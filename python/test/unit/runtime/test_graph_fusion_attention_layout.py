"""Exercise the FP32 score and head-layout matching rules without a P800 allocation."""
import operator
import unittest

import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
from triton.experimental.graph_fusion._p800_model_schedule import preserve_short_softmax


class AttentionLayoutTest(unittest.TestCase):
    def make_graph(self, *, dtype=torch.float32, layout=True, mask=True, relative=False, shared=False):
        graph = fx.Graph()
        mode = FakeTensorMode()
        batch, heads, q_len, k_len, depth = 3, 5, 7, 11, 16
        def describe(node, shape, stride=None):
            tensor = torch.empty(shape, device='meta', dtype=dtype) if stride is None else torch.empty_strided(
                shape, stride, device='meta', dtype=dtype)
            node.meta['example_value'] = FakeTensor(mode, tensor, torch.device('cuda:0'))
            return node
        def placeholder(name, shape, stride=None):
            return describe(graph.placeholder(name),shape,stride if layout else None)
        q = placeholder('q',(batch,heads,q_len,depth),(q_len*heads*depth,depth,heads*depth,1))
        k = placeholder('k',(batch,heads,depth,k_len),(k_len*heads*depth,depth,1,heads*depth))
        v = placeholder('v',(batch,heads,k_len,depth),(k_len*heads*depth,depth,heads*depth,1))
        m = placeholder('mask',(batch,1,1,k_len))
        bias = placeholder('bias',(1,heads,q_len,k_len)) if relative else None
        shape = (batch,heads,q_len,k_len)
        score = describe(graph.call_function(torch.matmul,(q,k)),shape)
        scaled = describe(graph.call_function(operator.truediv,(score,4.0)),shape)
        last = describe(graph.call_function(operator.iadd,(scaled,bias)),shape) if relative else scaled
        if mask:
            last = describe(graph.call_function(operator.add,(last,m)),shape)
        probs = describe(graph.call_function(torch.softmax,(last,-1)),shape)
        ctx = describe(graph.call_function(torch.matmul,(probs,v)),(batch,heads,q_len,depth))
        perm = describe(graph.call_method('permute',(ctx,0,2,1,3)),(batch,q_len,heads,depth),
                        (heads*q_len*depth,depth,q_len*depth,1))
        pack = graph.call_method('contiguous',(perm,))
        graph.output((pack,scaled) if shared else pack)
        return fx.GraphModule({},graph)

    def test_rectangular_attention_and_relative_bias(self):
        for relative in (True,False):
            gm = self.make_graph(relative=relative)
            rows = preserve_short_softmax(gm, encoder_attention_only=True)
            self.assertEqual([r['additive_terms'] for r in rows if r['kind']=='native_attention_scores'],
                             [2 if relative else 1])
            self.assertCountEqual([r['operand'] for r in rows if r['kind']=='native_attention_layout'],
                                  ['q','k','v','context'])
            with torch.no_grad():
                args=[torch.randn(3,5,7,16),torch.randn(3,5,16,11),torch.randn(3,5,11,16),torch.randn(3,1,1,11)]
                if relative: args.append(torch.randn(1,5,7,11))
                torch.testing.assert_close(gm(*args),self.make_graph(relative=relative)(*args),atol=0,rtol=0)

    def test_dense_operands_and_ineligible_scores(self):
        gm = self.make_graph(layout=False)
        records = preserve_short_softmax(gm, encoder_attention_only=True)
        self.assertEqual([r['operand'] for r in records if 'operand' in r],['context'])
        for options in [dict(dtype=torch.float16),dict(mask=False),dict(relative=True,shared=True)]:
            gm = self.make_graph(**options)
            original = gm.code
            self.assertFalse(preserve_short_softmax(gm,encoder_attention_only=True))
            self.assertEqual(original,gm.code)


    def test_graph_probe_preserves_only_actual_fusions(self):
        from triton.experimental.graph_fusion._p800_attention_route import _fused_producer, _sites
        gm = self.make_graph()
        site, product = _sites(gm.graph)[0]
        self.assertIsNotNone(product)
        before = gm.code
        self.assertFalse(preserve_short_softmax(gm, encoder_attention_only=True,
                         attention_routes={site.name: {'decision':'original_fused'}}))
        self.assertEqual(before, gm.code)
        self.assertIsNone(_fused_producer(product))
        g = fx.Graph()
        inputs = g.placeholder('inputs')
        attn = g.call_function(torch.ops.aten._scaled_dot_product_efficient_attention.default, (inputs,))
        output = g.call_function(operator.getitem,(attn,0))
        self.assertIn('efficient_attention', _fused_producer(output))
        self.assertIsNone(_fused_producer(g.call_function(operator.getitem,(attn,1))))

    def test_public_fp32_rejection_rebuilds_explicit_route(self):
        from triton.experimental.graph_fusion._p800_attention_route import calibrate, _validation
        audit, history, trials = [], [], []
        def build():
            mode = _validation.get()
            trials.append(mode)
            audit.append({'fp32_compute_regions':[{'kind':'attention_route',
                         'decision':'original_fused' if mode=='public' else 'explicit'}]})
            return lambda x: x + (mode=='public')
        def validate(x):
            self.assertEqual(x, 1)
        result = calibrate(build, 1, validate, lambda:None, audit, history)
        self.assertEqual(result(2), 2)
        self.assertEqual(trials, ['public','explicit'])
        self.assertEqual(history[0]['reason'], 'public_fp32')
        self.assertEqual(_validation.get(), 'segment')


if __name__=='__main__':
    unittest.main()
