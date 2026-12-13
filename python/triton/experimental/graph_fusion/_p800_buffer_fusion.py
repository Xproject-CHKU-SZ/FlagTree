"""Value-domain and buffer rewrites for functional, static P800 inference graphs."""
from collections import Counter
import operator
import torch

from ._model_inductor import _value

aten = torch.ops.aten
prims = torch.ops.prims
P = torch.ops.flagtree_p800
_VIEWS = {aten.unsqueeze.default, aten.permute.default, aten.expand.default, prims.device_put.default}
_ELEMENTWISE = {aten.where.self, prims.convert_element_type.default, aten.sub.Tensor,
                aten.add.Tensor, aten.mul.Tensor, aten.logical_not.default}


def _shape(n):
    v = _value(n)
    if isinstance(v, torch.Tensor) and all(type(d) is int for d in v.shape):
        return tuple(v.shape)
    return None


def _interval(n, known):
    if type(n) is int or type(n) is bool:
        return int(n), int(n)
    return known.get(n) if isinstance(n,torch.fx.Node) else None


def _bounds(n, known):
    if n.op != 'call_function' or not n.args:
        return None
    a = _interval(n.args[0], known)
    if n.target == prims.iota.default and _value(n).dtype == torch.int64:
        size, start, step = n.args[0], n.kwargs['start'], n.kwargs['step']
        if all(type(x) is int for x in (size,start,step)) and size>0:
            last = start+(size-1)*step
            return min(last,start),max(last,start)
    if (n.target in (aten.arange.default, aten.arange.start, aten.arange.start_step)
            and all(type(v) is int for v in n.args) and not set(n.kwargs) & {'start', 'end', 'step'}):
        # Shape is already known. Avoid re-computing a possibly large range.
        shape = _shape(n)
        if shape and len(shape) == 1 and shape[0] > 0 and _value(n).dtype == torch.int64:
            start = 0 if n.target == aten.arange.default else n.args[0]
            step = n.args[2] if len(n.args) == 3 else 1
            last = start + (shape[0] - 1) * step
            return min(start, last), max(start, last)
    if a is None:
        return None
    if n.target in _VIEWS or n.target in (aten.view.default, aten.reshape.default, aten.transpose.int,
                                        aten.slice.Tensor):
        return a
    if n.target == aten.neg.default and getattr(_value(n), 'dtype', None) == torch.int64:
        return -a[1], -a[0]
    if n.target==aten.logical_not.default and a[0]==a[1]:
        return (int(not a[0]),)*2
    if n.target==aten.abs.default and _value(n).dtype==torch.int64:
        return (0 if a[0]<=0<=a[1] else min(map(abs,a))), max(map(abs,a))
    if len(n.args)==2:
        b = _interval(n.args[1],known)
        if b and n.target==aten.sub.Tensor and not n.kwargs and _value(n).dtype==torch.int64:
            return a[0]-b[1],a[1]-b[0]
        if b and n.target==aten.le.Scalar:
            if a[1]<=b[0]:
                return 1,1
            if a[0]>b[1]:
                return 0,0
    return None


def simplify_broadcasts(gm):
    graph=gm.graph
    known={}
    compact={}
    stats=Counter()
    for n in list(graph.nodes):
        interval=_bounds(n,known)
        if interval and min(interval)>=-2**63 and max(interval)<2**63:
            known[n]=interval
        if n.op!='call_function' or _shape(n) is None:
            continue
        if n.target==aten.expand.default and _shape(n.args[0]) is not None:
            compact[n]=compact.get(n.args[0],n.args[0])
            continue
        if n.target not in _ELEMENTWISE:
            continue
        if n.target==aten.where.self and known.get(n.args[0]) in ((0,0),(1,1)):
            branch=n.args[1 if known[n.args[0]][0] else 2]
            if _value(branch).dtype!=_value(n).dtype or _value(branch).device!=_value(n).device:
                continue
            compact[n]=compact.get(branch,branch)
            stats['constant_predicate']+=1
        elif any(p in compact for p in n.all_input_nodes):
            args=torch.fx.map_arg(n.args,lambda x:compact.get(x,x))
            with graph.inserting_before(n):
                c=graph.call_function(n.target,args,dict(n.kwargs))
            # A real-mode make_fx trace can attach unrelated FakeTensor
            # modes to its inputs. Do not dispatch across those modes.
            if len({getattr(_value(t), 'fake_mode', None) for t in c.all_input_nodes}) > 1:
                continue
            val=n.target(*torch.fx.map_arg(args,_value),**n.kwargs)
            c.meta={'val':val}
            if tuple(val.shape)==_shape(n):
                if val.stride() == _value(n).stride():
                    n.replace_all_uses_with(c)
            else:
                compact[n]=c
                stats['smaller_domain']+=1
    # Compact expressions are used only in pointwise calls whose broadcast
    # result is unchanged. All original public shapes and alias contracts survive.
    graph.eliminate_dead_code()
    return stats


def _only_values(n):
    return n.users and all(u.target is operator.getitem and u.args==(n,0) for u in n.users)


def optimize(gm):
    from ._p800_weighted_rectified_max import _legal as pool_legal, pool_op
    from ._p800_table_regions import fuse_tables
    graph=gm.graph
    # These substitutions rely on functional SSA. Refuse mutable/opaque Python calls.
    for n in graph.nodes:
        if n.op not in ('call_function','placeholder','get_attr','output'):
            return []
        if n.op=='call_function' and n.target is not operator.getitem:
            schema=getattr(n.target,'_schema',None)
            if schema is None or schema.is_mutable:
                return []
            namespace=schema.name.split('::')[0]
            if namespace not in ('aten','prims','flagtree_p800'):
                return []
    stats=simplify_broadcasts(gm)
    stats.update(fuse_tables(gm))
    for n in list(graph.nodes):
        if n.target!=P.strided_max_dim.default or not _only_values(n):
            continue
        x=n.args[0]
        dim=n.args[1] if len(n.args)>1 else n.kwargs.get('dim')
        shape=_shape(x)
        if not shape or type(dim) is not int:
            continue
        keepdim=n.kwargs.get('keepdim',n.args[2] if len(n.args)>2 else False)
        with graph.inserting_before(n):
            fused=None
            if (x.target==P.strided_max_log1p.default and len(x.users)==1 and
                    x.args[0].target==P.strided_max_relu.default and len(x.args[0].users)==1):
                prod=x.args[0].args[0]
                if prod.target==P.strided_max_mul.default and len(prod.users)==1:
                    for data,weight in (prod.args[:2],prod.args[:2][::-1]):
                        if pool_legal(_value(data),_value(weight),dim):
                            fused=graph.call_function(pool_op,(data,weight,dim,keepdim))
                            break
            if fused is None:
                fused=graph.call_function(P.strided_amax.default,(x,[dim],keepdim))
            else:
                stats['fused_stride_reduction']+=1
            stats['dead_index']+=1
            fused.meta={'val':_value(n)[0]}
            for user in list(n.users):
                user.replace_all_uses_with(fused)
    graph.eliminate_dead_code()
    graph.lint()
    gm.recompile()
    return [dict(kind='buffer_plan',**stats)]
