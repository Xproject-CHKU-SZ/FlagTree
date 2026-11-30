"""Regression coverage for the P800 encoder reduction and pooled projection scopes."""
import unittest

import torch
import torch.nn.functional as F
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _p800_projection_precision as precision


class ProjectionOrderTest(unittest.TestCase):
    def test_reviewed_encoder_dots_keep_the_vendor_entry(self):
        graph = fx.Graph()
        mode = FakeTensorMode()
        def argument(name, shape, dtype):
            node = graph.placeholder(name)
            node.meta['example_value'] = FakeTensor(mode, torch.empty(shape, device='meta', dtype=dtype),
                                                     torch.device('cuda:0'))
            return node

        siglip = 'transformers.models.siglip.modeling_siglip.SiglipEncoderLayer'
        modern = 'transformers.models.modernbert.modeling_modernbert.ModernBertAttention'
        specs = [(siglip, 768, 768, True, torch.float32), (siglip, 768, 3072, True, torch.float32),
                 (siglip, 3072, 768, True, torch.float32), (modern, 768, 768, False, torch.float32),
                 (modern, 768, 2304, False, torch.float32), (siglip, 768, 768, True, torch.float16),
                 ('torch.nn.Linear', 768, 768, True, torch.float32)]
        args = [(argument(f'x{i}', (2, 7, k), dtype), argument(f'w{i}', (n, k), dtype),
                 argument(f'b{i}', (n,), dtype) if bias else None)
                for i, (_, k, n, bias, dtype) in enumerate(specs)]
        nodes = []
        for (owner, *_), operands in zip(specs, args):
            node = graph.call_function(F.linear, operands)
            node.meta['nn_module_stack'] = {'owner': ('encoder', owner)}
            nodes.append(node)
        graph.output(tuple(nodes))
        gm = fx.GraphModule(torch.nn.Module(), graph)
        records = precision.preserve_projection_order(gm)
        self.assertEqual([r['role'] for r in records], ['siglip_encoder'] * 3 + ['modernbert_attention_output'])
        self.assertEqual([n.target for n in nodes], [precision._linear._opoverload] * 4 + [F.linear] * 3)
        self.assertEqual([bool(n.meta.get('f06_vendor_projection')) for n in nodes], [True] * 4 + [False] * 3)

    def test_private_pool_projections_preserve_both_outputs(self):
        rng = torch.Generator().manual_seed(17)
        def sample(*size):
            return torch.randn(*size, generator=rng)
        q, key = sample(1, 2, 768), sample(3, 2, 768)
        args = (q, key, key, 768, 12, sample(2304, 768), sample(2304), None, None, False, 0.,
                sample(768, 768), sample(768))
        with torch.inference_mode():
            expected = F.multi_head_attention_forward(*args, training=False, need_weights=True)
            actual = precision._pool_forward(*args, training=False, need_weights=True)
        for observed, original in zip(actual, expected):
            torch.testing.assert_close(observed, original, rtol=0, atol=0)


if __name__ == '__main__':
    unittest.main()
