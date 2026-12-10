from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest
import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _p800_attention_layout as attention
from triton.experimental.graph_fusion import _p800_model_layernorm as norm
from triton.experimental.graph_fusion import _p800_row_fusion as row
from triton.experimental.graph_fusion._p800_model_schedule import preserve_short_softmax
from triton.experimental.graph_fusion._p800_subgraph_schedule import active_schedule, schedule_scope


def with_metadata(fn, shapes):
    gm = fx.symbolic_trace(fn)
    mode = FakeTensorMode()

    class Populate(fx.Interpreter):
        def run_node(self, node):
            value = super().run_node(node)
            if isinstance(value, torch.Tensor):
                node.meta['val'] = FakeTensor(mode, value, torch.device('cuda:0'))
            return value

    Populate(gm).run(*(torch.empty(shape, device='meta') for shape in shapes))
    return gm


def attention_graph(q, k, mask, v):
    return torch.softmax((q @ k.transpose(-1, -2)) * 0.25 + mask, -1) @ v


@pytest.mark.parametrize('width', (40, 230, 257))
@pytest.mark.parametrize('schedule', (None, 'auto', 'global'))
def test_frontend_score_visibility_and_unchanged_results(schedule, width):
    shapes = [(1, 2, 5, 16), (1, 2, width, 16), (1, 1, 5, width), (1, 2, width, 8)]
    gm = with_metadata(attention_graph, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True):
        preserve_short_softmax(gm, encoder_attention_only=True)
        attention.fuse_scheduled_softmax(gm)
    targets = {str(n.target) for n in gm.graph.nodes}
    boundary = ('tile_row' if schedule == 'auto' else 'model_short_softmax') if width <= 256 and schedule else 'model_attention_probs'
    assert 'flagtree_p800.' + boundary + '.default' in targets
    data = [torch.randn(shape) for shape in shapes]
    torch.testing.assert_close(gm(*data), attention_graph(*data))


@pytest.mark.parametrize('schedule', (None, 'auto', 'global'))
def test_native_fused_attention_remains_owned_by_inductor(schedule):
    gm = with_metadata(attention_graph, [(1, 2, 5, 16), (1, 2, 40, 16), (1, 1, 5, 40), (1, 2, 40, 8)])
    soft = next(n for n in gm.graph.nodes if n.target == torch.softmax)
    with schedule_scope(schedule):
        preserve_short_softmax(gm, encoder_attention_only=True,
                               attention_routes={soft.name: dict(decision='original_fused')})
        assert not attention.fuse_scheduled_softmax(gm)
    assert soft.target == torch.softmax


@pytest.mark.parametrize('schedule', (None, 'auto', 'global'))
def test_pre_aot_residual_norm_choices(schedule):
    def residual(x, y, w, b):
        residual = x + y
        return torch.nn.functional.layer_norm(residual, (64,), w, b), residual

    shapes = [(2, 5, 64), (2, 5, 64), (64,), (64,)]
    gm = with_metadata(residual, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True), \
            patch.object(norm, '_on_p800', return_value=True), patch.object(norm, 'toolchain_available', return_value=True):
        if schedule == 'auto':
            # A frontend can already have replaced layer_norm with its equivalent SDK marker.
            norm.preserve_unmatched_norms(gm)
        norm.rewrite(gm, fp32_only=True)
        norm.preserve_unmatched_norms(gm)
    targets = {str(n.target) for n in gm.graph.nodes}
    boundary = {None:'model_layernorm', 'auto':'tile_row', 'global':'vendor_layernorm'}[schedule]
    assert 'flagtree_p800.' + boundary + '.default' in targets
    data = [torch.randn(shape) for shape in shapes]
    torch.testing.assert_close(gm(*data), residual(*data), check_stride=True)


def test_schedule_scope_is_nested_and_thread_local():
    assert active_schedule() is None
    with schedule_scope('global'):
        with ThreadPoolExecutor(1) as workers:
            assert workers.submit(active_schedule).result() is None
        with schedule_scope(None):
            assert active_schedule() is None
        with pytest.raises(RuntimeError), schedule_scope('auto'):
            raise RuntimeError('candidate rejected')
        assert active_schedule() == 'global'
    assert active_schedule() is None
