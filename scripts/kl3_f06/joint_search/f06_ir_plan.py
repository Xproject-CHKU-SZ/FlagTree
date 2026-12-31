"""One fusion round. Costs in microseconds, bytes and scalar work units.

The vertices are current (possibly fused) scheduler nodes. Native edge order is
the final tie breaker. No IR, FX, tensor or executable is stored here.
"""
from dataclasses import dataclass
from functools import lru_cache
import math


@dataclass(frozen=True)
class Rates:
    # Initial priors from graph_fusion/_row_cost.py. Override per device.
    launch_us: float = 8.0
    bytes_per_us: float = 100_000.0
    ops_per_us: float = 10_000_000.0
    min_gain_us: float = 0.0

    def __post_init__(self):
        for value in (self.bytes_per_us, self.ops_per_us):
            if not math.isfinite(value) or value <= 0:
                raise ValueError('Invalid throughput')
        for value in (self.launch_us, self.min_gain_us):
            if not math.isfinite(value) or value < 0:
                raise ValueError('Invalid latency')

    def time(self, work, traffic):
        return self.launch_us + max(work / self.ops_per_us, traffic / self.bytes_per_us)


@dataclass(frozen=True)
class Kernel:
    work: int
    traffic: int


def saving(a, b, removed, extra_live, rates):
    """Extra input lifetime is priced as a conservative pressure penalty.

    A logical tensor is not a tile. Never use the graph's total bytes as
    evidence of a hardware scratchpad overflow.
    """
    if min(a.work, b.work, a.traffic, b.traffic, removed, extra_live) < 0:
        raise ValueError('Negative work or traffic')
    merged = a.traffic + b.traffic - removed
    if merged < 0:
        raise ValueError('Duplicate traffic credit')
    alone = rates.time(a.work, a.traffic) + rates.time(b.work, b.traffic)
    return alone - rates.time(a.work + b.work, merged) - extra_live / rates.bytes_per_us


@dataclass(frozen=True)
class Edge:
    left: int
    right: int
    gain: float


def _exact(vertices, ids, edges):
    bits = {v: 1 << i for i, v in enumerate(sorted(vertices))}
    links = {b: [] for b in bits.values()}
    for i in ids:
        a, b = bits[edges[i].left], bits[edges[i].right]
        links[a].append((i, b))
        links[b].append((i, a))

    @lru_cache(None)
    def visit(mask):
        if not mask:
            return 0., ()
        v = mask & -mask
        tail = mask ^ v
        best, chosen = visit(tail)  # leaving a node separate is always legal
        for i, bit in links[v]:
            if tail & bit:
                value, rest = visit(tail ^ bit)
                value += edges[i].gain
                if value >= best:
                    plan = tuple(sorted((*rest, i)))
                    if value > best or plan < chosen:
                        best, chosen = value, plan
        return best, chosen

    result = visit((1 << len(bits)) - 1)[1]
    visit.cache_clear()
    return result


def _bounded(ids, edges):
    """Compare weighted, native and low-conflict maximal matchings."""
    degree = {}
    for i in ids:
        for v in (edges[i].left, edges[i].right):
            degree[v] = degree.get(v, 0) + 1

    def take(order):
        used, accepted = set(), []
        for i in order:
            a, b = edges[i].left, edges[i].right
            if a not in used and b not in used:
                used.update((a, b))
                accepted.append(i)
        return sorted(accepted)

    weighted = sorted(ids, key=lambda i: -edges[i].gain)
    sparse = sorted(weighted, key=lambda i: degree[edges[i].left] + degree[edges[i].right])
    plans = (take(ids), take(weighted), take(sparse))
    return max(plans, key=lambda plan: sum(edges[i].gain for i in plan))


def select(edges, threshold=0., exact_limit=14):
    """Maximize total gain across disjoint pairs, independently per component."""
    links = {}
    for i, edge in enumerate(edges):
        if not math.isfinite(edge.gain) or edge.left == edge.right:
            raise ValueError('Invalid candidate')
        if edge.gain > threshold:
            for v in (edge.left, edge.right):
                links.setdefault(v, []).append(i)
    selected = []
    counts = dict(exact=0, bounded=0)
    while links:
        todo = [next(iter(links))]
        vertices, ids = set(), set()
        while todo:
            v = todo.pop()
            if v in vertices:
                continue
            vertices.add(v)
            for i in links.pop(v):
                if i not in ids:
                    ids.add(i)
                    edge = edges[i]
                    todo.append(edge.right if edge.left == v else edge.left)
        if len(vertices) <= exact_limit:
            counts['exact'] += 1
            selected.extend(_exact(vertices, sorted(ids), edges))
        else:
            counts['bounded'] += 1
            selected.extend(_bounded(sorted(ids), edges))
    return sorted(selected, key=lambda i: (-edges[i].gain, i)), counts
