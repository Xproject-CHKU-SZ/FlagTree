"""Regression coverage for local search under inference_mode and unsupported cost probes."""
import copy

import pytest
import torch
from torch import fx

from triton.experimental.graph_fusion._local_precision import LocalPrecisionSpace
from triton.experimental.graph_fusion._model_inductor import _ParameterPack
from triton.experimental.graph_fusion._model_pruning import ModelPruner, extract_regions

TYPES = [torch.float32, torch.float16, torch.bfloat16]
POLICIES = ("generated", "native_mul", "native")


class Region(torch.nn.Module):
    def __init__(self, effect):
        super().__init__()
        self.bias = torch.nn.Parameter(torch.arange(4).float() / 8, requires_grad=False)
        self.effect = effect

    def forward(self, x, *, index):
        if self.effect == "noop":
            x.add_(0)
        elif self.effect == "write":
            x.view_as(x).fill_(5)
        elif self.effect == "out":
            torch.add(x, 0, out=x)
        elif self.effect == "integer":
            index.zero_()
        elif self.effect == "alias":
            return x[:, 1:]
        elif self.effect == "local":
            x = x.clone()
            x.add_(0)
        return x + self.bias


class Model(torch.nn.Module):
    def __init__(self, effect):
        super().__init__()
        self.block = Region(effect)

    def forward(self, x, index):
        return self.block(x, index=index)


def space_for(mode, dtype, effect, device="cpu", *, capture=False):
    master = Model(effect).eval().to(device)
    low = copy.deepcopy(master).to(dtype)
    raw = torch.arange(12).float().reshape(4, 3).t().to(device)
    index = torch.tensor([1, 2, 3], device=device)
    record = {}

    def original(t, mask):
        return (t, mask), {}

    def native(t, mask):
        return (t.to(dtype), mask), {}

    with torch.inference_mode():
        if mode == "external":
            raw, index = raw.clone(), index.clone()
    graphs = None if capture else [fx.symbolic_trace(Model("local"))]
    with torch.inference_mode(mode == "internal"), torch.no_grad():
        try:
            space = LocalPrecisionSpace(low, source_tensors=dict(master.named_parameters()),
                                        prepare=native, source_prepare=original,
                                        validation_inputs=[((raw, index), {})], record=record,
                                        _captured_graphs=graphs)
        finally:
            assert not low.block._forward_hooks and not low.block._forward_pre_hooks
        assert record["zero_promotion_bitwise_equal"] and record["input_mutation_and_output_alias_checked"]
        for groups, expected in [((), low(raw.to(dtype), index)), (("block",), master(raw, index))]:
            torch.testing.assert_close(space.build(groups)(raw, index), expected, atol=0, rtol=0)


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("mode", ["internal", "external", "versioned"])
def test_pure_region_with_temporary_write(dtype, mode):
    space_for(mode, dtype, "local")


@pytest.mark.parametrize("dtype", TYPES)
def test_public_inference_capture(dtype):
    space_for("internal", dtype, "local", capture=True)


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("mode", ["internal", "versioned"])
@pytest.mark.parametrize("effect", ["noop", "write", "out", "integer", "alias"])
def test_observable_effect_rejected(dtype, mode, effect):
    reason = "floating input alias" if effect == "alias" else "mutates its input"
    with pytest.raises(ValueError, match=reason):
        space_for(mode, dtype, effect)


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("weight_type", TYPES)
@pytest.mark.parametrize("inference", [True, False])
def test_pack_refresh(dtype, weight_type, inference, device="cpu"):
    with torch.inference_mode(inference), torch.no_grad():
        param = torch.nn.Parameter(torch.arange(8).to(weight_type).to(device), requires_grad=False)
        pack = _ParameterPack(lambda x, p: x.float() + p, [1])
        x = torch.arange(8).to(dtype).to(device)
        for step in range(4):
            if step == 2:
                param.add_(2.)
            if step == 3:
                param = torch.nn.Parameter(param.clone() + 1., requires_grad=False)
            value = x + step
            torch.testing.assert_close(pack(value, param), value.float() + param.float(), atol=0, rtol=0)
            if step == 0:
                first = pack.entries[1]
            if step == 1:
                assert (first is pack.entries[1]) == (not inference)
            if step >= 2:
                assert first is not pack.entries[1]


def cpu_region(dtype, transpose=False):
    graph = fx.symbolic_trace(lambda x: (x * 8).to(torch.int64))

    class Record(fx.Interpreter):
        def run_node(self, node):
            value = super().run_node(node)
            node.meta["example_value"] = value
            return value

    x = (torch.arange(57 * 57).float().reshape(57, 57) / 8).to(dtype)
    if transpose:
        x = x.t()
    ref = Record(graph).run(x)
    assert torch.equal(ref, (x * 8).long())
    return graph


def pruner(resource):
    def forbidden(*args):
        raise AssertionError("unsupported region was measured")

    obj = ModelPruner({}, policies=POLICIES, resource_policy=resource)
    obj._measure = forbidden
    return obj


@pytest.mark.parametrize("dtype", TYPES + [torch.float64])
@pytest.mark.parametrize("resource", ["auto", "cluster", "sdnn"])
@pytest.mark.parametrize("transpose", [False, True])
def test_cpu_region_keeps_policies(dtype, resource, transpose):
    graph = cpu_region(dtype, transpose)
    key = extract_regions(graph)[0][0]["signature"]
    assert key == extract_regions(graph)[0][0]["signature"]
    obj = pruner(resource)
    assert obj.shortlist("native", [graph]) == list(POLICIES)
    assert obj.record["families"][-1]["state"] == "unsupported_domain_kept"
    assert not obj.record["calibration"] and not obj.cache


@pytest.mark.parametrize("dtype", TYPES + [torch.float64])
@pytest.mark.parametrize("transpose", [False, True])
def test_symbolic_shape_or_stride_does_not_specialize(dtype, transpose):
    from torch.fx.experimental.proxy_tensor import make_fx
    args = torch.ones(3, 7, dtype=dtype)
    if transpose:
        args = args.t()
    graph = make_fx(lambda a, b: a * b + a, tracing_mode="symbolic")(args, args.clone())
    obj = pruner("auto")
    assert obj.shortlist("dynamic", [graph]) == list(POLICIES)
    family = obj.record["families"][-1]
    assert family["state"] == "unsupported_domain_kept" and "symbolic" in family["reason"].lower()
    assert not obj.record["calibration"] and not obj.cache
