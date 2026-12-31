"""Guarded tensor methods. One binding per frozen trial, never per input length."""
import contextlib
import functools
import itertools
import time
import types

import torch
from torch.fx.experimental import _config as shape_config
from input_leaves import feature_leaves as tree_leaves


_serial = itertools.count()


def private_method(method):
    """A private Dynamo frame for each backend and entry, keeping self and closure."""
    if not isinstance(method, types.MethodType):
        raise ValueError("Expected a bound tensor method")
    f = method.__func__
    code = f.__code__.replace(co_name=f.__code__.co_name + "__f06_" + str(next(_serial)))
    fn = types.FunctionType(code, f.__globals__, f.__name__, f.__defaults__, f.__closure__)
    fn.__kwdefaults__ = f.__kwdefaults__
    fn.__annotations__ = f.__annotations__
    fn.__module__ = f.__module__
    fn.__qualname__ = f.__qualname__
    # Do not unwrap or skip user decorators, including autocast and no_grad.
    bound = types.MethodType(fn, method.__self__)
    # For an inherited torch.nn forward (e.g. Sequential), Dynamo would
    # insert external_utils.wrap_inline with the same frame for every route.
    # Use a private outer frame too, without changing the method or its hooks.
    from torch._dynamo import trace_rules
    if trace_rules.check(bound):
        def entry(*args, **kwargs):
            return bound(*args, **kwargs)
        entry.__code__ = entry.__code__.replace(co_name=f"entry__f06_{next(_serial)}")
        return entry
    return bound


def methods(adapter, entry, tensor_root):
    module = tensor_root(adapter) if entry == 'forward' else None
    if module is not None:
        return module, ('forward',)
    model = getattr(adapter, 'model', None)
    kind = type(adapter).__name__
    if kind in ('ImageTextModel', 'SiglipModel'):
        return model, {'forward': ('forward',), 'encode_texts': ('get_text_features',),
                       'encode_images': ('get_image_features',)}[entry]
    if kind == 'OpenClipModel':
        return model, {'forward': ('encode_image', 'encode_text'), 'encode_texts': ('encode_text',),
                       'encode_images': ('encode_image',)}[entry]
    raise ValueError('Unverified tensor boundary ' + kind + '.' + entry)


@contextlib.contextmanager
def input_axes(args, kwargs):
    # PyTorch 2.9 honors weak marks with dynamic=None. Freeze other axes such
    # as channel, width of a feature vector, and dimensions of model weights.
    # Do not pad or change identity, aliasing, strides, storage or device.
    original = {}
    geometry = []
    try:
        for t in tree_leaves((args, kwargs)):
            if not isinstance(t, torch.Tensor) or t.ndim == 0 or id(t) in original:
                continue
            axes = [0]
            if t.ndim in (2, 3) and t.dtype in (torch.int64, torch.int32, torch.bool, torch.int8,
                                           torch.int16, torch.uint8, torch.float16, torch.float32,
                                           torch.bfloat16):
                axes.append(1)
            geometry.append(list(t.shape))
            attr = '_dynamo_weak_dynamic_indices'
            saved = getattr(t, attr, None)
            original[id(t)] = (t, saved)
            if saved is not None:
                setattr(t, attr, set(saved))
            for axis in axes:
                if t.size(axis) > 1 and axis not in getattr(t, '_dynamo_static_indices', ()):
                    torch._dynamo.maybe_mark_dynamic(t, axis)
        yield geometry
    finally:
        for t, saved in original.values():
            if saved is None:
                if hasattr(t, '_dynamo_weak_dynamic_indices'):
                    del t._dynamo_weak_dynamic_indices
            else:
                t._dynamo_weak_dynamic_indices = saved


def trace_backend(lower, metrics):
    """Separately count backend builds, guard-induced specializations and calls."""
    def compile_graph(gm, examples):
        from torch._guards import TracingContext
        mode = getattr(TracingContext.try_get(), 'fake_mode', None)
        env = getattr(mode, 'shape_env', None)
        start = len(getattr(env, 'guards', ()))
        already = set(getattr(env, 'replacements', {}))
        row = dict(symbols=[str(v.node.expr) for v in examples if isinstance(v, torch.SymInt)],
                   nodes=len(gm.graph.nodes), executions=0)
        metrics['builds'].append(row)
        begin = time.perf_counter()
        try:
            fn = lower(gm, examples)
        finally:
            row['backend_seconds'] = round(time.perf_counter() - begin, 6)
            additions = getattr(env, 'guards', ())[start:]
            row['guards_added'] = len(additions)
            row['examples'] = [str(g.expr)[:180] for g in additions[:6]]
            row['substitutions'] = {str(k): str(v)[:180] for k, v in
                                    getattr(env, 'replacements', {}).items() if k not in already}
        def execute(*args, **kwargs):
            result = fn(*args, **kwargs)
            row['executions'] += 1
            return result
        if getattr(fn, '_boxed_call', False):
            execute._boxed_call = True
        return execute
    return compile_graph


def guarded(method, lower, metrics, *, fixed=False, fullgraph=False):
    compiled = torch.compile(private_method(method), backend=trace_backend(lower, metrics),
                             fullgraph=fullgraph, dynamic=False if fixed else None)
    @functools.wraps(method)
    def run(*args, **kwargs):
        start = len(metrics['builds'])
        before = sum(v['executions'] for v in metrics['builds'])
        scope = (contextlib.nullcontext([list(t.shape) for t in tree_leaves((args, kwargs))
                                          if isinstance(t, torch.Tensor)]) if fixed else input_axes(args, kwargs))
        with scope as shape:
            result = compiled(*args, **kwargs)
        metrics['calls'] += 1
        count = len(metrics['builds']) - start
        executed = sum(v['executions'] for v in metrics['builds']) - before
        if not executed:
            metrics['without_graph'] += 1
        elif not count:
            metrics['warm'] += 1
        if count:
            metrics['cold'].append(dict(call=metrics['calls'], shapes=shape, builds=count))
        return result
    return run


def make_binding(adapter, entry, backend, record, tensor_root, *, fixed=False, fullgraph=False):
    original = getattr(adapter, entry)
    model, names = methods(adapter, entry, tensor_root)
    if not isinstance(model, torch.nn.Module) or model.training:
        raise ValueError("Expected the frozen inference module")
    stats = record[entry] = dict(boundary='tensor', module=type(model).__qualname__,
                                 dynamic=not fixed, original_preprocessing=True, methods={})
    optimized = {}
    for name in names:
        metrics = stats['methods'][name] = dict(calls=0, warm=0, without_graph=0, builds=[], cold=[])
        optimized[name] = guarded(getattr(model, name), backend, metrics, fixed=fixed, fullgraph=fullgraph)

    @functools.wraps(original)
    def invoke(*args, **kwargs):
        with contextlib.ExitStack() as stack:
            # Don't couple two initially equal axes (e.g. B==S) across future
            # inputs. Only the input axes above are dynamic, not eps, defaults
            # or unrelated module state. Fail visibly on a real guard explosion.
            stack.enter_context(shape_config.patch(use_duck_shape=False))
            stack.enter_context(torch._dynamo.config.patch(
                assume_static_by_default=True, automatic_dynamic_shapes=False,
                specialize_float=True, specialize_int=True, fail_on_recompile_limit_hit=True))
            for name, method in optimized.items():
                if name in vars(model):
                    stack.callback(setattr, model, name, vars(model)[name])
                else:
                    stack.callback(delattr, model, name)
                setattr(model, name, method)
            return original(*args, **kwargs)
    # The model dispatcher can select a binding after the publisher has
    # tokenized the real request. Do not tokenize it again just for routing.
    invoke.tensor_methods = optimized
    return invoke, model
