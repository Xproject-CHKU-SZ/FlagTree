"""P800 whole-graph replay must preserve Inductor's wrapper semantics."""
import inspect
import types
from unittest.mock import patch

import pytest
import torch

from triton.experimental.graph_fusion import _p800_wrapper_launch as whole


def test_whole_graph_requires_constant_launch_suffix_and_discarded_results():
    def sites(*calls):
        return whole._sites('def call(args):\n    ' + '\n    '.join(calls))

    valid = 'triton_k.run(a, b, out, 123, stream=s)'
    assert sites(valid, valid.replace('out', 'alias')) == {'triton_k': (3, (123,))}
    for other in ('return ' + valid, 'fn = triton_k', 'global workspace', valid.replace('123', 'True'),
                  valid.replace('123', '124'), valid.replace('123', 'n + 1'), valid.replace('stream=s', '**kwargs'),
                  valid.replace('a, b, ', ''), valid.replace('stream=s', 'stream=get_stream()')):
        assert not sites(valid, other)
    assert sites(valid, 'triton_b.run(x, stream=s)') == {'triton_k': (3, (123,))}


def test_wrapper_preserves_scheduler_and_unknown_results():
    with (patch.object(whole, '_install') as install, patch('torch._inductor.compile_fx.compile_fx') as compiler):
        schedule = object()
        assert whole.whole_graph_compiler(compiler)('graph', [1], inner_compile=schedule) is compiler.return_value
        compiler.assert_called_once_with('graph', [1], inner_compile=schedule)
        install.assert_not_called()


def test_cached_inference_wrapper_only():
    from torch._inductor.output_code import CompiledFxGraph
    from functools import wraps

    def layer(compiled_fn, module, name):
        def fn(*args):
            return compiled_fn(*args)

        fn.__module__, fn.__qualname__ = module, name
        return fn

    graph = object.__new__(CompiledFxGraph)
    graph.compiled_fn_runner = None
    graph.fx_kwargs = {'is_inference': True, 'is_backward': False}
    run = layer(graph, 'torch._functorch._aot_autograd.runtime_wrappers', '_create_runtime_wrapper.<locals>.runtime_wrapper')
    body = layer(run, 'torch._functorch.aot_autograd', 'aot_module_simplified.<locals>.forward')

    @wraps(body)
    def cached(*args):
        return body(*args)

    compile_graph = whole.whole_graph_compiler(lambda gm, xs: cached)
    with patch.object(whole, '_install', side_effect=RuntimeError('missing source')) as install:
        assert compile_graph(None, []) is cached
        graph.fx_kwargs['is_backward'] = True
        assert compile_graph(None, []) is cached
        graph.fx_kwargs = {'is_inference': False}
        assert compile_graph(None, []) is cached
        install.assert_called_once_with(graph)


@pytest.mark.parametrize('method', [False, True])
def test_private_wrapper_preserves_alignment_and_global_tuner(method):
    from torch._inductor.runtime.triton_heuristics import CachingAutotuner
    from torch._inductor.utils import align_inputs_from_check_idxs
    from triton.experimental.graph_fusion import _resource_codegen

    source = """def call(args):
    a, b = args
    args.clear()
    stream = 42
    triton_k.run(a, b, 8, stream=stream)
    return (a,)
"""
    module = types.ModuleType('inductor_test')
    if method:
        source = 'class Runner:\n' + '\n'.join('    ' + s for s in source.replace('call(args)', 'call(self, args)').splitlines())
    exec(source, vars(module))
    if method:
        module.call = module.Runner().call
    tuner = object.__new__(CachingAutotuner)
    module.triton_k = tuner
    orig = align_inputs_from_check_idxs(module.call, [0], {0})
    graph = types.SimpleNamespace(current_callable=orig, source_code=source)
    with patch.object(_resource_codegen, '_bound_module', return_value=module):
        whole._install(graph)
    assert module.triton_k is tuner and graph.current_callable is not orig
    assert inspect.unwrap(graph.current_callable) is orig
    calls = []

    def run(a, b, n, *, stream):
        assert a.data_ptr() % 16 == 0
        calls.append((n, stream))
        a.add_(b)

    tuner.run = run
    x = torch.zeros(9)[1:]
    inputs = [x, torch.ones(8)]
    graph.current_callable(inputs)
    assert not inputs and calls == [(8, 42)]
    torch.testing.assert_close(x, torch.ones(8))
    assert module.triton_k is tuner and tuner.run is run


def test_preallocated_slots_never_use_the_allocating_fallback():
    from triton.experimental.graph_fusion._p800_bound_launch import _pack_launch

    def unexpected(*args):
        pytest.fail('unverified launcher called')

    assert _pack_launch(unexpected, (1, 1, 1, None, 42, (), None, None, None), (None,) * 2, (9, 10),
                        (None, None), None, (), None, None, output_count=0) is None


def test_p800_inductor_writes_preallocated_outputs_once():
    from triton.experimental.graph_fusion import _model_inductor, _p800_generated, _resource_codegen

    if (_resource_codegen.baidu_target() or {}).get('arch') != 3:
        pytest.skip('requires P800')
    exports, packets, hits = [], [], []
    resolve = _p800_generated._packet_for_buffers

    def bind(launcher, binary, nargs, constants):
        exports.append(hasattr(binary.run.launch.__self__, '_dense_launch_abi'))
        state = resolve(launcher, binary, nargs, constants)
        if not state:
            return None
        packet, *rest = state
        packets.append((packet, nargs))

        def issued(*args):
            out = packet(*args)
            hits.append((args[-1], out))
            return out

        return issued, *rest

    def fn(x, b):
        return x + b, x - b

    x, b = [torch.randn(32, 64, device='cuda') for _ in range(2)]
    with torch.no_grad(), patch.object(_p800_generated, '_packet_for_buffers', bind):
        compiled = _model_inductor.compile_native_inductor(torch.fx.symbolic_trace(fn), (x, b), on_p800=True,
                                                           direct_launch=True)
        a, prev = compiled(x, b)
        assert exports
        hits.clear()
        stream = torch.cuda.Stream()
        stream.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(stream):
            y = x + 1
            left, right = compiled(y, b)
        stream.synchronize()
        for actual, expected in zip((a, prev, left, right), (*fn(x, b), *fn(y, b))):
            torch.testing.assert_close(actual, expected)
        if not all(exports):
            assert not hits and not packets
            return
        assert hits and all(s == stream.cuda_stream and ok is True for s, ok in hits)
        for packet, n in packets:
            # These calls must fail closed before issuing any kernel.
            assert packet(*([x] * n)) is None
            assert packet(*([x] * n), object()) is None
            assert packet(torch.empty(2049, device='cuda')[1:], *([x] * (n - 1)), 0) is None
            assert packet(object(), *([x] * (n - 1)), 0) is None
            assert packet(torch.empty_like(x, device='cpu'), *([x] * (n - 1)), 0) is None
        hits.clear()
        with patch.object(torch.autograd.profiler, '_is_profiler_enabled', True):
            compiled(x, b)
        assert not hits
