"""Graph guards for the P800 projection writeback, executable without device access."""
import os
import unittest
from contextlib import contextmanager
from unittest.mock import patch

import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
from triton.experimental.graph_fusion import _p800_model_layernorm  # registers vendor_gelu
from triton.experimental.graph_fusion import _p800_linear_epilogue as epilogue
from triton.experimental.graph_fusion import _p800_linear_capability as capability


@contextmanager
def accepted(check=lambda key: True):
    with patch.object(epilogue, '_library', return_value=object()), patch.object(
            epilogue, 'supported_epilogues', side_effect=lambda device, keys: {key for key in keys if check(key)}) as probe:
        yield probe


class LinearEpilogueTest(unittest.TestCase):
    def graph(self, *, also_return_linear=False, approximate='none', rows=540,
              dtype=torch.float32, addmm=False, beta=1, transposed=True, device='cuda:0'):
        graph = fx.Graph()
        mode = FakeTensorMode()
        specs = [((rows, 384), (384, 1)), ((1536, 384), (384, 1)), ((1536,), (1,))]
        if addmm:
            specs[1] = ((384, 1536), (1, 384) if transposed else (1536, 1))
        args = []
        for name, (shape, stride) in zip(('x', 'weight', 'bias'), specs):
            node = graph.placeholder(name)
            meta = torch.empty_strided(shape, stride, device='meta', dtype=dtype)
            node.meta['val'] = FakeTensor(mode, meta, torch.device(device))
            args.append(node)
        x, w, bias = args
        if addmm:
            linear = graph.call_function(torch.ops.aten.addmm.default, (bias, x, w), {'beta': beta})
        else:
            linear = graph.call_function(torch.ops.aten.linear.default, (x, w, bias))
        gelu = graph.call_function(torch.ops.flagtree_p800.vendor_gelu.default, (linear, approximate))
        graph.output((linear, gelu) if also_return_linear else gelu)
        return fx.GraphModule({}, graph)

    def test_roberta_keeps_matrix_bias_and_native_gelu(self):
        gm = self.graph()
        gelu = next(n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.vendor_gelu.default)
        gelu.meta['nn_module_stack'] = {'ffn': ('intermediate', 'transformers.models.roberta.modeling_roberta.RobertaIntermediate')}
        with accepted():
            region, = epilogue.rewrite(gm)
        self.assertEqual(region['epilogue'], 'bias')
        self.assertEqual(gelu.args[0].target, torch.ops.flagtree_p800.linear_epilogue.default)
        self.assertFalse(gelu.args[0].args[-1])

    def test_encoder_attention_preserves_fp32_softmax_only(self):
        from triton.experimental.graph_fusion._p800_model_schedule import preserve_short_softmax
        owner = 'transformers.models.distilbert.modeling_distilbert.MultiHeadSelfAttention'
        for family, dtype, kwargs, expected in [
                (owner, torch.float32, {'dim': -1}, True),
                ('other.Attention', torch.float32, {'dim': -1}, False),
                (owner, torch.float16, {'dim': -1}, False),
                (owner, torch.float32, {'dim': -1, 'dtype': torch.float64}, False)]:
            with self.subTest(family=family, dtype=dtype, kwargs=kwargs):
                g = fx.Graph()
                x = g.placeholder('scores')
                x.meta['val'] = FakeTensor(FakeTensorMode(), torch.empty((2, 4, 130, 130), device='meta', dtype=dtype), torch.device('cuda:0'))
                node = g.call_function(torch.nn.functional.softmax, (x,), kwargs)
                node.meta['nn_module_stack'] = {'attention': ('attention', family)}
                g.output(node)
                gm = fx.GraphModule({}, g)
                self.assertEqual(bool(preserve_short_softmax(gm, encoder_attention_only=True)), expected)
                self.assertEqual(node.target == torch.ops.flagtree_p800.model_short_softmax.default, expected)

    def test_exact_gelu_must_own_the_projection(self):
        for options, expected in [({}, 'gelu_bias'), ({'also_return_linear': True}, 'bias'),
                                  ({'approximate': 'tanh'}, 'bias')]:
            with self.subTest(options=options):
                gm = self.graph(**options)
                with accepted():
                    record, = epilogue.rewrite(gm)
                self.assertEqual(record['epilogue'], expected)
                kept = [n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.vendor_gelu.default]
                self.assertEqual(bool(kept), expected == 'bias')
                # Execute rewritten graph on small CPU tensors to check alias-visible consumers.
                x, w, b = torch.randn(7, 8), torch.randn(12, 8), torch.randn(12)
                y = torch.nn.functional.linear(x, w, b)
                activated = torch.nn.functional.gelu(y, approximate=options.get('approximate', 'none'))
                torch.testing.assert_close(gm(x, w, b), (y, activated) if options.get('also_return_linear') else activated)

    def test_ineligible_shapes_layouts_device_dtype_and_missing_sdk(self):
        with accepted() as probe:
            for opts in ({'rows': 0}, {'dtype': torch.float16}, {'device': 'cpu'},
                         {'addmm': True, 'beta': 0}, {'addmm': True, 'transposed': False}):
                with self.subTest(opts=opts):
                    gm = self.graph(**opts)
                    original = gm.code
                    self.assertEqual(epilogue.rewrite(gm), [])
                    self.assertEqual(gm.code, original)
            probe.assert_not_called()
        with patch.object(epilogue, '_library', return_value=None):
            self.assertEqual(epilogue.rewrite(self.graph()), [])

    def test_chained_linear_uses_the_rewritten_gelu_value(self):
        gm = self.graph(rows=541)
        nodes = list(gm.graph.nodes)
        x, weight, bias, linear, gelu, output = nodes
        result = x.meta['val']
        # Use square projections so a second linear accepts the first output.
        mode = result.fake_mode
        weight.meta['val'] = FakeTensor(mode, torch.empty((384,384), device='meta'), result.device)
        bias.meta['val'] = FakeTensor(mode, torch.empty(384, device='meta'), result.device)
        gelu.meta['val'] = result
        with gm.graph.inserting_before(output):
            second = gm.graph.call_function(torch.ops.aten.linear.default, (gelu, weight, bias))
        output.args = (second,)
        with accepted():
            self.assertEqual([r['epilogue'] for r in epilogue.rewrite(gm)], ['gelu_bias', 'bias'])
        self.assertIs(second.args[0], linear)
        gm.graph.lint()

    def test_unlisted_shape_partial_and_complete_rejection(self):
        for permitted, expected in (({False, True}, 'gelu_bias'), ({True}, 'gelu_bias'),
                                    ({False}, 'bias'), (set(), None)):
            gm = self.graph(rows=541)
            original = gm.code
            with accepted(lambda key: key[-1] in permitted) as probe:
                records = epilogue.rewrite(gm)
            probe.assert_called_once_with(torch.device('cuda:0'), {(541, 384, 1536, flag) for flag in (False, True)})
            if expected is None:
                self.assertEqual((records, gm.code), ([], original))
            else:
                self.assertEqual([r['epilogue'] for r in records], [expected])
                self.assertEqual(any(n.target == torch.ops.flagtree_p800.vendor_gelu.default
                                     for n in gm.graph.nodes), expected == 'bias')

    def test_missing_probe_compiler_preserves_original_projection_and_gelu(self):
        gm = self.graph(rows=541)
        original = gm.code
        with patch.dict(capability._cache, clear=True), patch.dict(os.environ, PATH=''), patch.object(
                epilogue, '_library', return_value=object()):
            self.assertEqual(epilogue.rewrite(gm), [])
            self.assertEqual(gm.code, original)
            self.assertEqual(len(capability._cache), 2)
            self.assertFalse(any(capability._cache.values()))

    def test_cache_includes_epilogue_and_device_and_records_failed_probe(self):
        key, gelu = (541, 384, 1536, False), (541, 384, 1536, True)
        with patch.dict(capability._cache, clear=True), patch.object(
                capability, '_probe', side_effect=[{key}, OSError('compiler unavailable')]) as probe:
            for _ in range(2):
                self.assertEqual(capability.supported_epilogues('cuda:0', {key, gelu}), {key})
            for _ in range(2):
                self.assertEqual(capability.supported_epilogues('cuda:1', {key, gelu}), set())
            self.assertEqual(probe.call_count, 2)

    def test_only_finite_integer_mask_denominator_exposes_clamp_min(self):
        import operator
        from triton.experimental.graph_fusion._p800_model_schedule import expose_embedding_mask_floor

        for dtype, floor, expected in ((torch.int64, 1e-9, True), (torch.float32, 1e-9, False),
                                       (torch.int64, 1e-6, False)):
            graph = fx.Graph()
            mode = FakeTensorMode()
            mask = graph.placeholder('mask')
            mask.meta['val'] = FakeTensor(mode, torch.empty((10,54,384), device='meta', dtype=dtype),
                                          torch.device('cuda:0'))
            cast = graph.call_method('to', (mask, torch.float32))
            count = graph.call_method('sum', (cast, 1))
            count.meta['val'] = FakeTensor(mode, torch.empty((10,384), device='meta'), torch.device('cuda:0'))
            clamped = graph.call_function(torch.clamp, (count,), {'min': floor})
            graph.output(graph.call_function(operator.truediv, (count, clamped)))
            gm = fx.GraphModule({},graph)
            with self.subTest(dtype=dtype, floor=floor):
                self.assertEqual(bool(expose_embedding_mask_floor(gm)), expected)
                self.assertEqual(clamped.target, torch.ops.aten.clamp_min.default if expected else torch.clamp)
                zeros = torch.zeros((10,54,384),dtype=dtype)
                torch.testing.assert_close(gm(zeros), torch.zeros((10,384)))

    def test_addmm_uses_logical_rhs_transpose(self):
        gm = self.graph(addmm=True)
        with accepted():
            record, = epilogue.rewrite(gm)
        self.assertEqual(record['epilogue'], 'gelu_bias')
        x, rhs, b = torch.randn(4, 8), torch.randn(12, 8).t(), torch.randn(12)
        torch.testing.assert_close(gm(x, rhs, b), torch.nn.functional.gelu(torch.addmm(b, x, rhs)))


if __name__ == '__main__':
    unittest.main()
