"""Template classification must not preempt Inductor or trust unvalidated calls."""
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
import torch
from torch._inductor.scheduler import Scheduler

from triton.experimental.graph_fusion import _p800_gemm_candidates as gemm


def node(kind, operation=None):
    body = SimpleNamespace(get_nodes=lambda: [SimpleNamespace(op="call_method", target=operation)])
    return SimpleNamespace(is_template=lambda: kind == "template", is_reduction=lambda: kind == "reduction",
                           get_nodes=lambda: [SimpleNamespace(_body=body if operation else None)])


@pytest.fixture
def scoped_scheduler():
    audit = []
    with patch("triton.experimental.graph_fusion._p800_inductor_gelu._on_p800", return_value=True), \
            patch("triton.experimental.graph_fusion._p800_matmul.native_template_eligibility",
                  return_value=nullcontext()), patch.object(Scheduler, "can_fuse") as native, \
            gemm.p800_gemm_candidates(torch.device("cuda:0"), audit):
        yield native, audit


def test_native_rejections_never_go_through_pointwise_inspection(scoped_scheduler):
    native, audit = scoped_scheduler
    native.return_value = False
    template = node("template")
    with patch.object(gemm, "template_boundary_eligibility", side_effect=AssertionError):
        for other in ("template", "template", "reduction"):
            assert not Scheduler.can_fuse(None, template, node(other))
    assert native.call_count == 3
    assert audit == [dict(event="native_template_rejections", pairs={"template": 2, "reduction": 1})]


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("operation,expected", [("add", True), ("to_dtype", True), ("sigmoid", False), (None, False)])
def test_native_shortcut_still_requires_supported_arithmetic(scoped_scheduler, reverse, operation, expected):
    native, audit = scoped_scheduler
    native.return_value = True
    pair = [node("template"), node("pointwise", operation)]
    if reverse:
        pair.reverse()
    assert Scheduler.can_fuse(None, *pair) is expected
    native.assert_called_once_with(None, *pair)
    if expected:
        assert not audit
    else:
        assert audit[0]["boundary"] == ("prologue" if reverse else "epilogue")
        assert audit[0]["operations"] == [operation or "unknown_body"]


@pytest.mark.parametrize("variant", [
    "scale", "reverse", "bias", "row", "strided_row", "wrong_bias", "other_buffer", "fp16", "nonfinite", "tensor", "prologue",
    "other_template", "after_scale",
])
def test_only_single_fp32_template_output_scale_is_admitted(scoped_scheduler, variant):
    import sympy
    from torch._inductor import ir
    from torch._inductor.loop_body import LoopBody
    from torch._inductor.sizevars import SizeVarAllocator
    from torch._inductor.virtualized import V, ops

    native, audit = scoped_scheduler
    native.return_value = True
    matrix = Mock(spec=ir.MultiTemplateBuffer)
    matrix.get_name.return_value = "mm"
    matrix.get_size.return_value = [2, 8]
    origin = torch.ops.aten.bmm.default if variant == "other_template" else torch.ops.aten.mm.default
    matrix.origins = [SimpleNamespace(target=origin)]
    bias = Mock()
    bias.get_dtype.return_value = torch.float32
    bias.get_size.return_value = [2, 8] if variant == "wrong_bias" else [8]
    if variant in ("row", "strided_row"):
        bias.get_size.return_value = [1, 8]
        bias.get_stride.return_value = [8, 1 if variant == "row" else 2]
    matrix.get_dtype.return_value = torch.float16 if variant == "fp16" else torch.float32
    template = node("template")
    template.get_template_node = lambda: matrix

    def body(index, reduction):
        x = ops.load("other" if variant == "other_buffer" else "mm", index[0])
        if variant in ("bias", "row", "strided_row", "wrong_bias"):
            x = ops.add(x, ops.load("bias", index[0] % 8))
        if variant == "tensor":
            y = ops.load("y", index[0])
        else:
            y = ops.constant(float("inf") if variant == "nonfinite" else 1.702, torch.float32)
        result = ops.mul(y, x) if variant == "reverse" else ops.mul(x, y)
        if variant == "after_scale":
            result = ops.add(result, ops.load("bias", index[0] % 8))
        return ops.store("out", index[0], result)

    i = sympy.Symbol("i", integer=True)
    with V.set_graph_handler(SimpleNamespace(sizevars=SizeVarAllocator())):
        loop = LoopBody(body, ([i], []), {i: 16}, [i], [])
    pointwise = node("pointwise")
    pointwise.get_nodes = lambda: [SimpleNamespace(_body=loop)]
    pair = (pointwise, template) if variant == "prologue" else (template, pointwise)
    expected = variant in ("scale", "reverse", "bias", "row")
    with V.set_graph_handler(SimpleNamespace(try_get_buffer=lambda name: bias if name == "bias" else None)):
        assert Scheduler.can_fuse(None, *pair) is expected
    assert bool(audit) == (not expected)

