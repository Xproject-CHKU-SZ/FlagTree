"""Use KL3 packets for static Triton calls in an Inductor-owned inference wrapper.

Keep the wrapper's allocation, aliasing, mutation, alignment and stream code.
Only substitute the run attribute in a private copy of its global namespace.
"""
import ast
import inspect
import sys
import types

import torch
import triton


def _sites(source):
    """Prove that each reference is a discarded run with one fixed scalar suffix."""
    calls = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == 'call']
    if len(calls) != 1:
        return {}
    # A private namespace cannot reproduce writes back to module globals.
    if any(isinstance(n, ast.Global) for n in ast.walk(calls[0])):
        return {}
    seen, eligible = {}, {}
    for node in ast.walk(calls[0]):
        if isinstance(node, ast.Name) and node.id.startswith('triton_'):
            seen[node.id] = seen.get(node.id, 0) + 1
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        call = node.value
        fn = call.func
        if (not isinstance(fn, ast.Attribute) or fn.attr != 'run' or not isinstance(fn.value, ast.Name)
                or not fn.value.id.startswith('triton_') or len(call.keywords) != 1
                or call.keywords[0].arg != 'stream' or not isinstance(call.keywords[0].value, ast.Name)):
            continue
        n = 0
        while n < len(call.args) and isinstance(call.args[n], ast.Name):
            n += 1
        tail = call.args[n:]
        if n < 2 or any(not isinstance(x, ast.Constant) or type(x.value) is not int for x in tail):
            continue
        name = fn.value.id
        desc = n, tuple(x.value for x in tail)
        prev, count = eligible.get(name, (desc, 0))
        if desc == prev:
            eligible[name] = desc, count + 1
    return {k: desc for k, (desc, count) in eligible.items() if seen[k] == count}


class _Launch:
    def __init__(self, scope, name, tuner, nargs, constants):
        self.scope, self.name, self.tuner = scope, name, tuner
        self.nargs, self.constants = nargs, constants
        self.packet = None
        self.tried = False

    def bind(self):
        from torch._inductor.runtime.triton_heuristics import CachingAutotuner
        from triton import knobs
        from ._p800_generated import _packet_for_buffers
        tuner = self.tuner
        if (type(tuner) is not CachingAutotuner or len(tuner.launchers) != 1
                or getattr(tuner.run, '__func__', None) is not CachingAutotuner.run):
            return
        launcher, = tuner.launchers
        scope = getattr(launcher, '__globals__', {})
        binary = scope.get('bin')
        if binary is None:
            return
        packet = _packet_for_buffers(launcher, binary, self.nargs, self.constants)
        if packet is None:
            return
        self.launcher, self.binary, self.runtime = launcher, binary, knobs.runtime
        self.normal = CachingAutotuner.run
        self.entry = packet[2].launch

        def allocator(size, align, stream):
            return torch.empty(size, dtype=torch.int8, device=tuner.device_props.type)

        self.allocator = allocator
        self.enter, self.leave = scope.get('launch_enter_hook'), scope.get('launch_exit_hook')
        self.packet = packet

    def run(self, *args, stream):
        tuner = self.scope[self.name]
        if self.packet is None:
            # Native run performs any lazy compilation and autotuning first.
            result = tuner.run(*args, stream=stream)
            if tuner is self.tuner and not self.tried:
                self.tried = True
                try:
                    self.bind()
                except (AttributeError, ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError):
                    pass
            return result
        packed, code, runner, function, metadata = self.packet
        launcher, runtime = self.launcher, self.runtime
        scope = launcher.__globals__
        enter, leave = runtime.launch_enter_hook, runtime.launch_exit_hook
        if (tuner is not self.tuner or getattr(tuner.run, '__func__', None) is not self.normal
                or len(tuner.launchers) != 1 or tuner.launchers[0] is not launcher or launcher.store_cubin
                or tuner.triton_interpret or tuner.dump_launch_params or getattr(tuner, 'dump_launch_tensors', False)
                or tuner.inductor_meta.get('coordinate_descent_tuning', False)
                or sys.gettrace() or sys.getprofile() or torch.autograd._profiler_enabled()
                or torch.autograd.profiler._is_profiler_enabled
                or torch.jit.is_tracing() or torch._C._len_torch_dispatch_stack() or torch._C._is_torch_function_mode_enabled()
                or runtime.debug or getattr(runtime, 'disable_launch_fast_path', False)
                or triton.knobs.compilation.instrumentation_mode
                or getattr(enter, 'calls', enter)
                or getattr(leave, 'calls', leave)
                or (self.enter is not None and self.enter is not enter)
                or (self.leave is not None and self.leave is not leave)
                or launcher.__code__ is not code or scope.get('runner') is not runner
                or runner.launch is not self.entry
                or scope.get('bin') is not self.binary or scope.get('function') != function
                or scope.get('metadata') is not metadata or scope.get('launch_enter_hook') is not self.enter
                or scope.get('launch_exit_hook') is not self.leave
                or getattr(sys.modules.get(type(runner).__module__), '_PRINT_TRITON_FUNC', False)
                or args[self.nargs:] != self.constants):
            return tuner.run(*args, stream=stream)
        if hasattr(triton, 'set_allocator'):
            triton.set_allocator(self.allocator)
        if packed(*args[:self.nargs], stream) is None:
            return tuner.run(*args, stream=stream)


def _install(compiled):
    from torch._inductor.runtime.triton_heuristics import CachingAutotuner
    from torch._inductor.utils import align_inputs_from_check_idxs
    from ._resource_codegen import _bound_module
    original = compiled.current_callable
    module = _bound_module(compiled)
    method = module.call
    align = None
    if original is not method and original != method:
        if (not isinstance(original, types.FunctionType) or original.__module__ != 'torch._inductor.utils'
                or original.__qualname__ != 'align_inputs_from_check_idxs.<locals>.run'):
            return
        align = inspect.getclosurevars(original).nonlocals
        if (set(align) != {'model', 'inputs_to_check', 'mutated_input_idxs'} or align['model'] != method):
            return
    fn = method.__func__ if isinstance(method, types.MethodType) else method
    if not isinstance(fn, types.FunctionType) or fn.__globals__ is not vars(module):
        return
    sites = _sites(compiled.source_code)
    scope = dict(fn.__globals__)
    modified = False
    for name, (nargs, constants) in sites.items():
        tuner = scope.get(name)
        if type(tuner) is not CachingAutotuner:
            continue
        scope[name] = _Launch(fn.__globals__, name, tuner, nargs, constants)
        modified = True
    if not modified:
        return
    clone = types.FunctionType(fn.__code__, scope, fn.__name__, fn.__defaults__, fn.__closure__)
    clone.__kwdefaults__ = fn.__kwdefaults__
    body = types.MethodType(clone, method.__self__) if fn is not method else clone
    if align is not None:
        body = align_inputs_from_check_idxs(body, align['inputs_to_check'], align['mutated_input_idxs'])
    # Let Inductor evidence collection inspect the original module identity.
    (body.__func__ if isinstance(body, types.MethodType) else body).__wrapped__ = original
    compiled.current_callable = body


def _inference_graph(body):
    """Follow Torch 2.9's forward -> inference runtime -> CompiledFxGraph.

    On an AOTAutograd cache hit compile_fx does not call inner_compile. The
    final runtime wrapper holds the actual graph on both paths. Read only
    the compiled_fn cells, since unrelated cells can be empty.
    """
    from torch._inductor.output_code import CompiledFxGraph
    if not isinstance(body, types.FunctionType):
        return None
    fn = inspect.unwrap(body)
    for module, name in (
            ('torch._functorch.aot_autograd', 'aot_module_simplified.<locals>.forward'),
            ('torch._functorch._aot_autograd.runtime_wrappers', '_create_runtime_wrapper.<locals>.runtime_wrapper')):
        if not isinstance(fn, types.FunctionType) or fn.__module__ != module or fn.__qualname__ != name:
            return None
        cells = dict(zip(fn.__code__.co_freevars, fn.__closure__ or ()))
        fn = inspect.unwrap(cells['compiled_fn'].cell_contents)
    if type(fn) is CompiledFxGraph and fn.fx_kwargs.get('is_inference') and not fn.fx_kwargs.get('is_backward'):
        return fn
    return None


def whole_graph_compiler(compile_fx):
    """Preserve the chosen compiler, its options and the original outer callable."""
    def compile_graph(*args, **kwargs):
        body = compile_fx(*args, **kwargs)
        try:
            compiled = _inference_graph(body)
            if compiled is not None:
                _install(compiled)
        except (AttributeError, ImportError, KeyError, OSError, RuntimeError, SyntaxError, TypeError, ValueError):
            # Unrecognized runtime wrappers or source-less artifacts stay native.
            pass
        return body
    return compile_graph
