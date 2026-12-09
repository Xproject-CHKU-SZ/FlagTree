import pytest
import torch
from torch.fx.experimental.proxy_tensor import make_fx

from triton.experimental.graph_fusion._scalar_projection import fold_scalar_projections
from triton.experimental.graph_fusion._storage_layout import propagate_dense_writes, transparent_op, writable_strides


@torch.library.custom_op('storage_proof_test::writer', mutates_args=())
def _write(x: torch.Tensor, stride: list[int]) -> torch.Tensor:
    return torch.empty_strided(x.shape, stride, dtype=x.dtype, device=x.device).copy_(x)


@_write.register_fake
def _fake_write(x, stride):
    return torch.empty_strided(x.shape, stride, dtype=x.dtype, device=x.device)


@transparent_op('storage_proof_test::flatten_then_cos')
def _flatten(x: torch.Tensor) -> torch.Tensor:
    return x.flatten().cos()


@_flatten.register_fake
def _fake_flatten(x):
    return x.new_empty((x.numel(),))


@transparent_op('storage_proof_test::reads_strides')
def _stride_branch(x: torch.Tensor) -> torch.Tensor:
    flat=x.contiguous().view(-1)
    return flat.sin() if x.is_contiguous() else flat.cos()


@_stride_branch.register_fake
def _fake_branch(x):
    return x.new_empty((x.numel(),))


@pytest.mark.parametrize('shape',[(2,3,5),(4,3)])
@pytest.mark.parametrize('mode,expected',[('private',1),('shared_agree',1),('shared_disagree',0),('escape',0),
                                         ('view_escape',0),('capability',0),('metadata',0),('opaque',0),
                                         ('stride_branch',0)])
def test_layout_demands(shape,mode,expected):
    x=torch.randn(shape)
    stride=x.transpose(0,1).contiguous().transpose(0,1).stride()
    def fn(x):
        y=_write(x,list(stride))
        if mode=='opaque':
            return torch.ops.aten.sin.default(y)
        if mode=='stride_branch':
            return _stride_branch(y)
        z=_flatten(y)
        if mode=='shared_agree':
            return z,_flatten(y)
        if mode=='shared_disagree':
            return z,y.sin()
        if mode=='view_escape':
            return z,y.transpose(0,1)
        if mode=='escape':
            return z,y
        return z
    gm=make_fx(fn,tracing_mode='fake')(x)
    node=next(n for n in gm.graph.nodes if n.target==_write._opoverload)
    writable_strides(_write._opoverload,'stride',(0,) if mode=='capability' else ())
    if mode=='metadata':
        first=next(iter(node.users))
        first.meta['eager_input_vals']=((x,),{})
    assert propagate_dense_writes(gm)==expected
    assert not propagate_dense_writes(gm)
    gm.recompile()
    torch.testing.assert_close(gm(x),fn(x),check_stride=True)


@pytest.mark.parametrize('op,limit,expected',[(torch.maximum,float('-inf'),1),(torch.minimum,float('inf'),1),
                                              (torch.maximum,0.,0),(torch.minimum,float('nan'),0),
                                              (torch.add,0.,0)])
def test_scalar_proof(op,limit,expected):
    x=torch.tensor([-2147483648,0,2139095040,-8388608,2143289410,-4194280,1],dtype=torch.int32).view(torch.float32)
    def fn(x):
        return op(torch.full([1],limit),torch.clone(x))
    gm=make_fx(fn,tracing_mode='fake')(x)
    assert fold_scalar_projections(gm, device_type='cpu')==expected
    gm.recompile()
    if expected:
        # The actual compiled selector returns operand bits on unordered comparisons.
        assert torch.equal(gm(x).view(torch.int32),x.view(torch.int32))
    else:
        torch.testing.assert_close(gm(x),fn(x),equal_nan=True)


@pytest.mark.parametrize('kind',['input','returned_alias','shared','broadcast'])
def test_public_storage(kind):
    x=torch.zeros(1 if kind=='broadcast' else 8)
    def fn(x):
        a=x if kind=='input' else x.clone()
        b=torch.maximum(torch.full([8],float('-inf')),a)
        return (a,b) if kind=='returned_alias' else (b,a.sin()) if kind=='shared' else b
    gm=make_fx(fn,tracing_mode='fake')(x)
    assert not fold_scalar_projections(gm, device_type='cpu')


def test_inverse_permutation_and_conflicting_readers():
    x = torch.randn(2, 3, 5, 7)
    stride = (105, 7, 21, 1)
    writable_strides(_write._opoverload, 'stride', ())
    for conflict in (False, True):
        def fn(x):
            y = _write(x, list(stride))
            z = _flatten(y.permute(2, 0, 3, 1))
            return (z, _flatten(y)) if conflict else z
        gm = make_fx(fn, tracing_mode='fake')(x)
        assert propagate_dense_writes(gm) == int(not conflict)
        assert not propagate_dense_writes(gm)
        gm.recompile()
        torch.testing.assert_close(gm(x), fn(x), check_stride=True)


@pytest.mark.parametrize('choice', [False, True])
def test_selector_without_extremum(choice):
    def fn(x, y):
        return torch.where(torch.full([1], choice, dtype=torch.bool), x.sin(), y.cos())
    x, y = torch.randn(9), torch.randn(9)
    gm = make_fx(fn, tracing_mode='fake')(x, y)
    assert fold_scalar_projections(gm, device_type='cpu') == 1
    gm.recompile()
    assert torch.equal(gm(x, y), fn(x, y))


@pytest.mark.skipif(not torch.cuda.is_available(), reason='requires a Triton device')
@pytest.mark.parametrize('kind', ['upper', 'lower', 'select'])
def test_compiled_operand_bits(kind):
    """Compare emitted and folded programs on the same input, including NaN payloads."""
    bits = torch.tensor([-2147483648, 0, 2139095040, -8388608, 2143289410, -4194280, 1, -1],
                        dtype=torch.int32, device='cuda')
    x = bits.view(torch.float32)

    def fn(x):
        value = x.clone()
        if kind == 'upper':
            return torch.minimum(torch.full([1], float('inf'), device=x.device), value)
        if kind == 'lower':
            return torch.maximum(torch.full([1], float('-inf'), device=x.device), value)
        return torch.where(torch.full([1], True, dtype=torch.bool, device=x.device), value, x.sin())

    old = make_fx(fn, tracing_mode='fake')(x)
    new = make_fx(fn, tracing_mode='fake')(x)
    assert fold_scalar_projections(new) == 1
    new.graph.eliminate_dead_code()
    new.recompile()
    for program in (old, new):
        actual = torch.compile(program, backend='inductor', fullgraph=True)(x)
        assert torch.equal(actual.view(torch.int32), bits)
