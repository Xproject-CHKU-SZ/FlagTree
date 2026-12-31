"""CPU graph checks for both dynamic graph forms. Device validation is mandatory separately."""
import torch
from torch.nn import functional as F
from check_joint import Net
from shape_binding import guarded
from shape_routes import guards
from row_fusion import fuse
from live_extent import safe_index
from schedule_competition import plans,ROW_ROUTES


class Gated(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.block=torch.nn.Linear(64,64)
        self.norm=torch.nn.LayerNorm(64)
    def forward(self,x):
        y=self.block(x)
        # The unused branch survives Dynamo and is removed by Inductor.
        torch.tanh(self.block(x[:,0]))
        return self.norm(x+y),F.gelu(y,approximate='tanh'),y


class Broadcast(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.a=torch.nn.Linear(64,64,bias=False)
        self.norm=torch.nn.LayerNorm(64)
    def forward(self,x):
        return self.norm(self.a(x)+x[:,:1,:])


def check():
    assert list(plans('float32'))==list(plans('float16'))==list(ROW_ROUTES)
    assert safe_index(4096,768,3072) and not safe_index(0,64,64) and not safe_index(2**27,384,384)
    torch.manual_seed(117)
    torch.set_num_threads(1)
    results=[]
    for cls in (Net,Gated,Broadcast):
        for typ in (torch.float32,torch.float16):
            model=cls().eval().to(typ)
            for compiled in (True,False):
                sites=[]
                stats=dict(calls=0,builds=[],cold=[],warm=0,without_graph=0)
                def lower(gm,inputs):
                    m,record=fuse(gm,inductor=compiled,cpu=True)
                    sites.append(record)
                    return m.forward
                with guards(),torch.no_grad():
                    fn=guarded(model.forward,lower,stats,fullgraph=True)
                    for i,(b,n)in enumerate(((2,8),(16,256),(3,80),(4,13),(7,33),(3,17),(2,8))):
                        x=torch.randn((b,n,64),dtype=typ)
                        out=fn(x)
                        expected=model(x)
                        torch.testing.assert_close(out,expected,atol=0,rtol=0)
                        if i==2:
                            next(model.parameters()).add_(.125)
                    assert len(sites)==1 and stats['calls']==7
                    v=sites[0]
                    rows,linear=v['rows'],v['projections']
                    assert all(q['symbolic'] for q in linear)
                    assert sum(q['gelu'] for q in linear)==int(cls is Net and typ==torch.float32)
                    assert len(linear)=={Net:5,Gated:1,Broadcast:0}[cls]
                    assert len(rows)=={Net:2,Gated:1,Broadcast:0}[cls]
                    assert sum(q['dual']for q in rows)==int(cls is Net)
                    strided=x.transpose(0,1)
                    torch.testing.assert_close(fn(strided),model(strided),atol=0,rtol=0)
                    # The layout may have a different binding. Never accept
                    # an equal-size specialization as the multi-length result.
                    results.append(dict(name=cls.__name__,dtype=str(typ),inductor_ops=compiled,
                        dense_calls=7,dense_graphs=1,layouts=len(sites),rows=len(rows),linear=len(linear)))
                torch._dynamo.reset()
    assert not torch.cuda.is_initialized()
    return results
