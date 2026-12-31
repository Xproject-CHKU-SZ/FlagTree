"""Capture the adapter forward, or explicitly selected module entries, with Dynamo."""
from contextlib import ExitStack, contextmanager
import os
import time


def raw_fp32_reference_supported():
    """Only new wheels support validation before the reference's final rounding."""
    from inspect import signature
    from triton.experimental.graph_fusion._model_precision import compare_model_outputs
    return 'uncast_reference' in signature(compare_model_outputs).parameters


def certify_p800_fp32_reference(state, observed, on_p800):
    """Identify the pre-conversion eager execution that produced the public oracle."""
    import hashlib
    import json
    import torch

    evidence = state['native_fp32_candidate']
    checkpoint = state['checkpoint']
    device_dtypes = {device: counts for device, counts in observed.items()
                     if torch.device(device).type == 'cuda' and on_p800(torch.device(device))}
    if (not evidence.get('independent_weights') or not evidence.get('captured_before_half')
            or not checkpoint.get('revision') or checkpoint.get('model') != state['model']
            or 'input_manifest' not in state or not device_dtypes
            or any(set(counts) != {'torch.float32'} for counts in device_dtypes.values())
            or not any(evidence.get('fp32_device_operations', {}).get(device, 0) for device in device_dtypes)
            or any(torch.device(device).type != 'cpu' and device not in device_dtypes for device in observed)):
        raise ValueError('Independent original-revision P800 eager FP32 forward unavailable: '
                         f'observed floating dtypes by device {observed}')
    return dict(kind='p800_eager_fp32', public_outputs='all', uncast_reference=True,
                master_origin='original revision copied before candidate dtype conversion',
                model=checkpoint['model'], revision=checkpoint['revision'],
                loaded_parameter_dtypes=state.get('loaded_parameter_dtypes', {}),
                input_sha256=hashlib.sha256(json.dumps(state['input_manifest'], sort_keys=True,
                                                       separators=(',', ':')).encode()).hexdigest(),
                device_floating_dtypes=device_dtypes)


def validate_eager_fp32_outputs(output, reference, template, tolerance, records):
    """Preserve the adapter's public representation and compare against raw FP32."""
    import numpy as np
    import torch
    from torch.utils._pytree import tree_flatten, tree_map
    from triton.experimental.graph_fusion._model_precision import compare_model_outputs

    actual, structure = tree_flatten(output)
    expected, ref_structure = tree_flatten(reference)
    native, out_structure = tree_flatten(template)
    if structure != ref_structure or structure != out_structure:
        raise AssertionError('Complete public output structure differs')
    numpy_types = (np.ndarray, np.generic)
    for value, ref, contract in zip(actual, expected, native):
        if any(isinstance(x, numpy_types) for x in (value, ref, contract)):
            if not (type(value) is type(contract) and isinstance(ref, numpy_types)
                    and isinstance(contract, numpy_types) and value.shape == ref.shape == contract.shape
                    and value.dtype == contract.dtype):
                raise AssertionError('Public NumPy output representation differs')

    def as_tensor(value):
        return torch.from_numpy(np.asarray(value)) if isinstance(value, numpy_types) else value

    compare_model_outputs(tree_map(as_tensor, output), tree_map(as_tensor, reference), tolerance,
                          output_template=tree_map(as_tensor, template), records=records, uncast_reference=True)


@contextmanager
def observe_entries(roots):
    """Observe outermost calls even when an adapter calls children directly."""
    modules = {id(module): module for root in roots for module in root.modules()}
    entries = {}
    depth = 0

    def enter(module, args):
        nonlocal depth
        if depth == 0:
            entries.setdefault(id(module), module)
        depth += 1

    def leave(module, args, result):
        nonlocal depth
        depth -= 1

    with ExitStack() as cleanup:
        for module in modules.values():
            cleanup.callback(module.register_forward_pre_hook(enter).remove)
            cleanup.callback(module.register_forward_hook(leave, always_call=True).remove)
        yield entries


def observe_adapter_capture(adapter, inputs, cleanup, state):
    """Record real output layouts and keep host array conversion outside tensor graphs."""
    import numpy as np
    import torch
    from PIL import Image
    from torch.utils._pytree import tree_leaves
    from sdpa_layout_compat import calibrate_native_mha_layout, reviewed_p800_attention_runtime

    native_attention = state.get('dtype') in ('float16', 'float32')
    image_inputs = any(isinstance(item, (np.ndarray, Image.Image)) for item in tree_leaves(inputs))
    if not (native_attention or image_inputs) or not reviewed_p800_attention_runtime():
        return adapter.forward(inputs)
    record = state['p800_graph_capture'] = {'functional_attention_calls': 0}
    if image_inputs:
        cleanup.enter_context(torch._dynamo.config.patch(trace_numpy=False))
        record['trace_numpy'] = False
    if not native_attention:
        return adapter.forward(inputs)
    output, layout, restore = calibrate_native_mha_layout(lambda: adapter.forward(inputs), optional=True, capture=record)
    if restore is not None:
        cleanup.callback(restore)
        record['native_mha'] = layout
    return output


def split_output_allocations(graph_module, examples, lower, audit):
    """Materialize fresh output buffers outside candidate comparisons for layout-only graphs."""
    import copy
    import torch

    nodes = list(graph_module.graph.nodes)
    output = nodes[-1]
    if output.op != 'output' or type(output.args[0]) not in (tuple, list):
        return None
    outputs = output.args[0]
    positions = {}
    factories = {}
    for node in nodes[:-1]:
        if node.op == 'placeholder':
            continue
        if node.op == 'call_method' and node.target == 'contiguous' and len(node.args) == 1 and not node.kwargs:
            continue
        if not (node.op == 'call_function' and node.target is torch.empty and set(node.users) == {output}
                and not node.all_input_nodes and 'out' not in node.kwargs):
            return None
        # Explicit constant dtype/device keep allocations independent of ambient defaults.
        if not isinstance(node.kwargs.get('dtype'), torch.dtype) or node.kwargs.get('device') is None:
            return None
        if len(node.args) != 1 or not isinstance(node.args[0], (tuple, list)):
            return None
        if any(type(size) is not int or size < 0 for size in node.args[0]):
            return None
        factories[node] = (node.args, dict(node.kwargs))
    if not factories or not all(isinstance(node, torch.fx.Node) for node in outputs):
        return None
    initialized = []
    for index, node in enumerate(outputs):
        if node in factories:
            positions.setdefault(node, []).append(index)
        else:
            initialized.append(index)
    if not initialized or set(positions) != set(factories):
        return None

    data_graph = copy.deepcopy(graph_module)
    data_output = next(node for node in data_graph.graph.nodes if node.op == 'output')
    data_output.args = (tuple(data_output.args[0][i] for i in initialized),)
    data_graph.graph.eliminate_dead_code()
    data_graph.graph.lint()
    data_graph.recompile()
    audit_start = len(audit)
    compiled = lower(data_graph, examples)
    original_type = type(outputs)
    arity = len(outputs)
    layout = [(factories[node], slots) for node, slots in positions.items()]
    if len(audit) > audit_start:
        audit[-1]['output_allocations'] = dict(output_slots=[slots for _, slots in layout],
                                               validated_slots=initialized)

    def materialize(*args):
        values = compiled(*args)
        if not isinstance(values, (tuple, list)) or len(values) != len(initialized):
            raise RuntimeError('Compiled layout graph returned unexpected output arity')
        result = [None] * arity
        for index, value in zip(initialized, values):
            result[index] = value
        for (argspec, kwargs), slots in layout:
            buffer = torch.empty(*argspec, **kwargs)
            for index in slots:
                result[index] = buffer
        return original_type(result)

    return materialize


def separate_backend_allocations(backend, audit):
    import torch
    def compile_graph(graph, examples):
        if any(isinstance(x, torch.Tensor) and x.device.type == 'cuda' for x in examples):
            result = split_output_allocations(graph, examples, backend, audit)
            if result is not None:
                return result
        return backend(graph, examples)
    return compile_graph


def native_inductor_default(dtype):
    if dtype not in ('float16', 'float32'):
        return False
    from triton.experimental.graph_fusion import _model_inductor
    return hasattr(_model_inductor, 'native_inductor_backend')


def fixed_inductor_backend(tolerance, audit, environment_key, capture=None, *, native_candidates=False, policy=None):
    # Pinned scoring runners call this FP32 entry directly for separate towers.
    if policy is None and native_inductor_default('float32'):
        from triton.experimental.graph_fusion import _model_inductor
        if not hasattr(_model_inductor, 'guarded_layout_backend'):
            return _native_backend(audit, environment_key, capture)
        # A separately called tower has its own output boundary; validate the
        # available schedules there when the full-adapter oracle is unavailable.
        native_candidates = True
    import torch
    from torch._inductor.compile_fx import compile_fx
    from triton.experimental.graph_fusion._model_inductor import inductor_backend

    def prepare_tuned_graph(graph):
        if capture is not None:
            from siglip_attention_projection import expose_functional_attention
            graph, count = expose_functional_attention(graph)
            if count and not capture['functional_attention_calls']:
                print(f"F06 capture: native FP32 Linear boundary installed in {count} functional MHA node(s)", flush=True)
            capture['functional_attention_calls'] += count
        return graph

    if native_candidates:
        from triton.experimental.graph_fusion import _model_inductor
        lower = inductor_backend(tolerance=tolerance, audit=audit, environment_key=environment_key,
                                 candidate_names=getattr(_model_inductor, 'DEFAULT_P800_INDUCTOR_CANDIDATES',
                                                         ('inductor_native', 'inductor_p800_tuned')),
                                 _prepare_tuned_graph=prepare_tuned_graph)
    else:
        lower = inductor_backend(tolerance=tolerance, audit=audit, environment_key=environment_key,
            precision_policy='fuse_fp32_internals', resource_policy='cluster',
            precision_options=dict(linear_schedule='inductor', pointwise_policy='generated',
                                   matmul_policy='tuned', pointwise_buffer_bytes=2048, require_compiled=True))

    if policy == 'inductor_p800_row_producers':
        from triton.experimental.graph_fusion._model_inductor import guarded_row_backend
        lower = guarded_row_backend(tolerance=tolerance, environment_key=environment_key, audit=audit)
    elif policy == 'inductor_p800_subgraph_layout':
        from triton.experimental.graph_fusion._model_inductor import guarded_subgraph_backend
        lower = guarded_subgraph_backend(tolerance=tolerance, environment_key=environment_key, audit=audit)
    elif policy in ('inductor_p800_consumer_layout', 'inductor_p800_joint_projection'):
        from triton.experimental.graph_fusion._model_inductor import guarded_layout_backend
        lower = guarded_layout_backend(tolerance=tolerance, environment_key=environment_key,
                                       audit=audit, route=policy, fallback=lower)

    def backend(graph, examples):
        if any(isinstance(x, torch.Tensor) and x.device.type == 'cuda' for x in examples):
            separated = split_output_allocations(graph, examples, lower, audit)
            if separated is not None:
                return separated
            if not native_candidates:
                graph = prepare_tuned_graph(graph)
            if capture and capture.get('masked_efficient_layouts'):
                from sdpa_layout_compat import use_measured_efficient_layouts
                with use_measured_efficient_layouts(capture):
                    compiled = lower(graph, examples)
            else:
                compiled = lower(graph, examples)
            if not native_candidates:
                audit[-1]['state'] = 'compiled'
            return compiled
        compiled = compile_fx(graph, examples)
        audit.append(dict(state='compiled', route='inductor_cpu', p800_inputs=False))
        return compiled

    return backend


def _compile_scoring_tower(fn, compile_forward, *, backend, dynamic):
    """Keep raw text and image values out of Dynamo's tensor frame."""
    import hashlib
    import inspect
    import sys
    from functools import wraps

    if not inspect.ismethod(fn) or fn.__name__ not in ('encode_texts', 'encode_images'):
        return None
    module = sys.modules.get('x_benchmark.models.image_text')
    adapter = fn.__self__
    if module is None or type(adapter) not in (getattr(module, 'ImageTextModel', None),
                                               getattr(module, 'SiglipModel', None)):
        return None
    if fn.__func__ is not getattr(getattr(module, 'ImageTextModel', None), fn.__name__, None):
        return None
    # The external adapter is versioned independently. Preserve the normal
    # compilation path for unreviewed revisions and custom tower contracts.
    expected = {
        'encode_texts': '7916723c16d640c19ac02794d2d2bee5cd98e74343d96d02c552bc9391bcbad8',
        'encode_images': 'ad783c1a897dce890f961202238d5742d623a5d58f7763d4009b8b9d82664ff1',
    }
    try:
        actual = hashlib.sha256(inspect.getsource(fn.__func__).encode()).hexdigest()
    except (TypeError, OSError):
        return None
    if actual != expected[fn.__name__]:
        return None

    import torch

    if fn.__name__ == 'encode_texts':
        def features(inp):
            with torch.no_grad():
                value = module._unwrap_pooled_features(adapter.model.get_text_features(**inp))
            return module.l2_normalize(value)

        @wraps(fn)
        def run(texts):
            raw = adapter.processor(text=texts, **adapter._text_proc_kwargs())
            return compiled(module._to_device_aligned(raw, adapter.device, adapter.model))
    else:
        def features(inp):
            with torch.no_grad():
                value = module._unwrap_pooled_features(adapter.model.get_image_features(**inp))
            return module.l2_normalize(value)

        @wraps(fn)
        def run(images):
            raw = adapter.processor(images=images, return_tensors='pt')
            return compiled(module._to_device_aligned(raw, adapter.device, adapter.model))
    compiled = compile_forward(features, backend=backend, fullgraph=False, dynamic=dynamic)
    return run


def _compile_forward(fn, *, backend, dynamic=False, fullgraph=False):
    try:
        from triton.experimental.graph_fusion._p800_candidate_capture import compile_forward
    except ModuleNotFoundError as exc:
        if exc.name != 'triton.experimental.graph_fusion._p800_candidate_capture':
            raise
        import torch
        compile_forward = torch.compile
    if not fullgraph:
        tower = _compile_scoring_tower(fn, compile_forward, backend=backend, dynamic=dynamic)
        if tower is not None:
            return tower
    return compile_forward(fn, backend=backend, fullgraph=fullgraph, dynamic=dynamic)


def segmented_call(forward, entries, tolerance, audit, environment_key='f06-segmented-model', *,
                   backend=None, dynamic=False, capture=None):
    import torch
    from triton.experimental.graph_fusion._model_inductor import inductor_backend

    def entry_backend():
        if backend is not None:
            return backend
        lower = inductor_backend(tolerance=tolerance, environment_key=environment_key, audit=audit)
        if capture is None:
            return lower
        from siglip_attention_projection import expose_functional_attention
        def with_attention(graph, examples):
            graph, count = expose_functional_attention(graph)
            capture['functional_attention_calls'] += count
            return lower(graph, examples)
        return with_attention

    def compile_forward(fn):
        return _compile_forward(fn, backend=separate_backend_allocations(entry_backend(), audit),
                             fullgraph=False, dynamic=dynamic)

    return _compile_entries(forward, entries, compile_forward)


def _compile_entries(forward, entries, compile_forward):
    if entries is None:
        return compile_forward(forward)
    compiled = {module: compile_forward(module.forward) for module in entries.values()}

    def run(batch):
        with ExitStack() as restore:
            for module, optimized in compiled.items():
                if 'forward' in vars(module):
                    restore.callback(setattr, module, 'forward', module.forward)
                else:
                    restore.callback(delattr, module, 'forward')
                module.forward = optimized
            return forward(batch)

    return run


def _native_backend(audit, environment_key, capture, *, discover_fp16_islands=False, fp16_lm=False,
                    vendor_fp16_linear=False, vendor_fp16_gelu=False, vendor_fp16_norm=False, vendor_fp16_softmax=False, engine_schedule=False):
    from triton.experimental.graph_fusion._model_inductor import native_inductor_backend

    options = {'discover_fp16_islands': True} if discover_fp16_islands else {}
    if fp16_lm:
        options['fp16_lm'] = True
    if vendor_fp16_linear:
        options['vendor_fp16_linear'] = True
    if vendor_fp16_gelu:
        options['vendor_fp16_gelu'] = True
    if vendor_fp16_norm:
        options['vendor_fp16_norm'] = True
    if vendor_fp16_softmax:
        options['vendor_fp16_softmax'] = True
    if engine_schedule:
        options['engine_schedule'] = True
    lower = native_inductor_backend(audit=audit, environment_key=environment_key, **options)
    if not (capture and capture.get('masked_efficient_layouts')):
        return lower
    from sdpa_layout_compat import use_measured_efficient_layouts

    def backend(graph, examples):
        with use_measured_efficient_layouts(capture):
            return lower(graph, examples)
    return backend


def _native_segmented_call(adapter, entries, audit, environment_key, capture, dynamic, *,
                           share_fp16_capture=False, discover_fp16_islands=False, **options):
    import torch
    backend = _native_backend(audit, environment_key, capture, discover_fp16_islands=discover_fp16_islands, **options)

    def compile_forward(fn):
        # The FP16 native, vendor, and engine alternatives all capture the
        # original forward. Their distinct lowerings can reuse its shape guards.
        compile_entry = _compile_forward if share_fp16_capture else torch.compile
        return compile_entry(fn, backend=backend, fullgraph=False, dynamic=dynamic)

    return _compile_entries(adapter.forward, entries, compile_forward)


def prepared_processor_entry(adapter, backend, dynamic, record):
    """Compile the tensor model behind the common published image/text forward contract."""
    if not callable(getattr(adapter, 'processor', None)):
        return None
    from x_benchmark.models.image_text import ImageTextModel
    if (getattr(adapter.forward, '__func__', None) is not ImageTextModel.forward
            or getattr(adapter.model, 'training', True)):
        return None
    from tensor_pipeline import build_tensor_boundary, UnsupportedTensorBoundary
    try:
        from triton.experimental.graph_fusion._p800_encoder_io import compile_prepared_inference
    except ModuleNotFoundError as error:
        if error.name == 'triton.experimental.graph_fusion._p800_encoder_io':
            return None
        raise
    try:
        tensor_model, prepare, boundary = build_tensor_boundary(adapter)
    except UnsupportedTensorBoundary:
        return None
    if tensor_model is not adapter.model:
        return None
    record['prepared_model'] = dict(family=boundary['family'], scope=boundary['scope'],
                                    preprocessing='original processor and device transfers on every call')
    return compile_prepared_inference(tensor_model, prepare, backend, dynamic=dynamic)


def _select_segmented_path(adapter, entries, inputs, validate, tolerance, state, synchronize, *, dynamic=False, policy=None):
    name = 'inductor' if entries is None else 'segmented_inductor'
    audit = state['audit']
    record = state['segmented_execution'] = dict(fullgraph=False, dynamic=dynamic, entries=state['forward_entries'])
    started = time.perf_counter()
    environment_key = state.get('compile_settings', {}).get('segment_environment_key', 'f06-segmented-model')
    native = (native_inductor_default(state.get('dtype')) if policy is None else policy == 'inductor_native')
    vendor_gelu = policy == 'inductor_p800_vendor_fp16_gelu'
    vendor_linear = policy == 'inductor_p800_vendor_fp16_linear'
    vendor_norm = policy == 'inductor_p800_vendor_fp16_layernorm'
    vendor_softmax = policy == 'inductor_p800_vendor_fp16_softmax'
    engine_schedule = policy == 'inductor_p800_fp16_engine_schedule'
    combined = {}
    if policy:
        from triton.experimental.graph_fusion import _model_inductor
        combined = getattr(_model_inductor, 'FP16_SCHEDULE_ROUTES', {}).get(policy, {})
        if state.get('dtype') != 'float16' and (combined or vendor_linear or vendor_gelu or vendor_norm
                                                or vendor_softmax or engine_schedule):
            raise ValueError('Selected FP16 path requires a float16 candidate')
    precision_islands = policy == 'inductor_p800_fp32_islands'
    fp32_entry = not (native or precision_islands or policy == 'inductor_checked_outputs') and (entries is None or policy is not None) and state.get('dtype') == 'float32'
    native_candidates = False
    if fp32_entry and policy is None:
        from triton.experimental.graph_fusion import _model_inductor
        if hasattr(_model_inductor, 'compare_native_by_default'):
            native_candidates = _model_inductor.compare_native_by_default()
        else:
            native_candidates = (os.environ.get('FLAGTREE_P800_TILE_FUSION', 'auto') == 'auto'
                                 and hasattr(_model_inductor, 'compile_native_inductor'))
    record['fixed_schedule'] = fp32_entry and not native_candidates
    record['compare_native_inductor'] = native_candidates
    if native:
        record['candidate_policy'] = 'inductor_native'
    def build():
        if policy == 'inductor_p800_subgraph_layout':
            from triton.experimental.graph_fusion._p800_guard_combinations import begin_guard_attempt
            begin_guard_attempt()
        if native or vendor_linear or vendor_gelu or vendor_norm or vendor_softmax or engine_schedule or combined:
            options = dict(vendor_fp16_gelu=vendor_gelu, vendor_fp16_norm=vendor_norm,
                           engine_schedule=engine_schedule, vendor_fp16_softmax=vendor_softmax)
            if vendor_linear:
                options['vendor_fp16_linear'] = True
            options.update(combined)
            return _native_segmented_call(adapter, entries, audit, environment_key,
                                          state.get('p800_graph_capture'), dynamic,
                                          share_fp16_capture=state.get('dtype') == 'float16',
                                          discover_fp16_islands=state.get('discover_fp16_islands', False), **options)
        if precision_islands:
            from triton.experimental.graph_fusion._model_inductor import guarded_fp16_backend
            from inspect import signature
            import torch
            options = {}
            if 'public_fp32_validation' in signature(guarded_fp16_backend).parameters:
                ref = state.get('candidate_search_reference', {})
                options['public_fp32_validation'] = (ref.get('kind') == 'p800_eager_fp32'
                    and ref.get('uncast_reference') is True and ref.get('public_outputs') == 'all')
            lower = guarded_fp16_backend(tolerance=tolerance, audit=audit, environment_key=environment_key, **options)
            capture = state.get('p800_graph_capture')
            def backend(graph, examples):
                if capture and capture.get('masked_efficient_layouts'):
                    from sdpa_layout_compat import use_measured_efficient_layouts
                    with use_measured_efficient_layouts(capture):
                        return lower(graph, examples)
                return lower(graph, examples)
            def compile_forward(fn):
                return torch.compile(fn, backend=backend, fullgraph=False, dynamic=dynamic)
            return _compile_entries(adapter.forward, entries, compile_forward)
        backend = None
        if policy == 'inductor_checked_outputs':
            backend = checked_backend(tolerance,audit,environment_key,state['dtype'])
        if policy == 'inductor_fp16_residual':
            assert state['dtype'] == 'float16'
            backend = residual_backend(tolerance, audit, environment_key)
        if fp32_entry:
            backend = fixed_inductor_backend(tolerance, audit, environment_key, state.get('p800_graph_capture'),
                                             native_candidates=native_candidates, policy=policy)
            prepared = prepared_processor_entry(adapter, backend, dynamic, record) if entries is None else None
            if prepared is not None:
                state.setdefault('tensor_boundary', {}).update(record['prepared_model'])
                return prepared
        if state.get('dtype')=='float16' and state.get('p800_graph_capture') is not None:
            return segmented_call(adapter.forward, entries, tolerance, audit, environment_key, backend=backend,
                                  dynamic=dynamic, capture=state['p800_graph_capture'])
        return segmented_call(adapter.forward, entries, tolerance, audit, environment_key, backend=backend, dynamic=dynamic)

    compiled_at = started
    validation_seconds = 0.0
    def check(output):
        nonlocal compiled_at, validation_seconds
        compiled_at = time.perf_counter()
        try:
            validate(name, output, (), {})
        finally:
            synchronize()
            validation_seconds += time.perf_counter() - compiled_at

    original_adapter = adapter
    frozen_sites = 0
    if record['fixed_schedule'] and entries is None:
        try:
            from triton.experimental.graph_fusion import _p800_fp32_gelu as activation
        except ImportError as error:
            if error.name not in ('triton.experimental.graph_fusion', 'triton.experimental.graph_fusion._p800_fp32_gelu'):
                raise
            activation = None
        prepare_frozen = getattr(activation, 'frozen_gelu_candidate', None)
        private = prepare_frozen(adapter, getattr(adapter, 'model', None)) if prepare_frozen is not None else None
        if private is not None:
            adapter, frozen_sites = private
            record['frozen_exact_gelu_sites'] = frozen_sites

    calibrate = None
    if fp32_entry:
        try:
            from triton.experimental.graph_fusion._p800_attention_route import calibrate
        except ModuleNotFoundError as error:
            if error.name != 'triton.experimental.graph_fusion._p800_attention_route':
                raise
    if calibrate is None:
        call = build()
        output = call(inputs)
        synchronize()
        check(output)
    else:
        record['attention_retries'] = []
        try:
            call = calibrate(build, inputs, check, synchronize, audit, record['attention_retries'])
        except (AssertionError, ValueError) as error:
            if not frozen_sites:
                raise
            record['frozen_exact_gelu_rejection'] = str(error)[:512]
            audit.clear()
            adapter = original_adapter
            call = calibrate(build, inputs, check, synchronize, audit, record['attention_retries'])
    record['segment_routes'] = [item['route'] for item in audit if item.get('state') in ('compiled', 'selected')]
    if native:
        admitted = any(item.get('route') == 'inductor_native' and item.get('state') == 'compiled'
                       and item.get('p800_inputs') for item in audit)
    else:
        admitted = any(route not in ('original', 'inductor_cpu') for route in record['segment_routes'])
    record['admitted'] = admitted
    record['cold_seconds'] = time.perf_counter() - started
    record['compile_and_first_forward_seconds'] = record['cold_seconds'] - validation_seconds
    record['complete_output_validation_seconds'] = validation_seconds
    return (call, name) if admitted else (None, None)


def checked_routes(dtype):
    # Preserve native normalization as a separate alternative. The selector
    # compares every graph exit on the same operands before timing it.
    if dtype == 'float16':
        return ('inductor_f06_fp32', 'inductor_f06_fp32_attention', 'inductor_fp16_residual',
                'inductor_sdk_norm', 'inductor_f06')
    if dtype == 'float32':
        return ('inductor_sdk_norm', 'inductor_f06_sdk_math', 'inductor', 'inductor_f06')
    raise ValueError(dtype)


def checked_backend(tolerance, audit, environment_key, dtype):
    from triton.experimental.graph_fusion import _model_inductor as ind
    return ind.inductor_backend(tolerance=tolerance,audit=audit,
                                environment_key=environment_key+'/checked-exits-v1',
                                candidate_names=checked_routes(dtype))


def residual_backend(tolerance, audit, environment_key):
    from triton.experimental.graph_fusion import _model_inductor as ind
    # v25 considers the private FP16 accumulator only when explicitly requested.
    # Graphs without a safe residual keep the ordinary F06 candidate.
    return ind.inductor_backend(tolerance=tolerance, audit=audit, environment_key=environment_key,
                               candidate_names=('inductor_fp16_residual', 'inductor_f06'))

