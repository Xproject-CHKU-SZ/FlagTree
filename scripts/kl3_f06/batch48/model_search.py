"""Search and bind complete frozen inference plans for the pinned F06 runner."""
import copy
import ctypes
import functools
import os
import socket

import torch
from torch.utils._pytree import tree_flatten, tree_unflatten

from model_policy import PolicyCache, acceptable_task, digest, eligible, search
from precision_gate import check_public, store
from source_plans import instantiate, pack_source, schedules


def workload(model, job, state, runtime, template, tolerance):
    """Do not depend on transient per-attempt paths or just a model name."""
    from triton.experimental.graph_fusion._p800_route_cache import _compiler_identity, _device_key
    values, spec = tree_flatten(template)
    metadata = []
    for v in values:
        if isinstance(v, torch.Tensor):
            metadata.append([str(v.dtype), str(v.layout), list(v.shape),
                             list(v.stride()) if v.layout == torch.strided else None])
        else:
            metadata.append([type(v).__qualname__, str(getattr(v, 'dtype', '')),
                             list(getattr(v, 'shape', ()))])
    return dict(
        model={k: model[k] for k in ('model', 'revision', 'dtype', 'config', 'input_sha256',
                                      'batch', 'a100', 'a100_commit', 'a100_sha256', 'x_benchmark',
                                      'eval_config_sha256', 'mteb', 'integration', 'lib', 'adapter')},
        files=job['files'], bitcode=job['bitcode'], sdk=job['sdk'], package=job['package_manifest'],
        checkpoint=digest(state['checkpoint']['files']), inputs=digest(state['input_manifest']),
        oracle=state['candidate_search_reference'], tolerance=tolerance, structure=str(spec),
        outputs=metadata, engine={k: runtime[k] for k in ('wheel', 'lib', 'torch', 'f06',
            'profiler', 'compiler_backend', 'xdnn_sha256', 'align_gpu')},
        compiler=_compiler_identity(), device=_device_key(torch.device('cuda:0')),
        flags={k: v for k, v in os.environ.items() if k.startswith(
            ('F06_', 'XPU_', 'TRITON_', 'TORCHINDUCTOR_', 'XBLAS_', 'XDNN_', 'FLAGTREE_'))
            and not any(word in k for word in ('CACHE', 'DUMP', 'HOME', 'PATH', 'DIR'))},
        matmul=torch.get_float32_matmul_precision(), deterministic=torch.are_deterministic_algorithms_enabled(),
        autocast=torch.is_autocast_enabled('cuda'), host=socket.gethostname())


def batch_plan(config, entries):
    # Batch counts describe the evaluation dataset, not a model or precision policy.
    by_task = {
        (('Flickr30kT2IRetrieval',), 32): {'encode_texts': 157, 'encode_images': 32},
        (('NanoMSMARCORetrieval',), 16): {'forward': 320},
        (('MIRACLReranking',), 32): {'forward': 2460},
    }
    known = by_task.get((tuple(config['tasks']), config.get('batch_size')), {})
    return known if known.keys() <= set(entries) else {}


def backend(policy, state, tolerance, audit, key, notes):
    import segmented_execution as seg
    from task_paths import selected_task_backend
    from triton.experimental.graph_fusion import _model_inductor as ind
    from rope_alias import protect_rope

    contracts = policy.startswith('ft/')
    if contracts:
        policy = policy[3:]
    protected = policy == 'inductor_row_boundary'
    weighted = policy in ('inductor_weighted_gates', 'inductor_strided_weighted_gates')
    strided_only = policy in ('inductor_strided_gates', 'inductor_strided_weighted_gates')
    gated = policy == 'inductor_gated_regions' or weighted or strided_only
    if protected or gated:
        policy = 'inductor_native'
    if policy == 'preserve_operator':
        lower = ind.inductor_backend(
            tolerance=tolerance, environment_key=key, audit=audit, precision_policy=policy,
            precision_options=dict(linear_schedule='native', pointwise_policy='native', require_compiled=True))
    else:
        lower = selected_task_backend(seg, ind, state, dict(selection=dict(route=policy)),
                                      tolerance, audit, key)

    def compile_graph(gm, examples):
        if protected:
            from reduction_boundary import partition
            boundary = {}
            gm = partition(gm, boundary)
            if not any(boundary[k] for k in ('norms', 'attention', 'softmax')):
                raise ValueError("no repeated reduction boundary")
            notes.setdefault('reduction_boundaries', []).append(boundary)
        from ft_runtime import delegate
        if contracts:
            gm = delegate(gm, examples)
        # Protect only the exact fresh-buffer op schema. No model dispatch.
        if any('fused_rope_forward' in str(n.target) for n in gm.graph.nodes):
            gm = copy.deepcopy(gm)
            notes['rope_writes'] += protect_rope(gm)
        if gated:
            from gated_regions import lower_regions
            return lower_regions(gm, examples, lower, audit, with_rms=weighted, strided_only=strided_only)
        capture = state.get('p800_graph_capture') or {}
        if policy == 'preserve_operator' and capture.get('masked_efficient_layouts'):
            from sdpa_layout_compat import use_measured_efficient_layouts
            with use_measured_efficient_layouts(capture):
                return lower(gm, examples)
        return lower(gm, examples)
    return compile_graph


class Trial:
    """The same compiled binding is calibrated, timed and passed to the evaluator."""
    def __init__(self, plan, adapter, roots, context, state, profiler, expected, tolerance):
        import segmented_execution as seg
        from tensor_entry import Evidence, bind
        self.plan = plan
        self.adapter, self.roots = adapter, roots
        self.tolerance = tolerance
        self.profiler = profiler
        self.proof = Evidence(profiler)
        self.boundaries = {}
        self.towers = {}
        self.bindings = {}
        self.templates = {}
        self.reference = {}
        self.notes = dict(rope_writes=0)
        self._pre = None
        self.mixed = plan['precision'] != 'original'
        for entry, (template, reference, _) in context.items():
            self.templates[entry], self.reference[entry] = template, reference
            audit = self.towers[entry] = []
            lower = backend(plan['policy'], state, tolerance, audit, plan['id'] + '/' + entry, self.notes)
            graph = self.proof.instrument(lower, entry, audit)
            self.bindings[entry] = bind(adapter, entry, graph, self.boundaries)

    def invoke(self, entry, *args, **kwargs):
        value = self.bindings[entry](*args, **kwargs)
        if not self.mixed:
            return value
        # Keep only the transient uncast view needed by the next validation.
        # Task calls do not retain outputs.
        if getattr(self, 'checking', False):
            self._pre = value
        if entry == 'forward' and not getattr(self, 'task', False):
            return store(value, self.templates[entry])
        # The official evaluation may change both batch and sequence lengths.
        # Preserve its shapes, restoring only the declared output dtypes.
        values, spec = tree_flatten(value)
        templates, target = tree_flatten(self.templates[entry])
        if spec != target:
            raise ValueError('Task output structure changed')
        result = []
        for x, t in zip(values, templates):
            if isinstance(x, torch.Tensor) and isinstance(t, torch.Tensor):
                if x.layout != t.layout or x.device != t.device or x.is_floating_point() != t.is_floating_point():
                    raise ValueError('Task output representation changed')
                if x.is_floating_point():
                    x = x.to(t.dtype)
                elif x.dtype != t.dtype:
                    raise ValueError('Task index dtype changed')
            elif type(x) is not type(t):
                raise ValueError('Task output type changed')
            elif hasattr(x, 'dtype') and x.dtype != t.dtype:
                if x.dtype.kind != 'f' or t.dtype.kind != 'f':
                    raise ValueError('Task array dtype changed')
                x = x.astype(t.dtype, copy=False)
            result.append(x)
        return tree_unflatten(result, spec)

    def call(self, inputs):
        return self.invoke('forward', inputs)

    def verify(self, output, entry='forward'):
        pre, self._pre = self._pre, None
        if self.mixed and pre is None:
            raise ValueError('Missing original pre-store value')
        return check_public(output, self.reference[entry], self.templates[entry], self.tolerance, before=pre)

    def validate(self, inputs):
        results = {}
        self.checking = True
        try:
            for entry in self.bindings:
                args = (inputs if entry == 'forward' else self.samples[entry],)
                self.proof.begin(entry, args)
                totals = (ctypes.c_uint64 * 4)()
                sample = ctypes.create_string_buffer(160)
                self.profiler.pr32_begin()
                try:
                    value = self.invoke(entry, *args)
                finally:
                    self.profiler.pr32_end(totals, sample)
                    captured = self.proof.end(totals, sample)
                torch.cuda.synchronize()
                batch = self.proof.batches.pop()
                if totals[3]:
                    raise RuntimeError('P800 failed launch during calibration')
                if not captured:
                    raise ValueError('Missing graph-internal Triton submission for ' + entry)
                result = self.verify(value, entry)
                result['calibration_submissions'] = batch['inside']
                results[entry] = result
                if not eligible(result):
                    break
        finally:
            self._pre = None
        return results


def sample_context(data):
    """Use original public inputs and, when present, both separate scoring towers."""
    adapter, master = data['adapter'], data['native_fp32_adapter']
    inputs = data['inputs']
    ctx = {'forward': (data['native_public_output'], data['eager_fp32_public_output'], inputs)}
    for i, entry in enumerate(('encode_texts', 'encode_images')):
        if not callable(getattr(adapter, entry, None)):
            continue
        if not isinstance(inputs, (tuple, list)) or len(inputs) != 2 or not callable(getattr(master, entry, None)):
            raise ValueError('Missing paired tower calibration inputs')
        ref = getattr(master, entry)(inputs[i])
        template = getattr(adapter, entry)(inputs[i])
        ctx[entry] = (template, ref, inputs[i])
    return ctx


def candidate_specs(dtype, plans, ind):
    policies = ['inductor_native', 'inductor_checked_outputs', 'preserve_operator']
    if dtype == 'float16':
        policies += ['inductor_fp16_residual', ind.FP16_ISLAND_ROUTE, ind.FP16_LINEAR_ROUTE,
                     ind.FP16_GELU_ROUTE, ind.FP16_NORM_ROUTE, ind.FP16_SOFTMAX_ROUTE,
                     ind.FP16_ENGINE_ROUTE, *ind.FP16_SCHEDULE_ROUTES]
    elif dtype == 'float32':
        policies += ['inductor_p800_tuned', 'inductor_p800_row_producers',
                     'inductor_p800_subgraph_layout', 'inductor_p800_consumer_layout',
                     'inductor_p800_joint_projection']
    else:
        raise ValueError('Unsupported public precision')
    for name in dict.fromkeys(policies):
        yield dict(precision='original', policy=name, id=name)
    for precision in plans:
        for policy in ('inductor_native', 'preserve_operator'):
            yield dict(precision=precision, policy=policy, id=precision + '/' + policy)


def measure_task(trial, expected, timer, count=3):
    """Estimate per-batch wall time at real entry points, with task frequency weights."""
    weights = expected or {'forward': 1}
    measured = {}
    trial.checking = False
    try:
        for entry in weights:
            fn = functools.partial(trial.invoke, entry)
            times = timer(fn, (trial.samples[entry],), count=count)
            measured[entry] = [x / 1e6 for x in times]
    finally:
        trial.checking = True
    result = [sum(measured[k][i] * n for k, n in weights.items()) / sum(weights.values())
              for i in range(count)]
    return result, measured


def pick(data, model, job, runtime, profiler, folder, write, exclude=(), prior_order=None):
    from triton.experimental.graph_fusion import _model_inductor as ind
    from triton.experimental.graph_fusion._resource_benchmark import end_to_end
    state = data['state']
    oracle = state.get('candidate_search_reference', {})
    if (state['checkpoint']['revision'] != model['revision'] or state['model'] != model['model']
            or (model['input_sha256'] and digest(state['input_manifest']) != model['input_sha256'])):
        raise ValueError('Changed checkpoint or model input')
    tol = .003 if model['dtype'] == 'float16' else .0003
    tolerance = dict(atol=tol, rtol=tol)
    adapter = data['adapter']
    master = data['native_fp32_adapter']
    ctx = sample_context(data)
    expected = batch_plan(model['config'], ctx)
    packed, storage = None, {}
    if (oracle.get('kind') == 'p800_eager_fp32' and model['dtype'] == 'float16' and len(data['roots']) == 1
            and data['roots'][0] is getattr(adapter, 'model', None)):
        packed, storage = pack_source(master)
    plans = schedules(storage)
    from task_compat import policies
    specs = policies(list(candidate_specs(model['dtype'], plans, ind)))
    extra = []
    for spec in specs:
        if spec['policy'] == 'inductor_native':
            for name in ('inductor_strided_weighted_gates', 'inductor_strided_gates', 'inductor_gated_regions', 'inductor_row_boundary'):
                extra.append(dict(spec, policy=name, id=spec['id'].replace('inductor_native', name)))
    specs = extra + specs
    policy = PolicyCache(folder.parent,
                         workload(model, job, state, runtime, data['native_public_output'], tolerance), specs)
    audit = dict(source=storage, key=policy.key, public_reference=oracle, candidates=specs,
                 excluded_by_task=list(exclude), expected=expected, entry_seconds={},
                 timing_scope='calibration inputs, weighted by task batch counts where known')
    state['segmented_execution'] = dict(admitted=False, public_selection=audit)

    def build(spec):
        if spec['precision'] == 'original':
            subject, roots = adapter, data['roots']
        else:
            subject = instantiate(packed, plans[spec['precision']])
            roots = [subject.model]
        trial = Trial(spec, subject, roots, ctx, state, profiler, expected, tolerance)
        audit.setdefault('binding_stats', {})[spec['id']] = trial.boundaries
        audit.setdefault('lowering_notes', {})[spec['id']] = trial.notes
        trial.samples = {k: x[2] for k, x in ctx.items()}
        return trial

    def measure(fn):
        trial = fn.__self__
        samples, raw = measure_task(trial, expected, end_to_end)
        audit['entry_seconds'].setdefault(trial.plan['id'], []).append(raw)
        return samples

    # Candidates are independently compiled on the exact task boundary. Never
    # reopen the closed graph-capture context of an earlier public route.
    factories = {s['id']: functools.partial(build, s) for s in specs if s['id'] not in exclude}
    cached = policy.lookup() if not exclude else None
    audit['lookup'] = policy.status
    try:
        trial = search(factories, data['inputs'], measure, audit, cached, prior_order)
    finally:
        if audit.get('cache_rejected'):
            policy.invalidate()
        write('precision-search.json', audit)
    trial.checking = False
    state['audit'] = trial.towers['forward']
    state['segmented_execution'].update(admitted=True, segment_routes=[g.get('route') for g in state['audit']])
    return trial, policy, expected


def decision(policy, trial, expected, rec, result, folder):
    """A model-level decision is pending until the separate device guard seals it."""
    batches = trial.proof.batches
    by_entry = {k: v['batches'] for k, v in rec['calls'].items() if k != 'public'}
    proof = dict(completed=result.get('status') == 'Success' and bool(result.get('datasets') or result.get('full_results')),
                 matched=rec['matches_archived_input'] is True,
                 public=bool(rec['public_finite'] and rec['public_contract']),
                 bound=bool(rec['bound_contract']),
                 calls=rec['task_calls'], covered=rec['covered_batches'],
                 batches_complete=bool(expected) and by_entry == expected and len(batches) == rec['task_calls'],
                 no_errors=all(not b['failed'] and b['inside'] > 0 for b in batches),
                 score=result['main_score'], baseline=rec['a100'])
    if not acceptable_task(proof):
        return None
    return dict(key=policy.key, origin=folder.name, task=proof, route=trial.plan['id'])
