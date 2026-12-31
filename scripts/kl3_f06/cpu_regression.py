"""Host-only tests. No CUDA memory, GPU launch or model accuracy claim."""
import json
import os
from unittest.mock import patch
import torch
import torch.nn.functional as F
import f06
from torch import _dynamo
from torch.fx.experimental.symbolic_shapes import ShapeEnv
from torch._subclasses.fake_tensor import FakeTensorMode
import tensor_entry as entry
import segmented_execution as seg
from task_paths import selected_task_backend

assert os.environ['CUDA_VISIBLE_DEVICES']==os.environ['XPU_VISIBLE_DEVICES']==''
f06.activate()
assert f06.verify()==147
from triton.experimental.graph_fusion import _model_inductor as ind, _p800_inductor_gelu as platform
from triton.experimental.graph_fusion import _p800_candidate_capture as cap
from triton.experimental.graph_fusion import _operator_precision as op
from torch.fx import Graph,GraphModule


def linear(target, bias, kwargs=False, invalid=False):
    mode=FakeTensorMode(shape_env=ShapeEnv(),allow_non_fake_inputs=True)
    with mode:
        size=mode.shape_env.create_unbacked_symint()
        x=torch.empty(2,size,7,dtype=torch.float32,device='cuda:0')
        w=torch.empty(11,9 if invalid else 7,dtype=torch.float32,device='cuda:0')
        b=torch.empty(11,dtype=torch.float32,device='cuda:0')
    g=Graph()
    args=[x,w]+([b]if bias else [])
    nodes=[g.placeholder(v) for v in ['x','w','b'][:len(args)]]
    z=g.call_function(target,() if kwargs else tuple(nodes),dict(zip(('input','weight','bias'),nodes))if kwargs else {})
    g.output(z)
    gm=GraphModule({},g)
    with patch.object(platform,'_on_p800',return_value=True),patch.object(op,'_linear_fake',wraps=op._linear_fake) as fake:
        try:
            ind.refresh_graph_metadata(gm,args)
        except RuntimeError as exc:
            if not invalid or 'contraction dimension mismatch' not in str(exc):raise
            return 'invalid rejected'
        assert not invalid and fake.call_count==1
        result=z.meta['example_value']
        assert result.device==x.device and result.dtype==x.dtype
        assert tuple(map(str,result.shape))==('2',str(size),'11')
        assert tuple(map(str,z.meta['val'].shape))==tuple(map(str,result.shape))
        return 'symbolic shape retained'


def route():
    _dynamo.reset()
    def f(x):return x.sin()+3
    calls=[]
    def lower(name):
        def backend(gm,xs):
            def body(*xs):
                calls.append(name)
                return gm.forward(*xs)
            return body
        return backend
    x=torch.tensor([1.,-2.])
    with cap.shared_candidate_capture():
        a=cap.compile_forward(f,backend=lower('public1'))
        b=cap.compile_forward(f,backend=lower('public2'))
        for fn in (a,b):torch.testing.assert_close(fn(x),f(x))
    assert calls==['public1','public2'],calls
    old=False
    try:
        _dynamo.run(f)(x)
    except LookupError as exc:
        assert 'f06_candidate_lowering' in str(exc)
        old=True
    assert entry.begin_task({'model':'unrelated'})=='unchanged'
    entry.begin_task({'model':'nomic-ai/nomic-embed-text-v2-moe'})
    assert not _dynamo.eval_frame._debug_get_cache_entry_list(f)
    new=torch.compile(f,backend=lower('task'),dynamic=True)
    for v in (x,x.repeat(3)):torch.testing.assert_close(new(v),f(v))
    assert calls==['public1','public2','task','task']
    return dict(calls=calls,prior_stale_capture_reproduced=old)


def lengths():
    class Adapter:
        def forward(self,x):return x+1
        def encode_images(self,x):return x+2
        def encode_texts(self,x):return x+3
    out={}
    for name,count in [('forward',320),('encode_images',32),('encode_texts',157)]:
        _dynamo.reset()
        seen=[]
        def backend(gm,inputs):
            def actual(*values):
                seen.append(_dynamo.config.recompile_limit)
                return gm.forward(*values)
            return actual
        rec={};a=Adapter()
        old=(_dynamo.config.recompile_limit,_dynamo.config.accumulated_recompile_limit)
        limit=entry.graph_limit(name,count)
        fn=entry.bind(a,name,backend,seg,rec,limit=limit)
        sizes=[60,41,33,26,21,45,29,31,43]+list(range(62,93))
        if name=='encode_images':sizes=sizes[:12]
        for n in sizes:
            v=torch.arange(n,dtype=torch.float32)
            assert torch.equal(fn(v),getattr(a,name)(v))
            assert old==(_dynamo.config.recompile_limit,_dynamo.config.accumulated_recompile_limit)
        assert seen==[limit]*len(sizes) and rec[name]['recompile_limit']==limit
        out[name]=dict(calls=len(seen),limit=limit)
    return out


def arithmetic():
    # A private FP16 graph whose intermediate sum can exceed 65504.
    # The observable output is a normalized FP16 tensor.
    import operator
    g=Graph()
    x=g.placeholder('x'); y=g.placeholder('y')
    add=g.call_function(operator.add,(x,y))
    result=g.call_function(operator.truediv,(add,4.0))
    g.output((result,))
    gm=GraphModule({},g)
    a=torch.tensor([60000.,-60000.,0.25],dtype=torch.float16)
    b=torch.tensor([50000.,-50000.,0.5],dtype=torch.float16)
    expect=(a.float()+b.float())/4
    assert torch.isinf(gm(a,b)[0]).sum().item()==2
    ind.refresh_graph_metadata(gm,[a,b])
    fixed=ind.promote_whole_graph(gm,[a,b])
    r=fixed(a,b)[0]
    assert r.dtype==a.dtype and torch.equal(r,expect.half()) and torch.isfinite(r).all()
    for typ in ('float16','float32'):
        with patch.object(ind,'inductor_backend',return_value='checked') as builder:
            picked=selected_task_backend(seg,ind,{'dtype':typ},{'selection':{'route':'inductor_checked_outputs'}},{'atol':.003,'rtol':.003},[],'case')
            assert picked=='checked' and builder.call_args.kwargs['candidate_names']==seg.checked_routes(typ)
            assert 'original' not in seg.checked_routes(typ)
    return dict(stored_finite=3,output_dtype=str(r.dtype),max_error=float((r.float()-expect).abs().max()))


if __name__=='__main__':
    torch.set_num_threads(1)
    results={'library':str(torch.__version__),'version':f06.__version__,'device':'CPU',
             'platform_for_symbolic_test':'mocked P800 predicate with FakeTensor, no hardware'}
    with torch.no_grad():
        results['linear']=[linear(target,b,k) for target in (F.linear,torch.ops.aten.linear.default)
                           for b in (True,False)for k in (True,False)]
        results['invalid']=linear(F.linear,False,invalid=True)
        results['routing']=route()
        results['precision']=arithmetic()
        results['limits']=lengths()
    print(json.dumps(results))
