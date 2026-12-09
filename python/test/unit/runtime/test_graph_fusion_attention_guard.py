from unittest.mock import patch

import pytest
import torch
from torch import fx

from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _p800_attention_route as attention

FUSED = [{'decision': 'original_fused'}]
EXACT = {'atol': 0, 'rtol': 0}


def test_two_rejections_reuse_original_only_for_the_failed_geometry():
    graph = fx.symbolic_trace(lambda x: x + 1)
    report = {'route': 'tuned'}
    builds = []
    def fused(x):
        return x + (1 if len(x) == 4 else 2)
    def fallback(args):
        size = len(args[0])
        builds.append(size)
        assert attention._validation.get() == 'explicit'
        def explicit(x):
            assert size == len(x)
            return x + (1 if size == 5 else 3)
        return explicit
    with patch.object(attention, '_symbolic_inputs', return_value=[(0, 'size', 0)]):
        call = attention.checked_segment(fused, graph.forward, fallback, FUSED, EXACT,
                                         graph=graph.graph, record=report)
    for size in (2, 5, 4, 5, 2, 4):
        x = torch.rand(size)
        torch.testing.assert_close(call(x), x + 1)
    assert builds == [2, 5]
    assert attention._validation.get() == 'segment'
    cases = report['attention_segment_validation']
    assert [c['guard_values'] for c in cases] == [[2], [5], [4]]
    assert [c['selected'] for c in cases] == ['original_fx', 'explicit', 'original_fused']
    assert [r['route'] for r in cases[0]['rejected']] == ['original_fused', 'explicit']
    assert [len(c['rejected']) for c in cases] == [2, 1, 0]


def test_original_fallback_preserves_real_mutation_once_and_output_alias():
    class Model(torch.nn.Module):
        def forward(self, x, alias):
            x.add_(1)
            return alias
    graph = fx.symbolic_trace(Model())
    record = {'route':'tuned'}
    def wrong(x, alias):
        x.add_(8)
        return alias
    call = attention.checked_segment(wrong, graph.forward, lambda args: wrong, FUSED, EXACT,
                                     graph=graph.graph, record=record)
    x = torch.zeros(3)
    for i in (1, 2):
        out = call(x, x[:2])
        torch.testing.assert_close(out, torch.full((2,), float(i)))
        assert out.data_ptr() == x.data_ptr()
        torch.testing.assert_close(x, torch.full((3,), float(i)))
    assert record['route'] == 'original'
    assert record['attention_segment_validation'][0]['selected'] == 'original_fx'


def test_execution_errors_propagate_without_recording_a_successful_route():
    graph = fx.symbolic_trace(lambda x: x.cos())
    record = {'route': 'tuned'}
    def failure(*args):
        raise RuntimeError('device error')
    call = attention.checked_segment(failure, graph.forward, None, FUSED, EXACT,
                                     graph=graph.graph, record=record)
    with pytest.raises(RuntimeError, match='device error'):
        call(torch.ones(2))
    assert 'selected' not in record['attention_segment_validation'][0]


def test_row_baseline_is_a_subrecord_and_only_winner_is_published():
    graph = fx.symbolic_trace(lambda x: x + 1)
    audit = []
    def compiler(tolerance, key, kinds=()):
        def build(gm, args, rows):
            rows.append(dict(state='awaiting_complete_model_validation', route='fixed',
                             row_producer_kinds=['softmax'], p800_inputs=True))
            return lambda x: x + 1
        return build
    def measure(functions, args, **kwargs):
        return {'tuned': [4,4], 'softmax': [2,2]}
    with torch.no_grad(), patch.object(models, '_tuned_compiler', side_effect=compiler), \
            patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end',side_effect=measure):
        call = models.guarded_row_backend(tolerance=EXACT, environment_key='audit', audit=audit)(graph, ())
        torch.testing.assert_close(call(torch.ones(2)), torch.full((2,), 2.))
    assert [(a['route'],a['state']) for a in audit] == [('softmax','selected')]
    assert audit[0]['baseline_graphs'][0]['route'] == 'fixed'
    assert 'softmax' in audit[0]['row_producer_attempts']
