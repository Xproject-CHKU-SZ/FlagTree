"""CPU semantic tests of the optional search expansion. No real timing in these tests."""
from check_joint import Net,pair,torch,rt,guards,guarded,selection,patch,explore
from joint_cuts import CutProgram
from joint_searcher import WholeBank
from joint_ft import JointProduct,JointSession
from vendor_sdpa import bind_attention

def vendor(kind,x,w,bias):
    return JointProduct(kind,x,w,bias).reference()

def check():
    assert WholeBank.program_type is CutProgram
    class Attention(Net):
        def forward(self,x):
            shape=(*x.shape[:-1],4,16)
            q,k,v=[op(x).view(shape).transpose(1,2) for op in (self.a,self.b,self.c)]
            y=torch.nn.functional.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape_as(x)
            return self.e(torch.nn.functional.gelu(self.d(y)))+y
    class Exposed(Net):
        def forward(self,x):
            return self.a(x),self.b(x).transpose(1,2),self.c(x)
    class BoundAttention(Attention):
        pass
    trials=[]
    torch.set_num_threads(1)
    for typ in (torch.float32,torch.float16):
        for model_type in (Attention,BoundAttention,Exposed,Net):
            torch.manual_seed(9)
            net=model_type().eval().to(typ)
            captures=[]
            counters=dict(calls=0,builds=[],cold=[],warm=0,without_graph=0)
            def lower(gm,examples):
                captures.append(CutProgram(gm,examples,[],cpu=True,pair=pair))
                return captures[-1]
            with torch.no_grad(),guards(),rt.session({},factory=JointSession) as session,patch.object(session,'product',vendor):
                fn=guarded(net.forward,lower,counters,fullgraph=True)
                attention_stats={}
                if model_type==BoundAttention:
                    fn=bind_attention(fn,attention_stats)
                def run(x,policy):
                    token=selection.set(policy)
                    try:
                        return fn(x)
                    finally:
                        selection.reset(token)
                run(torch.randn(3,39,64,dtype=typ),'probe')
                program,=captures
                space=program.space
                p=space.families['parallel']
                assert p!=0 and bool(space.borrow)==(model_type!=Exposed),program.record
                assert not space.legal(space.borrow|space.families['packed'])
                assert not space.legal(p|space.direct|space.families['delegate'])
                def score(mask):
                    name='joint/a/'+format(mask,'x')
                    cost=1 if mask==p|space.borrow else 2 if mask==p else 5
                    ledger[name]=dict(weighted_ns=cost,attempt=hex(mask))
                    return cost
                ledger={}
                order,layers=explore(space.original,score)
                assert order[0]==p
                order=space.refine(order,layers,ledger,score)
                assert order[0]==p|space.borrow
                masks=set(order)|{p,p|space.borrow,p|space.available(p)}
                if model_type==Exposed:
                    masks={p,p|space.families['packed']}
                checked=0
                for size in (17,19,41,54,55):
                    x=torch.randn(3,size,64,dtype=typ)
                    a=net(x)
                    for mask in sorted(masks):
                        if not space.legal(mask):
                            continue
                        b=run(x,(program.signature,mask))
                        eps=.004 if typ==torch.float16 else .0003
                        torch.testing.assert_close(a,b,rtol=eps,atol=eps)
                        if model_type==Exposed:
                            assert len({t.untyped_storage().data_ptr() for t in b})==3
                            assert [t.stride() for t in a]==[t.stride() for t in b]
                        checked+=1
                    if size==41:
                        net.b.weight.add_(.05)
                assert len(captures)==1 and checked>=10
                if model_type==BoundAttention:
                    assert attention_stats['sdpa_calls']==checked+1
                if model_type!=Exposed:
                    assert program.record['sites'][hex(p|space.borrow)]['changed']['elided_clones']==3
                    changes=program.record['sites'][hex(p|space.available(p))]['changed']
                    assert changes['packed']==changes['contract']==changes['expand']==1
                    assert any(q=='contract' for t in program.record['sites'].values()for q in t['changed'])
                trials.append(dict(model=model_type.__name__,dtype=str(typ),verified=checked,graphs=len(captures)))
            torch._dynamo.reset()
    return trials
