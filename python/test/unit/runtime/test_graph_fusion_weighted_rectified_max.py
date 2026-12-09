import operator

import pytest
import torch
from torch._subclasses.fake_tensor import FakeTensorMode
from torch.fx import Graph, GraphModule

from triton.experimental.graph_fusion import _p800_strided_max as routing
from triton.experimental.graph_fusion import _p800_weighted_rectified_max as candidate


@pytest.mark.parametrize('keep,swap,scenario,expected', [
    (False,False,'private',1), (True,True,'private',1),
    (True,False,'index',0), (False,True,'shared_mul',0), (True,False,'other_axis',0),
    (False,False,'strided_x',0), (False,False,'vector_weights',0),
    (True,False,'1025_rows',0), (False,False,'fp16',0),
])
def test_only_private_values_replaced(keep, swap, scenario, expected):
    g=Graph()
    x, w = g.placeholder('x'), g.placeholder('w')
    mul=g.call_function(torch.ops.aten.mul.Tensor, (w,x) if swap else (x,w))
    relu=g.call_function(torch.ops.aten.relu.default,(mul,))
    log=g.call_function(torch.ops.aten.log1p.default,(relu,))
    axis=2 if scenario=='other_axis' else -2
    max_pair=g.call_function(torch.ops.aten.max.dim,(log,axis),{'keepdim':keep})
    values=g.call_function(operator.getitem,(max_pair,0))
    if scenario=='index':
        g.output((values,g.call_function(operator.getitem,(max_pair,1))))
    elif scenario=='shared_mul':
        g.output((values,mul))
    else:
        g.output(values)
    gm=GraphModule({},g)
    rows=1025 if scenario=='1025_rows' else 5
    shape=(2,rows,257)
    with FakeTensorMode():
        dtype=torch.float16 if scenario=='fp16' else torch.float32
        data=torch.empty(shape,device='cuda',dtype=dtype)
        if scenario=='strided_x':data=torch.empty((2,257,rows),device='cuda',dtype=dtype).transpose(1,2)
        x.meta['val']=data
        w.meta['val']=torch.empty(shape if scenario=='vector_weights' else (2,rows,1),device='cuda',dtype=dtype)
        for n in (mul,relu,log):n.meta['val']=torch.empty(shape,device='cuda',dtype=dtype)
        max_pair.meta['val']=log.meta['val'].max(dim=axis,keepdim=keep)
        values.meta['val']=max_pair.meta['val'][0]
    assert candidate.has_weighted_rectified_log_max(gm) == bool(expected)
    routing.route_strided_maxima(gm)
    assert candidate.optimize_weighted_rectified_log_max(gm)==expected
    assert sum(n.target==candidate.pool_op for n in g.nodes)==expected
    assert candidate.optimize_weighted_rectified_log_max(gm)==0
    if expected:
        data=torch.arange(2*rows*257,dtype=torch.float32).view(shape).cos()
        weights=torch.tensor([0.,-1.,.5,2.,1.]).repeat(2,1).unsqueeze(-1)
        reference=torch.log1p(torch.relu(data*weights)).max(dim=axis,keepdim=keep).values
        torch.testing.assert_close(gm(data,weights),reference,rtol=0,atol=0)



def test_dynamo_private_inplace_on_fresh_multiply():
    g = Graph()
    data, weights = g.placeholder('data'), g.placeholder('weights')
    multiplied = g.call_function(operator.mul, (data, weights))
    rectified = g.call_method('relu_', (multiplied,))
    logged = g.call_method('log1p_', (rectified,))
    reduced = g.call_function(torch.max, (logged,), {'dim': 1})
    g.output(g.call_function(operator.getitem, (reduced, 0)))
    gm = GraphModule({}, g)
    with FakeTensorMode():
        data.meta['example_value'] = torch.empty((3, 11, 257), device='cuda')
        weights.meta['example_value'] = torch.empty((3, 11, 1), device='cuda')
    original = gm.code
    assert candidate.has_weighted_rectified_log_max(gm)
    assert gm.code == original


@pytest.mark.skipif(not torch.cuda.is_available(), reason='requires a P800 device')
@pytest.mark.parametrize('shape,keep', [((17, 19), False), ((2, 41, 257), True), ((2, 1, 1024, 16), False)])
def test_device_special_values_and_strided_weights(shape, keep):
    # Last-dimension tails, the maximum supported row count, and nonpacked
    # weights all use the same source matcher and raw reduction as the model.
    torch.manual_seed(714)
    x = torch.randn(shape)
    x[..., :7] = torch.tensor([-0., 0., float('inf'), float('-inf'), float('nan'), -3., 2.])
    w = torch.rand((*shape[:-1], 3)).cuda()[..., 1:2]
    x = x.cuda()
    assert candidate._legal(x, w, -2)
    out = candidate.pool_op(x, w, -2, keep).cpu()
    split = torch.log1p(torch.relu(x * w))
    gold = routing._reductions[torch.ops.aten.max.dim](split, -2, keep)[0].cpu()
    assert out.shape == gold.shape and out.stride() == gold.stride()
    assert torch.equal(out.view(torch.int32), gold.view(torch.int32))
