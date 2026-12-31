"""CPU smoke tests run inside the pinned host release. No simulated time is performance evidence."""
from pathlib import Path
import json
import torch
import torch.nn.functional as F
import tempfile
from unittest.mock import patch
from bucket_policy import group, winner, summarize, confirm, verified, Recipes, measured_choice
from model_policy import digest
from residual_rows import rewrite
from attention_mask import realize


def check():
    import shape_routes
    from triton.experimental.graph_fusion import _p800_attention_route as att
    from triton.experimental.graph_fusion import _model_inductor as ind
    name='inductor_p800_subgraph_layout'
    assert 'fixed/'+name in shape_routes.catalog('float32')
    assert 'fixed/'+name not in shape_routes.catalog('float16')
    with patch.object(ind,'guarded_subgraph_backend',return_value=lambda a,b:a) as sub:
        shape_routes.lower('fixed/'+name,dict(dtype='float32'),{},[],{})
        sub.assert_called_once()
    old=(att._validation.get(),att.allow_linear_epilogue.get(),att.allow_gelu_epilogue.get())
    with shape_routes.projection_scope():
        assert att._validation.get()=='public' and att.allow_linear_epilogue.get() and att.allow_gelu_epilogue.get()
    assert old==(att._validation.get(),att.allow_linear_epilogue.get(),att.allow_gelu_epilogue.get())
    for rows in [1,2,3,7,11,12,13,63,64,65,127,191,2048,4096,8195]:
        span=(rows+11)//12
        assert [i for k in range(12) for i in range(k*span,min(rows,(k+1)*span))]==list(range(rows))
    import row_kernel
    from metadata_shapes import hoist_expand_sizes
    dynamic=[]
    def expanded(x,mask):
        return mask.unsqueeze(-1).expand(x.size()).to(x.dtype)+x
    def get_graph(gm,example):
        saved=[]
        result=hoist_expand_sizes(gm,saved)
        dynamic.append(saved)
        return result.forward
    dyn=torch.compile(expanded,backend=get_graph,fullgraph=True,dynamic=None)
    for b,n in [(4,45),(6,113),(2,67)]:
        a=torch.randn((b,n,8),dtype=torch.float16)
        m=torch.rand((b,n))>.5
        for v in (a,m):
            for axis in (0,1):torch._dynamo.mark_dynamic(v,axis)
        assert torch.equal(expanded(a,m),dyn(a,m))
    assert len(dynamic)==1 and dynamic[0][0]['symbolic']==2,dynamic
    def keep(x):
        return x.size()
    assert not hoist_expand_sizes(torch.fx.symbolic_trace(keep),[]).graph.find_nodes(
        op="call_method",target="expand")
    assert group('forward',(16,129)) != group('forward',(16,128))
    assert group('forward',(2,20)) != group('forward',(16,20))
    assert group('encode_images',(16,3,64,64)) != group('forward',(16,64))
    assert winner({'eager':5,'ft':5}) == 'eager'
    assert summarize([{'eager':[1,3,2],'x':[4]},{'eager':[3]}])=={'eager':2.5}
    for invalid in (0,-1,float('nan'),float('inf')):
        try:winner({'eager':5,'ft':invalid})
        except ValueError:pass
        else:raise AssertionError("bad timing")
    good=dict(group='x',route='ft',ns=7,vendor_ns=9,inside=1,builds=0,tuning=0)
    recipe={'x':'ft'}
    assert confirm([good],recipe)==recipe
    for k,v in [('ns',10),('inside',0),('builds',1),('tuning',10)]:
        assert confirm([dict(good,**{k:v})],recipe)=={'x':'eager'}
    summary=dict(rows=[good],complete=True,expected=1,errors=0,baseline=.5,score=.5,public=True)
    assert verified(summary,recipe,.5)
    a=dict(summary,routes=recipe,rows=[dict(good,digest='original')])
    b=dict(a,routes={'x':'hybrid'},rows=[dict(a['rows'][0],route='hybrid',ns=5)])
    assert measured_choice([a,b],.5)[0]==b['routes']
    assert measured_choice([a,dict(b,score=.47)],.5)[0]==recipe
    assert measured_choice([dict(a,score=.9)],.5)[0]=={'x':'eager'}
    try:measured_choice([a,dict(b,rows=[dict(b['rows'][0],digest='different')])],.5)
    except ValueError:pass
    else:raise AssertionError('unpaired inputs')
    for fld,v in [('expected',2),('score',.525),('score',.475),('public',False),('complete',False)]:
        assert not verified(dict(summary,**{fld:v}),recipe,.5)
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp)/'abc';p.mkdir()
        c=Recipes(p,{'dtype':32},['ft'],.5)
        rec=c.publish(p,recipe,summary,{})
        assert c.load() is None and c.state=='unsealed'
        (p/'execution.json').write_text(json.dumps(dict(phase='done',length_cache=rec)))
        (p/'eval.json').write_text(json.dumps(dict(status='Success',main_score=.5)))
        (p/'length-result.json').write_text(json.dumps(summary))
        with patch('bucket_policy.sealed',return_value=True):
            assert c.load()==rec
            (p/'length-result.json').write_text(json.dumps(dict(summary,rows=[])))
            assert c.load() is None
        assert c.key != Recipes(p,{'dtype':16},['ft'],.5).key

    def residual(x,y,w,b):
        s=x+y
        a=F.layer_norm(s,(64,),w,b,1e-5)
        return a,s
    def simulated(x,y,w,b,eps,dual):
        return F.layer_norm(x+y,(64,),w,b,eps),x+y
    def backend(gm,examples):
        r,sites=rewrite(gm,pair=simulated,cpu=True)
        assert sites[0]['dual']
        return r.forward
    fn=torch.compile(residual,backend=backend,fullgraph=True,dynamic=False)
    for d in (torch.float32,torch.float16):
        xs=[torch.randn(sz,dtype=d)for sz in ((17,64),(17,64),(64,),(64,))]
        for a,b in zip(residual(*xs),fn(*xs)):assert torch.equal(a,b)

    import vendor_sdpa
    g=torch.fx.Graph()
    q,k,v,c,y,n=[g.placeholder(t) for t in 'qkvcyn']
    w=g.call_function(torch.ops.aten.where.self,(c,y,n))
    w.meta['val']=torch.ones(3,1,13,13)
    def add():
        return g.call_function(torch.ops.kl3_f06.vendor_sdpa.default,(q,k,v,w,0.,False,None,False))
    one=add()
    stats=[];realize(g,stats)
    assert not stats
    two=add()
    realize(g,stats)
    assert len(stats)==1 and w.meta['inductor_realize_to_strides']
    w.meta.clear();w.meta['val']=torch.ones(3,1,13,13)
    g.output([one,two,w])
    realize(g,stats)
    assert len(stats)==1 and 'inductor_realize_to_strides' not in w.meta
    print('length policy, independent guards, mixed mask consumers and dynamic row pattern passed')
