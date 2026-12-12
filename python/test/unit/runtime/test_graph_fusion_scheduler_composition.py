"""Exercise the Inductor scheduler interface without compiling or launching a model."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import sympy
import torch
from torch._inductor import config
from torch._inductor.choices import InductorChoices
from torch._inductor.dependencies import MemoryDep, StarDep, WeakDep
from torch._inductor.scheduler import NodeUser, OutputNode, Scheduler
from torch._inductor.virtualized import V

from triton.experimental.graph_fusion import _engine_runtime as engine
from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule


def read(name):
    i = sympy.Symbol("i", integer=True)
    return MemoryDep(name, i, (i,), (sympy.Integer(65536),))


class Node:
    """Only the Scheduler node methods needed for enumeration and scoring."""
    def __init__(self, name, order, *, reads=(), outputs=(), template=False):
        self.name = name
        self.min_order = self.max_order = order
        self.read_writes = SimpleNamespace(reads=reads)
        self.outputs = outputs
        self.template = template

    def get_name(self):
        return self.name

    def get_operation_names(self):
        return {self.name}

    def get_outputs(self):
        return self.outputs

    def used_buffer_names(self):
        return [b.get_name() for b in self.outputs] + [r.name for r in self.read_writes.reads]

    def is_template(self):
        return self.template

    def is_reduction(self):
        return False

    def is_foreach(self):
        return False


def pair(name, *, dep=None, exported=False, alias=False, mutation=False, weak=False):
    consumer = Node("op_" + name, 1, reads=[read(name) if dep is None else dep])
    users = [NodeUser(consumer, is_weak=weak)]
    if exported:
        users.append(NodeUser(OutputNode(StarDep(name))))
    buf = SimpleNamespace(get_name=lambda: name, users=users,
                          get_aliases=lambda: ["base"] if alias else [],
                          get_mutations=lambda: ["base"] if mutation else [])
    return Node("src_" + name, 0, outputs=[buf]), consumer


@pytest.mark.parametrize("kwargs", [
    {"dep": WeakDep("x", mutating_buf="target"), "weak": True},
    {"dep": StarDep("x")},
    {"dep": read("different")},
    {"weak": True}, {"alias": True}, {"mutation": True}, {"exported": True},
])
def test_private_edge_requires_an_exclusive_value_read(kwargs):
    assert not engine._private_edge(*pair("x", **kwargs))


def test_fused_consumer_membership_and_template_boundary():
    src, dst = pair("x")
    group = Node("fused", 2, reads=[read("x")])
    assert not engine._private_edge(src, group)
    group.get_operation_names = lambda: {dst.name, "other"}
    assert engine._private_edge(src, group)
    for template in (src, group):
        template.template = True
        assert not engine._private_edge(src, group)
        template.template = False
    src.outputs[0].users.append(NodeUser(Node("outer_reader", 3)))
    assert not engine._private_edge(src, group)


def test_inductor_enumeration_preserves_eligibility_priority_and_primary_score():
    # Call the real pair enumeration, priority filter boundary, sort and score.
    exported = pair("public", exported=True)
    private = pair("private")
    rejected = pair("rejected")
    lower_priority = pair("later")
    pairs = [exported, private, rejected, lower_priority]
    nodes = [n for p in pairs for n in p]
    scheduler = SimpleNamespace(
        unfusable_node=lambda node: False,
        can_fuse=lambda a, b: (a, b) != rejected,
        get_possible_fusions_with_highest_priority=lambda ps: [p for p in ps if p != lower_priority],
        score_fusion_memory=lambda a, b: 64,
    )
    scheduler.score_fusion_key = lambda p: Scheduler.score_fusion_key(scheduler, p)
    stats = dict(scored_pairs=0, private_edges=0)
    with config.patch(aggressive_fusion=False), V.set_choices_handler(InductorChoices()):
        assert Scheduler.get_possible_fusions(scheduler, nodes) == [exported, private]
        with engine._scheduler_candidates(stats):
            assert Scheduler.get_possible_fusions(scheduler, nodes) == [private, exported]
            scheduler.score_fusion_memory = lambda a, b: 128 if a is exported[0] else 64
            assert Scheduler.get_possible_fusions(scheduler, nodes) == [exported, private]
    assert stats["scored_pairs"] == 4 and stats["private_edges"] == 2


@pytest.mark.parametrize("score_first", [False, True])
def test_nested_m58_and_matrix_choices_restore_after_compiler_error(score_first):
    from torch._inductor.codegen.triton import TritonKernel, TritonScheduling

    def hooks():
        return (TritonKernel.codegen_body, TritonKernel.codegen_kernel,
                TritonScheduling.generate_kernel_code_from_nodes, Scheduler.can_fuse,
                Scheduler.speedup_by_fusion, config.fx_graph_cache)

    prior = hooks()
    stats = dict(scored_pairs=0, private_edges=0)
    matrix = object()
    native = SimpleNamespace(get_mm_configs=Mock(return_value=[matrix]),
                             can_fuse=Mock(return_value=False),
                             score_fusion=Mock(return_value=(1, True, 64, -1)),
                             triton_kernel_kwargs=lambda cls, f, groups, kw: kw)
    graph = SimpleNamespace(sizevars=SimpleNamespace(size_hint=lambda n, fallback: int(n)),
                            get_dtype=lambda name: torch.float16)
    features = SimpleNamespace(numel=65536, reduction_numel=1, buf_accesses=lambda: ("a", "b"))
    scopes = [engine._scheduler_candidates(stats),
              p800_lm_schedule(buffer_bytes=1024, fp16_pointwise_only=True)]
    with V.set_graph_handler(graph), V.set_choices_handler(native):
        with pytest.raises(RuntimeError, match="lowering failed"), ExitStack() as stack:
            for scope in scopes if score_first else reversed(scopes):
                stack.enter_context(scope)
            assert V.choices.get_mm_configs("original") == [matrix]
            native.get_mm_configs.assert_called_once_with("original")
            src, dst = pair("x")
            assert not V.choices.can_fuse(None, src, dst, 64)
            V.choices.score_fusion(None, src, dst)
            native.score_fusion.assert_called_once_with(None, src, dst)
            assert stats["private_edges"] == 1
            fixed = {"fixed_config": object()}
            assert V.choices.triton_kernel_kwargs(None, features, [], fixed) is fixed
            kwargs = V.choices.triton_kernel_kwargs(None, features, [], {})
            assert kwargs["fixed_config"]["XBLOCK"] == 32768
            assert not config.fx_graph_cache
            raise RuntimeError("lowering failed")
        assert V.choices is native
        assert hooks() == prior


def test_waiting_compile_restores_original_codegen_hooks(monkeypatch):
    from torch._dynamo import convert_frame
    from torch._inductor.codegen.triton import TritonKernel, TritonScheduling

    def hooks():
        return (TritonKernel.codegen_body, TritonKernel.codegen_kernel,
                TritonScheduling.generate_kernel_code_from_nodes)

    lock = convert_frame.compile_lock
    waiting = Event()

    @contextmanager
    def observed_lock():
        waiting.set()
        with lock:
            yield

    def compile_second():
        with engine._scheduler_candidates(dict(scored_pairs=0, private_edges=0)):
            with p800_lm_schedule(buffer_bytes=2048):
                raise RuntimeError("second lowering failed")

    prior = hooks()
    # Any failure must leave global class methods usable for subsequent tests.
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            with p800_lm_schedule(buffer_bytes=1024):
                assert hooks() != prior
                with monkeypatch.context() as m:
                    m.setattr(convert_frame, "compile_lock", observed_lock())
                    second = pool.submit(compile_second)
                    assert waiting.wait(timeout=10)
            with pytest.raises(RuntimeError, match="second lowering failed"):
                second.result(timeout=10)
        assert hooks() == prior
    finally:
        (TritonKernel.codegen_body, TritonKernel.codegen_kernel,
         TritonScheduling.generate_kernel_code_from_nodes) = prior


@pytest.mark.parametrize("fuse_graph", [False, True])
def test_global_scoring_is_scoped_to_the_inner_compiler(monkeypatch, fuse_graph):
    graph = torch.fx.Graph()
    x = graph.placeholder("x")
    graph.output(graph.call_function(torch.ops.aten.neg.default, (x,)))
    gm = torch.fx.GraphModule({}, graph)
    monkeypatch.setenv("FLAGTREE_P800_ENGINE_SCHEDULE", "dual")
    monkeypatch.setenv("FLAGTREE_P800_BUFFER_FUSION", "0")
    monkeypatch.setenv("FLAGTREE_P800_STORAGE_CONTRACT", "off")
    monkeypatch.setattr(engine, "install_codegen", lambda: None)
    native = InductorChoices()
    old_state = engine._active.get()

    def fail(module):
        assert engine._active.get() is not old_state
        assert (V.choices is not native) == fuse_graph
        assert not config.fx_graph_cache and not config.fx_graph_remote_cache
        raise RuntimeError("inner compiler failed")

    with V.set_choices_handler(native), config.patch(fx_graph_cache=True, fx_graph_remote_cache=True):
        with pytest.raises(RuntimeError, match="inner compiler failed"):
            engine.compile_plans(gm, (), {}, fail, {}, fuse_graph=fuse_graph)
        assert V.choices is native and engine._active.get() is old_state
        assert config.fx_graph_cache and config.fx_graph_remote_cache
