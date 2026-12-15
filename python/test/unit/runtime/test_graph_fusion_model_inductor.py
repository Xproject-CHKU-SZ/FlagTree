"""Graph semantics for inference whole-graph exposure, executable without P800."""
import copy
import operator
import unittest

import torch
import torch.nn.functional as F
from torch import fx
from torch.fx.passes.shape_prop import ShapeProp
from triton.experimental.graph_fusion._model_inductor import expose_fp32_patterns, expose_linear, _fp32_reference


# XMLIR implements Linear in Python. Preserve its real target while
# tracing, without passing an FX proxy into the vendor tensor-state API.
_trace_linear = F.linear
fx.wrap('_trace_linear')


def trace(model, args):
    gm = fx.symbolic_trace(model)
    class Values(fx.Interpreter):
        def run_node(self, n):
            out = super().run_node(n)
            if isinstance(out, torch.Tensor):
                n.meta['example_value'] = out
            return out
    Values(gm).run(*args)
    return gm


class WholeGraphTests(unittest.TestCase):
    def test_fp16_residual_accumulator_holds_range_and_casts(self):
        from triton.experimental.graph_fusion._model_inductor import _fp16_residual_candidate

        def norm(x):
            t = x.float()
            return (t * torch.rsqrt(t.pow(2).mean(-1, keepdim=True) + 1e-6)).type_as(x)

        class Carry(torch.nn.Module):
            def forward(self, x, y, z):
                a = x + y
                b = a + z
                return norm(a), norm(b)

        for dtype in (torch.float16, torch.float32, torch.bfloat16):
            x = torch.tensor([[62000, -62000], [20, 9]], dtype=dtype)
            y = torch.tensor([[58000, -58000], [12, 21]], dtype=dtype)
            z = torch.tensor([[-58000, 58000], [12, 5]], dtype=dtype)
            gm = trace(Carry(), (x, y, z))
            old = gm.code
            changes = _fp16_residual_candidate(gm)
            if dtype != torch.float16:
                self.assertEqual(changes, [])
                self.assertEqual(old, gm.code)
                continue
            self.assertEqual(len(changes), 2)
            self.assertEqual(_fp16_residual_candidate(gm), [])
            self.assertTrue(torch.isnan(Carry()(x, y, z)[0]).any())
            for output, expected in zip(gm(x, y, z), Carry()(x.float(), y.float(), z.float())):
                self.assertEqual(output.dtype, dtype)
                self.assertTrue(torch.isfinite(output).all())
                self.assertTrue(torch.equal(output, expected.half()))

    def test_fp16_residual_preserves_observers_and_rejects_broadcast(self):
        from triton.experimental.graph_fusion._model_inductor import _fp16_residual_candidate

        class Uses(torch.nn.Module):
            def __init__(self, kind):
                super().__init__()
                self.kind = kind

            def forward(self, x, y):
                a = x + y
                t = a.float()
                result = t.square()
                if self.kind == 'public':
                    return result, a
                if self.kind == 'alias':
                    return result, t
                if self.kind == 'round':
                    return result, a.half()
                if self.kind == 'mutation':
                    x.copy_(a)
                return result

        x = torch.ones((5, 2), dtype=torch.float16)
        for kind in ('public', 'alias', 'round', 'broadcast', 'mutation'):
            gm = trace(Uses(kind), (x.clone(), x[:1] if kind == 'broadcast' else x))
            before = gm.code
            self.assertEqual(_fp16_residual_candidate(gm), [])
            self.assertEqual(gm.code, before)


    def test_compact_mask_and_bias_keep_integer_cast_and_original_order(self):
        from triton.experimental.graph_fusion._p800_model_schedule import prepare_attention_copies
        from triton.experimental.graph_fusion._explicit_rounding import protect_explicit_rounding

        def attention(x, m, bias):
            a = m.to(x.dtype)
            # Keep a public view of the source as an alias check.
            return torch.softmax(x + bias + (1. - a) * -13., -1), bias

        for dtype in (torch.float16, torch.float32, torch.bfloat16):
            args = (torch.randn(3, 4, 79, 79, dtype=dtype), torch.randint(-3, 5, (3, 1, 1, 79)),
                    torch.randn(79, 79, 4, dtype=dtype).permute(2, 0, 1))
            gm = trace(attention, args)
            protect_explicit_rounding(gm)
            copies = prepare_attention_copies(gm)
            self.assertEqual({r['kind'] for r in copies}, {'attention_mask_cast', 'attention_bias_copy'})
            self.assertEqual(prepare_attention_copies(gm), [])
            result, view = gm(*args)
            torch.testing.assert_close(result, attention(*args)[0], atol=0, rtol=0)
            self.assertIs(view, args[2])

    def test_mask_materialization_does_not_change_shared_storage_or_small_graphs(self):
        from triton.experimental.graph_fusion._p800_model_schedule import prepare_attention_copies

        for extent, dim in ((16, -1), (96, 1)):
            args = (torch.randn(2, 4, extent, extent), torch.ones(2, 1, 1, extent, dtype=torch.int64))
            gm = trace(lambda a, b: torch.softmax(a + b.float(), dim), args)
            self.assertEqual(prepare_attention_copies(gm), [])

    def test_attention_key_copy_only_when_head_split_forces_materialization(self):
        from triton.experimental.graph_fusion._p800_model_schedule import prepare_attention_keys

        def score(q, key):
            right = key.permute(0, 2, 3, 1)
            return q @ right, torch.matmul(q, right), right

        for dtype in (torch.float32, torch.float16, torch.bfloat16):
            q = torch.randn(2, 12, 13, 64).to(dtype)
            k = torch.randn(2, 79, 12, 64).to(dtype)
            gm = trace(score, (q, k))
            self.assertEqual(len(prepare_attention_keys(gm)), 1)
            self.assertFalse(prepare_attention_keys(gm))
            result = gm(q, k)
            for dst, ref in zip(result, score(q, k)):
                torch.testing.assert_close(dst, ref, atol=0, rtol=0)
            self.assertTrue(torch._C._is_alias_of(result[2], k))
            ready = k.transpose(1, 2).contiguous().transpose(1, 2)
            self.assertFalse(prepare_attention_keys(trace(score, (q, ready))))

    def test_xmlir_rmsnorm_functionalizes_private_outputs(self):
        from triton.experimental.graph_fusion._operator_precision import protect_p800_rms
        packet = getattr(torch.ops.custom_ops, 'rms_layer_norm', None)
        if packet is None or not torch._C._dispatch_has_kernel_for_dispatch_key('custom_ops::rms_layer_norm', 'CPU'):
            self.skipTest('requires XMLIR RMSNorm on CPU')
        from torch._dynamo.backends.common import aot_autograd
        from functorch.compile import make_boxed_func

        def f(x, w):
            y = x.new_empty(x.shape)
            s = x.new_empty(x.shape[:-1] + (1,), dtype=torch.float32)
            a, b = packet(x, 1e-6, True, w, y=y, rstd=s)
            return y, s, a, b

        def compiler(gm, args):
            self.assertEqual(protect_p800_rms(gm), 1)
            self.assertEqual(protect_p800_rms(gm), 0)
            return aot_autograd(fw_compiler=lambda m, _: make_boxed_func(m.forward))(gm, args)

        with torch.no_grad():
            compiled = torch.compile(f, fullgraph=True, backend=compiler)
            for dt in (torch.float16, torch.bfloat16, torch.float32):
                args = (torch.randn(2, 5, 128, dtype=dt).transpose(0, 1), torch.randn(128, dtype=dt))
                got = compiled(*args)
                self.assertIs(got[0], got[2])
                self.assertIs(got[1], got[3])
                for out, ref in zip(got, f(*args)):
                    torch.testing.assert_close(out, ref, rtol=0, atol=0, check_stride=True)

    def test_xmlir_rmsnorm_preserves_external_mutations(self):
        from triton.experimental.graph_fusion._operator_precision import protect_p800_rms
        packet = getattr(torch.ops.custom_ops, 'rms_layer_norm', None)
        if packet is None:
            self.skipTest('requires XMLIR operator registration')

        def f(x, y, s):
            packet(x, 1e-6, False, None, y=y, rstd=s)
            return y
        gm = fx.symbolic_trace(f)
        self.assertEqual(protect_p800_rms(gm), 0)
        self.assertIn('rms_layer_norm', gm.code)

    def test_p800_direct_cat_layout_and_padding_scope(self):
        from triton.experimental.graph_fusion._operator_precision import protect_p800_direct
        from unittest.mock import patch
        import torch._inductor.compile_fx as compiler
        from triton.experimental.graph_fusion._model_inductor import compile_native_inductor

        def layout(x, w):
            return torch.concat(tensors=(x.t(), x.t()), dim=-1) @ w

        for dt in (torch.float16, torch.bfloat16, torch.float32):
            args = (torch.randn(5, 3, dtype=dt), torch.randn(10, 7, dtype=dt))
            gm = trace(layout, args)
            original = gm.code
            config = {'max_autotune': False}
            with patch.object(compiler, 'compile_fx', side_effect=lambda mod, _, **opts: (mod, opts)):
                got, opts = compile_native_inductor(gm, args, on_p800=True, direct_launch=True, config_patches=config)
                stock, stock_opts = compile_native_inductor(gm, args, on_p800=True, config_patches=config)
            self.assertIn('precision_native_', got.code)
            self.assertEqual(opts['config_patches'], dict(config, shape_padding=False))
            self.assertEqual(config, {'max_autotune': False})
            self.assertNotIn('precision_native_', stock.code)
            self.assertEqual(stock_opts['config_patches'], config)
            self.assertEqual(gm.code, original)
            self.assertEqual(protect_p800_direct(got, {'shape_padding': True}), {'shape_padding': True})
            torch.testing.assert_close(got(*args), gm(*args), rtol=0, atol=0)

    def test_p800_direct_cat_does_not_rewrite_out_or_contiguous(self):
        from triton.experimental.graph_fusion._operator_precision import protect_p800_direct
        x = torch.randn(2, 3)
        for fn, args in [(lambda a: torch.cat([a, a]), (x,)),
                         (lambda a, b: torch.cat([a.t(), a.t()], out=b), (x, torch.empty(6, 2)))]:
            gm = trace(fn, args)
            before = gm.code
            self.assertIsNone(protect_p800_direct(gm, None))
            self.assertEqual(gm.code, before)

    def test_p800_broadcast_tiles_regenerate_the_mask_for_the_largest_config(self):
        from types import SimpleNamespace as NS
        from torch._inductor.codegen.triton import TritonScheduling
        from torch._inductor.virtualized import V
        from triton.experimental.graph_fusion._native_candidate_scope import native_candidate_scope

        graph = NS(graph_inputs={'bias': None}, name_to_buffer={}, constants={},
                   get_dtype=lambda name: torch.float16, get_numel=lambda name: 384,
                   sizevars=NS(statically_known_equals=operator.eq,
                               statically_known_multiple_of=lambda size, block: size % block == 0))
        original = TritonScheduling.kernel_type
        with native_candidate_scope(None, packet_search=True), V.set_graph_handler(graph):
            for n, expected in [(4096, False), (6272, False), (16384, True), (12288, False), (12289, False)]:
                k = object.__new__(TritonScheduling.kernel_type)
                node = NS(read_writes=NS(reads=[NS(name='bias')]))
                k.features = NS(numel=n, scheduler_nodes=lambda: [node])
                k.numels = {'x': n}
                k.fixed_config = None
                k.inside_reduction = k.no_x_dim = k.cooperative_reduction = False
                k.optimize_mask = True
                tree = NS(prefix='x', numel=n, is_reduction=False, grid_dim=0)
                self.assertEqual(k.max_block('x'), 8192)
                self.assertEqual(k._has_constant_mask(tree), expected)
        self.assertIs(TritonScheduling.kernel_type, original)

    def test_default_fp32_candidates_and_explicit_native_delegation(self):
        from unittest.mock import patch
        from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
        from triton.experimental.graph_fusion import _model_inductor as lowering

        expected = {'inductor_native', 'inductor_p800_tuned', 'inductor_p800_consumer_layout',
                    'inductor_p800_joint_projection', 'inductor_p800_row_producers', 'inductor_p800_subgraph_layout'}
        self.assertEqual(set(lowering.DEFAULT_P800_INDUCTOR_CANDIDATES), expected)
        graph = fx.symbolic_trace(lambda x: (F.gelu(x),))
        for dtype in (torch.float16, torch.float32):
            mode = FakeTensorMode()
            x = FakeTensor(mode, torch.empty(4, dtype=dtype, device='meta'), torch.device('cuda', 0))
            if dtype == torch.float32:
                with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
                        patch.object(lowering, '_select_p800_graph') as dispatch:
                    lowering.inductor_backend(tolerance={'rtol': 0., 'atol': 0.}, environment_key='default',
                                               audit=[])(graph, [x])
                dispatch.assert_called_once()
                self.assertEqual(dispatch.call_args.args[2], expected)
                self.assertTrue(dispatch.call_args.kwargs['protect_rounding'])
            requested = ('inductor_native',)
            with self.subTest(dtype=dtype, requested=requested):
                audit = []
                # No inner compiler, config patch, cold benchmark or resource lowering
                # can be injected along the native path.
                with patch('torch._inductor.compile_fx.compile_fx', autospec=True) as stock, \
                        patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
                        patch('torch._inductor.lowering.make_fallback') as fallback, \
                        patch.object(lowering, '_SelectGraph') as select:
                    compiled = lowering.inductor_backend(
                        tolerance={'rtol': 0., 'atol': 0.}, environment_key='native-default',
                        candidate_names=requested, audit=audit)(graph, [x])
                self.assertIs(compiled, stock.return_value)
                stock.assert_called_once()
                original, examples = stock.call_args.args
                self.assertEqual(original.code, graph.code)
                self.assertIs(examples[0], x)
                self.assertEqual(stock.call_args.kwargs, {})
                fallback.assert_not_called()
                select.assert_not_called()
                self.assertEqual(audit[-1]['route'], 'inductor_native')
    def test_native_inductor_exposes_only_vendor_linear_on_private_graph(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion import _model_inductor as lowering

        library = torch.library.Library('_dynamo_workaround', 'FRAGMENT')
        if not hasattr(torch.ops._dynamo_workaround, 'linear'):
            library.define('linear(Tensor input, Tensor weight, Tensor? bias=None) -> Tensor')
            # FX may keep an OpOverloadPacket after this test returns.
            # Keep its schema alive for the lifetime of this test module.
            global _linear_test_schema
            _linear_test_schema = library
        x, weight, bias = torch.randn(2, 3), torch.randn(4, 3), torch.randn(4)
        for target in (torch.ops._dynamo_workaround.linear, torch.ops._dynamo_workaround.linear.default):
            with self.subTest(target=target):
                graph = fx.Graph()
                args = [graph.placeholder(name) for name in ('x', 'weight', 'bias')]
                linear = graph.call_function(target, tuple(args))
                gelu = graph.call_function(F.gelu, (linear,))
                graph.output((gelu,))
                captured = fx.GraphModule(torch.nn.Module(), graph)
                with patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda gm, xs: gm.forward) as stock:
                    compiled = lowering.compile_native_inductor(captured, [x, weight, bias], on_p800=True)
                torch.testing.assert_close(compiled(x, weight, bias), (F.gelu(F.linear(x, weight, bias)),))
                prepared = stock.call_args.args[0]
                self.assertEqual([n.target for n in prepared.graph.nodes if n.op == 'call_function'],
                                 [torch.ops.aten.linear.default, F.gelu])
                self.assertIs(linear.target, target)

    def test_native_compile_failure_propagates_without_replaying_model(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import native_inductor_backend

        graph = fx.symbolic_trace(lambda x: x.add_(1))
        input_tensor = torch.zeros(1)
        error = RuntimeError('stock compile failed')
        backend = native_inductor_backend(audit=[], environment_key='native-error')
        with patch('torch._inductor.compile_fx.compile_fx', side_effect=error) as stock:
            with self.assertRaises(RuntimeError) as caught:
                backend(graph, [input_tensor])
        self.assertIs(caught.exception, error)
        stock.assert_called_once()
        torch.testing.assert_close(input_tensor, torch.zeros_like(input_tensor))

    def test_native_candidate_scope_isolates_installed_p800_hooks(self):
        from concurrent.futures import ThreadPoolExecutor
        from triton.experimental.graph_fusion import (
            _p800_fp32_region, _p800_inductor_gelu, _p800_inductor_layernorm, _p800_inductor_vector_rows,
        )
        from triton.experimental.graph_fusion._native_candidate_scope import native_candidate_scope

        class GraphProbe:
            owning_module = None

            @property
            def nodes(self):
                raise AssertionError('rewrite scanned the graph')

        hooks = (_p800_fp32_region.rewrite_native, _p800_inductor_vector_rows.rewrite,
                 _p800_inductor_gelu.rewrite, _p800_inductor_layernorm.rewrite)

        def check_rewrites_enabled():
            for hook in hooks:
                with self.assertRaisesRegex(AssertionError, 'rewrite scanned the graph'):
                    hook(GraphProbe())

        captured = fx.symbolic_trace(lambda x: x.sin())
        with self.assertRaisesRegex(ValueError, 'interrupted'):
            with native_candidate_scope(captured):
                with native_candidate_scope(captured):
                    self.assertEqual([hook(GraphProbe()) for hook in hooks], [False, None, None, None])
                with ThreadPoolExecutor(1) as pool:
                    pool.submit(check_rewrites_enabled).result(timeout=10)
                self.assertIs(_p800_fp32_region.rewrite_native(GraphProbe()), False)
                raise ValueError('interrupted')
        check_rewrites_enabled()

    def test_native_checked_embedding_isolated_in_warm_aot_and_fx_caches(self):
        import os
        import tempfile
        from unittest.mock import patch
        from torch._dynamo.utils import counters
        from torch._functorch import config as aot_config
        from torch._inductor import codecache, config as inductor_config
        from torch._inductor.compile_fx import compile_fx, compile_fx_inner
        from triton.experimental.graph_fusion._native_candidate_scope import native_candidate_scope
        from triton.experimental.graph_fusion._p800_native_embedding import _checked_target

        def lookup(weight, ids):
            return F.embedding(ids, weight)

        def checked_inner(gm, inputs, **kwargs):
            # Exercise the same checked ATen binding on CPU, with real caches.
            node, = [n for n in gm.graph.nodes if n.target is torch.ops.aten.embedding.default]
            node.target = _checked_target()
            gm.recompile()
            return compile_fx_inner(gm, inputs, **kwargs)

        inputs = (torch.randn(11, 7), torch.tensor([9, 3, 9], dtype=torch.int64))
        expected = lookup(*inputs)
        fx_hash = codecache.compiled_fx_graph_hash
        fx_keys = []
        def observe_fx(gm, *args, **kwargs):
            result = fx_hash(gm, *args, **kwargs)
            fx_keys.append(result[0])
            return result

        aot = counters['aot_autograd']
        with tempfile.TemporaryDirectory() as cache, patch.dict(os.environ, TORCHINDUCTOR_CACHE_DIR=cache), \
                aot_config.patch(enable_autograd_cache=True), inductor_config.patch(fx_graph_cache=True), \
                patch.object(codecache, 'compiled_fx_graph_hash', observe_fx), torch.no_grad():
            for checked, expected_counts in ((False, (1, 0)), (True, (1, 0)), (True, (0, 1))):
                # Start a fresh Dynamo capture and reuse only the disk caches.
                torch._dynamo.reset_code(lookup.__code__)
                before = (aot['autograd_cache_miss'], aot['autograd_cache_hit'])
                def backend(gm, args):
                    private = copy.deepcopy(gm)
                    options = {'inner_compile': checked_inner} if checked else {}
                    with native_candidate_scope(private, checked_embedding=checked):
                        return compile_fx(private, args, **options)
                compiled = torch.compile(lookup, backend=backend, fullgraph=True, dynamic=False)
                torch.testing.assert_close(compiled(*inputs), expected)
                self.assertEqual((aot['autograd_cache_miss'] - before[0],
                                  aot['autograd_cache_hit'] - before[1]), expected_counts)
        self.assertEqual(len(set(fx_keys)), 2)

    def test_native_scope_preserves_empty_graph_with_unused_embedding(self):
        from triton.experimental.graph_fusion._native_candidate_scope import native_candidate_scope
        from triton.experimental.graph_fusion._p800_native_embedding import embedding_compile_options

        gm = fx.symbolic_trace(lambda x: x)
        gm.add_module('unused_embedding', torch.nn.Embedding(5, 3))
        self.assertIn('inner_compile', embedding_compile_options(gm))
        previous = gm.code
        with native_candidate_scope(gm, checked_embedding=True):
            self.assertEqual(gm.code, previous)

    def test_native_inductor_forwards_caller_options(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import native_inductor_backend

        graph = fx.symbolic_trace(lambda x: x + 1)
        backend = native_inductor_backend(audit=[], environment_key='native-options')
        options = {'max_autotune': True}
        with patch('torch._inductor.compile_fx.compile_fx') as stock:
            backend(graph, [torch.zeros(1)], options=options)
        self.assertEqual(stock.call_args.kwargs, {'config_patches': options})

    def test_public_native_entry_points_compile_with_stock_cpu_inductor(self):
        import importlib.util
        from unittest.mock import patch
        from torch._inductor.compile_fx import compile_fx

        if importlib.util.find_spec('f06') is None:
            self.skipTest('the public package entry points require an installed F06 wheel')
        import f06

        class Model(torch.nn.Module):
            def forward(self, x):
                return x.sin() + x.square(), x < 0

        x = torch.linspace(-1, 1, 37)
        model = Model().eval()
        for entry, kwargs in ((f06.compile_model, {'vendor_capture': False}), (f06.compile, {}),
                              (f06.compile, {'mode': 'max-autotune-no-cudagraphs'}),
                              (f06.compile, {'options': {'layout_optimization': False}})):
            with self.subTest(entry=entry.__name__, kwargs=kwargs), torch.no_grad():
                audit = []
                # Wrap the stock compiler to observe the exact user options while
                # still lowering, generating and executing real CPU code.
                with patch('torch._inductor.compile_fx.compile_fx', wraps=compile_fx) as stock:
                    compiled = entry(model, fullgraph=True, tolerance=dict(atol=1e-5, rtol=1e-5),
                                     audit=audit, **kwargs)
                    torch.testing.assert_close(compiled(x), model(x))
                self.assertTrue(audit)
                self.assertTrue(all(item['route'] == 'inductor_cpu' and item['state'] == 'compiled'
                                    for item in audit))
                self.assertTrue(stock.called)
                expected = torch._TorchCompileInductorWrapper(kwargs.get('mode'), kwargs.get('options'), False).config
                self.assertEqual(stock.call_args_list[0].kwargs, {'config_patches': expected} if expected else {})

    def test_cpu_graph_without_device_timing(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import inductor_backend, _cpu_only_graph
        from triton.experimental.graph_fusion._resource_autotune import autotune_resource_backend

        graph = fx.symbolic_trace(lambda x: (x + x, x.float(), x >= 0))
        for dtype in (torch.float16, torch.bfloat16, torch.float32):
            x = torch.arange(-5, 5).to(dtype)
            self.assertTrue(_cpu_only_graph(graph, [x]))
            self.assertFalse(_cpu_only_graph(graph, [x, torch.empty(1, device='meta')]))
            self.assertFalse(_cpu_only_graph(fx.symbolic_trace(lambda y: y.to(device='meta')), [x]))
            for build, extra in ((inductor_backend, {}), (autotune_resource_backend, {'native_cpu': True})):
                records = []
                lower = build(tolerance={}, environment_key='cpu', audit=records, **extra)
                with patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda g, xs: g.forward), \
                        patch('torch.cuda.synchronize', side_effect=AssertionError), \
                        patch('triton.experimental.graph_fusion._resource_codegen.baidu_target', side_effect=AssertionError):
                    torch.testing.assert_close(lower(graph, [x])(x), graph(x))
                self.assertEqual([(r['route'], r['state']) for r in records], [('inductor_cpu', 'compiled')])

    def test_native_no_replay_on_mutated_module_state(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion import _model_inductor as lowering

        root = torch.nn.Module()
        root.register_buffer('counter', torch.zeros(1))
        graph = fx.Graph()
        x = graph.placeholder('x')
        counter = graph.get_attr('counter')
        updated = graph.call_method('add_', (counter, x))
        graph.output((updated,))
        gm = fx.GraphModule(root, graph)
        with patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda g, xs, **kw: g.forward), torch.no_grad():
            audit = []
            lower = lowering.inductor_backend(tolerance={'rtol': 0., 'atol': 0.}, environment_key='test',
                                               candidate_names=('inductor_native', 'inductor_p800_tuned'), audit=audit)
            x = torch.ones(1)
            call = lower(gm, [x])
            self.assertEqual(gm.counter.item(), 0)
            call(x)
            self.assertEqual(gm.counter.item(), 1)
            self.assertEqual(audit[-1]['calibration_mutable_attributes'], ['counter'])

    def test_calibration_preserves_mutable_inputs_and_views(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion import _model_inductor as lowering

        def normalize(mean, std, image):
            return image.sub_(mean).div_(std)

        graph = fx.symbolic_trace(normalize)
        writes, state = lowering._calibration_writes(graph.graph)
        self.assertIn(2, writes)
        self.assertEqual(state, [])
        image = torch.arange(12.0).reshape(3, 4).T
        start = image.clone()
        mean, std = torch.tensor(0.25), torch.tensor(0.5)
        calls = []
        def candidate(m, s, x):
            calls.append(x.clone())
            return normalize(m, s, x)
        def measure(functions, inputs, *, before_call, **settings):
            for _ in range(3):
                before_call('normalized')
                functions['normalized'](*inputs)
            return {'normalized': [1.0, 1.0]}
        log = dict(calibration_writable_inputs=writes, rejected=[], candidate_regions={})
        choose = lowering._SelectGraph({'normalized': candidate}, normalize, dict(atol=0, rtol=0), log)
        with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', measure):
            out = choose(mean, std, image)
        self.assertIs(out, image)
        self.assertEqual(len(calls), 5)
        self.assertTrue(all(torch.equal(x, start) for x in calls))
        torch.testing.assert_close(out, (start - mean) / std)

        base = torch.randn(4, 8)
        view = base[:, 1::2]
        bound = torch.nn.Parameter(base, requires_grad=False)
        unrelated = torch.randn(3)
        owned = lowering._isolated_calibration_inputs((bound, view, view, unrelated), [1])
        self.assertIs(owned[1], owned[2])
        self.assertIs(owned[3], unrelated)
        self.assertIsInstance(owned[0], torch.nn.Parameter)
        self.assertFalse(torch._C._is_alias_of(owned[0], bound))
        self.assertTrue(torch._C._is_alias_of(owned[0], owned[1]))
        self.assertEqual(owned[1].stride(), view.stride())
        self.assertEqual(owned[1].storage_offset(), view.storage_offset())
        owned[1].zero_()
        self.assertTrue(torch.equal(owned[0][:, 1::2], torch.zeros_like(view)))
        self.assertFalse(torch.equal(view, owned[1]))

    def test_calibration_finds_view_and_out_writes(self):
        from triton.experimental.graph_fusion._model_inductor import _calibration_writes

        for fn in (lambda a, b: a.view(-1).add_(b), lambda a, b: torch.add(b, b, out=a),
                   lambda a, b: torch.ops.aten.add.out(b, b, out=a)):
            writes, state = _calibration_writes(fx.symbolic_trace(fn).graph)
            self.assertIn(0, writes)
            self.assertEqual(state, [])
        for fn in (lambda a, b: a.clone().add_(b), lambda a, b: a + b):
            self.assertEqual(_calibration_writes(fx.symbolic_trace(fn).graph), ([], []))

    def test_row_proposals_validate_before_timing_and_build_once(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import _SelectGraph

        x = torch.tensor([1.0])
        built = []
        def identity(value):
            return value
        def propose(args):
            built.append(args)
            return {'layout_row_producers': lambda value: value, 'invalid_row': lambda value: value + 2}
        parents = {'plain': identity, 'layout': lambda value: value, 'invalid': lambda value: value + 1}
        record = dict(rejected=[], candidate_regions={})
        selector = _SelectGraph(parents.copy(), identity, dict(atol=0, rtol=0), record, propose=propose)
        def measure(functions, args, *, count, **settings):
            self.assertEqual(set(functions), {'plain', 'layout', 'layout_row_producers'})
            times = {'plain': 4., 'layout': 3., 'layout_row_producers': 2.}
            return {name: [times[name]] * count for name in functions}
        with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', measure):
            torch.testing.assert_close(selector(x), x)
            torch.testing.assert_close(selector(x), x)
        self.assertEqual(len(built), 1)
        self.assertIs(built[0][0], x)
        self.assertEqual(record['route'], 'layout_row_producers')
        self.assertEqual({v['route'] for v in record['rejected']}, {'invalid', 'invalid_row'})

    def test_nearby_layout_can_win_after_moving_residual(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import _SelectGraph

        x = torch.tensor([1.0])
        def identity(value):
            return value
        # Both row proposals compete even when the first makes its parent slower.
        for row_latency, expected in ((90., 'first_row_producers'), (109., 'second_row_producers')):
            with self.subTest(row_latency=row_latency):
                record = dict(rejected=[], candidate_regions={})
                parents = {'first': identity, 'second': lambda value: value, 'distant': lambda value: value}
                selector = _SelectGraph(parents, identity, dict(atol=0, rtol=0), record,
                                        propose=lambda args: {name + '_row_producers': (lambda value: value)
                                                              for name in ('first', 'second')})
                def measure(functions, args, **settings):
                    times = {'first': 100., 'second': 101., 'distant': 130.,
                             'first_row_producers': row_latency, 'second_row_producers': 93.}
                    return {name: [times[name]] for name in functions}
                with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', measure):
                    torch.testing.assert_close(selector(x), x)
                self.assertEqual(set(record['median_us']), {'first', 'second', 'distant',
                                                           'first_row_producers', 'second_row_producers'})
                self.assertEqual(record['route'], expected)

    def test_row_boundaries_recover_when_base_layouts_fail(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import _SelectGraph

        x = torch.tensor([2.0])
        record = dict(rejected=[], candidate_regions={}, resource_cost_search={})
        def fail():
            raise RuntimeError('unavailable')
        selector = _SelectGraph({'first': lambda value: value + 1}, lambda value: value,
                                dict(atol=0, rtol=0), record,
                                deferred={'first_row_producers': fail, 'second_row_producers': lambda: (lambda value: value)})
        def measure(functions, args, **settings):
            return {name: [1.] for name in functions}
        with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', measure):
            torch.testing.assert_close(selector(x), x)
        self.assertEqual(record['route'], 'second_row_producers')
        self.assertTrue(record['resource_cost_search']['fallback'])
        self.assertIn('first_row_producers', [r['route'] for r in record['rejected']])

    def test_outer_selector_compiles_only_requested_graph(self):
        from unittest.mock import patch
        from triton.experimental.graph_fusion._model_inductor import inductor_backend

        x = torch.randn(17)
        gm = trace(lambda a: a + 1, (x,))
        records = []
        backend = inductor_backend(tolerance={'atol': 3e-4, 'rtol': 3e-4}, audit=records,
                                   environment_key='unit-requested-routes', candidate_names=['inductor_sdk_norm'])
        with patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda graph, *args, **kw: graph.forward) as build:
            result = backend(gm, [x])
        self.assertEqual(build.call_count, 1)
        self.assertEqual(set(result.candidates), {'inductor_sdk_norm'})
        self.assertEqual(records[-1]['compiled_candidates'], ['inductor_sdk_norm'])
        torch.testing.assert_close(result.candidates['inductor_sdk_norm'](x), x + 1)

    def test_native_row_bias_candidate_keeps_fp32_order_and_strided_weights(self):
        from triton.experimental.graph_fusion._p800_gemm_candidates import _native_row_bias_mm
        torch.manual_seed(53)
        a = torch.randn(17, 32)
        w = torch.randn(23, 32)
        bias = torch.randn(23)
        for rhs in (w.t(), w.t().contiguous()):
            out = torch.empty(17, 23)
            expected = torch.mm(a, rhs) + bias
            actual = _native_row_bias_mm(bias.expand(17, 23), a, rhs, out=out)
            self.assertIs(actual, out)
            torch.testing.assert_close(actual, expected, atol=0, rtol=0)
        with self.assertRaises(AssertionError):
            _native_row_bias_mm(bias.expand(17, 23), a, w.t(), out=out, beta=0)

    def test_sdnn_matrix_epilogue_retains_nonlinear_cluster_boundary(self):
        from types import SimpleNamespace
        from triton.experimental.graph_fusion._p800_gemm_candidates import template_boundary_eligibility
        def candidate(operations):
            body=SimpleNamespace(get_nodes=lambda:[SimpleNamespace(op='call_method',target=x) for x in operations])
            return SimpleNamespace(get_nodes=lambda:[SimpleNamespace(_body=body)])
        self.assertTrue(template_boundary_eligibility(candidate(['load','add','add','to_dtype','store']))[0])
        self.assertFalse(template_boundary_eligibility(candidate(['load','mul','sigmoid','mul','store']))[0])
        self.assertFalse(template_boundary_eligibility(candidate(['load','exp','store']))[0])
        self.assertFalse(template_boundary_eligibility(candidate(['unknown_future_op']))[0])
        self.assertFalse(template_boundary_eligibility(SimpleNamespace(get_nodes=lambda:[object()]))[0])

    def test_sdnn_epilogue_accepts_real_inductor_index_bookkeeping(self):
        import sympy
        from types import SimpleNamespace
        from torch._inductor.loop_body import LoopBody
        from torch._inductor.virtualized import V, ops
        from torch._inductor.sizevars import SizeVarAllocator
        from triton.experimental.graph_fusion._p800_gemm_candidates import template_boundary_eligibility
        i=sympy.Symbol('i',integer=True)
        def body(index,reduction):
            x=ops.load('a',index[0])
            ops.store('b',index[0],ops.add(x,ops.constant(1,torch.float32)))
        with V.set_graph_handler(SimpleNamespace(sizevars=SizeVarAllocator())):
            loop=LoopBody(body,([i],[]),{i:16},[i],[])
        node=SimpleNamespace(get_nodes=lambda:[SimpleNamespace(_body=loop)])
        self.assertTrue(template_boundary_eligibility(node)[0])

    def test_p800_gemm_candidates_do_not_change_low_precision_or_small_matrices(self):
        from types import SimpleNamespace
        from triton.experimental.graph_fusion._p800_gemm_candidates import eligible_shape
        def node(shape, dtype=torch.float32):
            return SimpleNamespace(get_size=lambda:shape,get_dtype=lambda:dtype)
        self.assertEqual(eligible_shape(node([5770,1024]),node([1024,4096])),(5770,4096,1024))
        self.assertIsNone(eligible_shape(node([5770,1024],torch.float16),node([1024,4096],torch.float16)))
        self.assertIsNone(eligible_shape(node([64,1024]),node([1024,4096])))
        self.assertIsNone(eligible_shape(node([10,577,1024]),node([10,1024,577])))
        self.assertIsNone(eligible_shape(node([5770,1024]),node([512,4096])))

    def test_p800_gemm_tiles_preserve_existing_heuristic_state(self):
        from dataclasses import dataclass
        from triton.experimental.graph_fusion._p800_gemm_candidates import extended_configs
        @dataclass(frozen=True)
        class Config:
            block_m:int=128
            block_n:int=128
            block_k:int=64
            num_stages:int=3
            num_warps:int=8
        original=[Config()];expanded=extended_configs(original)
        self.assertEqual(original,[Config()])
        self.assertIs(expanded[0],original[0])
        self.assertEqual(len(expanded),8)
        self.assertIn(Config(256,256,128),expanded)
        self.assertEqual(extended_configs(expanded),expanded)

    def test_p800_gemm_scope_restores_lowerings_and_memory_heuristic_on_error(self):
        from contextlib import nullcontext
        from unittest.mock import patch
        from types import SimpleNamespace
        from torch._inductor import config
        from torch._inductor.lowering import lowerings
        from torch._inductor.kernel import mm as registration
        from torch._inductor.scheduler import Scheduler
        from torch._inductor.template_heuristics.triton import BaseConfigHeuristic
        from triton.experimental.graph_fusion._p800_gemm_candidates import p800_gemm_candidates
        nodes=[SimpleNamespace(get_size=lambda:[1024,1024],get_dtype=lambda:torch.float32)]*2
        original_checker=BaseConfigHeuristic._get_exceeding_shared_memory_checker
        original_configs=BaseConfigHeuristic.get_mm_configs
        original_fuse=Scheduler.can_fuse
        original_speedup=Scheduler.speedup_by_fusion
        def fail(*args,**kw):
            self.assertTrue(config.max_autotune_gemm)
            self.assertEqual(config.max_autotune_gemm_backends,'ATEN,TRITON')
            self.assertIsNone(BaseConfigHeuristic._get_exceeding_shared_memory_checker(None))
            raise ValueError('deliberate lowering failure')
        audit=[]
        with patch.dict(lowerings,{torch.ops.aten.mm.default:fail}), \
             patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800',return_value=True), \
             patch('triton.experimental.graph_fusion._p800_matmul.native_template_eligibility',return_value=nullcontext()), \
             config.patch({'max_autotune_gemm':False}):
            with self.assertRaisesRegex(ValueError,'deliberate'):
                with patch.object(Scheduler, 'can_fuse', return_value=True), \
                     p800_gemm_candidates(torch.device('cuda:0'), audit):
                    template=SimpleNamespace(is_template=lambda:True)
                    nonlinear=SimpleNamespace(is_template=lambda:False,get_nodes=lambda:[SimpleNamespace(_body=SimpleNamespace(
                        get_nodes=lambda:[SimpleNamespace(op='call_method',target='sigmoid')]))])
                    # Even a template shortcut in the original scheduler must
                    # not reach its nonlinear epilogue path.
                    self.assertFalse(Scheduler.can_fuse(object(),template,nonlinear))
                    self.assertFalse(Scheduler.can_fuse(object(),nonlinear,template))
                    lowerings[torch.ops.aten.mm.default](*nodes)
            self.assertIs(lowerings[torch.ops.aten.mm.default],fail)
            self.assertFalse(config.max_autotune_gemm)
        self.assertEqual(len(audit),3)
        self.assertIs(Scheduler.can_fuse,original_fuse)
        self.assertIs(Scheduler.speedup_by_fusion,original_speedup)
        self.assertIs(BaseConfigHeuristic._get_exceeding_shared_memory_checker,original_checker)
        self.assertIs(BaseConfigHeuristic.get_mm_configs,original_configs)

    def test_p800_full_k_retains_one_dot_after_native_preprocessing(self):
        from types import SimpleNamespace
        from torch._inductor import config
        from torch._inductor.virtualized import V
        from torch._inductor.sizevars import SizeVarAllocator
        from triton.experimental.graph_fusion._p800_gemm_candidates import full_k_configs
        from torch._inductor.template_heuristics.triton import BaseConfigHeuristic
        heuristic = BaseConfigHeuristic()
        for k in (512, 1024):
            raw = full_k_configs(heuristic.mm_configs, k)
            self.assertTrue(raw)
            with V.set_graph_handler(SimpleNamespace(sizevars=SizeVarAllocator())), \
                    config.patch({'max_autotune_prune_choices_based_on_shared_mem': False}):
                configs = list(heuristic.preprocess_mm_configs(5770, 1024, k, raw))
            self.assertTrue(configs)
            self.assertTrue(all(c.kwargs['BLOCK_K'] >= k for c in configs))
            pipelined_groups = {c.kwargs['GROUP_M'] for c in configs
                                if c.kwargs['BLOCK_M'] == 64
                                and c.kwargs['BLOCK_N'] == 256
                                and c.num_stages == 2}
            self.assertEqual(pipelined_groups, {8, 32, 64})
        self.assertEqual(full_k_configs([], 1024), [])
        for k in (768, 3072, 4096):
            self.assertEqual(full_k_configs(heuristic.mm_configs, k), [])

    def test_full_k_epilogue_benchmarks_tiles_excluded_by_unfused_order(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        from torch._inductor import ir, config
        from triton.experimental.graph_fusion._p800_gemm_candidates import benchmark_full_k_epilogue
        first, second, invalid = [Mock(spec=ir.TritonTemplateCallerBase) for _ in range(3)]
        for c, name in zip((first, second, invalid), ('first', 'second', 'invalid')):
            c.name=name; c.description=name
        multi=Mock(spec=ir.MultiTemplateBuffer)
        multi.get_dtype.return_value=torch.float32;multi.get_size.return_value=[5770,1024]
        multi.choice_timings.return_value={object():.10,first:.30,second:.40,invalid:float('nan')}
        multi.swap_as_triton_caller.side_effect=lambda _:nullcontext()
        multi._choice_timings={}
        n1=SimpleNamespace(is_template=lambda:True,get_template_node=lambda:multi,
            get_nodes=lambda:[SimpleNamespace(get_device=lambda:torch.device('cuda:0'))])
        n2=SimpleNamespace(is_template=lambda:False,get_device=lambda:torch.device('cuda:0'),get_nodes=lambda:[SimpleNamespace(_body=SimpleNamespace(
            get_nodes=lambda:[SimpleNamespace(op='call_method',target='add')]))])
        scheduler=Mock();scheduler.benchmark_fused_nodes.return_value=(.05,'pointwise.py')
        scheduler.benchmark_codegened_module.side_effect=[(.05,'pointwise.py'),(.20,'first.py'),(.09,'second.py')]
        audit=[]
        with config.patch({'multi_kernel_hints':[]}),patch('torch._inductor.codecache.PyCodeCache.load'):
            self.assertTrue(benchmark_full_k_epilogue(scheduler,n1,n2,audit))
        self.assertEqual(scheduler.benchmark_codegened_module.call_count,3)
        multi.finalize_as_triton_caller.assert_called_once_with(second)
        self.assertTrue(all(r['excluded_by_old_bound'] for r in audit[0]['candidates']))
        self.assertEqual(audit[0]['selected'],'second')
        self.assertEqual(multi._choice_timings[None],{first:.20,second:.09})

    def test_full_k_epilogue_rejects_slow_or_invalid_fused_results(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest.mock import Mock,patch
        from torch._inductor import ir,config
        from triton.experimental.graph_fusion._p800_gemm_candidates import benchmark_full_k_epilogue
        c=Mock(spec=ir.TritonTemplateCallerBase);c.name='candidate';c.description='candidate'
        multi=Mock(spec=ir.MultiTemplateBuffer);multi.get_dtype.return_value=torch.float32
        multi.get_size.return_value=[5770,1024];multi.choice_timings.return_value={object():.10,c:.30}
        multi.swap_as_triton_caller.side_effect=lambda _:nullcontext();multi._choice_timings={}
        n1=SimpleNamespace(is_template=lambda:True,get_template_node=lambda:multi,
            get_nodes=lambda:[SimpleNamespace(get_device=lambda:torch.device('cuda:0'))])
        body=SimpleNamespace(get_nodes=lambda:[SimpleNamespace(op='call_method',target='to_dtype')])
        n2=SimpleNamespace(is_template=lambda:False,get_device=lambda:torch.device('cuda:0'),get_nodes=lambda:[SimpleNamespace(_body=body)])
        s=Mock();s.benchmark_fused_nodes.return_value=(.05,'pointwise.py')
        with config.patch({'multi_kernel_hints':[]}),patch('torch._inductor.codecache.PyCodeCache.load'):
            for value in (.2,0.,-1.,float('nan'),float('inf')):
                s.benchmark_codegened_module.side_effect=[(.05,'pointwise.py')]+[(value,'candidate.py')]*3
                self.assertFalse(benchmark_full_k_epilogue(s,n1,n2,[]))
            body.get_nodes=lambda:[SimpleNamespace(op='call_method',target='sigmoid')]
            self.assertIsNone(benchmark_full_k_epilogue(s,n1,n2,[]))
        multi.finalize_as_triton_caller.assert_not_called()
        self.assertEqual(multi._choice_timings,{})

    def test_full_k_epilogue_invalid_measurements_are_retried_and_evicted(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        from triton.experimental.graph_fusion._p800_gemm_candidates import _valid_epilogue_timing
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'kernel.py';source.write_text('')
            cache=source.with_suffix('.kernel_perf');values=iter([-4.,float('nan'),.12])
            def measure(module,device):
                self.assertFalse(cache.exists())
                value=next(values);cache.write_text(str(value));return value,str(source)
            scheduler=SimpleNamespace(benchmark_codegened_module=measure);record={}
            with patch('torch._inductor.codecache.cache_dir',return_value=directory):
                value,_=_valid_epilogue_timing(scheduler,SimpleNamespace(__file__=str(source)),None,record)
            self.assertEqual(value,.12);self.assertEqual(float(cache.read_text()),.12)
            self.assertEqual(record['invalid_measurements'],['-4.0','nan'])

    def test_fixed_resource_graph_is_not_eliminated_by_inner_tensor_timing(self):
        from unittest.mock import patch
        from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
        from triton.experimental.graph_fusion._model_inductor import inductor_backend
        mode=FakeTensorMode()
        value=FakeTensor(mode,torch.empty(4,device='meta'),torch.device('cuda',0))
        audit=[];prepared=lambda x:x
        with patch('torch._inductor.compile_fx.compile_fx',return_value=prepared), \
             patch('torch._inductor.lowering.make_fallback'), \
             patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800',return_value=True), \
             patch('triton.experimental.graph_fusion._model_inductor._SelectGraph',side_effect=AssertionError('inner selection')):
            result=inductor_backend(tolerance=dict(atol=.003,rtol=.003),environment_key='resource',audit=audit,
                resource_policy='sdnn',graph_choice='inductor_p800_lm2048')(fx.symbolic_trace(torch.nn.Identity()),(value,))
        self.assertIs(result,prepared)
        self.assertEqual(audit[0]['state'],'awaiting_complete_model_validation')
        self.assertTrue(audit[0]['requires_original_fp32_model_validation'])

    def test_explicit_cluster_search_prunes_only_standalone_2k_schedules(self):
        from triton.experimental.graph_fusion._p800_subgraph_schedule import schedule_scope
        for mode in ('auto', 'global'):
            with self.subTest(mode=mode), schedule_scope(mode):
                self._check_pruned_schedules(mode)

    def _check_pruned_schedules(self, mode):
        from unittest.mock import patch
        from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
        from triton.experimental.graph_fusion._model_inductor import inductor_backend

        class Model(torch.nn.Module):
            def forward(self, x):
                return F.layer_norm(x + x, (64,))

        x = FakeTensor(FakeTensorMode(), torch.empty(2, 64, device="meta"), torch.device("cuda", 0))
        graph = fx.symbolic_trace(Model())
        # Both x+x and its layer norm preserve the input shape and layout.
        # Real Dynamo graphs annotate these intermediates for the auto row matcher.
        for node in graph.graph.nodes:
            if node.op in ('placeholder', 'call_function'):
                node.meta['example_value'] = x
        audit = []

        def packed(graph, inputs):
            return copy.deepcopy(graph), inputs, [], [dict(kind='packed_test')]

        with patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda graph, *a, **kw: graph.forward), \
             patch('triton.experimental.graph_fusion._p800_route_cache.route_file', return_value=None), \
             patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
             patch('triton.experimental.graph_fusion._p800_row_fusion._on_p800', return_value=True), \
             patch('triton.experimental.graph_fusion._p800_row_fusion.toolchain_available', return_value=True), \
             patch('triton.experimental.graph_fusion._p800_model_layernorm._on_p800', return_value=True), \
             patch('triton.experimental.graph_fusion._p800_model_layernorm.toolchain_available', return_value=True), \
             patch('triton.experimental.graph_fusion._p800_broadcast_tiles.toolchain_available', return_value=True), \
             patch('triton.experimental.graph_fusion._p800_model_gemm.packed_weight_candidate', side_effect=packed), \
             patch('triton.experimental.graph_fusion._model_inductor._SelectGraph',
                   side_effect=lambda candidates, *args, **kwargs: candidates):
            candidates = inductor_backend(tolerance=dict(atol=.0003, rtol=.0003),
                                          environment_key='prune-2k', audit=audit, resource_policy='cluster')(graph, (x,))
            requested = ('inductor_p800_lm_sdk_norm' if mode == 'auto' else 'inductor_p800_lm') + '_packed_gemm2048'
            limited_audit = []
            limited = inductor_backend(tolerance={'atol': .0003, 'rtol': .0003}, environment_key='test-subset',
                                       audit=limited_audit, candidate_names=[requested])(graph, (x,))
            self.assertEqual(set(limited), {requested}, limited_audit[0]['rejected'])
            self.assertEqual(limited_audit[0]['compiled_candidates'], [requested])
            self.assertEqual(limited_audit[0]['candidate_regions'][requested][-1]['kind'], 'packed_test')

        bases = ['inductor_p800_lm']
        if mode == 'auto':
            bases.append('inductor_p800_lm_sdk_norm')
        else:
            # Global leaves this row for post-AOT fusion. Both base FX graphs are identical.
            self.assertNotIn('inductor_p800_lm_sdk_norm', candidates)
        for base in bases:
            self.assertIn(base, candidates)
            self.assertNotIn(base + '2048', candidates)
            self.assertNotIn(base + '2048', audit[0]['graph_cleanup'])
            self.assertNotIn(base + '2048', audit[0]['candidate_regions'])
            self.assertIn(base + '_packed_gemm2048', candidates)
            self.assertEqual(audit[0]['candidate_regions'][base + '_packed_gemm2048'][-1]['kind'], 'packed_test')

    def test_sdnn_resource_eligibility_keeps_extent_masks_and_memory_layout(self):
        from triton.experimental.graph_fusion._p800_model_schedule import sdnn_pointwise_eligibility
        source='''
@triton_heuristics.fixed_config(config={'XBLOCK':32768})
@triton.jit
def generated(in_ptr0,out_ptr0,xnumel,XBLOCK):
    xoffset=tl.program_id(0)*XBLOCK
    xindex=xoffset+tl.arange(0,XBLOCK)[:]
    xmask=xindex<xnumel
    x0=xindex
    a=tl.load(in_ptr0+x0,xmask).to(tl.float32)
    b=a*tl.sigmoid(a*1.702)
    tl.store(out_ptr0+x0,b,xmask)
'''
        signature={'in_ptr0':'*fp16','out_ptr0':'*fp16','xnumel':'i32'}
        self.assertTrue(sdnn_pointwise_eligibility(source,signature)[0])
        from torch._inductor.utils import Placeholder
        template=source.replace('def generated(', 'def '+str(Placeholder.KERNEL_NAME)+'(')
        self.assertTrue(sdnn_pointwise_eligibility(template,signature)[0])
        self.assertIn(str(Placeholder.KERNEL_NAME),template)
        for changed in (source.replace('x0=xindex','x0=xindex%1024'),
                        source.replace('in_ptr0+x0,xmask','in_ptr0+x0'),
                        source.replace('tl.store(out_ptr0+x0,b,xmask)','tl.store(out_ptr0+x0,b,a>0)'),
                        source.replace('tl.sigmoid','libdevice.unreviewed')):
            self.assertFalse(sdnn_pointwise_eligibility(changed,signature)[0])
        self.assertFalse(sdnn_pointwise_eligibility(source,dict(signature,in_ptr0='*i64'))[0])

    def test_sdnn_option_survives_deferred_compile_and_restores_global_compile(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import triton
        from triton.experimental.graph_fusion._p800_model_schedule import p800_sdnn_config
        fn=object();seen=[]
        binary=SimpleNamespace(metadata=SimpleNamespace(buffer_size_limit=512,is_sdnn=True,effective_resource_kind='sdnn'))
        def compile(source,**kwargs):
            seen.append(kwargs['options']);return binary
        def fixed_config(**kwargs):
            self.assertEqual(kwargs['config']['XBLOCK'],131072)
            def decorate(function):
                return SimpleNamespace(_precompile_config=lambda:triton.compile(SimpleNamespace(fn=function),options={}))
            return decorate
        with patch('triton.compile',compile),patch('torch._inductor.runtime.triton_heuristics.fixed_config',fixed_config):
            tuner=p800_sdnn_config(config={'XBLOCK':32768},triton_meta={})(fn)
            self.assertEqual(seen,[])
            self.assertIs(tuner._precompile_config(),binary)
            self.assertEqual(seen,[dict(resource_kind='sdnn',buffer_size_limit=512)])
            self.assertIs(triton.compile,compile)

    def test_pointwise_buffers_include_all_live_reads(self):
        from triton.experimental.graph_fusion._p800_model_schedule import _sdnn_pointwise_block
        for dtype, n, expect in (('*fp32', 3, 131072), ('*fp32', 4, 65536), ('*bf16', 4, 65536),
                                 ('*fp16', 4, 131072), ('*fp16', 7, 65536), ('*fp32', 8, 32768)):
            signature = {f'p{i}': dtype for i in range(n + 1)}
            self.assertEqual(_sdnn_pointwise_block(signature, {}), expect)
            self.assertEqual(_sdnn_pointwise_block({'p': dtype}, {'num_load': n}), expect)
        self.assertEqual(_sdnn_pointwise_block({'p': '*fp16', 'q': '*fp32'}, {'num_load': 4}), 65536)

    def test_legacy_kl3_resource_still_requires_binary_evidence(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import triton
        from triton.experimental.graph_fusion._p800_model_schedule import p800_cluster_config, p800_sdnn_config

        fn = object()
        binary = SimpleNamespace()
        def decorate(function):
            return SimpleNamespace(_precompile_config=lambda: triton.compile(SimpleNamespace(fn=function)))
        with patch('triton.compile', return_value=binary), patch(
                'torch._inductor.runtime.triton_heuristics.fixed_config', return_value=decorate):
            for sdnn, config in ((False, p800_cluster_config), (True, p800_sdnn_config)):
                tuner = config(config={'XBLOCK': 1024}, triton_meta={})(fn)
                kind, other = ('sdnn', 'cluster') if sdnn else ('cluster', 'sdnn')
                fields = dict(buffer_size_limit=512, arch=3, is_sdnn=sdnn)
                for options in ({}, {'resource_kind': 'auto', 'effective_resource_kind': kind}):
                    binary.metadata = SimpleNamespace(**dict(fields, **options))
                    self.assertIs(tuner._precompile_config(), binary)
                for options in ({'is_sdnn': not sdnn}, {'is_sdnn': int(sdnn)}, {'is_sdnn': None},
                                {'arch': 2}, {'resource_kind': 'auto'}, {'resource_kind': kind},
                                {'effective_resource_kind': None}, {'effective_resource_kind': other},
                                {'resource_kind': other, 'effective_resource_kind': kind}):
                    binary.metadata = SimpleNamespace(**dict(fields, **options))
                    with self.subTest(kind=kind, options=options), self.assertRaisesRegex(RuntimeError, 'resource'):
                        tuner._precompile_config()

    def test_original_dtype_candidates_use_scoped_schedule_only_on_p800(self):
        from unittest.mock import patch
        from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
        from torch._inductor.virtualized import V
        from torch._inductor.codegen.triton import TritonKernel
        from triton.experimental.graph_fusion._model_inductor import inductor_backend
        mode = FakeTensorMode()
        fake = FakeTensor(mode, torch.empty(4, device='meta', dtype=torch.float16),
                          torch.device('cuda', 0))
        cpu = torch.empty(4, dtype=torch.float16)
        for policy in ('preserve_operator', 'fuse_fp32_internals'):
            for value, detected, expected in ((fake, True, True), (fake, False, False),
                                               (cpu, True, False)):
                with self.subTest(policy=policy, device=value.device, p800=detected):
                    gm = fx.symbolic_trace(torch.nn.Identity())
                    audit, observed = [], []
                    before, body = V.choices, TritonKernel.codegen_body
                    prepared = lambda x: x
                    def compile_candidate(graph, inputs, **kwargs):
                        observed.append(V.choices is not before)
                        self.assertEqual(inputs, (value,))
                        return prepared
                    with patch('torch._inductor.compile_fx.compile_fx', compile_candidate), \
                            patch('torch._inductor.lowering.make_fallback') as fallback, \
                            patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800',
                                  return_value=detected):
                        result = inductor_backend(tolerance=dict(atol=.003, rtol=.003),
                            environment_key='schedule-dispatch', audit=audit,
                            precision_policy=policy)(gm, (value,))
                    indexed_writes = {torch.ops.aten.index_put.default, torch.ops.aten.index_put_.default}
                    registered = {call.args[0] for call in fallback.call_args_list
                                  if call.kwargs.get('override_decomp')}
                    self.assertEqual(registered & indexed_writes, indexed_writes if expected else set())
                    self.assertEqual(observed, [expected])
                    self.assertIs(result, prepared)
                    self.assertIs(V.choices, before)
                    self.assertIs(TritonKernel.codegen_body, body)
                    self.assertEqual(audit[0]['pointwise_schedule'], 'p800_lm' if expected else 'default')
                    self.assertTrue(audit[0]['requires_original_fp32_model_validation'])
                    self.assertEqual(audit[0]['state'], 'awaiting_complete_model_validation')

    def test_original_dtype_compile_failure_restores_schedule_and_keeps_native_candidate(self):
        from unittest.mock import patch
        from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
        from torch._inductor.virtualized import V
        from torch._inductor.codegen.triton import TritonKernel
        from triton.experimental.graph_fusion._model_inductor import inductor_backend
        mode = FakeTensorMode()
        value = FakeTensor(mode, torch.empty(4, device='meta', dtype=torch.float16),
                           torch.device('cuda', 0))
        for policy in ('preserve_operator', 'fuse_fp32_internals'):
            with self.subTest(policy=policy):
                before, body = V.choices, TritonKernel.codegen_body
                audit, observed = [], []
                def fail_compile(*args, **kwargs):
                    observed.append(V.choices is not before)
                    raise RuntimeError('controlled compile failure')
                with patch('torch._inductor.compile_fx.compile_fx', fail_compile), \
                        patch('torch._inductor.lowering.make_fallback'), \
                        patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800',
                              return_value=True):
                    result = inductor_backend(tolerance=dict(atol=.003, rtol=.003),
                        environment_key='schedule-failure', audit=audit,
                        precision_policy=policy)(fx.symbolic_trace(torch.nn.Identity()), (value,))
                self.assertEqual(observed, [True])
                self.assertIs(result(value), value)
                self.assertIs(V.choices, before)
                self.assertIs(TritonKernel.codegen_body, body)
                self.assertEqual(audit[0]['route'], 'original')
                self.assertIn('controlled compile failure', audit[0]['rejected'][0]['error'])

    def test_grouped_projection_complete_outputs_and_versioned_weights(self):
        from triton.experimental.graph_fusion._p800_model_gemm import grouped_projection_candidate, GroupedProjectionPack
        class Model(torch.nn.Module):
            def forward(self, x, w1, w2, w3, b1, b2, b3):
                q=torch.ops.aten.linear.default(x,w1,b1);k=torch.ops.aten.linear.default(x,w2,b2);v=torch.ops.aten.linear.default(x,w3,b3)
                q=q.view(2,7,3,4).transpose(1,2)
                k=k.view(2,7,3,4).transpose(1,2)
                v=v.view(2,7,3,4).transpose(1,2)
                return q.sin()+k.cos(),v.sigmoid(),x
        x=torch.randn(2,7,16)
        params=[torch.nn.Parameter(torch.randn(*shape),requires_grad=False)
                for shape in [(12,16)]*3+[(12,)]*3]
        original=Model();gm=trace(original,(x,*params));before=gm.code
        candidate=grouped_projection_candidate(gm,(x,*params))
        self.assertIsNotNone(candidate)
        body,examples,groups,records=candidate
        packed=GroupedProjectionPack(body.forward,groups)
        for fresh in (x,x+1):
            torch.testing.assert_close(packed(fresh,*params),original(fresh,*params))
        saved={key:value[2] for key,value in packed.entries.items()}
        params[1].add_(.25);params[5].sub_(.5)
        torch.testing.assert_close(packed(x,*params),original(x,*params))
        self.assertTrue(all(value[2] is not saved[key] for key,value in packed.entries.items()))
        self.assertEqual(gm.code,before)
        self.assertEqual(len(records),1)
        self.assertTrue(all(v[2].dtype==torch.float32 for v in packed.entries.values()))

    def test_grouped_projection_preserves_unused_result_mask_mutation(self):
        from triton.experimental.graph_fusion._p800_model_gemm import grouped_projection_candidate, GroupedProjectionPack
        class Model(torch.nn.Module):
            def forward(self, x, w1, w2, w3):
                mask = torch.ones_like(x[:, :, 0])
                mask.masked_fill_(mask > 0, 0)
                q = torch.ops.aten.linear.default(x, w1).view(2, 7, 3, 4).transpose(1, 2)
                k = torch.ops.aten.linear.default(x, w2).view(2, 7, 3, 4).transpose(1, 2)
                v = torch.ops.aten.linear.default(x, w3).view(2, 7, 3, 4).transpose(1, 2)
                return q + k + v + mask[:, None, :, None]
        x = torch.randn(2, 7, 16)
        params = [torch.nn.Parameter(torch.randn(12, 16), requires_grad=False) for _ in range(3)]
        model = Model()
        graph, examples, groups, records = grouped_projection_candidate(trace(model, (x, *params)), (x, *params))
        self.assertTrue(any(n.op == 'call_method' and n.target == 'masked_fill_' for n in graph.graph.nodes))
        torch.testing.assert_close(GroupedProjectionPack(graph.forward, groups)(x, *params), model(x, *params))

    def test_grouped_projection_keeps_shared_weights_and_public_layout(self):
        from triton.experimental.graph_fusion._p800_model_gemm import grouped_projection_candidate
        class Model(torch.nn.Module):
            def forward(self,x,w1,w2):return torch.ops.aten.linear.default(x,w1),torch.ops.aten.linear.default(x,w2)
        x=torch.randn(3,16);w1=torch.nn.Parameter(torch.randn(12,16),requires_grad=False)
        w2=torch.nn.Parameter(torch.randn(12,16),requires_grad=False)
        gm=trace(Model(),(x,w1,w2))
        self.assertIsNone(grouped_projection_candidate(gm,(x,w1,w2)))
        class Shared(torch.nn.Module):
            def forward(self,x,w1,w2):return torch.ops.aten.linear.default(x,w1).sin()+torch.ops.aten.linear.default(x,w1).cos()+w2.sum()
        gm=trace(Shared(),(x,w1,w2))
        self.assertIsNone(grouped_projection_candidate(gm,(x,w1,w2)))

    def test_split_addmm_restores_lowering_and_preserves_other_semantics(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from torch._inductor.lowering import lowerings
        from torch._inductor.kernel import mm as _mm_registration
        from triton.experimental.graph_fusion._p800_model_schedule import _split_fp32_addmm
        op=torch.ops.aten.addmm.default;mm=torch.ops.aten.mm.default
        fp32=SimpleNamespace(get_dtype=lambda:torch.float32)
        half=SimpleNamespace(get_dtype=lambda:torch.float16)
        original=lambda *a,**kw:('original',kw)
        with patch.dict(lowerings,{op:original,mm:lambda *a:'product'}), \
                patch('triton.experimental.graph_fusion._p800_model_schedule._add_bias_to_product',
                      side_effect=lambda a,b:('sum',a,b)):
            with self.assertRaisesRegex(RuntimeError,'restore'):
                with _split_fp32_addmm(True):
                    self.assertEqual(lowerings[op](fp32,fp32,fp32),('sum','product',fp32))
                    for args,kwargs in [((half,half,half),{}),((fp32,fp32,fp32),{'beta':0}),
                                        ((fp32,fp32,fp32),{'alpha':.5})]:
                        self.assertEqual(lowerings[op](*args,**kwargs)[0],'original')
                    raise RuntimeError('restore')
            self.assertIs(lowerings[op],original)

    def test_packed_contraction_preserves_bias_outputs_and_fresh_inputs(self):
        from triton.experimental.graph_fusion._p800_model_gemm import packed_weight_candidate, pack_column_major
        class Model(torch.nn.Module):
            def forward(self, x, w, b):
                y = torch.ops.aten.linear.default(x, w, b)
                return y, y.sigmoid(), x
        x = torch.randn(8,512,512)
        w = torch.nn.Parameter(torch.randn(128,512),requires_grad=False)
        b = torch.randn(128)
        gm = trace(Model(), (x,w,b))
        candidate=packed_weight_candidate(gm,(x,w,b))
        self.assertIsNotNone(candidate)
        gm,examples,indices,records=candidate
        self.assertEqual(indices,[1]);self.assertEqual(len(records),1)
        self.assertEqual(examples[1].stride(),(1,128))
        for args in ((x,w,b),(x+1,w*.5,b-2)):
            packed=(args[0],pack_column_major(args[1]),args[2])
            torch.testing.assert_close(gm(*packed),Model()(*args),atol=1e-4,rtol=1e-4)
            self.assertEqual(gm(*args)[2].data_ptr(),args[0].data_ptr())
            self.assertTrue(gm(*args)[0].is_contiguous())
            self.assertEqual(gm(*args)[0].view(-1).numel(),8*512*128)

    def test_backend_retune_requires_forwarding_proof(self):
        from types import SimpleNamespace
        from triton.experimental.graph_fusion._p800_model_schedule import _validate_buffer_option
        for actual in (16,512,1024,2048):
            binary=SimpleNamespace(metadata=SimpleNamespace(buffer_size_limit=actual))
            with self.assertRaisesRegex(RuntimeError,'not applied'):
                _validate_buffer_option(binary,2048,[])
            result=_validate_buffer_option(binary,2048,[binary])
            self.assertEqual(result['actual'],actual)
            self.assertEqual(result['retuned'],actual!=2048)
            self.assertEqual(_validate_buffer_option(binary,2048,[]),result)
        for actual in (None,0,8,1000,4096,True):
            binary=SimpleNamespace(metadata=SimpleNamespace(buffer_size_limit=actual))
            with self.assertRaisesRegex(RuntimeError,'retuned legally'):
                _validate_buffer_option(binary,2048,[binary])

    def test_packed_contraction_keeps_other_dtypes_and_small_shapes(self):
        from triton.experimental.graph_fusion._p800_model_gemm import packed_weight_candidate
        class Model(torch.nn.Module):
            def forward(self, x, w):return torch.ops.aten.linear.default(x,w)
        for dtype in (torch.float16,torch.bfloat16,torch.float32):
            x=torch.randn(32,64).to(dtype);w=torch.randn(16,64).to(dtype)
            gm=trace(Model(),(x,w));before=gm.code
            self.assertIsNone(packed_weight_candidate(gm,(x,w)))
            self.assertEqual(gm.code,before)

    def test_native_column_major_changes_only_private_frozen_weight_layout(self):
        from triton.experimental.graph_fusion._operator_precision import _linear
        from triton.experimental.graph_fusion._p800_model_gemm import (
            column_major_weight_sites, pack_column_major, packed_weight_candidate,
        )
        class Projection(torch.nn.Module):
            def forward(self, x, weight, bias):
                return torch.ops.flagtree_p800.precision_linear.default(x, weight, bias)

        inputs = (torch.randn(4096, 512), torch.nn.Parameter(torch.randn(128, 512), requires_grad=False),
                  torch.randn(128))
        graph = trace(Projection(), inputs)
        self.assertFalse(column_major_weight_sites(graph, inputs))
        sites = column_major_weight_sites(graph, inputs, include_native=True)
        self.assertEqual(len(sites), 1)
        self.assertEqual((sites[0]['original_stride'], sites[0]['packed_stride']), ((512, 1), (1, 128)))
        packed, examples, indices, _ = packed_weight_candidate(graph, inputs, include_native=True)
        self.assertEqual(indices, [1])
        self.assertEqual(examples[1].stride(), (1, 128))
        self.assertEqual([n.target for n in packed.graph.nodes if n.op == 'call_function'], [_linear._opoverload])
        x, w, b = inputs
        torch.testing.assert_close(packed(x, pack_column_major(w), b), graph(x, w, b), rtol=0.0003, atol=0.0003)
        self.assertFalse(column_major_weight_sites(graph, (x, torch.nn.Parameter(w), b), include_native=True))
        # An observable use of the same weight prevents changing its strides.
        output = next(n for n in graph.graph.nodes if n.op == 'output')
        parameter = next(n for n in graph.graph.nodes if n.op == 'placeholder' and n.name == 'weight')
        output.args = ((output.args[0], parameter),)
        self.assertFalse(column_major_weight_sites(graph, inputs, include_native=True))

    def test_weight_layout_cache_invalidates_without_caching_activations(self):
        from triton.experimental.graph_fusion._model_inductor import _ParameterPack
        from triton.experimental.graph_fusion._p800_model_gemm import pack_column_major
        x=torch.randn(3,8);w=torch.nn.Parameter(torch.randn(16,8),requires_grad=False)
        pack=_ParameterPack(lambda a,b:a@b.t(),[1],transform=pack_column_major)
        torch.testing.assert_close(pack(x,w),x@w.t())
        saved=pack.entries[1][2]
        self.assertEqual(saved.stride(),(1,16));self.assertEqual(saved.dtype,torch.float32)
        torch.testing.assert_close(saved,w,atol=0,rtol=0)
        torch.testing.assert_close(pack(x+1,w),(x+1)@w.t())
        self.assertIs(pack.entries[1][2],saved)
        w.copy_(w+2)
        torch.testing.assert_close(pack(x,w),x@w.t())
        self.assertIsNot(pack.entries[1][2],saved)

    def test_aot_boxed_return_and_fx_tuple_match(self):
        from triton.experimental.graph_fusion._model_inductor import _compare
        x=torch.randn(4)
        _compare([x], (x,), dict(atol=0,rtol=0))
        with self.assertRaises(AssertionError):
            _compare([x,x], (x,), dict(atol=0,rtol=0))

    def test_dual_output_broadcast_fp32_internal_and_final_dtype(self):
        class Model(torch.nn.Module):
            def forward(self,a,b):
                z=a+b
                return F.layer_norm(z,(64,)),z
        for dtype in (torch.float32,torch.float16,torch.bfloat16):
            args=(torch.randn(2,3,64).to(dtype),torch.randn(1,3,64).to(dtype))
            gm=trace(Model(),args)
            records=expose_fp32_patterns(gm)
            self.assertEqual(records[0]['outputs'],2)
            self.assertTrue(records[0]['broadcast'])
            out,residual=gm(*args)
            total=args[0].float()+args[1].float()
            torch.testing.assert_close(residual,total.to(dtype),atol=0,rtol=0)
            torch.testing.assert_close(out,F.layer_norm(total,(64,)).to(dtype),atol=0,rtol=0)
            self.assertEqual(out.dtype,dtype)

    def test_quick_gelu_does_not_narrow_intermediates(self):
        class Model(torch.nn.Module):
            def forward(self,x):return x*torch.sigmoid(1.702*x)
        for dtype in (torch.float32,torch.float16,torch.bfloat16):
            x=torch.linspace(-9,9,1024).to(dtype)
            gm=trace(Model(),(x,));records=expose_fp32_patterns(gm)
            self.assertEqual(len(records),1)
            expected=(x.float()*torch.sigmoid(1.702*x.float())).to(dtype)
            torch.testing.assert_close(gm(x),expected,atol=0,rtol=0)

    def test_mutation_order_unchanged(self):
        class Model(torch.nn.Module):
            def forward(self,a,b):
                z=a+b
                a.mul_(2)
                return F.layer_norm(z,(64,)),a
        args=(torch.randn(2,64).half(),torch.randn(2,64).half())
        gm=trace(Model(),tuple(x.clone() for x in args));before=gm.code
        self.assertEqual(expose_fp32_patterns(gm),[])
        self.assertEqual(gm.code,before)

    def test_other_sigmoid_constants_are_not_quick_gelu(self):
        class Model(torch.nn.Module):
            def forward(self,x):return x*torch.sigmoid(1.7*x)
        gm=trace(Model(),(torch.randn(4).half(),));before=gm.code
        self.assertEqual(expose_fp32_patterns(gm),[]);self.assertEqual(gm.code,before)

    def test_quick_gelu_preserves_inner_output_writes(self):
        class ScaleOutput(torch.nn.Module):
            def forward(self, x, out):
                return x * torch.sigmoid(torch.mul(x, 1.702, out=out)), out

        class SigmoidOutput(torch.nn.Module):
            def forward(self, x, out):
                return x * torch.sigmoid(1.702 * x, out=out), out

        for model in (ScaleOutput(), SigmoidOutput()):
            for dtype in (torch.float32, torch.float16, torch.bfloat16):
                for aliases_input in (False, True):
                    with self.subTest(model=type(model).__name__, dtype=dtype, aliases_input=aliases_input):
                        x = torch.linspace(-9, 9, 128).to(dtype)
                        out = x if aliases_input else torch.full_like(x, -123)
                        gm = trace(model, (x.clone(), out.clone()))
                        expose_fp32_patterns(gm)
                        ref_x = x.clone()
                        ref_out = ref_x if aliases_input else out.clone()
                        expected = model(ref_x, ref_out)
                        actual = gm(x, out)
                        for got, want in zip(actual, expected):
                            torch.testing.assert_close(got, want, atol=0, rtol=0)
                        torch.testing.assert_close(out, ref_out, atol=0, rtol=0)
                        torch.testing.assert_close(x, ref_x, atol=0, rtol=0)
                        self.assertEqual(actual[1].data_ptr(), out.data_ptr())

    def test_parameter_pack_invalidates_and_never_caches_input(self):
        from triton.experimental.graph_fusion._model_inductor import _ParameterPack
        w=torch.nn.Parameter(torch.randn(8).half(),requires_grad=False)
        pack=_ParameterPack(lambda x,p:x.float()+p,[1])
        x=torch.randn(8).half()
        torch.testing.assert_close(pack(x,w),x.float()+w.float(),atol=0,rtol=0)
        saved=pack.entries[1][2]
        pack(x+1,w);self.assertIs(pack.entries[1][2],saved)
        w.copy_(w+2)
        torch.testing.assert_close(pack(x,w),x.float()+w.float(),atol=0,rtol=0)
        self.assertIsNot(pack.entries[1][2],saved)
        w.data=torch.randn_like(w)
        torch.testing.assert_close(pack(x*2,w),x.float()*2+w.float(),atol=0,rtol=0)
        other=torch.nn.Parameter(torch.randn_like(w),requires_grad=False)
        torch.testing.assert_close(pack(x,other),x.float()+other.float(),atol=0,rtol=0)

    def test_whole_graph_fp32_candidate_preserves_final_dtype(self):
        from triton.experimental.graph_fusion._model_inductor import promote_whole_graph
        class Model(torch.nn.Module):
            def forward(self,a,b):return (a+b).sigmoid(),a+b
        a=torch.randn(2,8).half();b=torch.randn(2,8).half()
        gm=trace(Model(),(a,b));promote_whole_graph(gm)
        actual=gm(a,b)
        for value,want in zip(actual,((a.float()+b.float()).sigmoid(),a.float()+b.float())):
            self.assertEqual(value.dtype,torch.float16)
            torch.testing.assert_close(value,want.half(),atol=0,rtol=0)

    def test_promoted_attention_is_compared_with_the_original_fp32_candidate(self):
        from unittest.mock import patch
        from torch._subclasses.fake_tensor import FakeTensorMode
        from triton.experimental.graph_fusion import _p800_inductor_gelu
        from triton.experimental.graph_fusion._model_inductor import inductor_backend

        def attention(q, k, v, mask):
            scores = torch.matmul(q, k.transpose(-1, -2)) / 8.0
            return torch.matmul(F.softmax(scores + mask, dim=-1), v)

        names = ('inductor_f06_fp32', 'inductor_f06_fp32_attention')
        with FakeTensorMode():
            args = [torch.empty((2, 4, 41, 64), device='cuda', dtype=torch.float16) for _ in range(3)]
            args.append(torch.empty((2, 1, 1, 41), device='cuda', dtype=torch.float16))
            gm = trace(attention, args)
            audit = []
            backend = inductor_backend(tolerance={'atol': 3e-4, 'rtol': 3e-4}, audit=audit,
                                       environment_key='promoted-attention', candidate_names=names)
            with patch.object(_p800_inductor_gelu, '_on_p800', return_value=True), \
                    patch('torch._inductor.lowering.make_fallback'), \
                    patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda graph, *a, **kw: graph.forward):
                selected = backend(gm, args)
            self.assertEqual(set(selected.candidates), set(names))
            self.assertEqual(sum(r['kind'] == 'native_attention_scores' for r in
                                 audit[-1]['candidate_regions'][names[1]]), 1)
            for candidate in selected.candidates.values():
                output = candidate(*args)
                self.assertEqual(output.dtype, torch.float16)
                self.assertEqual(tuple(output.shape), (2, 4, 41, 64))

    def test_fp32_reference_promotes_explicit_dtype(self):
        class Model(torch.nn.Module):
            def forward(self,a):return (a.to(torch.float16)*1.702).sigmoid()
        x=torch.randn(512).half();gm=trace(Model(),(x,))
        reference=_fp32_reference(gm)
        torch.testing.assert_close(reference(x),(x.float()*1.702).sigmoid(),atol=0,rtol=0)

    def test_promoted_pool_projection_survives_region_pass(self):
        from triton.experimental.graph_fusion._model_inductor import promote_whole_graph, refresh_graph_metadata
        from triton.experimental.graph_fusion._p800_fp32_region import rewrite
        from torch.fx.passes.fake_tensor_prop import FakeTensorProp
        from torch._subclasses.fake_tensor import FakeTensorMode
        class Model(torch.nn.Module):
            def forward(self,x,mask,weight):
                pooled=(x*mask).sum(1)/mask.sum(1)
                return torch.ops.aten.linear.default(torch.cat([pooled],1),weight,None)
        for dtype in (torch.float16,torch.bfloat16):
            args=(torch.randn(2,5,8).to(dtype),torch.ones(2,5,1).to(dtype),torch.randn(8,8).to(dtype))
            gm=fx.symbolic_trace(Model())
            FakeTensorProp(gm,mode=FakeTensorMode(allow_non_fake_inputs=True)).propagate(*args)
            for node in gm.graph.nodes:
                if 'val' in node.meta:node.meta['example_value']=node.meta['val']
            with torch.no_grad():
                promote_whole_graph(gm,args)
                # This used to insert an FP16/BF16 cast before the FP32 weight.
                self.assertFalse(rewrite(gm.graph,native=True))
                actual=gm(*args)
                expected=Model()(*(x.float() for x in args)).to(dtype)
                torch.testing.assert_close(actual,expected,atol=0,rtol=0)
                # Packed parameters change placeholder metadata as well.
                packed=(args[0],args[1],args[2].float())
                refresh_graph_metadata(gm,packed)
                self.assertFalse(rewrite(gm.graph,native=True))
                torch.testing.assert_close(gm(*packed),expected,atol=0,rtol=0)
                changed=(args[0]+1,args[1],args[2]*2)
                torch.testing.assert_close(gm(*changed),Model()(*(x.float() for x in changed)).to(dtype),atol=0,rtol=0)

    def test_metadata_refresh_does_not_mutate_real_inputs_or_parameters(self):
        from triton.experimental.graph_fusion._model_inductor import refresh_graph_metadata
        class Model(torch.nn.Module):
            def __init__(self):
                super().__init__();self.register_buffer('offset',torch.ones(8))
            def forward(self,x):
                x.add_(self.offset)
                return x,x.shape[0]
        gm=fx.symbolic_trace(Model());x=torch.zeros(2,8);saved=x.clone()
        refresh_graph_metadata(gm,(x,))
        torch.testing.assert_close(x,saved,atol=0,rtol=0)
        torch.testing.assert_close(gm.offset,torch.ones(8),atol=0,rtol=0)

    def test_vendor_short_rows_and_transpose_preserve_masks_and_values(self):
        from triton.experimental.graph_fusion._p800_model_schedule import preserve_short_softmax, preserve_block_transpose
        class Model(torch.nn.Module):
            def forward(self,x):
                return F.softmax(x,dim=-1),x.transpose(1,2).contiguous()
        for n in (3,45,77,128):
            x=torch.randn(2,7,n)
            x[0,0,:]=float('-inf')
            x[0,1,0]=float('inf')
            x[0,2,-1]=float('nan')
            gm=trace(Model(),(x,))
            self.assertEqual(len(preserve_short_softmax(gm)),1)
            self.assertEqual(len(preserve_block_transpose(gm)),1)
            actual=gm(x)
            expected=Model()(x)
            torch.testing.assert_close(actual,expected,atol=0,rtol=0,equal_nan=True)
            self.assertTrue(actual[1].is_contiguous())
            self.assertNotEqual(actual[1].data_ptr(),x.data_ptr())
        class Other(torch.nn.Module):
            def forward(self,x):
                return F.softmax(x,dim=1,dtype=torch.float64)
        gm=trace(Other(),(torch.randn(2,3,45),))
        self.assertFalse(preserve_short_softmax(gm))

    def test_lm_options_cover_homogeneous_half_without_changing_mixed_conversions(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from torch._inductor.codegen.triton import TritonKernel
        from torch._inductor.virtualized import V
        from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
        original = V.choices
        with patch.object(TritonKernel,'codegen_body',return_value=None) as body:
            with self.assertRaisesRegex(RuntimeError,'restore'):
                with p800_lm_schedule(buffer_bytes=2048):
                    for signature, fixed, expected in [({'a':'*fp32','b':'*fp32'},True,2048),
                                                      ({'a':'*fp16','b':'*fp16'},True,2048),
                                                      ({'a':'*fp32','b':'*i64'},True,None),
                                                      ({'a':'*fp32','b':'*fp16'},True,None),
                                                      ({'a':'*fp32'},False,None)]:
                        kernel=SimpleNamespace(triton_meta={'signature':signature},fixed_config=fixed)
                        TritonKernel.codegen_body(kernel)
                        self.assertEqual(kernel.triton_meta.get('buffer_size_limit'),expected)
                    raise RuntimeError('restore')
            self.assertIs(TritonKernel.codegen_body,body)
        self.assertIs(V.choices,original)

    def test_half_tile_selected_before_mask_generation(self):
        from types import SimpleNamespace
        from torch._inductor.virtualized import V
        from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
        from unittest.mock import patch
        feature = SimpleNamespace(numel=98304, reduction_numel=1, buf_accesses=lambda: {'a': [], 'b': []})
        before = V.choices
        for dtypes, size, expected in [((torch.float16,torch.float16),2048,65536),
                                      ((torch.float16,torch.float16),1024,32768),
                                      ((torch.float16,torch.float32),2048,32768),
                                      ((torch.float32,torch.float32),2048,32768)]:
            graph = SimpleNamespace(sizevars=SimpleNamespace(size_hint=lambda x,**kw:x),
                get_dtype=lambda name:dict(zip(('a','b'),dtypes))[name])
            with V.set_graph_handler(graph), patch.object(before,'triton_kernel_kwargs',side_effect=lambda *args:args[-1]):
                with p800_lm_schedule(buffer_bytes=size):
                    result = V.choices.triton_kernel_kwargs(None,feature,None,{})
                    self.assertEqual(result['fixed_config']['XBLOCK'],expected)
        self.assertIs(V.choices,before)

    def test_fp32_packet_tile_matches_buffer_and_is_audited(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from torch._inductor.virtualized import V
        from torch._inductor.codegen.triton import TritonKernel
        from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
        feature=SimpleNamespace(numel=98305,reduction_numel=1,buf_accesses=lambda:{'a':[]})
        graph=SimpleNamespace(sizevars=SimpleNamespace(size_hint=lambda x,**kw:x),get_dtype=lambda _:torch.float32)
        before=V.choices
        with patch.object(TritonKernel,'codegen_body',return_value=None), V.set_graph_handler(graph), patch.object(before,'triton_kernel_kwargs',side_effect=lambda *a:a[-1]):
            for size in (512,1024,2048):
                audit=[]
                with p800_lm_schedule(buffer_bytes=size,buffer_audit=audit):
                    result=V.choices.triton_kernel_kwargs(None,feature,None,{})
                    self.assertEqual(result['fixed_config']['XBLOCK'],size*16)
                    kernel=SimpleNamespace(triton_meta={'signature':{'a':'*fp32'}},fixed_config=True)
                    TritonKernel.codegen_body(kernel)
                    self.assertEqual(audit,[dict(storage='float32',requested=size)])

    def test_fusion_benchmark_uses_execution_tile_before_mask_generation(self):
        from types import SimpleNamespace
        from unittest.mock import patch, Mock
        from torch._inductor.virtualized import V
        from torch._inductor.codegen.triton import TritonScheduling
        from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
        features = SimpleNamespace(numel=5908480, reduction_numel=1, buf_accesses=lambda: {'a': []})
        graph = SimpleNamespace(sizevars=SimpleNamespace(size_hint=lambda x, **kw: x), get_dtype=lambda _: torch.float32)
        node = SimpleNamespace(is_template=lambda: False, is_reduction=lambda: False, group=('cuda', (5908480, 1)))
        kernel = SimpleNamespace(codegen_kernel=lambda: 'verified schedule')
        constructor = Mock(return_value=kernel)
        scheduler = SimpleNamespace(generate_node_schedule=lambda *a: [node], select_tiling=lambda *a: {'x': 5908480},
            kernel_type=constructor, codegen_node_schedule_with_kernel=Mock())
        original = TritonScheduling.generate_kernel_code_from_nodes
        with V.set_graph_handler(graph), patch('torch._inductor.codegen.simd_kernel_features.SIMDKernelFeatures', return_value=features):
            with p800_lm_schedule(buffer_bytes=1024):
                source = TritonScheduling.generate_kernel_code_from_nodes(scheduler, [node], True)
                self.assertEqual(source, 'verified schedule')
                self.assertEqual(constructor.call_args.kwargs['fixed_config']['XBLOCK'], 16384)
                scheduler.codegen_node_schedule_with_kernel.assert_called_once_with([node], kernel)
        self.assertIs(TritonScheduling.generate_kernel_code_from_nodes, original)

    def test_half_candidates_keep_existing_fp32_buffer(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from torch._inductor.codegen.triton import TritonKernel
        from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
        with patch.object(TritonKernel,'codegen_body',return_value=None):
            for size in (512,1024,2048):
                with p800_lm_schedule(buffer_bytes=2048,fp16_buffer_bytes=size):
                    for dtype,want in [('fp16',size),('fp32',2048)]:
                        kernel=SimpleNamespace(triton_meta={'signature':{'a':'*'+dtype,'b':'*'+dtype}},fixed_config=True)
                        TritonKernel.codegen_body(kernel)
                        self.assertEqual(kernel.triton_meta['buffer_size_limit'],want)

    def test_short_softmax_preserves_explicit_output_and_aliases(self):
        from triton.experimental.graph_fusion._p800_model_schedule import preserve_short_softmax

        class Model(torch.nn.Module):
            def forward(self, x, out):
                value = torch.softmax(x, dim=-1, out=out)
                return value, out

        for width in (3, 45, 77, 128):
            x = torch.randn(2, 7, width)
            out = torch.full_like(x, -12345.)
            gm = trace(Model(), (x, out))
            preserve_short_softmax(gm)
            out.fill_(-12345.)
            value, alias = gm(x, out)
            torch.testing.assert_close(out, torch.softmax(x, dim=-1), atol=0, rtol=0)
            self.assertEqual(value.data_ptr(), out.data_ptr())
            self.assertEqual(alias.data_ptr(), out.data_ptr())

    def test_backend_buffer_option_survives_whitelist_and_restores_after_error(self):
        import triton
        from types import SimpleNamespace
        from unittest.mock import patch
        from triton.experimental.graph_fusion._p800_model_schedule import _compile_buffer_option
        fn=object()
        with patch.object(triton,'compile',side_effect=lambda source,**kwargs:kwargs) as original:
            with self.assertRaisesRegex(RuntimeError,'restore'):
                with _compile_buffer_option(fn,2048):
                    actual=triton.compile(SimpleNamespace(fn=fn),options={'debug':True})
                    self.assertEqual(actual['options'],{'debug':True,'buffer_size_limit':2048})
                    other=triton.compile(SimpleNamespace(fn=object()),options={'debug':True})
                    self.assertEqual(other['options'],{'debug':True})
                    raise RuntimeError('restore')
            self.assertIs(triton.compile,original)

    def test_pointwise_workaround_does_not_disable_reduction_choices(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from torch._inductor import config
        from torch._inductor.codegen.triton import TritonKernel
        from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
        with config.patch({'triton.autotune_pointwise': False}):
            with patch.object(TritonKernel,'codegen_kernel',lambda *a,**k: str(config.triton.autotune_pointwise)):
                with p800_lm_schedule():
                    for reduction in (False,True):
                        k=SimpleNamespace(inside_reduction=reduction,triton_meta={})
                        self.assertEqual(TritonKernel.codegen_kernel(k),str(reduction))
                        self.assertFalse(config.triton.autotune_pointwise)

    def test_vendor_norm_remains_eligible_for_fast_schedules_without_aliases(self):
        from triton.experimental.graph_fusion._p800_model_schedule import schedule_variants
        from triton.experimental.graph_fusion._p800_model_layernorm import preserve_unmatched_norms
        class Model(torch.nn.Module):
            def forward(self, x):
                y = F.layer_norm(x, (8,))
                return y * torch.sigmoid(1.702 * y)
        x = torch.randn(2, 8)
        fused = trace(Model(), (x,))
        vendor = copy.deepcopy(fused)
        self.assertEqual(preserve_unmatched_norms(vendor), 1)
        originals = (fused.code, vendor.code)
        variants = schedule_variants([('inductor_p800_lm', fused, []),
            ('inductor_p800_lm_sdk_norm', vendor, []), ('duplicate', copy.deepcopy(vendor), [])])
        self.assertEqual([x[0] for x in variants], ['inductor_p800_lm', 'inductor_p800_lm2048',
            'inductor_p800_lm_sdk_norm', 'inductor_p800_lm_sdk_norm2048'])
        for name, gm, regions in variants:
            torch.testing.assert_close(gm(x), Model()(x), atol=0, rtol=0)
            targets = [n.target for n in gm.graph.nodes if n.op == 'call_function']
            self.assertEqual(torch.ops.flagtree_p800.vendor_layernorm.default in targets, 'sdk_norm' in name)
        self.assertEqual((fused.code, vendor.code), originals)

    def test_final_conversion_keeps_dtype_layout_and_fresh_storage(self):
        from triton.experimental.graph_fusion._p800_model_layernorm import _final_cast
        x=torch.randn(7,13).t()
        x[0,0]=float('inf');x[1,0]=float('nan')
        for dtype in (torch.float16,torch.bfloat16):
            result=_final_cast(x,dtype)
            expected=x.to(dtype=dtype,copy=True)
            self.assertEqual(result.dtype,dtype)
            self.assertEqual(result.stride(),expected.stride())
            self.assertNotEqual(result.data_ptr(),x.data_ptr())
            torch.testing.assert_close(result,expected,atol=0,rtol=0,equal_nan=True)

    def test_sdnn_tensor_spans_are_conservative_and_reject_unknown_layouts(self):
        from types import SimpleNamespace
        from torch._inductor.codegen.common import TensorArg
        from triton.experimental.graph_fusion._p800_gemm_candidates import static_tensor_spans
        def node(size,stride,offset=0):
            return SimpleNamespace(get_size=lambda:size,get_stride=lambda:stride,
                                   get_layout=lambda:SimpleNamespace(offset=offset))
        args=[TensorArg('arg0','x',torch.float32),TensorArg('arg1','w',torch.float16)]
        nodes={'x':node((3,5),(8,1),2),'w':node((5,7),(1,5))}
        self.assertEqual(static_tensor_spans(args,nodes.get),(92,70))
        for bad in (node((3,5),(-5,1)),node((0,5),(5,1)),node((3,5),(5,1),-1),None):
            nodes['x']=bad
            self.assertEqual(static_tensor_spans(args,nodes.get),())
        self.assertEqual(static_tensor_spans([object()],nodes.get),())

    def test_sdnn_autotune_output_need_not_be_in_global_graph(self):
        from types import SimpleNamespace
        from torch._inductor.codegen.common import TensorArg
        from triton.experimental.graph_fusion._p800_gemm_candidates import template_tensor_spans
        output=SimpleNamespace(get_name=lambda:'buf_out',get_size=lambda:(7,11),
            get_stride=lambda:(11,1),get_layout=lambda:SimpleNamespace(offset=0))
        kernel=SimpleNamespace(input_nodes=[],output_node=output)
        def lookup(name):
            raise RuntimeError('Failed to find buffer matching name '+name)
        self.assertEqual(template_tensor_spans(kernel,[TensorArg('out','buf_out',torch.float32)],lookup),(308,))
        self.assertEqual(template_tensor_spans(kernel,[TensorArg('other','missing',torch.float32)],lookup),())
        larger=SimpleNamespace(get_name=lambda:'buf_out',get_size=lambda:(11,11),
            get_stride=lambda:(11,1),get_layout=lambda:SimpleNamespace(offset=0))
        kernel.input_nodes=[larger]
        self.assertEqual(template_tensor_spans(kernel,[TensorArg('out','buf_out',torch.float32)],lookup),(484,))

    def test_sdnn_bounds_reach_only_matching_deferred_compile(self):
        import triton
        from types import SimpleNamespace
        from unittest.mock import patch
        from triton.experimental.graph_fusion._p800_model_schedule import _compile_buffer_option
        fn=object();bounds=(4096,8192,2048)
        def compile(source,**kw):return kw
        with patch.object(triton,'compile',compile):
            with _compile_buffer_option(fn,512,sdnn_tensor_bytes=bounds):
                result=triton.compile(SimpleNamespace(fn=fn),options={'debug':True})
                self.assertEqual(result['options']['xpu_sdnn_tensor_bytes'],bounds)
                other=triton.compile(SimpleNamespace(fn=object()),options={'debug':True})
                self.assertEqual(other['options'],{'debug':True})
            self.assertIs(triton.compile,compile)

    def test_sdnn_deferred_compile_binding_can_cross_process_boundary(self):
        import pickle
        from functools import partial
        from types import SimpleNamespace
        from triton.experimental.graph_fusion._p800_gemm_candidates import _precompile_sdnn_config
        tuner=SimpleNamespace(triton_meta={'xpu_sdnn_tensor_bytes':(2048,4096)})
        tuner._precompile_config=partial(_precompile_sdnn_config,tuner)
        restored=pickle.loads(pickle.dumps(tuner))
        self.assertIs(restored._precompile_config.func,_precompile_sdnn_config)
        self.assertIs(restored._precompile_config.args[0],restored)

    def test_sdnn_template_imports_preserve_decorator_indentation(self):
        import ast
        from pathlib import Path
        from triton.experimental.graph_fusion._p800_gemm_candidates import _sdnn_template_source
        original = '\n            @triton_heuristics.template(\n                triton_meta={},\n            )\n            @triton.jit\n'
        for text in (original, __import__('textwrap').dedent(original)):
            source = _sdnn_template_source(text, (64,128), Path(__file__))
            module = ast.parse(source + 'def kernel(x, y):\n    return x + y\n')
            self.assertEqual(len(module.body[-1].decorator_list),2)
            self.assertIn("'xpu_sdnn_tensor_bytes': (64, 128)",source)

    def test_backend_options_do_not_wait_for_parent_graph_lock(self):
        import threading
        import triton
        from types import SimpleNamespace
        from unittest.mock import patch
        from torch._dynamo.convert_frame import compile_lock
        from triton.experimental.graph_fusion._p800_model_schedule import _compile_buffer_option
        done=threading.Event();errors=[];results=[];fn=object()
        def worker():
            try:
                with _compile_buffer_option(fn,512,sdnn_tensor_bytes=(64,128)):
                    results.append(triton.compile(SimpleNamespace(fn=fn)))
            except BaseException as exc:errors.append(exc)
            finally:done.set()
        with patch.object(triton,'compile',lambda source,**kw:kw) as original:
            with compile_lock:
                t=threading.Thread(target=worker);t.start()
                finished=done.wait(5)
            t.join(5)
            self.assertTrue(finished,'worker waited for parent compile_lock')
            self.assertFalse(errors)
            self.assertEqual(results[0]['options']['xpu_sdnn_tensor_bytes'],(64,128))
            self.assertIs(triton.compile,original)

    def test_backend_options_do_not_leak_to_unrelated_compile_thread(self):
        import threading
        import triton
        from types import SimpleNamespace
        from unittest.mock import patch
        from triton.experimental.graph_fusion._p800_model_schedule import _compile_buffer_option
        fn=object();seen=[]
        with patch.object(triton,'compile',lambda source,**kw:kw):
            with _compile_buffer_option(fn,512,sdnn_tensor_bytes=(64,128)):
                t=threading.Thread(target=lambda:seen.append(triton.compile(SimpleNamespace(fn=fn))))
                t.start();t.join(5)
                self.assertFalse(t.is_alive())
                self.assertEqual(seen,[{}])


if __name__=='__main__':unittest.main()


def test_dropout_replay_requires_a_deterministic_nonmutating_call():
    from triton.experimental.graph_fusion._model_inductor import _fp16_replay_safe

    def safe(target, *args, **kwargs):
        graph = fx.Graph()
        x = graph.placeholder('x')
        graph.output(graph.call_function(target, (x, *args), kwargs))
        return _fp16_replay_safe(graph)

    dropout = torch.ops.aten.dropout.default
    for op in (dropout, torch.dropout, F.dropout):
        assert safe(op, 0., True)
        assert safe(op, 1., True)
        assert safe(op, .3, False)
        assert not safe(op, .3, True)
    assert safe(dropout, p=.5, train=False)
    assert safe(F.dropout, p=0.)
    assert not safe(F.dropout, p=0., inplace=True)
    assert not safe(F.dropout, .2, True, False, p=0.)
    assert not safe(dropout, p=-1., train=True)
    assert not safe(torch.ops.aten.native_dropout.default, 0., True)
    assert not _fp16_replay_safe(fx.symbolic_trace(lambda x: F.dropout(x, 0.) + torch.rand_like(x)).graph)


def test_grouped_linear_binds_named_weights_and_crosses_only_pure_calls():
    from triton.experimental.graph_fusion._p800_model_gemm import grouped_projection_candidate, GroupedProjectionPack

    def fn(x, q, k, v, a, b, c):
        query = _trace_linear(input=x, weight=q, bias=a)
        side = F.relu(torch.add(input=x, other=1.), False)
        key = _trace_linear(x, weight=k, bias=b)
        value = _trace_linear(input=x, weight=v, bias=c)

        def heads(y):
            return y.view(2, 7, 2, 6).transpose(1, 2)

        return heads(query) + heads(key), heads(value) * .5, side

    args = (torch.randn(2, 7, 16), *(torch.nn.Parameter(torch.randn(*s), requires_grad=False)
            for s in [(12, 16)] * 3 + [(12,)] * 3))
    gm = trace(fn, args)
    body, _, groups, _ = grouped_projection_candidate(gm, args)
    assert groups == [(1, 2, 3), (4, 5, 6)]
    packed = GroupedProjectionPack(body.forward, groups)
    for i in (1, 5):
        args[i].add_(.125)
        torch.testing.assert_close(packed(*args), fn(*args))
    relu = next(n for n in gm.graph.nodes if n.target is F.relu)
    relu.args = (relu.args[0], True)
    assert grouped_projection_candidate(gm, args) is None
    relu.args = (relu.args[0], False)
    add = relu.args[0]
    add.kwargs = dict(add.kwargs, out=add.kwargs['input'])
    assert grouped_projection_candidate(gm, args) is None


def test_grouped_projection_rechecks_public_strides_before_selection():
    from triton.experimental.graph_fusion._model_inductor import _SelectGraph

    def original(x):
        return x.t().contiguous()

    def packed(x):
        return x.clone().t()

    record = dict(validation_reference='eager', rejected=[],
                  candidate_regions={'original': [], 'packed': [dict(kind='fp32_grouped_projections')]})
    fn = _SelectGraph(dict(original=original, packed=packed), original, dict(atol=.0003, rtol=.0003),
                      record, preferred_valid='packed')
    with torch.no_grad():
        x = torch.randn(3, 4)
        torch.testing.assert_close(fn(x), original(x), check_stride=True)
    assert record['route'] == 'original'
    assert 'stride' in record['rejected'][0]['error']
