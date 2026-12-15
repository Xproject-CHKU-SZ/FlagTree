"""Live KL3 arguments, allocation-only graph outputs, and calibration lifetimes."""
from types import SimpleNamespace
from unittest.mock import patch
import weakref

import pytest
import torch

from triton.experimental.graph_fusion._model_inductor import split_output_allocations
from triton.experimental.graph_fusion._whole_model_selection import ModelRoute, select_whole_model

TYPES = [torch.float32, torch.float16, torch.bfloat16]


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("sized", [True, False])
@pytest.mark.parametrize("native", [True, False])
@pytest.mark.parametrize("affine", [True, False])
def test_live_layernorm_slots(dtype, sized, native, affine, device="cpu"):
    from contextlib import nullcontext
    from triton import runtime
    from triton.backends.xpu import driver as xpu_driver
    from triton.experimental.graph_fusion import _p800_bound_launch as binding
    from triton.experimental.graph_fusion._p800_reduce import _bind_layernorm_launch

    calls, streams, held = [], [71, 78], []
    launcher = type("Launcher", (), {"__module__": xpu_driver.__name__, "supports_sized_pointers": True})()
    launcher.launch = lambda *args: calls.append(args)
    metadata = SimpleNamespace(is_sdnn=False, tensor_args=[0] if sized else [])
    binary = SimpleNamespace(run=launcher, metadata=metadata, function=55, packed_metadata=())
    current = torch.cuda.current_device() if device == "cuda" else None
    active = SimpleNamespace(get_current_device=lambda: current, get_current_stream=lambda _: streams[len(calls)])

    def allocate(shape, stride, dtype):
        return torch.empty_strided(shape, stride, device=device, dtype=dtype)

    def inputs():
        return tuple(torch.empty(size, dtype=dtype, device=device)
                     for size in ([(7, 32), (32,)] + [(32,)] * (2 if affine else 0)))

    with torch.no_grad(), patch.object(runtime, "driver", SimpleNamespace(active=active)), patch.object(
            torch._C._dynamo.guards, "_empty_strided_cuda", allocate), (
            nullcontext() if native else patch.object(binding, "_pack_launch", return_value=None)):
        run = _bind_layernorm_launch(binary, SimpleNamespace(pre_run_hooks=[]), 12, inputs(), affine)
        for pos in range(2):
            args = inputs()
            out = run(args)
            assert out is not None and out.shape == args[0].shape and out.dtype == dtype
            tensors = (*args, out) if affine else (*args, args[1], args[1], out)
            held.append(tensors)
            assert calls[-1][3] == streams[pos]
            assert calls[-1][9:] == tuple((t.data_ptr(), t.numel()) if sized else t.data_ptr() for t in tensors)
    assert len(calls) == 2
    assert all(a.data_ptr() != b.data_ptr() for a, b in zip(*held))


def make_layout(dtype, allocation, container, device, read=False):
    g = torch.fx.Graph()
    x = g.placeholder("x")
    y = g.call_method("contiguous", (x,))
    args = ((5, 4), (1, 5)) if "strided" in str(allocation) else ((5, 4),)
    buf = g.call_function(allocation, args, {"device": torch.device(device), "dtype": dtype})
    items = [y, buf, x, buf]
    if read:
        items.append(g.call_method("clone", (buf,)))
    g.output(container(items))
    return torch.fx.GraphModule({}, g)


FACTORIES = [torch.empty, torch.empty_strided, torch.ops.aten.empty.memory_format,
             torch.ops.aten.empty_strided.default]


@pytest.mark.parametrize("dtype", TYPES + [torch.int64, torch.bool])
@pytest.mark.parametrize("allocation", FACTORIES)
@pytest.mark.parametrize("container", [list, tuple])
def test_unwritten_storage_materialized_once(dtype, allocation, container, device="cpu"):
    gm = make_layout(dtype, allocation, container, device)
    audit = []
    x = torch.arange(20).reshape(4, 5).float().to(device).t()

    def lower(graph, examples):
        assert not any(n.target in FACTORIES for n in graph.graph.nodes)
        assert len(graph(*examples)) == 2
        audit.append({})
        return graph

    call = split_output_allocations(gm, (x,), lower, audit)
    assert call is not None
    assert audit[0]["output_allocations"] == {"output_slots": [[1, 3]], "validated_slots": [0, 2]}
    saved = []
    for data in (x, x + 1):
        values = call(data)
        assert type(values) is container
        y, a, passed, b = values
        assert a is b and passed is data and a.dtype == dtype and a.device == data.device
        assert tuple(a.shape) == (5, 4) and a.stride() == ((1, 5) if "strided" in str(allocation) else (4, 1))
        assert y.is_contiguous() and torch.equal(y.cpu(), data.cpu())
        saved.append(a)
    assert saved[0].data_ptr() != saved[1].data_ptr()


@pytest.mark.parametrize("allocation", FACTORIES)
def test_scratch_with_reader_is_not_removed(allocation):
    gm = make_layout(torch.float32, allocation, tuple, "cpu", read=True)
    assert split_output_allocations(gm, (), None, []) is None


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("reject", [False, True])
def test_validation_releases_outputs_before_measurement(dtype, reject, device="cpu"):
    refs = []
    x = torch.ones(4, dtype=dtype, device=device)

    def validate(name, output, args, kwargs):
        refs.append(weakref.ref(output))
        if reject and name == "last":
            raise AssertionError("reject")

    def measure(call):
        assert len(refs) == 3 and all(ref() is None for ref in refs)
        return [1., 1.]

    record = {}
    routes = {key: ModelRoute(lambda t: t.clone()) for key in ("first", "second", "last")}
    select_whole_model(routes, validation_inputs=[((x,), {})], validate=validate, measure=measure,
                       record=record, rounds=2)
    assert len(record["rejected"]) == int(reject)
