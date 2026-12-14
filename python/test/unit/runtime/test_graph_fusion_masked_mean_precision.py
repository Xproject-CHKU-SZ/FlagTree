"""Preserve the two original ATen sums without changing operand precision."""
import operator

import pytest
import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion._p800_model_schedule import preserve_masked_mean_sums


def make_pair(dtype, weight, n, width, style, *, dense=False, op=operator.mul, axis=1, source=torch.int64):
    graph = fx.Graph()
    data, mask = graph.placeholder('data'), graph.placeholder('mask')
    mode = FakeTensorMode()
    shape = (2, n, width)

    def fake(t, dt):
        t.meta['val'] = FakeTensor(mode, torch.empty(shape, device='meta', dtype=dt), torch.device('cuda:0'))

    fake(data, dtype)
    base = torch.empty(shape if dense else (2, n, 1), device='meta', dtype=source)
    mask.meta['val'] = FakeTensor(mode, base.expand(shape), torch.device('cuda:0'))
    keep = style == 'aten'
    if style == 'aten':
        cast = graph.call_function(torch.ops.aten._to_copy.default, (mask,), {'dtype': weight})
        product = graph.call_function(torch.ops.aten.mul.Tensor, (cast, data))
        num = graph.call_function(torch.ops.aten.sum.dim_IntList, (product, [-2], keep), {'dtype': torch.float32})
        den = graph.call_function(torch.ops.aten.sum.dim_IntList, (cast, [axis], keep))
        floor = graph.call_function(torch.ops.aten.clamp_min.default, (den, 0.001))
        out = graph.call_function(torch.ops.aten.div.Tensor, (num, floor))
    elif style == 'method':
        cast = graph.call_method({torch.float16: 'half', torch.bfloat16: 'bfloat16', torch.float32: 'float'}[weight], (mask,))
        product = graph.call_method('mul', (data, cast))
        num = graph.call_method('sum', (product,), {'dim': 1})
        den = graph.call_function(torch.sum, (), {'input': cast, 'dim': axis, 'dtype': torch.float32})
        floor = graph.call_method('clamp', (den,), {'min': 1e-9})
        out = graph.call_method('div', (num, floor))
    else:
        cast = graph.call_method('to', (mask, weight))
        product = graph.call_function(op, (data, cast))
        num = graph.call_function(torch.sum, (product, 1))
        den = graph.call_method('sum', (cast, axis))
        floor = graph.call_function(torch.clamp, (den,), {'min': 0.001})
        out = graph.call_function(operator.truediv, (num, floor))
    fake(cast, weight)
    fake(product, torch.promote_types(dtype, weight))
    graph.output((out, num, den, product, floor))
    return fx.GraphModule({}, graph), num, den


@pytest.mark.parametrize('dtype,weight', [
    (torch.float32, torch.float32), (torch.float16, torch.float16), (torch.bfloat16, torch.bfloat16),
    (torch.float16, torch.float32), (torch.bfloat16, torch.float32), (torch.float16, torch.bfloat16),
])
@pytest.mark.parametrize('style', ['aten', 'method', 'function'])
@pytest.mark.parametrize('n,width,source', [
    (13, 384, torch.int64), (18, 47, torch.bool), (65, 129, torch.int32), (119, 384, torch.int64),
    (128, 64, torch.bool), (151, 193, torch.int64), (513, 63, torch.int32),
])
def test_masked_mean_original_reductions(dtype, weight, style, n, width, source):
    gm, num, den = make_pair(dtype, weight, n, width, style, source=source)
    gen = torch.Generator().manual_seed(154)
    x = torch.randn((2, width, n), generator=gen).transpose(1, 2).to(dtype)
    mask = torch.randint(2, (2, n, 1), generator=gen).to(source)
    mask[0].zero_()
    mask = mask.expand_as(x)
    expected = gm(x, mask)
    report, = preserve_masked_mean_sums(gm)
    assert report['length'] == n
    assert num.target is den.target and 'precision_native_' in str(num.target)
    assert not preserve_masked_mean_sums(gm)
    actual = gm(x, mask)
    assert len(actual) == len(expected)
    for result, ref in zip(actual, expected):
        assert result.dtype == ref.dtype and result.shape == ref.shape and result.stride() == ref.stride()
        assert torch.equal(result.contiguous().view(torch.uint8), ref.contiguous().view(torch.uint8))


@pytest.mark.parametrize('kwargs', [
    dict(n=64), dict(n=1), dict(dense=True), dict(axis=0), dict(op=operator.add), dict(source=torch.float32)
])
def test_unrelated_reductions_are_unchanged(kwargs):
    kwargs = dict(kwargs)
    gm, _, _ = make_pair(torch.float16, torch.float32, kwargs.pop('n', 119), 384, 'function', **kwargs)
    before = gm.code
    assert not preserve_masked_mean_sums(gm)
    assert gm.code == before


@pytest.mark.parametrize('dtype', [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize('n', [18, 119])
def test_masked_mean_native_entry_uses_private_copy(dtype, n):
    from unittest.mock import patch
    from triton.experimental.graph_fusion._model_inductor import compile_native_inductor

    gm, _, _ = make_pair(dtype, torch.float32, n, 384, 'method')
    args = [torch.randn(2, n, 384).to(dtype), torch.randint(2, (2, n, 1)).expand(2, n, 384)]
    before = gm.code
    with patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda gm, xs, **kwargs: gm) as compiler:
        cpu = compile_native_inductor(gm, args, on_p800=False)
        kl3 = compile_native_inductor(gm, args, on_p800=True)
    assert compiler.call_count == 2
    assert gm.code == before == cpu.code
    assert len([v for v in kl3.graph.nodes if 'precision_native_' in str(v.target)]) == 2
    for actual, expected in zip(kl3(*args), gm(*args)):
        torch.testing.assert_close(actual, expected, atol=0, rtol=0, equal_nan=True)
