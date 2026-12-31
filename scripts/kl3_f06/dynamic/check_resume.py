"""Guarded dynamic attention and inherited Sequential.forward across backend changes."""
import sys
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F


class BertSdpaSelfAttention(nn.Module):
    def forward(self,x):
        bsz,tgt_len,_=x.shape
        query=x.view(bsz,tgt_len,2,8).transpose(1,2)
        out=F.scaled_dot_product_attention(query,query,query,attn_mask=None,dropout_p=0.,is_causal=False)
        return out.transpose(1,2).reshape(bsz,tgt_len,16)+1


BertSdpaSelfAttention.__module__='transformers.models.bert.modeling_bert'


class TextEncoder(nn.Sequential):
    def encode(self,x):
        return self(x)


class EmbeddingModel:
    def __init__(self,attention):
        ops=[nn.Linear(16,16)]
        if attention:
            ops.extend((BertSdpaSelfAttention(),nn.Linear(16,16),BertSdpaSelfAttention()))
        self.model=TextEncoder(*ops).eval()

    def forward(self,x):
        return self.model.encode(x)


@torch.no_grad()
def check(folder,kind):
    sys.path.insert(0,str(folder))
    import tensor_entry
    assert Path(tensor_entry.__file__).resolve().parent==folder
    flags=torch._dynamo.config
    assert (flags.recompile_limit,flags.accumulated_recompile_limit)==(8,256)
    attn=kind!='outer'
    targets=18 if kind!='length' else 1
    model=EmbeddingModel(attn)
    original=F.scaled_dot_product_attention
    metrics=[]
    counter=[0]*targets
    def backend(i):
        def lower(gm,inputs):
            def run(*args):
                counter[i]+=1
                return gm(*args)
            return run
        return lower
    for i in range(targets):
        state={}
        call=tensor_entry.bind(model,'forward',backend(i),state)
        shapes=[(10,54),(16,18),(16,16),(16,13),(2,8),(16,151),(16,119),
                (16,27),(16,92),(5,21),(3,37),(9,77)]
        for b,s in shapes:
            x=torch.randn(b,s,16)
            out=call(x)
            assert F.scaled_dot_product_attention is original
            assert 'forward' not in vars(model.model)
            torch.testing.assert_close(out,model.forward(x),rtol=0,atol=0)
        m=state['forward']['methods']['forward']
        metrics.append((len(m['builds']),m['warm'],m['without_graph']))
        if attn:
            assert state['forward']['sdpa_calls']>=len(shapes)*2
    print(kind,targets,metrics,counter)
    assert all(t==(1,len(shapes)-1,0) for t in metrics),metrics
    assert all(n==len(shapes) for n in counter)
    assert (flags.recompile_limit,flags.accumulated_recompile_limit)==(8,256)


if __name__=='__main__':
    check(Path(sys.argv[1]).resolve(),sys.argv[2])
