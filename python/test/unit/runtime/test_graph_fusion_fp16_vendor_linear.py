"""The vendor FP16 Linear and ordinary Inductor must remain separate candidates."""
from unittest.mock import patch

import pytest
import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _operator_precision as precision


@pytest.fixture(scope="session")
def vendor():
    # Stock Torch CI has no P800 operator. A CPU-only fragment suffices to
    # exercise discovery and the fake ABI without requiring accelerator kernels.
    if hasattr(torch.ops._dynamo_workaround, 'linear'):
        yield torch.ops._dynamo_workaround.linear
    else:
        lib = torch.library.Library('_dynamo_workaround', 'FRAGMENT')
        lib.define('linear(Tensor input, Tensor weight, Tensor? bias=None) -> Tensor')
        # FX may keep an OpOverloadPacket after this test returns.
        # Keep its schema alive for the lifetime of this test module.
        global _linear_test_schema
        _linear_test_schema = lib
        yield torch.ops._dynamo_workaround.linear


def linear_graph(target, *, bias=True, keywords=False, effect=False, weight_dtype=torch.float16, bad_kw=None):
    graph = fx.Graph()
    mode = FakeTensorMode()
    def arg(name, shape, dtype):
        node = graph.placeholder(name)
        node.meta['val'] = FakeTensor(mode, torch.empty(shape, dtype=dtype, device='meta'), torch.device('cuda:0'))
        return node
    x = arg('x', (2, 7, 5), torch.float16)
    w = arg('weight', (3, 5), weight_dtype)
    b = arg('bias', (3,), torch.float16) if bias else None
    if effect:
        graph.call_method('zero_', (x,))
    args, kwargs = ((), dict(input=x, weight=w, bias=b)) if keywords else ((x, w, b), {})
    if bad_kw:
        kwargs[bad_kw] = x
    graph.output(graph.call_function(target, args, kwargs))
    return fx.GraphModule({}, graph), x.meta['val']


@pytest.mark.parametrize('keywords,bias,use_default', [(False, False, False), (True, True, True)])
def test_native_and_vendor_arithmetic_survive_capture(vendor, keywords, bias, use_default):
    gm, x = linear_graph(vendor.default if use_default else vendor, keywords=keywords, bias=bias)
    audit = []
    targets = lambda g: [n.target for n in g.graph.nodes if n.op == 'call_function']
    with torch.no_grad(), patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
            patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda g, *args, **kwargs: g):
        native = models.native_inductor_backend(audit=audit, environment_key='test',
                                                discover_fp16_islands=True)(gm, [x])
        reviewed = models.native_inductor_backend(audit=audit, environment_key='test',
                                                 vendor_fp16_linear=True)(gm, [x])
    assert targets(gm) == [vendor.default if use_default else vendor]
    assert targets(native) == [torch.ops.aten.linear.default]
    assert targets(reviewed) == [precision._linear._opoverload]
    assert models.FP16_LINEAR_ROUTE in audit[0]['precision_proposals']
    assert audit[1]['route'] == models.FP16_LINEAR_ROUTE and len(audit[1]['regions']) == 1
    value = precision._linear_fake(torch.empty((2, 7, 5), dtype=torch.half, device='meta'),
                                   torch.empty((3, 5), dtype=torch.half, device='meta'), None)
    assert value.shape == (2, 7, 3) and value.dtype == torch.float16


@pytest.mark.parametrize('case', ['aten', 'mixed', 'mutation', 'out', 'duplicate', 'other_device'])
def test_excludes_unproven_dispatch_and_writes(vendor, case):
    target = torch.ops.aten.linear.default if case == 'aten' else vendor.default
    gm, _ = linear_graph(target, effect=case=='mutation',
                         weight_dtype=torch.float32 if case=='mixed' else torch.float16,
                         bad_kw={'out':'out', 'duplicate':'input'}.get(case))
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=case!='other_device'):
        assert not models._fp16_linear_regions(gm)


def test_rejected_vendor_second_output_cannot_displace_native():
    from triton.experimental.graph_fusion._whole_model_selection import select_p800_inference_paths
    native, vendor = 'inductor_native', models.FP16_LINEAR_ROUTE
    def prepare(route):
        call = (lambda x: (x, x)) if route == native else (lambda x: (x, x-1))
        return call, {vendor} if route == native else set(), True
    def validate(pair):
        assert pair == (5, 5)
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end',return_value=[2.]):
        chosen, route = select_p800_inference_paths(prepare,5,validate,{},dtype='float16')
    assert route == native and chosen(5) == (5, 5)


@pytest.mark.parametrize('ambient', [True, False])
def test_autocast_preserves_original_dispatch(vendor, ambient):
    gm, _ = linear_graph(vendor.default)
    if not ambient:
        from torch.amp.autocast_mode import _enter_autocast, _exit_autocast
        linear = next(n for n in gm.graph.nodes if n.op == 'call_function')
        with gm.graph.inserting_before(linear):
            ctx = gm.graph.call_function(_enter_autocast, ('cuda', torch.bfloat16, True, False))
        with gm.graph.inserting_after(linear):
            gm.graph.call_function(_exit_autocast, (ctx,))
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
            patch.object(torch, 'is_autocast_enabled', return_value=ambient):
        assert not models._fp16_linear_regions(gm)
        precision.retain_vendor_fp16_linear(gm)
        assert any(n.target is vendor.default for n in gm.graph.nodes)
