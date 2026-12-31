"""Bounded alternatives for legal Inductor edges and measured task policies."""

from collections import Counter, defaultdict
from contextvars import ContextVar
from math import isfinite
import os
from statistics import median

from f06_ir_plan import Edge, select

ALTERNATE = "symbolic/f06_ir_alternate"
alternative = ContextVar("f06_total_alternative", default=False)


def enabled():
    value = os.getenv("F06_IR_TOTAL", "0")
    if value not in ("0", "1"):
        raise ValueError("Unknown whole-task policy")
    if value == "1":
        from f06_ir_tiles import enabled as lowering_enabled
        if not lowering_enabled():
            raise ValueError("Whole-task search requires the planned Inductor lowering")
        return True
    return False


def fusion_choices(edges, rates, detail):
    """Reprice launch savings once. Only challenge a near tie between conflicting covers."""
    primary, components = select(edges, rates.min_gain_us)
    if not enabled() or not primary:
        return primary, components
    # Remove one saved launch per edge. A bandwidth-sensitive alternative must
    # add a genuinely different edge and stay within one launch of the best.
    conservative = [Edge(e.left, e.right, e.gain - rates.launch_us) for e in edges]
    alternate, _ = select(conservative, rates.min_gain_us)
    # Keep profitable disjoint pairs outside the changed component.
    used = {v for i in alternate for v in (edges[i].left, edges[i].right)}
    alternate.extend(i for i in primary if used.isdisjoint((edges[i].left, edges[i].right)))
    alternate.sort(key=lambda i: (-edges[i].gain, i))

    def gain(plan):
        return sum(edges[i].gain for i in plan)

    if set(alternate) - set(primary) and gain(primary) - gain(alternate) <= rates.launch_us:
        detail["contested"] = dict(primary=primary, alternate=alternate, primary_us=gain(primary),
                                   alternate_us=gain(alternate), applied=alternative.get())
        if alternative.get():
            return alternate, components
    return primary, components


def positive(ns):
    if type(ns) is not int or ns <= 0:
        raise ValueError("Missing synchronized timing")
    return ns


def geometry(trace):
    if not trace:
        raise ValueError("Empty calibration stream")
    entries, counts = {}, Counter()
    for row in trace:
        key = row["group"]
        shape = row["entry"], tuple(row["shape"])
        if entries.setdefault(key, shape) != shape:
            raise ValueError("A group spans different physical shapes")
        counts[key] += 1
    return entries, counts


def representatives(trace, measurements, limit=8):
    """Spend a bounded repeat budget on high-impact requests across entries."""
    entries, counts = geometry(trace)
    weight = {k: counts[k] * median(positive(pair[0]) for pairs in variants.values() for pair in pairs)
              for k, variants in measurements.items() if variants}
    ordered = sorted(weight, key=lambda k: (-weight[k], k))
    first = {}
    for key in ordered:
        first.setdefault(entries[key][0], key)
    return list(dict.fromkeys([*first.values(), *ordered]))[:limit]


def propose(trace, measurements, vendor):
    """Price full policies in ns. Each physical input contributes its actual multiplicity."""
    entries, counts = geometry(trace)
    if not measurements.keys() <= counts.keys():
        raise ValueError("Unknown input in calibration")
    costs, stats = {}, {}
    variants = set()
    for k, n in counts.items():
        data = measurements.get(k, {})
        if vendor in data:
            raise ValueError("Baseline cannot be its own challenger")
        # An unqualified group is identical in every plan. Its constant
        # latency cancels when comparing plans and is still measured in full.
        costs[k] = {vendor: 0.0}
        stats[k] = dict(count=n, routes={})
        for name, pairs in data.items():
            variants.add(name)
            deltas = [positive(t) - positive(v) for v, t in pairs]
            center = median(deltas)
            # A soft dispersion cost only affects admission to the paired test.
            spread = median(abs(d - center) for d in deltas)
            costs[k][name] = n * (center + spread / len(deltas)**0.5)
            stats[k]["routes"][name] = dict(delta_ns=center, mad_ns=spread, pairs=pairs)
    base = dict.fromkeys(counts, vendor)
    plans = {"eager": base}
    for i, name in enumerate(sorted(variants)):
        plans[f"uniform-{i}"] = {k: name if name in costs[k] else vendor for k in counts}
    by_entry = defaultdict(list)
    for k in counts:
        by_entry[entries[k][0]].append(k)
    shared = {}
    for keys in by_entry.values():
        # A failed shape is always left on the vendor implementation.
        route = min([vendor, *sorted(variants)], key=lambda r: sum(costs[k].get(r, 0) for k in keys))
        shared.update({k: route if route in costs[k] else vendor for k in keys})
    plans["entry"] = shared
    plans["weighted"] = {k: min(c, key=lambda r: (c[r], r != vendor, r)) for k, c in costs.items()}
    totals = {label: sum(costs[k][r] for k, r in plan.items()) for label, plan in plans.items()}
    if not all(isfinite(t) for t in totals.values()):
        raise ValueError("Invalid screening estimate")
    # Always retain the strongest intact challenger even if a noisy sample loses.
    uniform = [label for label in plans if label.startswith("uniform-")]
    finalists = {}
    if uniform:
        intact = min(uniform, key=totals.get)
        finalists[intact] = plans[intact]
        if os.getenv("F06_IR_PIPELINE") == "1":
            for label in uniform:
                if plans[label] != base:
                    finalists[label] = plans[label]
        fastest = min(totals, key=totals.get)
        if plans[fastest] != base and plans[fastest] not in finalists.values():
            finalists[fastest] = plans[fastest]
    return finalists, dict(groups=stats, plans=plans, estimated_delta_ns=totals, finalists=list(finalists))


def winner(records, vendor):
    """Choose one complete measured route map. Use both orders, never splice rows."""
    valid = []
    for race in records:
        times, native = race["candidate_ns"], race["vendor_ns"]
        if len(times) != 2 or len(native) != 2 or not race["routes"]:
            raise ValueError("Incomplete paired test")
        total = sum(map(positive, times))
        baseline = sum(map(positive, native))
        if all(r == vendor for r in race["routes"].values()) or total < baseline:
            valid.append((total, race["label"]))
    return min(valid)[1] if valid else None
