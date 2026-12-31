"""Host controls only. Timing below is synthetic and never reported as hardware performance."""
import os
from unittest.mock import patch
from types import SimpleNamespace
import torch
from torch.nn import functional as F
from triton.runtime import autotuner
from triton.backends.compiler import GPUTarget
import ft_runtime as rt
import ft_tiles
from joint_graph import Program, selection, Space, Region, Packed, materialize
from joint_ft import JointSession, project
from joint_searcher import explore
from shape_binding import guarded
from shape_routes import guards

def pair(x,y,w,b,eps,dual):
    z=x+y
    return F.layer_norm(z,(w.numel(),),w,b,eps),z if dual else None

class Net(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.a=torch.nn.Linear(64,64)
        self.b=torch.nn.Linear(64,64)
        self.c=torch.nn.Linear(64,64)
        self.ln=torch.nn.LayerNorm(64)
        self.d=torch.nn.Linear(64,128)
        self.e=torch.nn.Linear(128,64)
        self.ln2=torch.nn.LayerNorm(64)
    def forward(self,x):
        a,b,c=self.a(x),self.b(x),self.c(x)
        skip=a*b+c+x
        y=self.ln(skip)
        z=self.e(F.gelu(self.d(y)))+y
        return self.ln2(z),skip


def check():
    from bucket_policy import executed,confirm,verified,measured_choice
    route='joint/abc/1'
    event=dict(route=route,applied=route,cover='abc',group='g',digest='d',ns=81,vendor_ns=100,
               inside=0,graph_count=1,calls=1,tuning=0,builds=0)
    plan={'g':route}
    trial=dict(complete=True,public=True,errors=0,baseline=.6,score=.6,rows=[event],routes=plan,expected=1)
    assert executed(event) and verified(trial,plan,.6)
    assert measured_choice([trial],.6)[0]==plan
    assert all(not executed(dict(event,**diff)) for diff in (
        dict(calls=0),dict(cover='wrong'),dict(applied='eager'),dict(graph_count=2),dict(route='residual_rows')))
    assert confirm([dict(event,ns=101)],plan)=={'g':'eager'}
    assert not verified(dict(trial,score=.56),plan,.6)
    assert not verified(dict(trial,rows=[dict(event,builds=1)]),plan,.6)
    assert not torch.cuda.is_initialized() and os.environ['XPU_VISIBLE_DEVICES']==os.environ['CUDA_VISIBLE_DEVICES']==''
    torch.manual_seed(124)
    torch.set_num_threads(1)
    counts=[]
    results=[]
    fake=SimpleNamespace(active=SimpleNamespace(get_current_target=lambda:GPUTarget('cuda',3,1)))
    def run(a,b,out,bias,m,n,k,planes,transposed,config,*,family_grid):
        assert family_grid
        counts.append(m)
        z=a@b
        if bias is not None:z=z+bias
        out.copy_(z)
    def timer(call,quantiles):
        n=len(counts)
        call()
        return [1. if len(counts)>n else 21.]*len(quantiles)
    toy=Space([Region('row',('a','b')),Region('gelu',('c','d')),Region('parallel',('d','e'))])
    assert not toy.legal(6) and toy.legal(3)
    order,_=explore(toy,lambda mask: 1.0 if mask==3 else 12. if mask in (1,2) else 6.)
    assert order[0]==3 and 6 not in order
    mixed=Space([Region('row',(str(i),)) for i in range(8)])
    assert explore(mixed,lambda m:1 if m==15 else 4)[0][0]==15
    for typ in (torch.float32,torch.float16):
        model=Net().eval().to(typ)
        captures=[]
        stats={}
        report={}
        def lower(gm,examples):
            p=Program(gm,examples,[],cpu=True,pair=pair)
            captures.append(p)
            return p
        counters=dict(calls=0,builds=[],cold=[],warm=0,without_graph=0)
        with torch.no_grad(),guards(),patch.object(autotuner,'driver',fake),patch.object(ft_tiles,'launch',run),rt.session(report,factory=JointSession,bench=timer)as s:
            forward=guarded(model.forward,lower,counters,fullgraph=True)
            x=torch.randn(3,17,64,dtype=typ)
            token=selection.set('probe')
            try:forward(x)
            finally:selection.reset(token)
            assert len(captures)==1
            program=captures[0]
            fam=program.space.families
            assert {'row','parallel','gelu','delegate'}<=set(fam),program.record
            assert len([r for r in program.space.regions if r.family=='row'])==2
            tested=0
            for size in (17,19,41,54,55):
                x=torch.randn(3,size,64,dtype=typ)
                expected=model(x)
                for mask in range(1,program.space.limit+1):
                    if not program.space.legal(mask):continue
                    token=selection.set((program.signature,mask))
                    try:
                        out=forward(x)
                    finally:
                        selection.reset(token)
                    for a,b in zip(out,expected):
                        torch.testing.assert_close(a,b,atol=.004 if typ==torch.float16 else .0003,
                                                   rtol=.004 if typ==torch.float16 else .0003)
                    tested+=1
                if size==41:
                    model.a.bias.add_(.035)
            assert len(captures)==1 and counters['warm']==tested
            assert s.counts['hits']>0 and s.counts['ft_searches'] and s.counts['new_extent_checks']
            saved=dict(s.exported)
            assert saved
            results.append(dict(dtype=str(typ),graphs=len(captures),cases=tested,features=list(fam),counters=dict(s.counts)))
        with torch.no_grad(),patch.object(autotuner,'driver',fake),patch.object(ft_tiles,'launch',run),rt.session({},factory=JointSession,bench=timer)as session:
            session.seeds=saved
            x=torch.randn(3,17,64,dtype=typ)
            project(x,model.d.weight,model.d.bias,True)
            assert session.counts['seed_hits']==1,session.counts
    return results


def check_calls():
    from joint_call_cost import direct,equal,vendor
    class Simple(torch.nn.Module):
        def forward(self,x,w,b):
            return torch.ops.kl3_f06.product.default(x,w,b,'linear_bias')
    original=torch.fx.symbolic_trace(Simple())
    plain,count=direct(original)
    assert count==1 and 'kl3_f06.product' in original.code and 'kl3_f06.product' not in plain.code
    with torch.no_grad(),rt.session({},factory=JointSession) as owner,patch.object(owner,'product',vendor):
        for seq in [1,3,64,95]:
            x,w,b=torch.randn(2,seq,64),torch.randn(32,64),torch.randn(32)
            assert equal(original(x,w,b),plain(x,w,b))
    return count
