"""Extra graph cuts ranked against the original search on the very same input stream."""
from collections import Counter
import operator
import torch
from torch.fx.node import map_arg
from torch.nn import functional as F
from ft_runtime import delegate, _current
from joint_graph import Program, Region, Space, Packed, linear_args, value, materialize
from model_policy import digest
import vendor_sdpa


# A packed slice may only pass through known shape transforms to a fresh
# result. Do not change strides for visible tensors or arbitrary extensions.
def reads_only(nodes):
    views={'view','reshape','transpose','permute','flatten','unflatten',
           'unsqueeze','squeeze','movedim','detach','contiguous','expand'}
    shape_fns={torch.reshape,torch.transpose,torch.permute,torch.flatten,
               torch.unsqueeze,torch.squeeze,torch.movedim}
    consuming={vendor_sdpa._native,torch.ops.aten.scaled_dot_product_attention.default,
               torch.ops.kl3_f06.vendor_sdpa.default,
               torch.matmul,torch.bmm,torch.mm,operator.matmul,operator.add,operator.sub,operator.mul,
               torch.add,torch.sub,torch.mul,torch.clone,F.linear,F.gelu}
    seen=set()
    todo=list(nodes)
    while todo:
        node=todo.pop()
        if node in seen:
            continue
        seen.add(node)
        if not node.users:
            return False
        for user in node.users:
            if 'out' in user.kwargs or user.kwargs.get('inplace') is not None:
                return False
            if user.op=='call_method' and user.target in views:
                todo.append(user)
            elif user.op=='call_function' and user.target in shape_fns:
                todo.append(user)
            elif user.op=='call_function' and user.target in consuming:
                continue
            elif user.op=='call_method' and user.target in ('size','dim','numel'):
                continue
            else:
                return False
    return True


def family(w):
    n,k=value(w).shape
    return 'expand' if n>k else 'contract' if n<k else 'square'


def tuned(x,w,bias,kind):
    session=_current.get()
    if session is None or torch.is_grad_enabled() or torch.is_autocast_enabled(x.device.type):
        raise RuntimeError('An inference tuning session is required')
    return session.product(kind,x,w,bias)


class Cuts(Space):
    def __init__(self, original, fields, views, removed):
        self.original=original
        self.view_sites=views
        additional=[Region(k,(),tuple(v)) for k,v in sorted(fields.items()) if v]
        if views:
            additional.append(Region('borrow',(),(views,)))
        super().__init__(original.regions+additional)
        self.direct=sum(self.families.get(k,0) for k in ('expand','contract','square','packed'))
        self.borrow=self.families.get('borrow',0)
        self.removed=removed

    def available(self,base):
        allowed=self.direct
        for family,removals in self.removed.items():
            if not any(not (mask & base) for mask in removals):
                allowed &= ~self.families.get(family,0)
        if not base & self.original.families.get('parallel',0):
            allowed &= ~self.families.get('packed',0)
        return allowed

    def legal(self, mask):
        if not super().legal(mask):
            return False
        if mask & self.borrow and not mask & self.view_sites:
            return False
        if mask & self.direct and mask & self.original.families.get('delegate',0):
            return False
        if mask & self.direct & ~self.available(mask):
            return False
        return True

    def proposals(self, winner):
        """Prioritize comparisons that differ by exactly one cut, including copies."""
        fam=self.original.families
        p=fam.get('parallel',0)
        # Preserve a no-delegation reference even if the original winner used it.
        anchor=winner & ~fam.get('delegate',0)
        base=anchor or p
        if p:
            bits=[1<<i for i in range(len(self.original.regions)) if p & 1<<i]
            if len(bits)>1:
                yield sum(bits[:len(bits)//2])
                yield sum(bits[len(bits)//2:])
                for bit in bits:
                    yield p ^ bit
        scopes=[self.families[k] for k in ('packed','square','expand','contract') if k in self.families]
        for origin in dict.fromkeys([base,p,0]):
            for layout in dict.fromkeys([0,self.borrow]):
                main=origin|layout
                yield main
                yield main|self.available(main)
                for bit in scopes:
                    yield main|bit
        if p:
            # Also allow a change in the producer/consumer boundary, without
            # obliging the graph to delegate all unrelated matrix operations.
            for family_name in ('row','gelu'):
                group=fam.get(family_name,0)
                if group:
                    yield self.original.extend(p,group)|self.borrow
            yield self.original.extend(p,fam.get('row',0)|fam.get('gelu',0))|self.borrow

    def refine(self, order, layers, trials, measure, limit=28):
        scores={int(n.split('/')[-1],16):z['weighted_ns']for n,z in trials.items() if z.get('weighted_ns')}
        seen={int(v['attempt'],16)for v in trials.values()}
        extra=[]
        def evaluate(mask):
            if not mask or mask in seen or not self.legal(mask) or len(extra)>=limit:
                return
            seen.add(mask)
            extra.append(hex(mask))
            cost=measure(mask)
            if cost and cost>0:
                scores[mask]=cost
        packed = self.original.families.get('parallel', 0)
        if packed and self.borrow:
            evaluate(packed | self.borrow)
            limit += len(extra)
        for mask in self.proposals(order[0]):
            evaluate(mask)
        # Recombine promising individual decisions without assuming additivity.
        top=sorted(scores,key=scores.get)[:5]
        for a in top:
            for b in top:
                evaluate(a|b)
        if extra:
            layers.append(extra)
        return sorted(scores,key=scores.get)


class CutProgram(Program):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        original=self.space
        slots={n.name:n for n in self.gm.graph.nodes}
        fields={k:[] for k in ('expand','contract','square','packed')}
        views=0
        for i,r in enumerate(original.regions):
            if r.family!='parallel':
                continue
            fields['packed'].append(i)
            if reads_only([slots[name] for name in r.nodes]):
                views |= 1<<i
        numbered={n.name:i for i,n in enumerate(self.gm.graph.nodes)}
        removed={k:[] for k in ('expand','contract','square')}
        for n in slots.values():
            args=linear_args(n,self.cpu)
            if args:
                kind=family(args[1])
                fields[kind].append(numbered[n.name])
                removed[kind].append(sum(1<<i for i,r in enumerate(original.regions)
                                         if r.family in ('parallel','gelu') and n.name in r.nodes))
        self.space=Cuts(original,fields,views,removed)
        self.record['sites']={}
        self.record['old_signature']=self.signature
        self.record['copy_eligible']=hex(views)
        self.record['regions'] += [(q.family,[],q.detail) for q in self.space.regions[len(original.regions):]]
        self.signature=digest(['cuts-v1',self.signature,self.record['regions']])[:20]
        self.record.update(signature=self.signature,families=Counter(r.family for r in self.space.regions))
        self.packed_cache={}

    def build(self,mask):
        space=self.space
        if not space.legal(mask):
            raise ValueError('Illegal boundary combination')
        original=space.original
        base=mask & original.limit
        extras=mask & ~base
        mod,proof=materialize(self.gm,original.regions,base,cpu=self.cpu,pair=self.pair,
                              shared=self.shared,examples=self.examples)
        selected={k for k,bit in space.families.items()if extras & bit}
        changed=Counter()
        touched=[]
        # Serial numbers in materialize refer to the selected regions only.
        for pos,i in enumerate(j for j in range(len(original.regions)) if base & (1<<j)):
            r=original.regions[i]
            if r.family!='parallel':
                continue
            tag='_joint_parallel_'+str(pos)
            while hasattr(self.gm,tag):
                tag+='_'
            layer=mod.get_submodule(tag)
            if not isinstance(layer,Packed):
                raise ValueError('Packed projection differs from the discovered region')
            borrow=bool('borrow' in selected and (1<<i)&space.view_sites)
            lower='packed' in selected
            if borrow or lower:
                # Never mutate an existing graph or its packed-parameter cache.
                key=(i,borrow,lower or layer.lowered)
                packed=self.packed_cache.get(key)
                if packed is None:
                    packed=Packed(key[-1])
                    packed.borrow=borrow
                    self.packed_cache[key]=packed
                mod.set_submodule(tag,packed)
                if borrow:
                    changed['borrow']+=1
                    changed['elided_clones']+=len(r.nodes)
                if lower:
                    changed['packed']+=1
        if selected.intersection(('expand','contract','square')):
            # Consult exactly the original delegate eligibility checks. Keep
            # other projections as native ATen calls in the FX graph.
            checked=delegate(mod,self.examples,cpu_test=self.cpu)
            mapped={n.name:n for n in mod.graph.nodes}
            for n in checked.graph.nodes:
                if n.target!=torch.ops.kl3_f06.product.default:
                    continue
                target=mapped[n.name]
                args=linear_args(target,self.cpu)
                if not args:
                    continue
                kind=family(args[1])
                if kind in selected:
                    target.op='call_function'
                    target.target=tuned
                    target.args=map_arg(n.args,lambda val:mapped[val.name])
                    target.kwargs={}
                    changed[kind]+=1
                    touched.append(target.name)
            mod.graph.lint()
            mod.recompile()
        self.record['sites'][hex(mask)]=dict(changed=dict(changed),nodes=touched)
        if any(not changed[k] for k in selected):
            raise ValueError('Requested boundary has no applicable sites')
        return mod,proof
