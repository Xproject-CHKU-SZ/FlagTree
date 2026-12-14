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


@pytest.mark.parametrize('schedule', (None, 'auto', 'global'))
@pytest.mark.parametrize('count, unique', ((3, 3), (7, 3), (4, 4), (8, 3)))
def test_attention_row_terms_preserve_native_arity(schedule, count, unique):
    import json
    from triton.experimental.graph_fusion import _p800_global_fusion as plan

    def attention_terms(q, k, a, b, c, d, v):
        qk = q @ k.transpose(-1, -2)
        expanded = a.expand_as(qk)
        score = qk / 3.0 + expanded + b + c
        for _ in range(count - 3):
            score = score + (d if unique == 4 else expanded)
        return torch.softmax(score, -1) @ v, expanded

    shapes = [(1, 2, 5, 16), (1, 2, 67, 16), (1, 1, 5, 67), (1, 2, 5, 1),
              (1, 1, 1, 67), (1, 2, 1, 67), (1, 2, 67, 8)]
    gm = with_metadata(attention_terms, shapes)
    with schedule_scope(schedule), patch.object(row, '_on_p800', return_value=True), \
            patch.object(row, 'toolchain_available', return_value=True):
        records = preserve_short_softmax(gm, encoder_attention_only=True)
        if schedule == 'global':
            plan.fuse_graph(gm)
        else:
            attention.fuse_scheduled_softmax(gm)
    gm.graph.lint()
    assert all(n.target != torch.ops.flagtree_p800.model_attention_probs.default for n in gm.graph.nodes)
    tiles = [n for n in gm.graph.nodes if n.target == torch.ops.flagtree_p800.tile_row.default]
    if schedule and count <= 7 and unique <= 3:
        tile, = tiles
        assert len(tile.args[0]) == 4
        assert sum(op[0] == 'add' for op in json.loads(tile.args[3])[1]) == count
    else:
        assert not records and not tiles
    data = [torch.randn(shape) for shape in shapes]
    out, view = gm(*data)
    torch.testing.assert_close(out, attention_terms(*data)[0])
    assert torch._C._is_alias_of(view, data[2]) and view.stride(1) == 0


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
    assert 'float t0[768]' in src and 'float t1[' not in src and 'float t2[' not in src
    assert src.index('scalar1 = (float32x16_t)t0[16]') < src.index('GM2LM(X0+')
    assert src.index('scalar2 = (float32x16_t)t0[32]') < src.index('GM2LM(X0+')
    for sizes in ((1, 704, 1), (1, 768, 1), (768, 768, 1), (832, 832, 1), (1536, 1, 1)):
        assert f'float t0[{max(sizes)}]' in emit(*sizes)
    for sizes in ((767, 1, 1), (1600, 1, 1)):
        with pytest.raises(ValueError, match='Unsupported row tile'):
            emit(*sizes)


@pytest.mark.parametrize('width, switch', [(832, 356), (896, 360), (1024, 368), (1280, 384), (1472, 384), (1536, 384)])
def test_layernorm_reduction_parts(width, switch):
    import json
    from triton.experimental.graph_fusion import _p800_tile_codegen as tile

    for rows, parts in ((switch - 1, 4), (switch, 2)):
        spec = ['layernorm', [['input', 0], ['neg', 0]], [[rows, width]], False, 0, 1e-5]
        src = tile.native_source(json.dumps(spec))
        assert 'finish_welford_row<0>' in src
        for eps in (1e-6, 1e-12, 1e-3):
            spec[-1] = eps
            assert 'finish_welford_row<0>' in tile.native_source(json.dumps(spec))
        spec[-1] = 0.0
        assert f'finish_model_row<float,0,{parts}>' in tile.native_source(json.dumps(spec))
        assert 'svxor_uint32x16(0x80000000u, (uint32x16_t)v0)' in src


@pytest.mark.parametrize('eps', (1e-5, 1e-6))
def test_layernorm_calibration_uses_actual_fp32_operands(eps):
    def model(x, a, b, w):
        r = x + a + b
        return r, torch.nn.functional.layer_norm(r, (832,), w, eps=eps)

    shapes = [(2, 832), (2, 1), (1,), (832,)]
    gm = with_metadata(model, shapes)
    mixed = with_metadata(lambda x, a, b, w: model(x, a, b, w)[1].relu(), shapes)
    with patch.object(row, '_on_p800', return_value=True), patch.object(row, 'toolchain_available', return_value=True):
        build = row.layernorm_comparison(gm)
        assert row.layernorm_comparison(mixed) is None
    x = torch.linspace(49.99, 50.01, 1664).reshape(2, 832)
    args = (x, torch.tensor([[0.125], [0.25]]), torch.tensor([0.03]), torch.ones(832))
    r = x + args[1] + args[2]
    gold = torch.nn.functional.layer_norm(r.double(), (832,), args[3].double(), eps=eps)
    tolerance = dict(atol=3e-4, rtol=3e-4)
    check = build(args)
    check([r, gold.float()], tolerance)
    with pytest.raises(AssertionError):
        check((r, gold.float() + 0.02), tolerance)
    with pytest.raises(ValueError, match='residual bits'):
        check((torch.nextafter(r, x), gold.float()), tolerance)
    with pytest.raises(ValueError, match='contract'):
        check((r, gold), tolerance)
    # Rounding the reference to FP32 would hide the lost low bits.
    with pytest.raises(AssertionError):
        check((r, gold.float()), dict(atol=0, rtol=0))


def test_layernorm_failed_calibration_keeps_fp64_reference():
    from triton.experimental.graph_fusion._model_inductor import _SelectGraph

    def model(x):
        return torch.nn.functional.layer_norm(-x, (64,))

    gm = with_metadata(model, [(2, 64)])
    with patch.object(row, '_on_p800', return_value=True), patch.object(row, 'toolchain_available', return_value=True):
        build = row.layernorm_comparison(gm)
    bad = torch.zeros_like
    record = dict(rejected=[], validation_reference='CPU FP64 LayerNorm')
    selector = _SelectGraph({'tuned': bad}, bad, dict(atol=3e-4, rtol=3e-4), record, prepare_comparison=build)
    for _ in range(2):
        with torch.no_grad(), pytest.raises(RuntimeError, match='passed CPU FP64 LayerNorm'):
            selector(torch.arange(128.).reshape(2, 64))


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
    expected = (-x).cpu()
    assert torch.equal(actual[1].cpu().view(torch.int32), expected.view(torch.int32))
    gold = torch.nn.functional.layer_norm(expected.double(), (1536,))
    assert actual[0].device == x.device and actual[0].dtype == torch.float32
    torch.testing.assert_close(actual[0].cpu().double(), gold, atol=3e-4, rtol=3e-4, equal_nan=True)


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
    ('auto', 67, 1536), ('global', 67, 1536),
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

    eps = 1e-6 if width == 1536 else 1e-5

    def residual(x, a, b, w, s):
        y = a + x + b if width == 704 else x + a + b
        return torch.nn.functional.layer_norm(y, (width,), w, s, eps), y

    batch = 2 if width == 704 else 1
    second = width if width == 1536 else 1
    shapes = [(batch, rows, width), (batch, 1, second), (1, rows, 1), (width,), (width,)]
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
        compiled = torch.compile(gm, fullgraph=True, dynamic=False)
        actual, sources = run_and_get_code(compiled, *xs)
    assert any('tle.raw.call(' + symbol(tile.args[3]) in src for src in sources)
    # Preserve the actual FP32 residual. Accumulating its statistics in FP64
    # avoids using the same cancellation-prone formula as the device under test.
    x, a, b, w, shift = xs
    expected = a + x + b if width == 704 else x + a + b
    assert torch.equal(actual[1].view(torch.int32), expected.view(torch.int32))
    gold = torch.nn.functional.layer_norm(expected.cpu().double(), (width,), w.cpu().double(), shift.cpu().double(), eps)
    assert actual[0].device == x.device and actual[0].dtype == torch.float32
    torch.testing.assert_close(actual[0].cpu().double(), gold, atol=3e-4, rtol=3e-4)

    # A single outlier followed by affine cancellation stresses both the
    # variance and centering, even when the other columns are identical.
    x.fill_(50.)
    x[..., 0] = 54.
    a.zero_()
    b.zero_()
    w.fill_(1.)
    target = torch.nn.functional.layer_norm(x[0, 0].cpu().double(), (width,), eps=eps)
    shift.copy_(-target.to(shift))
    with torch.no_grad():
        y, r = compiled(*xs)
    assert torch.equal(r.view(torch.int32), x.view(torch.int32))
    gold = torch.nn.functional.layer_norm(x.cpu().double(), (width,), w.cpu().double(), shift.cpu().double(), eps)
    torch.testing.assert_close(y.cpu().double(), gold, atol=3e-4, rtol=3e-4)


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
    source = emit('layernorm', 448)
    assert 'col+=128' in source and 'float t0[448]' in source
    for dual, buf in ((True, 'R'), (False, 'Y')):
        spec = ['layernorm', steps, [[2, 1536]] * 4, dual, 0, 1e-6]
        source = tile.native_source(json.dumps(spec))
        assert 'float t0[1536]' in source and 'float t1[' not in source
        write = source.index(f'LM2GM(t0, {buf}+row*1536+col')
        read = source.index(f'GM2LM({buf}+row*1536, t0')
        assert write < read < source.index('finish_welford_row<0>')
    with pytest.raises(ValueError, match='Unsupported row tile'):
        emit('layernorm', 1600)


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


@pytest.mark.parametrize('enabled,paired,expected', [(False, True, 1), (True, True, 0), (False, False, 0)])
def test_vendor_norm_only_ignores_balanced_disabled_scopes(enabled, paired, expected):
    gm = with_metadata(lambda x: torch.nn.functional.layer_norm(x.half(), (64,)), [(3, 64)])
    node = next(n for n in gm.graph.nodes if n.target is torch.nn.functional.layer_norm)
    with gm.graph.inserting_before(node):
        handle = gm.graph.call_function(torch.amp.autocast_mode._enter_autocast, ('cuda', None, enabled, None))
    if paired:
        with gm.graph.inserting_after(node):
            gm.graph.call_function(torch.amp.autocast_mode._exit_autocast, (handle,))
    assert len(list(norm.vendor_norm_sites(gm, fp16_only=True))) == expected


def test_row_aliases_match_with_default_semantics_only():
    gm = with_metadata(lambda a, b: torch.negative(torch.absolute(torch.multiply(a, torch.subtract(a, b)))),
                       [(2, 64), (64,)])
    nodes = [n for n in gm.graph.nodes if n.op == 'call_function']
    assert len(nodes) == 4 and all(row._point(n) for n in nodes)
    nodes[0].kwargs = {'alpha': 2}
    assert not row._point(nodes[0])


def test_named_vector_reduction_keeps_axis_and_precision_guards():
    from triton.experimental.graph_fusion import _p800_inductor_vector_rows as vector
    gm = fx.symbolic_trace(lambda x, b: torch.sum(input=x*b, dim=-1, keepdim=True))
    node = next(n for n in gm.graph.nodes if n.target is torch.sum)
    assert vector._operation(node) == ('mul_sum', True)
    node.kwargs = dict(node.kwargs, dim=0)
    assert vector._operation(node) is None
    node.kwargs = dict(node.kwargs, dim=-1, dtype=torch.float64)
    assert vector._operation(node) is None


def test_named_permutation_still_requires_unique_axes():
    from triton.experimental.graph_fusion import _p800_consumer_layout as layout, _storage_layout as storage
    g = fx.Graph()
    x = g.placeholder('x')
    t = g.call_function(torch.transpose, (x, 1), {'dim1': -2})
    assert layout._permute_order(t, 4) == [0, 2, 1, 3]
    p = g.call_function(torch.ops.aten.permute.default, (x,), {'dims': [0, -2, 1, 3]})
    assert storage._permutation(p, 4) == (0, 2, 1, 3)
    p.kwargs = {'dims': [0, 1, -3, 3]}
    assert storage._permutation(p, 4) is None
    t.kwargs = {'dim0': 2, 'dim1': 3}
    assert layout._permute_order(t, 4) is None


def test_gelu_packet_checks_mode_and_out_before_proposing():
    from triton.experimental.graph_fusion import _resource_fx as region
    gm = fx.symbolic_trace(lambda a, b: torch.ops.aten.gelu(a+b, approximate='tanh'))
    nodes = [n for n in gm.graph.nodes if n.op == 'call_function']
    assert region._add_gelu_mode(nodes) == 'tanh'
    region.build_region(gm, 0, 2)
    for kw in ({'out': nodes[0]}, {'approximate': 'invalid'}):
        nodes[1].kwargs = kw
        assert region._add_gelu_mode(nodes) is None
        with pytest.raises(region.UnsupportedGraph):
            region.build_region(gm, 0, 2)


def test_named_activation_requires_actual_add_and_no_other_compute():
    from triton.experimental.graph_fusion import _p800_native_mm as mm
    args = (torch.empty(8, 16), torch.empty(16, 32), torch.empty(32))
    gm = fx.symbolic_trace(lambda a, w, b: torch.relu(input=a@w+b))
    assert mm.match(gm, args)['act'] == 2
    gm = fx.symbolic_trace(lambda a, w, b: (a@w+b, torch.relu(input=b)))
    assert mm.match(gm, args) is None


def test_projection_only_accepts_absent_functional_output():
    from triton.experimental.graph_fusion import _p800_projection_precision as precision
    graph = fx.Graph()
    x, w = graph.placeholder('x'), graph.placeholder('w')
    with FakeTensorMode():
        x.meta['val'] = torch.empty(1, 8, 768, device='cuda')
        w.meta['val'] = torch.empty(768, 768, device='cuda')
    node = graph.call_function(torch.nn.functional.linear, (x, w), {'out': None})
    node.meta['nn_module_stack'] = {'encoder': ('encoder', precision._MODERN_ATTN)}
    assert precision._encoder_projection(node)[0] == 'modernbert_attention_output'
    for kwargs in ({'out': x}, {'other': None}, {'input': x}):
        node.kwargs = kwargs
        assert precision._encoder_projection(node) is None
    node.target, node.kwargs = torch.ops.aten.linear.default, {'out': None}
    assert precision._encoder_projection(node) is None


def test_shared_entry_mul_sum_binds_input_before_inductor():
    from triton.experimental.graph_fusion import _p800_reduce
    gm = fx.symbolic_trace(lambda x, b: torch.sum(input=x*b, dim=-1, keepdim=True))
    args = (torch.empty(32, 768), torch.empty(768))
    with patch.object(_p800_reduce, '_decline_mulsum', return_value=False):
        assert _p800_reduce.match(gm, args)['keepdim']
        node = next(n for n in gm.graph.nodes if n.target is torch.sum)
        for kw in ({'out': node.kwargs['input']}, {'dtype': torch.float64}, {'dim': 0}):
            node.kwargs = dict(input=node.kwargs['input'], dim=-1) | kw
            assert _p800_reduce.match(gm, args) is None


def test_lut_range_suffix_preserves_the_activation():
    from triton.experimental.graph_fusion._p800_tables import _function_name
    for op in ('math.exp', 'math.exp2', 'math.log', 'math.log2', 'math.rsqrt', 'tt.sigmoid', 'tt.gelu',
               'tt.silu', 'tt.tanh'):
        assert _function_name(op) == _function_name(op + '@3246374912:4') == op
    assert _function_name('tt.gelu@3238002688:4') == _function_name('tt.gelu@1:2') == 'tt.gelu'
    for key in ('math.exp@bad', 'tt.sigmoid@bad', 'tt.gelu@1:', 'tt.gelu@1:2x', 'tt.gelu@1:2@3:4',
                'tt.fake@1:2', 'math.exp3@1:2'):
        assert _function_name(key) == key


def test_native_mm_private_clone_and_named_operands():
    from triton.experimental.graph_fusion import _p800_native_mm as mm
    from triton.experimental.graph_fusion._resource_autotune import candidate_plans

    xs = (torch.empty(2048, 64), torch.empty(64, 2048), torch.empty(2048))
    for fn in (lambda a, w, b: torch.relu(torch.add(input=b, other=torch.mm(input=a, mat2=w).clone())),
               lambda a, w, b: torch.relu(a.matmul(w).add(b)),
               lambda a, w, b: torch.relu((a @ w).clone(memory_format=torch.contiguous_format) + b),
               lambda a, w, b: torch.relu(torch.clone(a @ w) + b)):
        gm = fx.symbolic_trace(fn)
        assert mm.match(gm, xs)['act'] == 2
        assert 'native_mm_grouped_relu' in {p.name for p in candidate_plans(gm, xs)}

    def shared(a, w, b):
        value = a @ w
        return torch.relu(value.clone() + b), value

    for fn in (shared, lambda a, w, b: torch.relu((a @ w).clone(memory_format=torch.channels_last) + b),
               lambda a, w, b: torch.add(input=(a @ w).clone(), other=b, alpha=2),
               lambda a, w, b: torch.mm(a, w, out=a) + b,
               lambda a, w, b: torch.relu((a @ w) * .25 + b)):
        assert mm.match(fx.symbolic_trace(fn), xs) is None


@pytest.mark.parametrize('op, mode', [
    (lambda t: torch.relu(input=t), 'relu'),
    (lambda t: torch.ops.aten.relu.default(self=t), 'relu'),
    (lambda t: torch.ops.aten.silu.default(self=t), 'silu'),
    (lambda t: torch.nn.functional.gelu(input=t, approximate='tanh'), 'gelu_tanh'),
    (lambda t: torch.ops.aten.gelu(self=t, approximate='tanh'), 'gelu_tanh'),
    (lambda t: torch.ops.aten.gelu.default(self=t, approximate='tanh'), 'gelu_tanh'),
    (lambda t: torch.nn.functional.gelu(input=t), None),
])
def test_mm_epilogue_binds_named_inputs(op, mode):
    from triton.experimental.graph_fusion import _p800_fp32_region as region

    for bias in (lambda t: t + 0.5, lambda t: torch.ops.aten.add.Scalar(self=t, other=0.5)):
        gm = fx.symbolic_trace(lambda a, b: op(bias(a @ b)))
        node = list(gm.graph.nodes)[-2]
        assert region._mm_epilogue(node) == mode
        if mode is not None:
            assert region._epilogue_input(node) is list(gm.graph.nodes)[-3]
    gm = fx.symbolic_trace(lambda a, b: op((a @ b) * 0.5))
    assert region._mm_epilogue(list(gm.graph.nodes)[-2]) is None


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16])
def test_projection_only_accepts_reviewed_vendor_narrow_bias(dtype):
    from triton.experimental.graph_fusion import _p800_projection_precision as precision

    graph = fx.Graph()
    x, w, b = (graph.placeholder(key) for key in ('x', 'w', 'b'))
    node = graph.call_function(torch.nn.functional.linear, (x, w, b))
    with FakeTensorMode():
        x.meta['val'] = torch.empty(1, 8, 768, device='cuda')
        w.meta['val'] = torch.empty(768, 768, device='cuda')
        b.meta['val'] = torch.empty(768, device='cuda', dtype=dtype)
        assert precision._encoder_projection(node) is None
        node.meta['nn_module_stack'] = {'m': ('m', precision._SIGLIP_LAYER)}
        assert precision._encoder_projection(node)[0] == 'siglip_encoder'
        node.target = torch.ops.aten.linear.default
        assert precision._encoder_projection(node) is None
        node.target = torch.nn.functional.linear
        for value in (torch.empty_strided((768,), (2,), dtype=dtype, device='cuda'),
                      torch.empty(767, dtype=dtype, device='cuda'), torch.empty(768, dtype=dtype)):
            b.meta['val'] = value
            assert precision._encoder_projection(node) is None


@pytest.mark.parametrize('matrix', [False, True])
@pytest.mark.parametrize('target', [torch.ops.aten.gelu, torch.ops.aten.gelu.default])
def test_native_gelu_binds_named_operand_and_validates_positional_mode(matrix, target):
    from triton.experimental.graph_fusion import _p800_flat, _p800_native_mm

    match = _p800_native_mm.match if matrix else _p800_flat.match
    args = [torch.empty(64, 64)]
    if matrix:
        args.append(torch.empty(64, 64))
    args.append(torch.empty(64))
    fn = (lambda a, w, b: target(self=a @ w + b, approximate='tanh')) if matrix else (
        lambda a, b: target(self=a + b, approximate='tanh'))
    gm = fx.symbolic_trace(fn)
    spec = match(gm, args)
    assert spec['act' if matrix else 'kind'] == (3 if matrix else 'gelu_tanh')
    act = next(n for n in gm.graph.nodes if n.target is target)
    act.args = (act.kwargs['self'],)
    act.kwargs = {'approximate': 'unknown'}
    assert match(gm, args) is None
    act.kwargs = {'out': act.args[0]}
    assert match(gm, args) is None
