"""Discover table-valued subgraphs and their signed half-permutation consumers."""
from collections import defaultdict
import operator
import torch

from ._model_inductor import _value
from . import _p800_buffer_kernels as kernels

A=torch.ops.aten
P=torch.ops.flagtree_p800


def _op(x,target):
    return isinstance(x,torch.fx.Node) and x.op=='call_function' and x.target==target


def _shape(x):
    v=_value(x)
    return tuple(v.shape) if isinstance(v,torch.Tensor) else ()


def _trig(x,target):
    if not (_op(x,A.unsqueeze.default) and x.args[1]==1):
        return
    x=x.args[0]
    if _op(x,A.mul.Tensor) and x.args[1:]==(1.0,):
        x=x.args[0]
    if _op(x,target):
        return x


def _table(angle,t,d):
    if not (angle.target in (A.reshape.default,A.view.default,A._unsafe_view.default) and _shape(angle)==(1,t,d)):
        return
    clone=angle.args[0]
    if not _op(clone,A.clone.default):
        return
    expand=clone.args[0]
    if not (_op(expand,A.expand.default) and _shape(expand)==(1,t,2,d//2)):
        return
    view=expand.args[0]
    if not (_op(view,A.unsqueeze.default) and view.args[1]==2):
        return
    trans=view.args[0]
    if not (_op(trans,A.permute.default) and list(trans.args[1])==[0,2,1]):
        return
    mm=trans.args[0]
    if not (_op(mm,P.precision_matmul.default) and mm.args[2:] == ('matmul',)):
        return
    freq,pos=mm.args[:2]
    if not (_op(freq,A.expand.default) and _shape(freq)==(1,d//2,1) and _shape(pos)==(1,1,t)):
        return
    a=freq.args[0]
    if not (_op(a,A.unsqueeze.default) and a.args[1]==2):
        return
    a=a.args[0]
    if not (_op(a,A.unsqueeze.default) and a.args[1]==0 and a.args[0].op=='placeholder'):
        return
    base=a.args[0]
    if _shape(base)!=(d//2,) or not _value(base).is_contiguous():
        return
    # Only intern positions with the same pure expression and the same root.
    # Keys include every operand, dtype, device and axis.
    def key(n):
        if n.target in (A.unsqueeze.default,torch.ops.prims.convert_element_type.default):
            return n.target,key(n.args[0]),tuple(n.args[1:]),tuple(n.kwargs.items())
        return n
    return base,pos,key(pos)


def _match(n):
    if not (_op(n,P.table_add.default) and n.kwargs.get('alpha',1)==1):
        return
    l,r=n.args[:2]
    if not (_op(l,P.table_mul.default) and _op(r,P.table_mul.default)):
        return
    x,cos=l.args[:2]
    cat,sin=r.args[:2]
    co,si=_trig(cos,P.table_cos.default),_trig(sin,P.table_sin.default)
    if co is None or si is None or co.args[0] is not si.args[0] or not _op(cat,A.cat.default):
        return
    shape=_shape(x)
    if len(shape)!=4 or not all(type(s) is int and s>0 for s in shape):
        return
    _,_,t,d=shape
    if (d%32 or d>512 or _value(x).numel()>=2**31 or _value(x).dtype!=torch.float32 or
            _value(x).device.type!='cuda' or _shape(n)!=shape or
            any(s<0 or s>=2**31 for s in _value(x).stride()) or
            len(cat.args[0])!=2 or cat.args[1] not in (-1,3)):
        return
    neg,lo=cat.args[0]
    if not _op(neg,P.table_neg.default) or any(len(node.users)!=1 for node in (neg,cat,l,r)):
        return
    hi=neg.args[0]
    for part,start,end in ((lo,0,d//2),(hi,d//2,d)):
        if not (_op(part,A.slice.Tensor) and part.args[0] is x and part.args[1] in (-1,3)
                and part.args[2]==start and min(part.args[3],d)==end and part.args[4:] in ((),(1,))):
            return
    stride=list(n.kwargs.get('stride',()))
    if len(stride)!=4 or stride[-1]!=1 or any(type(s) is not int or s<0 or s>=2**31 for s in stride):
        return
    # Each row writes a disjoint interval, also for padded/permuted outputs.
    extent=1
    for step,size in sorted(zip(stride,shape)):
        if size>1:
            if step<extent:
                return
            extent+=(size-1)*step
    table=_table(co.args[0],t,d)
    if table is None or _value(table[0]).dtype!=torch.float32 or _value(table[1]).dtype!=torch.float32:
        return
    return x,table,stride


def fuse_tables(gm):
    graph=gm.graph
    groups=defaultdict(list)
    for n in graph.nodes:
        m=_match(n)
        if m:
            x,(f,pos,key),stride=m
            groups[(key,_shape(f),_value(f).device)].append((n,x,f,pos,stride))
    counts={'table_banks':0,'signed_half_regions':0}
    for group in groups.values():
        freqs=list(dict.fromkeys(f for _,_,f,_,_ in group))
        pos=group[0][3]
        with graph.inserting_before(group[0][0]):
            bank=graph.call_function(kernels.bank_op,(freqs,pos))
            bank.meta={'val':kernels.bank_meta([_value(f) for f in freqs],_value(pos))}
            tables=graph.call_function(operator.getitem,(bank,0))
            tables.meta={'val':bank.meta['val'][0]}
            indices=graph.call_function(operator.getitem,(bank,1))
            indices.meta={'val':bank.meta['val'][1]}
        for n,x,f,_,stride in group:
            with graph.inserting_before(n):
                out=graph.call_function(kernels.mix_op,(x,tables,indices,freqs.index(f),stride))
                out.meta=dict(n.meta)
            n.replace_all_uses_with(out)
        counts['table_banks']+=1
        counts['signed_half_regions']+=len(group)
    graph.eliminate_dead_code()
    return counts
