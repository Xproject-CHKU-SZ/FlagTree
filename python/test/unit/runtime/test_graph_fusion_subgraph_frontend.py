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


@pytest.mark.parametrize('width', (40, 230, 257, 513, 768, 769, 1409, 2049))
@pytest.mark.parametrize('schedule', (None, 'auto', 'global'))
def test_frontend_score_visibility_and_unchanged_results(schedule, width):
    shapes = [(1, 2, 5, 16), (1, 2, width, 16), (1, 1, 5, width), (1, 2, width, 8)]
    gm = with_metadata(attention_graph, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True):
        preserve_short_softmax(gm, encoder_attention_only=True)
        attention.fuse_scheduled_softmax(gm)
    targets = {str(n.target) for n in gm.graph.nodes}
    boundary = ('tile_row' if schedule == 'auto' else 'model_short_softmax') if schedule else 'model_attention_probs'
    assert 'flagtree_p800.' + boundary + '.default' in targets
    data = [torch.randn(shape) for shape in shapes]
    torch.testing.assert_close(gm(*data), attention_graph(*data))


@pytest.mark.parametrize('schedule', ('auto', 'global'))
@pytest.mark.parametrize('width, last_axis, reuse', (
    (512, 512, False), (513, 513, False), (256, 1, False),
    (1281, 1281, False), (2049, 2049, False),
    (1281, 1281, True), (2049, 2049, True), (2049, 1, False),
))
def test_attention_tile_counts_distinct_rows(schedule, width, last_axis, reuse):
    from triton.experimental.graph_fusion import _p800_global_fusion as plan

    def two_masks(q, k, mask, bias, v):
        extra = mask if reuse else bias
        return torch.softmax((q @ k.transpose(-1, -2)) * 0.25 + mask + extra, -1) @ v

    shapes = [(1, 2, 5, 16), (1, 2, width, 16), (1, 1, 5, width), (1, 2, 1, last_axis), (1, 2, width, 8)]
    gm = with_metadata(two_masks, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True):
        preserve_short_softmax(gm, encoder_attention_only=True)
        if schedule == 'global':
            plan.fuse_graph(gm)
        else:
            attention.fuse_scheduled_softmax(gm)
    targets = {n.target for n in gm.graph.nodes}
    assert torch.ops.flagtree_p800.model_attention_probs.default not in targets
    fused = next(n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default)
    assert len(fused.args[0]) == (2 if reuse else 3)
    data = [torch.randn(shape) for shape in shapes]
    torch.testing.assert_close(gm(*data), two_masks(*data))


@pytest.mark.parametrize('schedule', ('auto', 'global'))
@pytest.mark.parametrize('divide, expand', ((True, False), (False, True), (True, True)))
def test_attention_preserves_division_and_expanded_mask_users(schedule, divide, expand):
    from triton.experimental.graph_fusion import _p800_global_fusion as plan

    def scores(q, k, mask, v):
        qk = q @ k.transpose(-1, -2)
        bias = mask.expand_as(qk) if expand else mask
        scaled = qk / 3.0 if divide else qk * 0.25
        return torch.softmax(scaled + bias + bias, -1) @ v, bias

    shapes = [(2, 2, 5, 16), (2, 2, 67, 16), (2, 1, 1, 67), (2, 2, 67, 8)]
    gm = with_metadata(scores, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True):
        preserve_short_softmax(gm, encoder_attention_only=True)
        if schedule == 'global':
            plan.fuse_graph(gm)
        else:
            attention.fuse_scheduled_softmax(gm)
    gm.graph.lint()
    tile = next(n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default)
    assert len(tile.args[0]) == 2 and tile.args[0][1].name == 'mask'
    if divide:
        scaled = tile.args[0][0]
        assert scaled.target == torch.ops.flagtree_p800.model_attention_div.default
        assert scaled.args[1] == 3.0
    xs = [torch.randn(s) for s in shapes]
    actual = gm(*xs)
    torch.testing.assert_close(actual, scores(*xs), atol=0, rtol=0, check_stride=True)
    assert actual[1].data_ptr() == xs[2].data_ptr()


@pytest.mark.parametrize('schedule', (None, 'auto', 'global'))
def test_attention_noncontiguous_base_keeps_original_boundary(schedule):
    def scores(q, k, bias, v):
        qk = q @ k.transpose(-1, -2)
        mask = bias.transpose(1, 2).expand_as(qk)
        return torch.softmax(qk / 3.0 + mask, -1) @ v

    shapes = [(1, 2, 5, 16), (1, 2, 64, 16), (1, 5, 2, 1), (1, 2, 64, 8)]
    gm = with_metadata(scores, shapes)
    with schedule_scope(schedule):
        preserve_short_softmax(gm, encoder_attention_only=True)
    assert any(n.target == torch.ops.flagtree_p800.model_attention_probs.default for n in gm.graph.nodes)
    xs = [torch.randn(s) for s in shapes]
    torch.testing.assert_close(gm(*xs), scores(*xs), atol=0, rtol=0)


@pytest.mark.parametrize('schedule', ('auto', 'global'))
def test_p800_attention_division_then_expanded_bias(schedule):
    if not torch.cuda.is_available() or torch.version.hip:
        pytest.skip('requires a KL3 P800')
    pytest.importorskip('triton.backends.xpu.driver')
    if not row._on_p800(torch.device('cuda')) or not row.toolchain_available():
        pytest.skip('requires KL3 and the raw-kernel toolchain')
    from torch._inductor.utils import run_and_get_code
    from triton.experimental.graph_fusion import _p800_global_fusion as plan
    from triton.experimental.graph_fusion._p800_tile_codegen import symbol

    def scores(q, k, mask, v):
        qk = q @ k.transpose(-1, -2)
        return torch.softmax(qk / 3.0 + mask.expand_as(qk), -1) @ v

    shapes = [(2, 2, 5, 16), (2, 2, 257, 16), (2, 1, 1, 257), (2, 2, 257, 8)]
    gm = with_metadata(scores, shapes)
    with schedule_scope(schedule):
        preserve_short_softmax(gm, encoder_attention_only=True)
        if schedule == 'global':
            plan.fuse_graph(gm)
        else:
            attention.fuse_scheduled_softmax(gm)
    tile = next(n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default)
    args = [torch.randn(s, device='cuda') for s in shapes]
    args[2][0].fill_(-float('inf'))
    with torch.no_grad():
        out, sources = run_and_get_code(torch.compile(gm, fullgraph=True, dynamic=False), *args)
    assert any('torch.ops.aten.div.Scalar(' in src for src in sources)
    assert any('tle.raw.call(' + symbol(tile.args[3]) in src for src in sources)
    torch.testing.assert_close(out, scores(*args), atol=3e-4, rtol=3e-4, equal_nan=True)


def test_singleton_attention_keeps_strided_mask_on_native_path():
    def masked(q, k, bias, v):
        return attention_graph(q, k, bias.transpose(1, 2), v)

    gm = with_metadata(masked, [(1, 2, 5, 16), (1, 2, 64, 16), (1, 5, 2, 1), (1, 2, 64, 8)])
    with schedule_scope('auto'):
        preserve_short_softmax(gm, encoder_attention_only=True)
    assert any(n.target == torch.ops.flagtree_p800.model_attention_probs.default for n in gm.graph.nodes)


@pytest.mark.parametrize('width', (129, 1025, 2049))
def test_softmax_singleton_is_read_once_before_t0_reuse(width):
    import json
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    steps = [['input', 0], ['input', 1], ['sub', 0, 1], ['input', 2], ['mul', 2, 3]]
    shapes = [[2, 1, 5, 1], [2, 3, 5, width], [1]]
    src = tile.native_source(json.dumps(['softmax', steps, shapes, True, 0, 0.0]))
    assert src.count('GM2LM(X0+') == src.count('GM2LM(X2+') == 1
    assert 'GM2LM(X2+(0), t2, sizeof(float))' in src
    assert src.index('scalar0 =') < src.index('vstore_lm_float32x16(t0')
    if width > 512:
        assert src.index('scalar0 =') < src.index(' col=0;')
    with pytest.raises(ValueError, match='Incompatible dense row broadcast'):
        tile.row_index((2, 3), (2, width))


def test_layernorm_broadcast_charges_actual_buffers():
    import json
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    steps = [['input', 0], ['input', 1], ['add', 0, 1], ['input', 2], ['add', 2, 3]]

    def emit(first, second, last):
        spec = ['layernorm', steps, [[2, first], [2, second], [last]], True, 0, 1e-5]
        return tile.native_source(json.dumps(spec))

    src = emit(768, 1, 1)
    assert 'float t0[768]' in src and 'float t1[16]' in src and 'float t2[16]' in src
    assert 'float t0[704]' in emit(1, 704, 1)
    assert 'float t0[1472]' in emit(1472, 1, 1)
    # The first buffer must fit the full result, even when its input is a scalar.
    for sizes in ((1, 768, 1), (768, 768, 1), (832, 832, 1), (1536, 1, 1), (767, 1, 1)):
        with pytest.raises(ValueError, match='Unsupported row tile'):
            emit(*sizes)


@pytest.mark.parametrize('width, switch', [(832, 356), (896, 360), (1024, 368), (1280, 384), (1472, 384), (1536, 384)])
def test_layernorm_reduction_parts(width, switch):
    import json
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    for rows, parts in ((switch - 1, 4), (switch, 2)):
        spec = ['layernorm', [['input', 0], ['neg', 0]], [[rows, width]], False, 0, 1e-5]
        src = tile.native_source(json.dumps(spec))
        assert f'finish_model_row<float,0,{parts}>' in src
        assert 'svxor_uint32x16(0x80000000u, (uint32x16_t)v0)' in src


def test_p800_layernorm_negated_residual_bits():
    if not torch.cuda.is_available() or torch.version.hip:
        pytest.skip('requires a KL3 P800')
    pytest.importorskip('triton.backends.xpu.driver')
    if not row._on_p800(torch.device('cuda')) or not row.toolchain_available():
        pytest.skip('requires KL3 and the raw-kernel toolchain')
    from torch._inductor.utils import run_and_get_code
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    def residual(x):
        y = -x
        return torch.nn.functional.layer_norm(y, (1536,)), y

    gm = with_metadata(residual, [(3, 1536)])
    with schedule_scope('auto'):
        norm.preserve_unmatched_norms(gm)
        norm.rewrite(gm, fp32_only=True)
    spec = next(n.args[3] for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default)
    x = torch.zeros((3, 1536), dtype=torch.float32)
    x[0, :4] = torch.tensor([0, 0x80000000, 1, 0x80000001], dtype=torch.uint32).view(torch.float32)
    x[1, :2] = torch.tensor([0x7fc00123, 0xffc00456], dtype=torch.uint32).view(torch.float32)
    x[2] = torch.linspace(-1, 1, 1536)
    x = x.cuda()
    with torch.no_grad():
        actual, sources = run_and_get_code(torch.compile(gm, fullgraph=True, dynamic=False), x)
    assert any('tle.raw.call(' + tile.symbol(spec) in src for src in sources)
    expected = residual(x)
    torch.testing.assert_close(actual[0], expected[0], atol=3e-4, rtol=3e-4, equal_nan=True)
    assert torch.equal(actual[1].cpu().view(torch.int32), expected[1].cpu().view(torch.int32))


@pytest.mark.parametrize('schedule', ('auto', 'global'))
@pytest.mark.parametrize('width', (768, 832))
def test_layernorm_broadcast_frontend(schedule, width):
    from triton.experimental.graph_fusion import _p800_global_fusion as plan

    def residual(x, a, b):
        y = x + a + b
        return torch.nn.functional.layer_norm(y, (width,)), y

    shapes = [(2, 3, width), (2, 1, 1), (1, 3, 1)]
    gm = with_metadata(residual, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True):
        norm.preserve_unmatched_norms(gm)
        if schedule == 'global':
            plan.fuse_graph(gm)
        else:
            norm.rewrite(gm, fp32_only=True)
    gm.graph.lint()
    tile = next(n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default)
    assert len(tile.args[0]) == 3
    data = [torch.randn(s) for s in shapes]
    torch.testing.assert_close(gm(*data), residual(*data), check_stride=True)


@pytest.mark.parametrize('schedule, rows, width', [
    ('auto', 67, 704), ('global', 67, 704), ('auto', 355, 832), ('global', 356, 832),
])
def test_p800_layernorm_broadcast_with_residual(schedule, rows, width):
    if not torch.cuda.is_available() or torch.version.hip:
        pytest.skip('requires a KL3 P800')
    pytest.importorskip('triton.backends.xpu.driver')
    if not row._on_p800(torch.device('cuda')) or not row.toolchain_available():
        pytest.skip('requires KL3 and the raw-kernel toolchain')
    from torch._inductor.utils import run_and_get_code
    from triton.experimental.graph_fusion import _p800_global_fusion as plan
    from triton.experimental.graph_fusion._p800_tile_codegen import symbol

    def residual(x, a, b, w, s):
        y = a + x + b if width == 704 else x + a + b
        return torch.nn.functional.layer_norm(y, (width,), w, s), y

    batch = 2 if width == 704 else 1
    shapes = [(batch, rows, width), (batch, 1, 1), (1, rows, 1), (width,), (width,)]
    gm = with_metadata(residual, shapes)
    with schedule_scope(schedule):
        norm.preserve_unmatched_norms(gm)
        if schedule == 'global':
            plan.fuse_graph(gm)
        else:
            norm.rewrite(gm, fp32_only=True)
    tile = next(n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default)
    assert len(tile.args[0]) == 3
    rng = torch.Generator().manual_seed(1984)
    xs = [torch.randn(s, generator=rng).cuda() for s in shapes]
    xs[0].mul_(0.05)
    xs[1].add_(50.0)
    with torch.no_grad():
        actual, sources = run_and_get_code(torch.compile(gm, fullgraph=True, dynamic=False), *xs)
    assert any('tle.raw.call(' + symbol(tile.args[3]) in src for src in sources)
    expected = residual(*xs)
    torch.testing.assert_close(actual[0], expected[0], atol=3e-4, rtol=3e-4, equal_nan=True)
    if width == 832:
        assert torch.equal(actual[0].view(torch.int32), expected[0].view(torch.int32))
    assert torch.equal(actual[1].view(torch.int32), expected[1].view(torch.int32))


@pytest.mark.parametrize('arity, direct', ((1, 1536), (2, 1408), (3, 1280), (4, 1152)))
def test_softmax_codegen_respects_row_budget(arity, direct):
    import json
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    steps = [['input', 0]]
    for i in range(1, arity):
        steps.extend([['input', i], ['add', len(steps) - 1, len(steps)]])

    def emit(width):
        spec = json.dumps(['softmax', steps, [[2, width]] * arity, False, 0, 0.0])
        return tile.native_source(spec)

    assert 'store_probs(t0,' in emit(direct)
    assert 'kl3_row_softmax_f32(Y, Y,' in emit(direct + 1)
    with pytest.raises(ValueError, match='Unsupported row tile'):
        emit(2**30)


def test_chunked_prologue_keeps_only_one_full_row():
    import json
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    steps = [['input', 0], ['input', 1], ['add', 0, 1], ['input', 2], ['sub', 2, 3],
             ['input', 3], ['mul', 4, 5]]

    def emit(kind, width):
        return tile.native_source(json.dumps([kind, steps, [[2, width]] * 4, True, 0, 0.0]))

    assert 'col+=128' not in emit('softmax', 384)
    source = emit('softmax', 447)
    assert 'float t0[448]' in source
    assert all(f'float t{i}[128]' in source for i in (1, 2, 3))
    assert source.index('LM2GM(t0, R+') < source.index('t0[k]=-__builtin_inff()')
    assert 'kl3_row_softmax_f32(R, Y,' in emit('softmax', 4097)
    with pytest.raises(ValueError, match='Unsupported row tile'):
        emit('layernorm', 448)


@pytest.mark.parametrize('width, dual, singleton', (
    (447, False, False), (1153, True, False), (4097, False, False), (449, True, True), (1409, False, True),
))
def test_p800_compiled_chunked_softmax(width, dual, singleton):
    if not torch.cuda.is_available() or torch.version.hip:
        pytest.skip('requires a KL3 P800')
    pytest.importorskip('triton.backends.xpu.driver')
    if not row._on_p800(torch.device('cuda')) or not row.toolchain_available():
        pytest.skip('requires KL3 and the raw-kernel toolchain')
    from torch._inductor.utils import run_and_get_code

    def forward(x, a, b, c):
        scores = ((a - x * -0.25) * b + c) if singleton else (x * -0.25 - a) * (b + c)
        probs = torch.softmax(scores, -1)
        return (probs, scores) if dual else probs

    shapes = [(2, 2, 5, width), (2, 1, 5, width), (1, 2, 1, width), (width,)]
    if singleton:
        shapes[1], shapes[3] = (2, 1, 5, 1), (1,)
    gm = with_metadata(forward, shapes)
    with schedule_scope('auto'):
        preserve_short_softmax(gm)
        records = attention.fuse_scheduled_softmax(gm)
    assert len(records) == 1 and len(records[0]['input_shapes']) == 4
    xs = [torch.randn(shape, device='cuda') for shape in shapes]
    xs[0][0, 0, 0, -1] = float('nan')
    before = [x.clone() for x in xs]
    with torch.no_grad():
        actual, sources = run_and_get_code(torch.compile(gm, fullgraph=True, dynamic=False), *xs)
        assert any('tle.raw.call(' + records[0]['symbol'] in src for src in sources)
        torch.testing.assert_close(actual, forward(*before), atol=3e-4, rtol=3e-4, equal_nan=True)
    for x, expected in zip(xs, before):
        assert torch.equal(x.view(torch.uint8), expected.view(torch.uint8))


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

