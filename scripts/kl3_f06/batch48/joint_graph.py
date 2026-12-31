"""Discover fusible regions in one FX graph. A plan is a compatible cover of that DAG."""
import copy
from collections import Counter, defaultdict
from contextvars import ContextVar
from dataclasses import dataclass
from itertools import combinations
import torch
from torch.fx import GraphModule
from vendor_projections import VendorPacked, combine, linear_args, sibling_groups, value
from torch.nn import functional as F
from model_policy import digest
from residual_rows import rewrite, run_pair
from joint_ft import project
from ft_runtime import delegate, _current

selection = ContextVar('joint_graph_plan', default=None)


class Packed(VendorPacked):
    def __init__(self, lowered):
        super().__init__()
        self.lowered = lowered

    def project(self, x, w, b):
        return project(x, w, b, False) if self.lowered else super().project(x, w, b)


@dataclass(frozen=True)
class Region:
    family: str
    nodes: tuple
    detail: tuple = ()


def discover(gm, cpu):
    nodes = list(gm.graph.nodes)
    regions = []
    def row(norm, add, width, dual):
        regions.append(Region('row', (add.name, norm.name), (width,dual)))
        return True
    try:
        rewrite(gm, choose=row, cpu=cpu)
    except ValueError as exc:
        if str(exc)!='no supported residual LayerNorm region':
            raise
    for n in nodes:
        args = linear_args(n,cpu)
        if not args:
            continue
        x,w,b = args
        u = n.next
        if (b is not None and len(n.users)==1 and u.op=='call_function' and u.target in (F.gelu,torch.ops.aten.gelu.default)
                and u.args==(n,) and set(u.kwargs)<={'approximate'} and u.kwargs.get('approximate','none')=='none'):
            regions.append(Region('gelu',(n.name,u.name)))
    for group, size in sibling_groups(nodes, cpu):
        regions.append(Region('parallel', tuple(n.name for n in group), (size,)))
    # Matrix lowering applies to all remaining contractions after boundary selection.
    if any(linear_args(n,cpu) or n.target in (torch.mm,torch.matmul,torch.bmm,torch.addmm) for n in nodes):
        regions.append(Region('delegate',()))
    return regions


class Space:
    def __init__(self, regions):
        self.regions = regions
        self.families = defaultdict(int)
        self.conflicts = []
        for i,r in enumerate(regions):
            self.families[r.family] |= 1<<i
            self.conflicts.append(sum(1<<j for j,q in enumerate(regions)
                                      if i!=j and not set(r.nodes).isdisjoint(q.nodes)))
        self.limit = (1<<len(regions))-1

    def legal(self, mask):
        return 0 <= mask <= self.limit and all(not (mask & 1<<i and mask & c)
                                                for i,c in enumerate(self.conflicts))

    def extend(self, base, add):
        for i in range(len(self.regions)):
            if (1<<i)&add:
                base = base & ~self.conflicts[i] | (1<<i)
        return base

    def seeds(self):
        # Include non-greedy combinations even when a component loses in isolation.
        families = list(self.families.values())
        if len(self.regions)<=4:
            return [i for i in range(1,self.limit+1)if self.legal(i)]
        masks = [self.extend(0,self.limit), *families]
        if self.families.get('row'):
            r = self.families['row']
            masks += [self.extend(r,f)for f in families] + [self.extend(0,self.limit & ~f)for f in families]
        masks += [self.extend(a,b)for a,b in combinations(families,2)]
        return list(dict.fromkeys(m for m in masks if m and self.legal(m)))

    def neighbours(self, mask):
        # Permit different cuts for repeated occurrences of the same operation.
        # Bisect topological groups, then offer individual sites.
        for family in self.families.values():
            bits = [1<<i for i in range(len(self.regions)) if family & 1<<i]
            if len(bits)>1:
                for part in (bits[:len(bits)//2],bits[len(bits)//2:]):
                    yield self.extend(mask & ~sum(part), sum(part) & ~mask)
        for i in range(len(self.regions)):
            yield self.extend(mask & ~(1<<i), (1<<i) & ~mask)


def materialize(gm, regions, mask, *, cpu=False, pair=run_pair, shared=None, examples=()):
    if not Space(regions).legal(mask):
        raise ValueError('Overlapping or unknown regions')
    kept = [r for i,r in enumerate(regions) if mask & (1<<i)]
    ids = {r.nodes[-1] for r in kept if r.family=='row'}
    if ids:
        mod, proof = rewrite(gm, cpu=cpu, pair=pair, choose=lambda norm,*_:norm.name in ids)
        if len(proof) != len(ids):
            raise ValueError('Residual sites changed')
    else:
        mod=GraphModule(gm,copy.deepcopy(gm.graph))
        proof=[]
    graph = mod.graph
    index = {n.name:n for n in graph.nodes}
    lower = any(r.family=='delegate'for r in kept)
    for serial,r in enumerate(kept):
        if r.family not in ('parallel','gelu'):
            continue
        nodes = [index[name] for name in r.nodes]
        if r.family=='gelu':
            n, activation = nodes
            x,w,b = linear_args(n,cpu)
            n.target=project
            n.args=(x,w,b,True)
            n.kwargs={}
            activation.replace_all_uses_with(n)
            graph.erase_node(activation)
        else:
            args=[linear_args(n,cpu) for n in nodes]
            label='_joint_parallel_'+str(serial)
            while hasattr(mod,label):
                label+='_'
            packed=Packed(lower) if shared is None else shared.setdefault((r.nodes, lower),Packed(lower))
            combine(mod, nodes, args, label, packed)
    graph.lint()
    mod.recompile()
    if lower:
        mod=delegate(mod,examples,cpu_test=cpu)
    return mod,proof


class Program:
    def __init__(self, gm, examples, report, *, cpu=False, pair=run_pair):
        self.gm,self.cpu,self.pair=gm,cpu,pair
        self.space=Space(discover(gm,cpu))
        numbered={n.name:i for i,n in enumerate(gm.graph.nodes)}
        ops=[(n.op,str(getattr(n.target,'__name__',n.target)) if n.op not in ('placeholder','get_attr') else n.op,
              [numbered[q.name] for q in n.all_input_nodes]) for n in gm.graph.nodes]
        sites=[(r.family,[numbered[n] for n in r.nodes],r.detail) for r in self.space.regions]
        self.signature=digest([ops,sites])[:20]
        self.record=dict(signature=self.signature,regions=sites,nodes=len(ops),policies={},edges=sum(len(x[2])for x in ops),
                         families=Counter(r.family for r in self.space.regions))
        report.append(self.record)
        self.cache={}
        self.shared={}
        self.examples=examples
        self.applied=None

    def build(self, mask):
        return materialize(self.gm,self.space.regions,mask,cpu=self.cpu,pair=self.pair,
                           shared=self.shared,examples=self.examples)

    def __call__(self,*args):
        selected=selection.get()
        if selected=='probe':
            self.applied='probe'
            return self.gm(*args)
        sig,mask=selected
        if sig!=self.signature:
            raise ValueError('Graph topology changed, cannot apply cached boundaries')
        if mask not in self.cache:
            mod,proof=self.build(mask)
            self.cache[mask]=mod
            self.record['policies'][hex(mask)]=dict(rows=proof,calls=0)
        result=self.cache[mask](*args)
        self.applied='joint/'+self.signature+'/'+format(mask,'x')
        self.record['policies'][hex(mask)]['calls']+=1
        return result
