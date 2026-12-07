from itertools import product
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

# The cover solver has no runtime or hardware dependency.
MODULES = Path(__file__).resolve().parents[3] / 'triton/experimental/graph_fusion'
with patch.object(sys, 'path', [str(MODULES), *sys.path]):
    from _tile_cover import Charge, Region, solve


def exhaustive(options, outputs):
    best = None
    for plan in product(*([None, *choices] for choices in options)):
        available = 0
        score = 0
        for i, opt in enumerate(plan):
            if opt is None:
                continue
            if opt.needs & ~available:
                break
            available |= (1 << i) | opt.extra
            score += opt.charge.score
        else:
            if not outputs & ~available and (best is None or score < best):
                best = score
    return best


class TileCoverTests(unittest.TestCase):
    def test_frontier_matches_complete_plan_enumeration(self):
        rng = random.Random(392)
        for i in range(250):
            count = rng.randrange(1, 7)
            options = []
            # A secondary output can only serve later readers, as in row candidates.
            for k in range(count):
                raw = rng.randrange(1 << k)
                choices = [Region(raw, 0, Charge(read=rng.randrange(20000)), None)]
                if raw:
                    leaf = raw & -raw
                    j = leaf.bit_length() - 1
                    needs = (raw ^ leaf) | options[j][0].needs
                    choices.append(Region(needs, 0, Charge(read=rng.randrange(20000)), None))
                    if all(not any(c.needs & leaf for c in opts) for opts in options[j + 1:]):
                        choices.append(Region(needs, leaf, Charge(read=rng.randrange(20000)), None))
                options.append(choices)
            outputs = rng.randrange(1, 1 << count)
            with self.subTest(graph=i):
                _, stats = solve(options, outputs)
                self.assertEqual(stats['discarded_states'], 0)
                self.assertEqual(stats['score'], exhaustive(options, outputs))

    def test_multioutput_region_can_cover_a_live_secondary_result(self):
        source = Region(0, 0, Charge(read=1000), None)
        combined = Region(0, 1, Charge(read=900), None)
        chosen, _ = solve([[source], [combined]], 1)
        self.assertEqual(chosen, {1: combined})


if __name__ == '__main__':
    unittest.main()
