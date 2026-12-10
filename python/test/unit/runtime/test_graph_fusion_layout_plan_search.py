import unittest

from triton.experimental.graph_fusion._layout_plan_search import RegionChoice, compose_plans


def choice(family, gain, *nodes, measurement=0, parameter=(16, 32)):
    return RegionChoice(family, parameter, gain, frozenset(nodes), measurement)


class LayoutPlanSearchTests(unittest.TestCase):
    def test_heterogeneous_sites_can_choose_different_families_and_skip(self):
        choices = {
            'x': [choice('layout', 4, 'x'), choice('tile', -1, 'x', 'projection')],
            'y': [choice('layout', 1, 'y', measurement=1), choice('tile', 8, 'y', measurement=1)],
            'z': [choice('layout', -5, 'z', measurement=2)],
        }
        plans = compose_plans(choices)
        gain, best = plans[0]
        self.assertEqual(gain, 12)
        self.assertEqual({site: c.family for site, c in best.items()}, {'x': 'layout', 'y': 'tile'})
        self.assertLessEqual(len(plans), 3)
        self.assertGreater(len(plans), 1)

    def test_equivalent_layers_share_choices_and_retain_second_tile(self):
        inputs = {site: [choice('tile', gain, site, parameter=tile) for gain, tile in
                         [(3, (16, 32)), (2, (16,64)), (1, (32, 32))]] for site in ('x', 'y', 'z')}
        plans = compose_plans(inputs)
        self.assertEqual([gain for gain, _ in plans], [9, 6, 3])
        for _, plan in plans:
            self.assertEqual(len({c.parameter for c in plan.values()}), 1)

    def test_overlapping_groups_never_rewrite_same_node(self):
        inputs = {'a': [choice('layout', 5, 'a', 'b'), choice('tile', 1, 'a')],
                  'b': [choice('layout', 20, 'b')]}
        plans = compose_plans(inputs)
        self.assertEqual(plans[0][0], 21)
        for _, plan in plans:
            claimed = set()
            for option in plan.values():
                self.assertFalse(claimed & option.members)
                claimed.update(option.members)

    def test_no_eligible_region(self):
        self.assertEqual(compose_plans({'only': []}), [])


if __name__ == '__main__':
    unittest.main()
