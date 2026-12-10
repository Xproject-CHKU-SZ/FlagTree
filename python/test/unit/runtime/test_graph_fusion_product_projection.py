import unittest
from types import SimpleNamespace
from unittest.mock import patch

import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
from triton.experimental.graph_fusion import _p800_product_projection as joint


def projection(p, v, w, bias):
    packed = (p @ v).transpose(1, 2).contiguous().flatten(2)
    return torch.ops.aten.linear.default(packed, w, bias)


def flat_projection(p, v, w, bias):
    packed = torch.matmul(p, v).permute(0, 2, 1, 3).reshape(-1, 93)
    return torch.ops.aten.linear.default(packed, w)


class ProductProjectionTest(unittest.TestCase):
    def trace(self, function, dtype=torch.float32, shapes=((2,3,17,23),(2,3,23,31),(33,93),(33,))):
        gm = fx.symbolic_trace(function)
        mode = FakeTensorMode()

        class Metadata(fx.Interpreter):
            def run_node(self, node):
                value = super().run_node(node)
                if isinstance(value, torch.Tensor):
                    node.meta['val'] = FakeTensor(mode, value, torch.device('cuda:0'))
                return value

        args = [torch.empty(shape, device='meta', dtype=dtype)
                for shape in shapes]
        Metadata(gm).run(*args)
        return gm

    def test_close_group_at_projection_and_preserve_rank(self):
        for fn, shape in ((projection, (2, 17, 33)), (flat_projection, (34, 33))):
            gm = self.trace(fn)
            (start, group), = joint.discover(gm.graph).items()
            self.assertEqual(group.shape, shape)
            joint.apply(gm, {start: (group, (16, 32))})
            self.assertEqual(sum(n.target == joint.project for n in gm.graph.nodes), 1)
            self.assertFalse(any(n.name in group.nodes for n in gm.graph.nodes))
            self.assertEqual(sum(n.target == torch.ops.aten.reshape.default for n in gm.graph.nodes),
                             int(len(shape) == 2))

    def test_exposed_value_and_mutation_block_expansion(self):
        def exposed(p, v, w, bias):
            m = p @ v
            return m, torch.ops.aten.linear.default(m.transpose(1, 2).flatten(2), w, bias)

        def intervening_write(p, v, w, bias):
            m = p @ v
            p.add_(1)
            return torch.ops.aten.linear.default(m.transpose(1, 2).flatten(2), w, bias)

        for fn in (exposed, intervening_write):
            self.assertFalse(joint.discover(self.trace(fn).graph))
        self.assertFalse(joint.discover(self.trace(projection, torch.float16).graph))

    def test_compose_views_across_independent_read(self):
        def model(p,v,w,bias):
            value=p@v
            side=torch.sin(bias)
            # Two distinct swaps and a final transpose compose to the required order.
            x=value.transpose(0,1).transpose(2,3).permute(1,3,0,2)
            return torch.ops.aten.linear.default(x.flatten(2),w,bias),side
        gm=self.trace(model)
        (key,group),=joint.discover(gm.graph).items()
        self.assertNotIn('sin',group.nodes)
        joint.apply(gm,{key:(group,(16,32))})
        self.assertTrue(any(n.target==torch.sin for n in gm.graph.nodes))

    def test_dense_expression_regions(self):
        from triton.experimental.graph_fusion import _p800_dot_region as dense
        def tree(a,b,c,d):
            return (a@b)@(c@d)
        def external(a,b,c,d):
            x=a@b
            return x,x@(c@d)
        shapes=((19,23),(23,27),(27,16),(16,31))
        gm=self.trace(tree,shapes=shapes)
        regions=dense.discover(gm.graph)
        self.assertEqual(len(regions),1)
        self.assertEqual(regions[0].ops,((-1,-2),(-3,-4),(0,1)))
        plan=dense.plans(gm.graph,8)['inductor_p800_dot_regions']
        dense.apply(gm,plan)
        self.assertEqual(sum(n.target==dense.operation for n in gm.graph.nodes),1)
        gm=self.trace(external,shapes=shapes)
        region,=dense.discover(gm.graph)
        self.assertEqual(len(region.ops),2)
        self.assertIn('matmul',region.leaves)

    def test_search_preserves_reduction_order_and_mutations(self):
        from triton.experimental.graph_fusion import _p800_dot_region as dense
        def sharing(a,b,c,d):
            x=a@b
            return x@x
        def mutation(a,b,c,d):
            x=a@b
            a.add_(1)
            return x@c
        shapes=((32,32),)*4
        region,=dense.discover(self.trace(sharing,shapes=shapes).graph)
        self.assertEqual(region.ops,((-1,-2),(0,0)))
        self.assertFalse(joint.discover(self.trace(sharing,shapes=shapes).graph))
        self.assertFalse(dense.discover(self.trace(mutation,shapes=shapes).graph))

    def test_existing_qualified_shapes_remain_reachable_without_speculative_pairs(self):
        for length, rejected in ((230, (16, 1024)), (40, (16, 256))):
            operands = [torch.empty(shape, device='meta') for shape in
                        ((32, 12, length, length), (32, 12, length, 64), (768, 768))]
            proposals = joint.tile_plans(*operands, 8)
            tiles = {p['tile'] for p in proposals}
            self.assertNotIn(rejected, tiles)
            self.assertIn(1024, {n for _, n in tiles})
            self.assertGreater(len(tiles), 1)

    def test_fatal_launch_keeps_first_bad_tile_and_stops_remaining_trials(self):
        x = torch.zeros((2, 2))
        plans = [dict(tile=(16, 32)), dict(tile=(16, 64)), dict(tile=(32, 64))]
        compiled, row = [], {}

        def region(p, v, w, bias, tile, compile_region):
            compiled.append(tile)
            if tile == (16, 64):
                def fail(*args):
                    raise RuntimeError('Exception in kernel execution(err_code: -714)')
                return fail
            return lambda *args: (x.clone(),)

        with patch.object(joint, '_region', side_effect=region), patch.object(joint, 'tile_plans', return_value=plans), \
                patch('torch.cuda.get_device_properties', return_value=SimpleNamespace(multi_processor_count=8)):
            with self.assertRaisesRegex(RuntimeError, '-714'):
                joint.calibrate(x, x, x, None, dict(atol=0, rtol=0), None, row)
        self.assertEqual(compiled, [None, (16, 32), (16, 64)])
        self.assertEqual((row['current_tile'], row['stage']), ('16x64', 'tile_run'))
        self.assertTrue(row['plans'][0]['validated'])
        self.assertEqual(row['plans'][1]['failed_stage'], 'tile_run')
        self.assertNotIn('error', row['plans'][2])

    def test_output_tile_propagates_through_both_contractions(self):
        gm = self.trace(projection)
        p, v, w, _ = (n.meta['val'] for n in gm.graph.nodes if n.op == 'placeholder')
        plans = joint.tile_plans(p, v, w, 8)
        self.assertEqual(len(plans), 3)
        self.assertEqual([p['score'] for p in plans], sorted(p['score'] for p in plans))
        for plan in plans:
            bm, bn = plan['tile']
            self.assertEqual(plan['input_tiles'], dict(p=(bm, 32), v=(32, 32), weight=(32, bn)))
            self.assertEqual(plan['intermediate'], (bm, 32))
            self.assertEqual(plan['head_steps'], 3)
            self.assertEqual(plan['live_bytes'], 4 * (bm * 32 * 2 + 32 * 32 + 32 * bn + bm * bn))


if __name__ == '__main__':
    unittest.main()
