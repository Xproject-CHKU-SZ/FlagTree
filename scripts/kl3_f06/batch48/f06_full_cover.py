"""Whole-DAG pricing. The input graph is sealed before any offers are built."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from math import isfinite
from hashlib import sha256
import json


@dataclass(frozen=True)
class Value:
    index: int
    name: str
    op: str
    inputs: tuple
    dtype: str
    shape: tuple
    size: int
    work: int
    traffic: int
    attrs: tuple = ()


@dataclass(frozen=True)
class Region:
    kind: str
    nodes: tuple
    time: float
    saved: int = 0
    overhead: float = 0.
    stages: int = 1


def partition(cost, entries, limit=18):
    """Exact maximum saving on small conflict components, bounded beam otherwise."""
    by_vertex = defaultdict(list)
    options = []
    for item in entries:
        if (not item.nodes or len(set(item.nodes)) != len(item.nodes)
                or not isfinite(item.time) or item.time < 0):
            raise ValueError("Invalid cover")
        benefit = sum(cost[i] for i in item.nodes) - item.time
        if benefit <= 0:
            continue
        for i in item.nodes:
            by_vertex[i].append(len(options))
        options.append((item, benefit))
    unseen = set(by_vertex)
    result, components = [], []
    while unseen:
        stack = [min(unseen)]
        members, ids = set(), set()
        while stack:
            v = stack.pop()
            if v not in unseen:
                continue
            unseen.remove(v)
            members.add(v)
            for i in by_vertex[v]:
                ids.add(i)
                stack.extend(options[i][0].nodes)
        bit = {v: 1 << n for n, v in enumerate(sorted(members))}
        allbits = (1 << len(bit)) - 1
        mask = {i: sum(bit[v] for v in options[i][0].nodes) for i in ids}
        if len(members) <= limit:
            at = {bit[v]: by_vertex[v] for v in members}

            @lru_cache(None)
            def solve(free):
                if not free:
                    return 0., ()
                b = free & -free
                best = solve(free ^ b)
                for i in at[b]:
                    if mask[i] & free == mask[i]:
                        value, selection = solve(free ^ mask[i])
                        candidate = value + options[i][1]
                        if candidate > best[0]:
                            best = candidate, selection + (i,)
                return best

            gain, winners = solve(allbits)
            solve.cache_clear()
            method = "exact"
        else:
            beam = {0: (0., ())}
            for i in sorted(ids, key=lambda i: (-options[i][1], i)):
                for used, (value, selection) in list(beam.items()):
                    if used & mask[i]:
                        continue
                    key = used | mask[i]
                    score = value + options[i][1]
                    if score > beam.get(key, (-1., ()))[0]:
                        beam[key] = score, selection + (i,)
                beam = dict(sorted(beam.items(), key=lambda x: -x[1][0])[:64])
            gain, winners = max(beam.values())
            method = "beam64"
        components.append(dict(vertices=len(bit), offers=len(ids), method=method, gain_us=gain))
        result.extend(options[i][0] for i in winners)
    return sorted(result, key=lambda t: t.nodes), components


def whole(values, outputs, rates, alternate=False, extension=None):
    """Estimate a cover including every output, shared read and fallback."""
    values = tuple(values)
    if not outputs or not values or any(v.index != i or any(k >= i or k < 0 for k in v.inputs)
                                        for i, v in enumerate(values)):
        raise ValueError("Incomplete IR or bad producer")
    if not all(0 <= i < len(values) for i in outputs):
        raise ValueError("Unknown public value")
    users = defaultdict(set)
    for v in values:
        for k in v.inputs:
            users[k].add(v.index)
    for i in outputs:
        users[i].add(len(values))
    last = [max(users[i], default=i) for i in range(len(values))]
    live, peak = 0, 0
    release = Counter()
    offers = []
    base = []
    for v in values:
        base.append(rates.time(v.work, v.traffic) if v.traffic or v.work else 0.)
        if v.op not in ("input", "view", "scalar"):
            live += v.size
            release[last[v.index]] += v.size
        peak = max(peak, live)
        live -= release[v.index]
    launch = rates.launch_us
    bw = rates.bytes_per_us

    def offer(kind, ids, estimate, saved=0, extra=0., stages=1):
        offers.append(Region(kind, tuple(ids), max(estimate, 0.), saved, extra, stages))

    for v in values:
        i, kind = v.index, v.op
        if kind == "native_copy":
            # Keep layout-only transfers out of generic strided pointwise
            # codegen. The paired measurement still decides against eager.
            direct = base[i]
            base[i] += v.traffic / bw
            offer("native_copy", [i], direct)
        elif kind == "transpose_copy":
            dense = base[i]
            base[i] += v.traffic/bw
            offer("block_copy", [i], dense)
        elif kind == "softmax" and v.dtype == "float32" and len(v.shape) == 4 and v.attrs[0] in (-1, 3):
            add = values[v.inputs[0]]
            if add.op not in ("add", "mask") or len(add.inputs) != 2 or users[add.index] != {i}:
                continue
            scale = values[add.inputs[0]]
            if (scale.op != "scale" or users[scale.index] != {add.index}
                    or scale.shape != add.shape or add.shape != v.shape):
                continue
            # The dynamic backend still writes scale and mask intermediates.
            # Price those writes. The unfused reduction also needs max and sum.
            direct = base[scale.index] + base[add.index] + base[i]
            base[i] += 2*launch + 2*v.size/bw
            offer("masked_softmax", [scale.index, add.index, i], direct)
        elif kind == "attention":
            # The unfused logical path needs the score matrix and reductions.
            score_bytes = v.attrs[0]
            base[i] += 2*launch + 2*score_bytes/bw
            offer("sdpa", [i], rates.time(v.work, v.traffic), 2*score_bytes)
        elif kind == "projection":
            # Price both the independent ATen implementation and eligible
            # writers into Inductor's output. Kernel details stay unbound.
            direct = base[i]
            base[i] += launch + 2*v.size/bw
            offer("aten_mm", [i], direct)
            writer = "sdk_linear" if v.dtype == "float32" else "ft_linear"
            offer(writer, [i], max(0., direct - min(direct*.04, launch)))
            chain, tail = [i], i
            while len(users[tail]) == 1:
                u = next(iter(users[tail]))
                if u >= len(values) or values[u].op != "view":
                    break
                chain.append(u)
                tail = u
            if len(users[tail]) == 1 and v.dtype == "float32":
                end = next(iter(users[tail]))
                if (end < len(values) and values[end].op == "gelu"
                        and values[end].size == v.size and values[end].inputs == (tail,)):
                    offer("sdk_linear_gelu", chain+[end], direct + v.size/(4*bw), 2*v.size)
        elif kind == "norm":
            # Native is an implementation of the entire row reduction. Keep
            # its separate incoming edge when pricing shared producers.
            external = base[i]
            base[i] += 2*launch + 2*v.size/bw
            offer("native_norm", [i], external)
            if extension is not None:
                # Producer programs now come from the closed tensor frontier.
                continue
            if not v.attrs or not v.inputs:
                continue
            p = values[v.inputs[0]]
            if p.op not in ("add", "sub", "mul") or p.dtype != v.dtype or p.shape != v.shape:
                continue
            if not p.attrs or any(k < i for k in users[p.index]):
                continue
            dual = len(users[p.index]) > 1
            if dual and not p.attrs[0]:
                continue
            width, rows = v.attrs
            # Two fixed-width row programs. Padded offsets and temporary
            # vectors are checked again with the concrete runtime geometry.
            padded = 1 << (width-1).bit_length()
            grid = max(32, 1 << ((rows-1)//8).bit_length())
            if (width % 64 or width < 64 or width > 1024 or grid*8*width > 2**25
                    or padded*4*14*4 > 256*1024):
                continue
            saved = (1 if dual else 2)*p.size
            traffic = p.traffic + v.traffic - saved
            pad = (padded-width)*rows
            cost = rates.time(p.work + v.work + 9*pad, traffic)
            tail = ((-rows) % 8)*width*(4 if v.dtype == "float32" else 2)/bw
            # A second graph prices the ideal I/O floor. The primary also
            # charges dispatch, mask handling and two simultaneous outputs.
            extra = tail + (0 if alternate else launch*2 + 2*v.size/bw)
            suffix = "_pair" if dual else ""
            ids = [p.index, i]
            offer("packed"+suffix, ids, cost+extra, saved, extra)
            # Two schedules with the same logical I/O. No assumed DMA
            # overlap. Resolve this tie only on the validated device binaries.
            offer("pipeline"+suffix, ids, cost+extra, saved, extra, 2)
            if p.op == "add" and width <= 768:
                offer("cluster"+suffix, ids, cost+tail + (0 if alternate else launch*.5), saved, tail)
    if extension is not None:
        extension.expand(values, users, rates, base, offers, offer, alternate)
    plan, parts = partition(base, offers)
    by_id = {}
    for region in plan:
        for i in region.nodes:
            if i in by_id:
                raise AssertionError("Ambiguous materialization")
            by_id[i] = region
    for v in values:
        if v.index not in by_id:
            by_id[v.index] = Region("inductor", (v.index,), base[v.index])
    distinct = sorted(set(by_id.values()), key=lambda t: t.nodes)
    if sum(len(t.nodes) for t in distinct) != len(values):
        raise AssertionError("Missing operation")
    signature = [(t.kind, t.nodes) for t in distinct]
    digest = sha256(json.dumps(signature).encode()).hexdigest()
    return by_id, dict(ir_values=len(values), outputs=list(outputs), cover=digest,
                       peak_live_bytes=peak, lifetime_end=last, components=parts,
                       offered=dict(Counter(t.kind for t in offers)),
                       selected=dict(Counter(t.kind for t in distinct)),
                       regions=signature, offers=[vars(t) for t in offers],
                       base_us=sum(base), estimated_us=sum(t.time for t in distinct))
