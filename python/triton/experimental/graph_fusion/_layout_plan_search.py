"""Combine measured, non-overlapping private-region choices on one guarded FX graph."""
from typing import NamedTuple


class RegionChoice(NamedTuple):
    family: str
    parameter: tuple
    gain_us: float
    members: frozenset
    measurement: int


def compose_plans(options, *, limit=3):
    """Search distinct measured geometries, retaining the unmodified choice at every step.

    Gains compare each region to its own unchanged boundary. They rank proposals for
    graph measurement; different family boundaries need not predict an additive speedup.
    Repeated equivalent regions share settings, unless their overlap requires an
    independent choice. The bounded search never forces a previously accepted rewrite.
    """
    owners = {}
    for site, choices in options.items():
        for choice in choices:
            for node in choice.members:
                owners.setdefault(node, set()).add(site)
    groups = {}
    for site, choices in options.items():
        if not choices:
            continue
        signature = tuple((c.family, c.parameter, c.measurement) for c in choices)
        overlap = any(len(owners[n]) > 1 for c in choices for n in c.members)
        groups.setdefault((signature, site if overlap else None), []).append(site)

    # Each state has a projected saving, the assigned regions, and the nodes it rewrites.
    empty = (0.0, {}, frozenset())
    beam = [empty]
    for sites in groups.values():
        next_beam = list(beam)  # Materialize on the original path for this geometry.
        for index in range(len(options[sites[0]])):
            selection = {site: options[site][index] for site in sites}
            members = frozenset(n for c in selection.values() for n in c.members)
            gain = sum(c.gain_us for c in selection.values())
            for total, assignments, claimed in beam:
                if not claimed.intersection(members):
                    next_beam.append((total + gain, {**assignments, **selection}, claimed | members))
        next_beam.sort(key=lambda state: -state[0])
        beam = next_beam[:max(2 * limit, 8)]
        if not any(not assignments for _, assignments, _ in beam):
            beam.append(empty)

    candidates = [(gain, assignments) for gain, assignments, _ in beam if assignments]
    if not candidates:
        return []
    # Preserve one structural alternative when many nearby tile sizes have similar cost.
    selected, structures = [], set()
    for item in candidates:
        structure = tuple(sorted((site, choice.family) for site, choice in item[1].items()))
        if structure not in structures:
            structures.add(structure)
            selected.append(item)
            if len(selected) == limit:
                return selected
    selected.extend(item for item in candidates if item not in selected)
    return selected[:limit]
