"""Expose dynamic row producers to F06 before its static Inductor pattern pass."""
import copy
import operator

import torch
from torch.nn import functional as F
from torch._inductor import ir
from torch._inductor.lowering import register_lowering, make_fallback
from torch._inductor.select_algorithm import ExternKernelChoice

from joint_graph import linear_args, value
from residual_rows import rewrite as residual
from live_extent import active


def write(x,w,b,*,gelu,out):
    return active.get().linear(x,w,b,gelu,out)


def normalize(x,y,w,b,*,eps,out):
    return active.get().norm(x,y,w,b,eps,False,out)


def affine(x,w,b,gelu):
    if not x.is_cuda:
        z=F.linear(x,w,b)
        return F.gelu(z) if gelu else z
    out=x.new_empty((*x.shape[:-1],w.shape[0]))
    return write(x,w,b,gelu=gelu,out=out)


def direct_pair(x,y,w,b,eps,dual):
    if not x.is_cuda:
        r=x+y
        return F.layer_norm(r,(w.numel(),),w,b,eps),r if dual else None
    out=x.new_empty(x.shape)
    z=active.get().norm(x.contiguous(),y.contiguous(),w,b,eps,dual,out)
    return z if dual else (z,None)


@torch.library.custom_op('kl3_f06::extent_linear',mutates_args=())
def _affine(x:torch.Tensor,w:torch.Tensor,b:torch.Tensor,gelu:bool)->torch.Tensor:
    return affine(x,w,b,gelu)


@_affine.register_fake
def _fake_linear(x,w,b,gelu):
    return x.new_empty((*x.shape[:-1],w.shape[0]))


@torch.library.custom_op('kl3_f06::extent_norm',mutates_args=())
def _single(x:torch.Tensor,y:torch.Tensor,w:torch.Tensor,b:torch.Tensor,eps:float)->torch.Tensor:
    return direct_pair(x,y,w,b,eps,False)[0]


@_single.register_fake
def _fake_norm(x,y,w,b,eps):
    return x.new_empty(x.shape)


@torch.library.custom_op('kl3_f06::extent_pair',mutates_args=())
def _dual(x:torch.Tensor,y:torch.Tensor,w:torch.Tensor,b:torch.Tensor,eps:float)->tuple[torch.Tensor,torch.Tensor]:
    return direct_pair(x,y,w,b,eps,True)


@_dual.register_fake
def _fake_pair(x,y,w,b,eps):
    return x.new_empty(x.shape),x.new_empty(x.shape)


# Preserve the paired output ABI. The single-output cases emit the external
# kernel into the wrapper directly, with the destination allocated by Inductor.
make_fallback(torch.ops.kl3_f06.extent_pair.default)
_matrix=ExternKernelChoice(write,name='kl3_dynamic_linear_v1')
_norm=ExternKernelChoice(normalize,name='kl3_dynamic_norm_v1')


def external(choice,shape,operands,**kw):
    x=operands[0]
    # The batch and sequence expressions stay symbolic through scheduling.
    layout=ir.FixedLayout(x.get_device(),x.get_dtype(),shape,ir.FlexibleLayout.contiguous_strides(shape))
    args=[ir.ExternKernel.require_contiguous(t) for t in operands]
    return choice.bind(args,layout,**kw).output_node()


@register_lowering(torch.ops.kl3_f06.extent_linear.default,type_promotion_kind=None)
def lower_linear(x,w,b,gelu):
    return external(_matrix,[*x.get_size()[:-1],w.get_size()[0]],(x,w,b),gelu=gelu)


@register_lowering(torch.ops.kl3_f06.extent_norm.default,type_promotion_kind=None)
def lower_norm(x,y,w,b,eps):
    return external(_norm,list(x.get_size()),(x,y,w,b),eps=eps)


def fuse(gm,*,inductor,cpu=False):
    """Only a single biased contraction followed by its sole exact GELU may fold."""
    # AOT removes pure unused branches after capture. Do not turn them into
    # expected device calls. Leave all nodes and any side effects in place.
    live=set()
    for node in reversed(list(gm.graph.nodes)):
        if node.op=='output' or node in live:
            live.add(node)
            live.update(node.all_input_nodes)
    names={node.name for node in live}
    try:
        mod,rows=residual(gm,pair=direct_pair,cpu=cpu,choose=lambda norm,*_:norm.name in names)
    except ValueError as exc:
        if str(exc)!='no supported residual LayerNorm region':
            raise
        mod=torch.fx.GraphModule(gm,copy.deepcopy(gm.graph))
        rows=[]
    graph=mod.graph
    sites=[]
    for node in list(graph.nodes):
        if node.target is direct_pair and inductor:
            dual=node.args[-1]
            node.args=node.args[:-1]
            if dual:
                node.target=torch.ops.kl3_f06.extent_pair.default
            else:
                get,=node.users
                if get.target!=operator.getitem or get.args!=(node,0):
                    raise ValueError('Unexpected non-private residual')
                node.target=torch.ops.kl3_f06.extent_norm.default
                node.meta=dict(get.meta)
                get.replace_all_uses_with(node)
                graph.erase_node(get)
            continue
        if node.name not in names:
            continue
        args=linear_args(node,cpu)
        if not args or args[2] is None:
            continue
        x,w,b=args
        a,weight,bias=map(value,args)
        if not (weight.is_contiguous() and bias.is_contiguous()) or any(
                t.is_neg() or t.is_conj() for t in (a,weight,bias)):
            continue
        n,k=weight.shape
        if k%16 or n%16 or min(n,k)<16:
            continue
        u=node.next
        gelu=(a.dtype==torch.float32 and len(node.users)==1 and u.op=='call_function'
              and u.target in (F.gelu,torch.ops.aten.gelu.default) and u.args==(node,)
              and set(u.kwargs)<={'approximate'} and u.kwargs.get('approximate','none')=='none')
        if gelu:
            u.replace_all_uses_with(node)
            node.meta=dict(u.meta)
            graph.erase_node(u)
        sites.append(dict(node=node.name,gelu=gelu,k=k,n=n,dtype=str(a.dtype),
                          symbolic=any(isinstance(s,torch.SymInt)for s in a.shape[:-1])))
        node.target=torch.ops.kl3_f06.extent_linear.default if inductor else affine
        node.args=(x,w,b,gelu)
        node.kwargs={}
    graph.lint()
    mod.recompile()
    return mod,dict(rows=rows,projections=sites)
