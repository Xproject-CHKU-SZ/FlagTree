"""Scoped tensor-method dispatch after normal preprocessing. All weights retain their selected dtype."""
from collections import Counter
from contextlib import contextmanager, ExitStack
import ctypes
import hashlib
import math
import time
from unittest.mock import patch
import torch
from torch.fx.experimental import _config as shape_config
from input_leaves import feature_leaves
from model_search import backend
from tensor_entry import tensor_root, Evidence
from shape_binding import methods, make_binding
from attention_mask import shared_masks
from bucket_policy import VENDOR, group
from ft_runtime import _current


def catalog(dtype):
    from triton.experimental.graph_fusion import _model_inductor as ind
    # Higher-cost fixed projection candidates may be used only where this
    # geometry repeats. Never lower them once per distinct sequence length.
    routes = ['residual_rows','preserve_operator','inductor_row_boundary',
              'ft/inductor_native','inductor_native']
    if dtype == 'float32':
        routes += ['fixed/inductor_p800_tuned','fixed/inductor_p800_subgraph_layout']
    elif dtype == 'float16':
        routes += ['fixed/'+ind.FP16_ENGINE_ROUTE]
    else:
        raise ValueError('Unsupported input precision')
    return routes


def geometry(entry, args, kwargs):
    for t in feature_leaves((args, kwargs)):
        if not isinstance(t, torch.Tensor):
            continue
        if entry == 'encode_images' and t.ndim == 4:
            return tuple(t.shape)
        if entry != 'encode_images' and t.ndim == 2 and t.dtype in (torch.int32, torch.int64):
            return tuple(t.shape)
    raise ValueError("No token IDs or image tensor at the published model boundary")


def identify(entry, args, kwargs, hot):
    shape = geometry(entry, args, kwargs)
    token = group(entry, shape)
    if shape in hot.get(entry, ()):
        token += '/exact-' + 'x'.join(map(str, shape))
    return token, shape


def lower(name, state, tol, log, notes):
    policy = name.removeprefix('fixed/')
    if policy == 'residual_rows':
        from residual_rows import rewrite
        def rows(gm, examples):
            module, sites = rewrite(gm)
            log.append(dict(route='F06/residual_rows', sites=sites))
            return module.forward
        return rows
    if name.startswith('fixed/') and policy == 'inductor_p800_tuned':
        # The original F06 integration enabled the linear epilogue only
        # under its own public-output validation scope. Keep that restriction.
        from triton.experimental.graph_fusion import _model_inductor as ind
        from triton.experimental.graph_fusion._p800_attention_route import allow_gelu_epilogue, allow_linear_epilogue
        core = ind.inductor_backend(tolerance=tol, audit=log, environment_key=name,
            precision_policy='fuse_fp32_internals', resource_policy='cluster',
            precision_options=dict(linear_schedule='inductor', pointwise_policy='generated',
                                   matmul_policy='tuned', pointwise_buffer_bytes=2048, require_compiled=True))
        def call(gm, examples):
            t = allow_gelu_epilogue.set(True)
            u = allow_linear_epilogue.set(True)
            try:
                return core(gm, examples)
            finally:
                allow_linear_epilogue.reset(u)
                allow_gelu_epilogue.reset(t)
    else:
        call = backend(policy, state, tol, log, name, notes)
    def compile_graph(gm, examples):
        if policy == 'preserve_operator':
            from metadata_shapes import hoist_expand_sizes
            gm = hoist_expand_sizes(gm,notes.setdefault('expand_sizes',[]))
        with shared_masks(notes.setdefault('shared_masks', [])):
            return call(gm, examples)
    return compile_graph


@contextmanager
def projection_scope():
    """Keep the original epilogue and attention options active during deferred compilation."""
    from triton.experimental.graph_fusion import _p800_attention_route as route
    from triton.experimental.graph_fusion._p800_gemm_candidates import public_matrix_choice
    options=[(route._validation,'public'),(route.allow_gelu_epilogue,True),
             (route.allow_linear_epilogue,True),(public_matrix_choice,())]
    tokens=[(flag,flag.set(value)) for flag,value in options]
    try:
        yield
    finally:
        for flag,token in reversed(tokens):
            flag.reset(token)


class Bank:
    def __init__(self, data, vendor, tol, profiler):
        self.adapter = data['adapter']
        self.vendor = vendor
        self.state = data['state']
        self.tol = tol
        self.prof = profiler
        self.hot = {}
        self.routines = {}
        self.stats = {}
        self.public = {}

    def prepare(self, entry, route, *, compiler=None, fullgraph=False):
        if (entry, route) in self.routines:
            return self.routines[entry, route]
        audit, notes, boundary = [], dict(rope_writes=0), {}
        proof = Evidence(self.prof)
        lower_graph = (compiler if compiler is not None
                       else lower(route, self.state, self.tol, audit, notes))
        graph = proof.instrument(lower_graph, entry, audit)
        bind, _ = make_binding(self.adapter, entry, graph, boundary, tensor_root,
                               fixed=route.startswith('fixed/'), fullgraph=fullgraph)
        funcs = bind.tensor_methods
        # Fixed graph schedules must see the actual SDPA op. Symbolic
        # captures use the operator's own rank, head and dropout guards.
        if not route.startswith('fixed/') and not (
                __import__('os').getenv('F06_COMPLETE_IR') == '1'
                and route in ('symbolic/f06_ir', 'symbolic/f06_ir_alternate')):
            from vendor_sdpa import bind_attention
            funcs = {k:bind_attention(v, boundary[entry]) for k,v in funcs.items()}
        self.stats[entry+'|'+route] = dict(audit=audit, graphs=proof.graphs, boundary=boundary, notes=notes)
        self.routines[entry, route] = funcs, proof, boundary[entry]
        return funcs, proof, boundary[entry]

    @contextmanager
    def scope(self, entry, routes, event, *, observe=False, public=False):
        # Dispatch at the method receiving tensors. Vendor preprocessing,
        # tokenization, sorting, pooling, and downstream conversions stay live.
        model, names = methods(self.vendor, entry, tensor_root)
        if len(names) != 1:
            raise ValueError("A single raw tensor boundary is required per adapter entry")
        method = names[0]
        original = getattr(model, method)
        def dispatch(*args, **kwargs):
            if not public and event.get('group') is not None:
                raise ValueError("Multiple tensor calls for one scoring batch")
            key, shape = identify(entry, args, kwargs, self.hot)
            route = routes.get(key, VENDOR) if isinstance(routes, dict) else routes
            event.update(group=key, shape=shape, route=route)
            if public:
                event.setdefault('chunks', []).append(dict(group=key,shape=shape,route=route))
            if observe or route == VENDOR:
                return original(*args, **kwargs)
            if route.startswith('fixed/') and shape not in self.hot.get(entry, ()):
                raise ValueError('unseen fixed geometry')
            if route in ('bucket14', 'bucket14-sums', 'bucket14-accumulate'):
                return self.bucket(entry, method, event, *args, **kwargs)
            funcs, proof, metrics = self.prepare(entry, route)
            start = len(metrics['methods'][method]['builds'])
            proof.begin(entry, ())
            try:
                if route in ('fixed/inductor_p800_subgraph_layout','fixed/inductor_p800_tuned'):
                    with projection_scope():
                        result = funcs[method](*args, **kwargs)
                else:
                    result = funcs[method](*args, **kwargs)
                event['inside'] += proof.batch['inside']
                event['tuning'] += proof.batch.get('tuning',0)
                event['builds'] += len(metrics['methods'][method]['builds'])-start
                event['calls'] += sum(proof.batch['graphs'].values())
                if route.startswith('fixed/'):
                    event['subgraphs'] = sorted((i, n) for i, n in proof.batch['graphs'].items())
                return result
            finally:
                proof.batch=None
        with patch.object(model, method, dispatch):
            yield

    def run(self, entry, inputs, routes=None, *, observe=False, public=False):
        event = dict(entry=entry, inside=0, tuning=0, builds=0, calls=0, route=VENDOR)
        fn = getattr(self.vendor, entry)
        values = (ctypes.c_uint64*4)()
        sample = ctypes.create_string_buffer(160)
        with ExitStack() as stack:
            if routes is not None:
                stack.enter_context(self.scope(entry, routes, event, observe=observe, public=public))
            torch.cuda.synchronize()
            recording = getattr(self, "recording", False)
            if recording:
                self.prof.pr32_begin()
            try:
                start = time.perf_counter_ns()
                y = fn(inputs)
                torch.cuda.synchronize()
                event['ns'] = time.perf_counter_ns() - start
            finally:
                if recording:
                    self.prof.pr32_end(values, sample)
        if values[3]:
            raise RuntimeError("P800 failed launch, stop scoring")
        if routes is not None and 'group' not in event:
            raise ValueError("Missing tensor boundary for "+entry)
        if event['inside']+event['tuning']>values[1]:
            raise RuntimeError('Invalid profiler totals')
        event.update(instrumented=recording, submits=list(values), first_kernel=sample.value.decode(errors='replace'))
        return y, event


@contextmanager
def guards():
    with shape_config.patch(use_duck_shape=False), torch._dynamo.config.patch(
            assume_static_by_default=True, automatic_dynamic_shapes=False, specialize_float=True,
            specialize_int=True, fail_on_recompile_limit_hit=True):
        yield
