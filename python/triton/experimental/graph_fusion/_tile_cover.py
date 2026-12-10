"""Choose whole-DAG materialization boundaries over a finite set of legal tile regions."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Charge:
    read: int = 0
    write: int = 0
    work: int = 0
    launches: int = 1

    @property
    def score(self):
        # Proxy units, not a latency prediction. One unit per equivalent FP32
        # scalar operation, one per logical byte and 16 Ki units per launch.
        return self.read + self.write + self.work + self.launches * 16384


@dataclass(frozen=True)
class Region:
    needs: int
    extra: int
    charge: Charge
    payload: object
    calibrated_score: int | None = None

    @property
    def score(self):
        return self.charge.score if self.calibrated_score is None else self.calibrated_score


def solve(options, required, limit=512):
    """Reverse topological DP. The frontier is the union of outstanding values.

    A second output discharges a live dependency. Overlapping interiors are
    allowed and are charged in each region. Equal frontier states have identical
    continuations. A bounded beam is used only when the frontier exceeds limit.
    """
    states = {required: (0, None)}
    peak = 1
    pruned = 0
    for index in reversed(range(len(options))):
        bit = 1 << index
        next_states = {}
        for live, (score, link) in states.items():
            if not live & bit:
                if live not in next_states or score < next_states[live][0]:
                    next_states[live] = score, link
            for region in options[index]:
                if not live & (bit | region.extra):
                    continue
                pending = (live & ~(bit | region.extra)) | region.needs
                cost = score + region.score
                if pending not in next_states or cost < next_states[pending][0]:
                    next_states[pending] = cost, (index, region, link)
        peak = max(peak, len(next_states))
        if len(next_states) > limit:
            pruned += len(next_states) - limit
            next_states = dict(sorted(next_states.items(), key=lambda kv: kv[1][0])[:limit])
        states = next_states
    score, link = states[0]
    selected = {}
    while link:
        index, region, link = link
        selected[index] = region
    return selected, dict(score=score, frontier_peak=peak, discarded_states=pruned)
