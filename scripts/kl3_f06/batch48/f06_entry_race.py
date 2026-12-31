"""Nominate one whole entry combination. Never combine measured times into a result."""
from collections import defaultdict


def nominate(trace, records, blocks, vendor):
    """Use only already validated pairs. An entry is indivisible in this search."""
    groups = defaultdict(set)
    for row in trace:
        groups[row["entry"]].add(row["group"])
    keys = set().union(*groups.values())
    if sum(map(len, groups.values())) != len(keys):
        raise ValueError("A route group spans multiple entries")
    if len(groups) < 2 or len(records) < 2:
        return None, {}
    times = {}
    # A mixed-by-shape plan is allowed to win the usual race. It is not an
    # independent observation of one implementation for the entire entry.
    for record in records:
        label = record["label"]
        routes = record["routes"]
        if routes.keys() != keys or len(blocks[label]) != 2:
            raise ValueError("Unpaired entry observation")
        for entry, entry_keys in groups.items():
            kinds = {routes[k] for k in entry_keys}
            if len(kinds) != 1 or vendor in kinds:
                continue
            route, = kinds
            measured = times.setdefault(entry, {})
            if route in measured:
                continue
            pairs = []
            for run in blocks[label]:
                data = [r for r in run["rows"] if r["entry"] == entry]
                if ({r["group"] for r in data} != entry_keys
                        or any(r["route"] != route for r in data)):
                    raise ValueError("Invalid entry attribution")
                pairs.append([sum(r["ns"] for r in data), sum(r["vendor_ns"] for r in data)])
            measured[route] = pairs

    def dominates(left, right):
        # Require agreement in both call orders, before and after normalizing
        # against each observation's own eager runner.
        return all(t < other and t * base2 < other * base
                   for (t, base), (other, base2) in zip(left, right))

    policy = {}
    for entry, entry_keys in groups.items():
        options = times.get(entry, {})
        wins = [route for route, pairs in options.items()
                if all(t < base for t, base in pairs) and
                all(dominates(pairs, other) for name, other in options.items() if name != route)]
        if not wins:
            # No stable preference. Keep the best measured complete plan's
            # choices here, even if its individual groups were mixed.
            valid = [r for r in records if sum(r["candidate_ns"]) < sum(r["vendor_ns"])
                     or all(v == vendor for v in r["routes"].values())]
            # Reuse only eligible measured plans. Nominate native when every
            # complete implementation loses this entry to native in both orders.
            if not valid or (options and all(t >= b for pairs in options.values() for t,b in pairs)):
                policy.update(dict.fromkeys(sorted(entry_keys), vendor))
            else:
                intact = min(valid, key=lambda r: sum(r["candidate_ns"]))
                policy.update({k: intact["routes"][k] for k in sorted(entry_keys)})
        else:
            policy.update(dict.fromkeys(sorted(entry_keys), wins[0]))
    if any(policy == r["routes"] for r in records):
        return None, times
    return policy, times
