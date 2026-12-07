"""Tile-family graph cover for the P800 pointwise and full-row emitters."""
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import product
import json
import math
import operator
import os

import torch

from . import _p800_graph_fusion as pointwise
from . import _p800_row_fusion as row
from ._model_inductor import _value
from ._tile_cover import Charge, Region, solve


@dataclass
class Kernel:
    dest: object
    kind: str
    members: frozenset
    leaves: tuple
    target: tuple = ()
    program: tuple = ()


def footprint(source, shape, width):
    """Logical reads summed over output tiles, with distinct lanes within each tile."""
    value = _value(source)
    if not isinstance(value, torch.Tensor):
        return 0
    columns = shape[-1]
    scalar_lane = not value.ndim or value.shape[-1] == 1 or value.stride()[-1] == 0
    lanes = (columns + width - 1) // width if scalar_lane else columns
    return math.prod(shape[:-1]) * lanes * value.element_size()


def _bytes(node):
    t = _value(node)
    return (t.numel() * t.element_size() if isinstance(t, torch.Tensor) and
            all(type(d) is int for d in t.shape) else 0)


def _fixed_edges(nodes, ids):
    # Opaque kernel interiors are unknown. Report boundary demand by storage
    # value. Views and graph outputs expose existing storage without a copy.
    reads = Counter()
    writes = 0
    for n in nodes:
        if n in ids or n.op != 'call_function':
            continue
        schema = getattr(n.target, '_schema', None)
        if n.target is operator.getitem or schema and any(r.alias_info for r in schema.returns):
            continue
        for x in n.all_input_nodes:
            reads[x] += 1
        writes += _bytes(n)
    return dict(logical_input_bytes=sum(_bytes(x)*count for x,count in reads.items()),
                logical_output_bytes=writes, shared_inputs=sum(count > 1 for count in reads.values()))


def discover(gm):
    nodes = list(gm.graph.nodes)
    order = {n: i for i, n in enumerate(nodes)}
    shapes = {}
    points = set()
    anchors = {}
    # Number the barrier intervals once. Only pure producers in the same
    # interval as their destination may be cloned or moved.
    epochs = {}
    epoch = 0
    for n in nodes:
        epochs[n] = epoch
        v = row._metadata(n)
        if v is not None:
            if pointwise.point(n) and all(pointwise.point_operand(p, v.device) for p in n.all_input_nodes):
                points.add(n)
                shapes[n] = tuple(v.shape)
            else:
                for kind in ('softmax', 'layernorm'):
                    target = row._anchor(n, kind)
                    if target is not None:
                        anchors[n] = kind, target
                        shapes[n] = tuple(v.shape)
                        break
        # Both recognized row emitters are pure, so an independent fork can
        # rematerialize a producer on the far side of another row kernel.
        if n not in anchors and not row._may_cross(n):
            epoch += 1
    eligible = list(shapes)
    ids = {n: i for i, n in enumerate(eligible)}
    def mask(items):
        return sum(1 << ids[n] for n in set(items) if n in ids)

    expressions = {}
    options = []
    truncated = 0
    for dest in eligible:
        shape = shapes[dest]
        candidates = []
        def add(k, extra=None):
            row_kind = k.kind in ('softmax', 'layernorm') or dest in anchors
            width = shape[-1] if row_kind else min(256, shape[-1])
            affine = [p for p in anchors[dest][1][1:3] if p is not None] if dest in anchors else []
            data = k.program[1] if k.target else ([anchors[dest][1][0]] if dest in anchors else k.leaves)
            reads = sum(footprint(n, shape, width) for n in data)
            reads += sum(_bytes(n) * ((math.prod(shape[:-1])+63)//64) for n in affine)
            elements = math.prod(shape)
            # Evaluate once per distinct lane in the destination iteration space.
            # The common intrinsic reduction at a given row sink cancels among alternatives.
            weight = sum(16 if pointwise.opcode(n) in ('erf','exp','log1p','tanh','sigmoid') else 1
                         for n in k.members if n in points)
            candidates.append(Region(mask(k.leaves), mask([extra]), Charge(
                reads, _bytes(dest) + (_bytes(extra) if extra is not None else 0), elements * weight), k))
        add(Kernel(dest, 'native', frozenset({dest}), tuple(dest.all_input_nodes)))
        if dest in points:
            parents = list(dest.all_input_nodes)
            empty = frozenset()
            choices = [(empty, *expressions.get(p, ())) if epochs[p] == epochs[dest] else (empty,)
                       for p in parents]
            groups = {frozenset({dest}).union(*parts) for parts in product(*choices)}
            legal = []
            for group in sorted(groups, key=lambda g: (len(g), tuple(sorted(order[n] for n in g)))):
                if len(group) > 32:
                    continue
                steps, leaves = row._program(dest, group, pointwise.opcode)
                if len(leaves) <= 8:
                    legal.append((group, steps, leaves))
            if len(legal) > 64:
                truncated += len(legal) - 64
                legal = legal[:32] + legal[-32:]
            expressions[dest] = [group for group, _, _ in legal]
            for group, steps, leaves in legal:
                if len(group) > 1:
                    add(Kernel(dest, 'pointwise', group, tuple(leaves), program=(steps,)))
        else:
            kind, target = anchors[dest]
            root, w, b, _ = target
            outside = [u for u in root.users if u is not dest]
            dual = outside and all(order[u] > order[dest] for u in outside)
            for group in expressions.get(root, ()):
                if (epochs[root] != epochs[dest] or len(group) > 8 or
                        any(not row._point(n) for n in group)):
                    continue
                plan = row._leaf_plan(root, group, shape, _value(dest).device)
                if plan:
                    leaves = tuple(dict.fromkeys([*plan[1], *(p for p in (w,b) if p is not None)]))
                    k = Kernel(dest, kind, group | {dest}, leaves, target, plan)
                    add(k)
                    if dual:
                        add(k, root)
        options.append(candidates)
    required = mask(n for n in eligible if any(u not in ids for u in n.users))
    return nodes, eligible, ids, options, required, truncated


def summarize(selected, eligible):
    fields = Counter()
    owners = {}
    shared = Counter()
    for i, region in selected.items():
        fields.update(asdict(region.charge))
        for n in region.payload.members:
            owners.setdefault(n, []).append(eligible[i].name)
        shared.update(region.payload.leaves)
    return dict(**fields,
                repeated_ops={n.name: dest for n, dest in owners.items() if len(dest) > 1},
                shared_reads={n.name: users for n, users in shared.items() if users > 1})


def fuse_graph(gm):
    buffer_audit = []
    if os.environ.get("FLAGTREE_P800_BUFFER_FUSION", "1") == "1":
        from ._p800_buffer_fusion import optimize
        buffer_audit = optimize(gm)
    nodes, eligible, ids, options, required, truncated = discover(gm)
    chosen, stats = solve(options, required)
    alternatives = {}
    single, baseline = solve([[opts[0]] for opts in options], required)
    alternatives['separate'] = dict(**baseline, **summarize(single, eligible))
    # Compare against a complete plan that forbids cloning shared intermediates,
    # including broadcast producers. A row's explicitly exported second result
    # is safe when every other use is after that row.
    shared_once = [[r for r in opts if all(n is r.payload.dest or
                     all(u in r.payload.members for u in n.users) or r.extra == 1 << ids[n]
                     for n in r.payload.members)] for opts in options]
    once, once_stats = solve(shared_once, required)
    alternatives['materialize_shared'] = dict(**once_stats, **summarize(once, eligible))
    one_output, one_stats = solve([[r for r in opts if not r.extra] for opts in options], required)
    alternatives['single_output'] = dict(**one_stats, **summarize(one_output, eligible))
    tile_readers = Counter(n for r in chosen.values() for n in r.payload.leaves)
    readers = tile_readers.copy()
    readers.update(n for fixed in nodes if fixed not in ids for n in fixed.all_input_nodes)
    audits = [dict(kind='global_plan', visited=len(nodes), tile_families=len(eligible),
                   candidates=sum(map(len,options)), discarded_candidates=truncated,
                   fixed_edges=_fixed_edges(nodes, ids), alternatives=alternatives,
                   **stats, **summarize(chosen, eligible))]
    graph = torch.fx.Graph()
    env = {}
    for dest in nodes:
        if dest not in ids:
            env[dest] = graph.node_copy(dest, env.__getitem__)
            continue
        region = chosen.get(ids[dest])
        if region is None:
            continue
        k = region.payload
        # Several native FX readers may lower to a single kernel. Preserve
        # their native scheduling when no selected tile consumes the cut.
        shared_point = readers[dest] > 1 and tile_readers[dest] > 0 and pointwise.point(dest)
        if k.kind == 'native' and not shared_point:
            env[dest] = graph.node_copy(dest, env.__getitem__)
            continue
        if k.kind in ('pointwise', 'native'):
            steps, leaves = row._program(dest, k.members, pointwise.opcode)
            op = (torch.ops.flagtree_p800.shared_pointwise_region if shared_point else
                  torch.ops.flagtree_p800.pointwise_region)
            out = graph.call_function(op.default,
                                      ([env[n] for n in leaves], json.dumps(steps, separators=(',', ':'))))
            rec = dict(kind='pointwise', steps=steps, shared_buffer=shared_point)
        else:
            root, w, b, eps = k.target
            steps, leaves, sizes = k.program
            affine = {(False,False):0,(True,True):1,(True,False):2,(False,True):3}[w is not None,b is not None]
            dual = bool(region.extra)
            spec = json.dumps([k.kind,steps,sizes,dual,affine,eps], separators=(',', ':'))
            call = graph.call_function(torch.ops.flagtree_p800.tile_row.default,
                                       ([env[p] for p in leaves], env.get(w), env.get(b), spec, row._revision()))
            out = graph.call_function(operator.getitem, (call,0))
            if dual:
                extra = graph.call_function(operator.getitem, (call,1))
                extra.meta = dict(root.meta)
                env[root] = extra
            rec = dict(kind=k.kind, steps=steps, symbol=row.symbol(spec), extra_output=dual)
        out.meta = dict(dest.meta)
        env[dest] = out
        audits.append(dict(**rec, dest=dest.name, members=sorted(n.name for n in k.members),
                           leaves=[n.name for n in k.leaves], **asdict(region.charge)))
    graph.lint()
    gm.graph = graph
    gm.recompile()
    return [*buffer_audit, *audits]
