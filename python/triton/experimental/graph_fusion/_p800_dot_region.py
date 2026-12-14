"""Emit closed matrix-expression DAGs from their FX operands and tile demands."""
from dataclasses import dataclass
from functools import lru_cache
import json

import torch
import triton
from torch._inductor.lowering import fallback_handler, register_lowering

from ._contraction_search import Dot, RegionSearch, pull_tiles
from ._model_inductor import _value
from ._p800_consumer_layout import _reads_values
from ._p800_product_projection import _matmul


@dataclass(frozen=True)
class Region:
    nodes: tuple
    leaves: tuple
    # Negative refs address inputs; other refs address earlier dots.
    ops: tuple
    sizes: tuple


def _matrix(t):
    return (isinstance(t, torch.Tensor) and t.ndim == 2 and t.device.type == 'cuda'
            and t.dtype == torch.float32 and t.layout == torch.strided and not t.is_neg()
            and not t.is_conj() and all(type(s) is int and s>0 for s in t.shape)
            and all(type(s) is int and s>=0 for s in t.stride())
            and sum((n-1)*s for n,s in zip(t.shape,t.stride())) < 2**31)


def discover(graph):
    def supported(node):
        if not _matmul(node):
            return False
        a,b = map(_value,node.args)
        c = _value(node)
        return (all(_matrix(t) for t in (a,b,c)) and a.device == b.device == c.device
                and a.shape[1] == b.shape[0] and tuple(c.shape)==(a.size(0),b.size(1))
                and c.is_contiguous() and 2 <= a.size(1) <= 256 and c.numel()<2**31)
    search = RegionSearch(graph, supported, lambda n:n.op in ('get_attr','placeholder') or _reads_values(n))
    regions = []
    for sink in graph.nodes:
        if sink not in search.supported:
            continue
        members = search.producers(sink)
        if len(members)<2:
            continue
        ids = {n:i for i,n in enumerate(members)}
        leaves = tuple(dict.fromkeys(p for n in members for p in n.args if p not in ids))
        ids.update({p:-i-1 for i,p in enumerate(leaves)})
        regions.append(Region(tuple(n.name for n in members),tuple(n.name for n in leaves),
            tuple(tuple(ids[p] for p in n.args) for n in members),tuple(tuple(_value(p).shape) for p in leaves)))
    return regions


def _program(sizes, ops):
    shape = {-i-1:(m,n) for i,(m,n) in enumerate(sizes)}
    dots = []
    for i,(left,right) in enumerate(ops):
        m,k = shape[left]
        k2,n = shape[right]
        if k!=k2 or not 2<=k<=256:
            raise ValueError('Unsupported contraction reduction')
        dots.append(Dot(left,right,max(16,triton.next_power_of_2(k))))
        shape[i]=(m,n)
    return shape,dots


def plans(graph, clusters, *, regions=None):
    if regions is None:
        regions = discover(graph)
    options = []
    for region in regions:
        shape,dots = _program(region.sizes,region.ops)
        last = len(dots)-1
        m,n = shape[last]
        tiles = []
        leaves = tuple(range(-len(region.leaves),0))
        for bm in (16,32,64,128):
            if bm>max(16,triton.next_power_of_2(m)):
                continue
            for bn in (16,32,64,128):
                if bn>max(16,triton.next_power_of_2(n)):
                    continue
                demands = pull_tiles(dots,last,(bm,bn))
                # A reused node may have several offsets for rectangles of the
                # same size. Count generated tiles by coordinate, not size alone.
                accesses, _ = _accesses(dots,bm,bn)
                live = 4*sum(rsize*csize for _,(_,rsize),(_,csize) in accesses)
                if live>1605632:
                    continue
                # Padding and output cropping are launches outside the matrix
                # tile. Charge them once per invocation rather than once per block.
                copies = 0
                launches = 0
                for ref in leaves:
                    height,width = shape[ref]
                    alignment_m = max(r for r,_ in demands[ref])
                    alignment_n = max(c for _,c in demands[ref])
                    physical = (triton.cdiv(height,alignment_m)*alignment_m
                                * triton.cdiv(width,alignment_n)*alignment_n)
                    if physical != height*width:
                        copies += physical + height*width
                        launches += 1
                if m%bm or n%bn:
                    copies += 2*m*n
                    launches += 1
                reads = sum(r[1]*c[1] for ref,r,c in accesses if ref<0)
                work = sum(2*r[1]*c[1]*dots[ref].reduction for ref,r,c in accesses if ref>=0)
                waves=triton.cdiv(triton.cdiv(m,bm)*triton.cdiv(n,bn),max(1,clusters))
                tiles.append((waves*(4*(reads+bm*bn)+work/32) + 4*copies/max(1,clusters),bm,bn,live,
                              {ref:sorted(v) for ref,v in demands.items()}, launches))
        if tiles:
            options.append((region,min(tiles,key=lambda x:x[0])))
    # Propose both maximal groups and shorter private groups when they differ.
    selections={}
    for name,sign in (('inductor_p800_dot_regions',-1),('inductor_p800_dot_prefixes',1)):
        used,plan=set(),[]
        for region,tile in sorted(options,key=lambda v:sign*len(v[0].nodes)):
            if not used.intersection(region.nodes):
                plan.append((region,tile))
                used.update(region.nodes)
        plan.sort(key=lambda item:item[0].nodes[-1])
        if plan and plan not in selections.values():
            selections[name]=plan
    return selections


def _accesses(dots,bm,bn):
    """Tile identity includes its coordinate source, even for equal-width axes."""
    order={}
    def visit(ref,row,col):
        key = (ref,row,col)
        if key not in order:
            if ref>=0:
                dot=dots[ref]
                # Reductions start at zero. Equal full axes can reuse a tile.
                axis=('inner',dot.reduction)
                visit(dot.left,row,axis)
                visit(dot.right,axis,col)
            order[key]=len(order)
        return key
    sink=visit(len(dots)-1,('row',bm),('col',bn))
    return order,sink


@lru_cache(128)
def _kernel(spec,strides,out_stride):
    from torch._inductor.codecache import PyCodeCache
    sizes,ops,bm,bn=json.loads(spec)
    shape,dots=_program(sizes,ops)
    order,sink=_accesses(dots,bm,bn)
    args=[f'X{i}' for i in range(len(sizes))]
    lines=['import triton','import triton.language as tl','@triton.jit',
           'def fused('+', '.join([*args,'Out'])+'):',
           f'    row = tl.program_id(0)*{bm}+tl.arange(0,{bm})',
           f'    col = tl.program_id(1)*{bn}+tl.arange(0,{bn})']
    for k in sorted({dot.reduction for dot in dots}):
        lines.append(f'    k{k} = tl.arange(0,{k})')
    def axis(a):
        return 'k'+str(a[1]) if a[0]=='inner' else a[0]
    for (ref,r,c),i in order.items():
        a,b=axis(r)+'[:,None]',axis(c)+'[None,:]'
        m,n=shape[ref]
        mask=f'(({a}<{m}) & ({b}<{n}))'
        if ref<0:
            x=-1-ref
            s0,s1=strides[x]
            # Widen coordinates before arithmetic so masked tail addresses cannot wrap.
            lines.append(f'    v{i}=tl.load(X{x}+{a}.to(tl.int64)*{s0}+{b}.to(tl.int64)*{s1})')
        else:
            dot=dots[ref]
            inner=('inner',dot.reduction)
            lhs,rhs=order[dot.left,r,inner],order[dot.right,inner,c]
            lines.append(f'    v{i}=tl.dot(v{lhs},v{rhs},input_precision="ieee",out_dtype=tl.float32)')
            if (ref,r,c)!=sink and (m%r[1] or n%c[1]):
                lines.append(f'    v{i}=tl.where({mask},v{i},0.)')
    m,n=shape[len(dots)-1]
    lines.append(f'    tl.store(Out+row[:,None].to(tl.int64)*{out_stride}+col[None,:],v{order[sink]})')
    return PyCodeCache.load('\n'.join(lines)+'\n').fused


def _output(inputs,spec):
    sizes,ops,bm,bn=json.loads(spec)
    if (not 2<=len(ops)<=11 or not inputs or len(sizes)!=len(inputs)
            or any(not _matrix(t) or t.device!=inputs[0].device or list(t.shape)!=s for t,s in zip(inputs,sizes))
            or any(type(v) is not int or not -len(inputs)<=v<i for i,pair in enumerate(ops) for v in pair)
            or bm not in (16,32,64,128) or bn not in (16,32,64,128)):
        raise ValueError('Invalid matrix region contract')
    shape,_=_program(sizes,ops)
    return shape[len(ops)-1]


@torch.library.custom_op('flagtree_p800::dot_region',mutates_args=())
def _execute(inputs:list[torch.Tensor],spec:str)->torch.Tensor:
    rows,cols=_output(inputs,spec)
    sizes,ops,bm,bn=json.loads(spec)
    _, dots=_program(sizes,ops)
    demands=pull_tiles(dots,len(ops)-1,(bm,bn))
    padded=[]
    for i,t in enumerate(inputs):
        tiles=demands[-1-i]
        rm=max(r for r,_ in tiles)
        cn=max(c for _,c in tiles)
        pad=((-t.size(1))%cn,(-t.size(0))%rm)
        padded.append(torch.nn.functional.pad(t,(0,pad[0],0,pad[1])) if any(pad) else t)
    rm,cn=triton.cdiv(rows,bm),triton.cdiv(cols,bn)
    buffer=inputs[0].new_empty((rm*bm,cn*bn))
    _kernel(spec,tuple(t.stride() for t in padded),cn*bn)[(rm,cn)](
        *padded,buffer,num_warps=4,num_stages=1)
    return buffer[:rows,:cols].contiguous()


@_execute.register_fake
def _fake(inputs,spec):
    return inputs[0].new_empty(_output(inputs,spec))
operation=_execute._opoverload
register_lowering(operation,type_promotion_kind=None)(fallback_handler(operation,add_to_fallback_set=False))


def apply(gm,plan):
    nodes={n.name:n for n in gm.graph.nodes}
    audit=[]
    position={n:i for i,n in enumerate(nodes)}
    for region,(_,bm,bn,live,demands,launches) in sorted(plan,key=lambda item:position[item[0].nodes[-1]]):
        sink=nodes[region.nodes[-1]]
        spec=json.dumps([region.sizes,region.ops,bm,bn],separators=(',',':'))
        with gm.graph.inserting_before(sink):
            value=gm.graph.call_function(operation,([nodes[n] for n in region.leaves],spec))
        value.meta=dict(sink.meta)
        sink.replace_all_uses_with(value)
        nodes[sink.name]=value
        for n in reversed(region.nodes):
            gm.graph.erase_node(sink if n==sink.name else nodes[n])
        audit.append(dict(kind='dot_region',nodes=list(region.nodes),inputs=list(region.leaves),
                          operations=region.ops,tile=[bm,bn],live_bytes=live,demands=demands,padding_and_crop_launches=launches))
    gm.graph.lint()
    gm.recompile()
    return audit
