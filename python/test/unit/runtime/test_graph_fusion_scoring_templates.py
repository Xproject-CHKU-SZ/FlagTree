"""Graph and numerical contracts of FP32 pool and standardized-score regions."""
import os
import unittest

import torch
from torch import fx, nn
import torch.nn.functional as F

from triton.experimental.graph_fusion import _scoring_templates as scoring
from triton.experimental.graph_fusion import _template_local_fusion as local


class Pool(nn.Module):
    def __init__(self, *, expanded=False, side=False, p=2):
        super().__init__()
        self.expanded, self.side, self.p = expanded, side, p

    def forward(self, x, mask):
        w = mask.unsqueeze(-1)
        if self.expanded:
            w = w.expand_as(x)
        w = w.to(torch.float32)
        product = x * w
        numerator = product.sum(1)
        count = w.sum(1)
        mean = numerator / torch.clamp(count, min=1e-9)
        if self.expanded:
            mean = torch.cat([mean], dim=-1)
        v = F.normalize(mean, p=self.p, dim=1, eps=1e-12)
        return (v, product, count) if self.side else v


class Traditional(nn.Module):
    def forward(self, x, mean, scale, weight, bias):
        standardized = (x - mean) * scale
        scores = torch.sigmoid(F.linear(standardized, weight, bias))
        return scores, scores >= 0.5


class Recommend(nn.Module):
    def forward(self, ids, table, dense, bias):
        crossed = F.embedding(ids, table) * dense.unsqueeze(1)
        return crossed, torch.sigmoid(crossed.sum((-1, -2)) + bias)


def ml_fixture(k):
    rng = torch.Generator().manual_seed(20261127)
    mean = torch.randn(k, generator=rng) / 8
    scale = torch.rand(k, generator=rng) + .5
    w = torch.randn(8, k, generator=rng) / 8
    b = torch.randn(8, generator=rng) / 8
    # Exactly representable zero logit plus rows on each side of the threshold.
    b[0] = 0
    x = torch.randn(34, k, generator=rng)
    x[:3] = torch.stack((mean, mean + w[0], mean - w[0]))
    return x, mean, scale, w, b


def ml_reference(x, mean, scale, w, b):
    standardized = (x - mean) * scale
    logits = torch.stack([(standardized * row).sum(1) + offset for row, offset in zip(w, b)], dim=1)
    prob = 1 / (1 + torch.exp(-logits))
    return prob, prob.ge(.5)


class ScoringTests(unittest.TestCase):
    def test_pool_partitions_complete_region_and_retains_extra_outputs(self):
        for expanded in (False, True):
            for side in (False, True):
                model = Pool(expanded=expanded, side=side)
                audit = {}
                gm = local.partition_regions(fx.symbolic_trace(model), ('masked_pool_l2',), lambda gm, row: gm, audit)
                row, = audit['regions']
                self.assertEqual(row['single_result'], not side)
                self.assertEqual(len(row['outputs']), 3 if side else 1)
                for batch in (3, 2):
                    x = torch.randn(batch, 17, 32)
                    mask = torch.rand(batch, 17) > .4
                    mask[-1].zero_()
                    actual = gm(x, mask)
                    if side:
                        actual, masked, count = actual
                        torch.testing.assert_close(masked, torch.where(mask.unsqueeze(-1), x, 0.))
                        counts = mask.sum(1, keepdim=True).float()
                        torch.testing.assert_close(count, counts.expand_as(count) if expanded else counts)
                    for value, seq, valid in zip(actual, x, mask):
                        mean = seq[valid].mean(0) if valid.any() else torch.zeros_like(value)
                        torch.testing.assert_close(value, mean / max(mean.norm().item(), 1e-12))

    def test_other_norms_and_different_count_sources_remain_unmatched(self):
        def distinct(x, m, other):
            w = m.unsqueeze(-1).to(torch.float32)
            mean = (x * w).sum(1) / other.sum(1).clamp_min(1)
            return F.normalize(mean, dim=1)
        for fn in (Pool(p=1), distinct):
            self.assertFalse(local.discover_regions(fx.symbolic_trace(fn), ('masked_pool_l2',))[0])

    def test_scoring_shape_precision_and_threshold_boundaries(self):
        gm = fx.symbolic_trace(Traditional())
        match, = local.discover_regions(gm)[0]
        self.assertEqual(match[0].template_id, 'standardized_linear_sigmoid')
        for width in (64, 256, 257):
            args = ml_fixture(width)
            self.assertEqual(scoring.eligible(match[1].kind, args), width <= 256)
            scores, labels = ml_reference(*args)
            self.assertEqual(labels[:3, 0].tolist(), [True, True, False])
            self.assertEqual(scores[0, 0].item(), .5)
            torch.testing.assert_close(gm(*args), (scores, labels))
        self.assertFalse(scoring.eligible(match[1].kind, tuple(t.half() for t in args)))

    def test_pool_only_accepts_same_batch_and_token_axes(self):
        for h, t, accepted in ((32, 17, True), (384, 17, True), (384, 65, False)):
            x = torch.empty(2, t, h)
            self.assertEqual(scoring.eligible('masked_pool_l2', (x, torch.ones(2, t, dtype=torch.bool))), accepted)
            self.assertFalse(scoring.eligible('masked_pool_l2', (x, torch.ones(t, 2))))

    def test_untouched_operators_between_matched_nodes_keep_order(self):
        def mutated(x, m, scale, w, b):
            centered = x - m
            x.add_(1)
            return torch.sigmoid(F.linear(centered * scale, w, b))
        selected, rejected = local.discover_regions(fx.symbolic_trace(mutated))
        self.assertEqual(selected, [])
        self.assertEqual(rejected[0]['reason'], 'intervening_computation_or_side_effect')

    @unittest.skipUnless(os.environ.get('TRITON_INTERPRET') == '1', 'Triton CPU interpreter')
    def test_actual_row_programs_against_cpu_references(self):
        import triton
        from triton.experimental.graph_fusion._p800_scoring_kernels import masked_pool_l2, standardized_linear_sigmoid

        rng = torch.Generator().manual_seed(23)
        for tokens, hidden in ((17, 32), (17, 384), (64, 512), (13, 31), (1, 1)):
            mask = torch.randint(2, (3, tokens), generator=rng)
            mask[-1].zero_()
            x = torch.randn(3, tokens, hidden, generator=rng)
            result = torch.empty(3, hidden)
            masked_pool_l2[(3,)](x, mask, result, tokens, hidden, triton.next_power_of_2(hidden), 1e-9, 1e-12)
            torch.testing.assert_close(result, Pool()(x, mask), atol=3e-4, rtol=3e-4)
        for width, classes in ((1, 1), (64, 8), (155, 7), (256, 32)):
            x, mean, scale, _, _ = ml_fixture(width)
            w = torch.randn(classes, width, generator=rng)
            b = torch.randn(classes, generator=rng)
            b[0] = 0
            result = torch.empty(len(x), classes)
            standardized_linear_sigmoid[(len(x),)](x, mean, scale, w, b, result, width, classes,
                                                   triton.next_power_of_2(width), triton.next_power_of_2(classes))
            probs, labels = ml_reference(x, mean, scale, w, b)
            torch.testing.assert_close(result, probs, atol=3e-4, rtol=3e-4)
            torch.testing.assert_close(result >= .5, labels)
