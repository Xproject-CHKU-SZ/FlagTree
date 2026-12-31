"""Optional x-benchmark measurement after the archived selector rejects all routes.

The isolated evaluator cannot export a provisional route to the production cache.
Strict candidate errors stay in the original audit. Public outputs and task scores
are evaluated separately by the unchanged benchmark runner.
"""
import math
import os
import statistics
import threading
from functools import partial

import torch


def _tuple(value):
    return tuple(value) if isinstance(value, (tuple, list)) else value


def _diagnose(value, reference, template, args, tolerance, strict_storage):
    from score_policy import validate_public
    from torch.utils._pytree import tree_leaves
    from triton.experimental.graph_fusion._p800_consumer_layout import check_output_storage
    from triton.experimental.graph_fusion._p800_guard_combinations import check_input_aliases
    value, reference, template = map(_tuple, (value, reference, template))
    rows = []
    proof = validate_public(value, reference, template, tolerance, rows)
    if not rows or len(rows) != len(tree_leaves(reference)):
        raise ValueError('incomplete graph diagnostics')
    for ref, row in zip(tree_leaves(reference), rows):
        if isinstance(ref, torch.Tensor) and ref.is_floating_point():
            if ref.dtype != torch.float32 or row.get('nonfinite_mismatches') != 0:
                raise ValueError('missing finite FP32 comparison')
        if not row['passed'] and not row.get('elements_outside_uncast_tolerance'):
            raise ValueError('not a finite numerical difference')
    check_input_aliases(value, template, args)
    if strict_storage:
        check_output_storage(value, template)
    return dict(proof, outputs=rows)


def trial(selector, args, log):
    from triton.experimental.graph_fusion._model_inductor import raise_if_device_fault
    from triton.experimental.graph_fusion._resource_benchmark import paired_end_to_end
    r = selector.record
    if (torch.is_grad_enabled() or r.get('state') != 'rejected'
            or r.get('backend') != 'inductor_whole_graph' or not r.get('p800_inputs')
            or r.get('calibration_writable_inputs') or r.get('calibration_mutable_attributes')
            or selector.retry or selector.prepare_comparison or selector.preferred_valid
            or selector.retain_valid or not selector.candidates or not selector.reference
            or getattr(selector.reference, '_f06_widened_stores', None)):
        return False
    reference = selector.reference(*args)
    storage = getattr(selector.reference, '_f06_storage_reference', None)
    template = storage(*args) if storage else reference
    rejected = {x['route']: x for x in r['rejected']
                if x.get('error', '').startswith('Complete output validation failed:')}
    checked = {}
    eligible = {}
    for name, fn in selector.candidates.items():
        if name not in rejected:
            continue
        regions = r['candidate_regions'].get(name, ())
        strict = (storage is not None or r.get('subgraph_candidate_family')
                  or name in r.get('layout_candidate_audits', {})
                  or any(x.get('kind') == 'fp32_grouped_projections' for x in regions if isinstance(x, dict)))
        try:
            output = fn(*args)
            checked[name] = _diagnose(output, reference, template, args, selector.tolerance, strict)
        except (ValueError, AssertionError) as exc:
            raise_if_device_fault(exc)
            checked[name] = dict(contract_passed=False, error=str(exc))
            continue
        eligible.setdefault(id(fn), name)
    if not eligible:
        return False
    funcs = {k: selector.candidates[k] for k in eligible.values()}
    samples = paired_end_to_end(funcs, args, count=32, warmup=5, seed=719)
    medians = {k: statistics.median(v) for k, v in samples.items()}
    if set(medians) != set(funcs) or any(not math.isfinite(v) or v <= 0 for v in medians.values()):
        raise ValueError('invalid candidate timing')
    winner = min(medians, key=medians.get)
    log.append(dict(strict_state=r['state'], rejections=list(r['rejected']), diagnostics=checked,
                    median_us=medians, route=winner, persistent_cache=False))
    r.update(state='pending_task_score', route=winner, strict_state='rejected',
             regions=r['candidate_regions'].get(winner, []), median_us=medians)
    r.pop('preparing', None)
    selector.selected = funcs[winner]
    selector.candidates = selector.reference = None
    return True


def _attach(backend, log, graph, examples, **kwargs):
    from triton.experimental.graph_fusion._model_inductor import _SelectGraph
    selected = backend(graph, examples, **kwargs)
    if not isinstance(selected, _SelectGraph):
        return selected
    prepare = selected.prepare

    def evaluate(args):
        try:
            prepare(args)
        except RuntimeError as exc:
            if not str(exc).startswith('No whole-graph candidate passed ') or not trial(selected, args, log):
                raise
        finally:
            del selected.prepare
    selected.prepare = evaluate
    return selected


_create_lock = threading.RLock()


def compile_for_task(log, model, **kwargs):
    """Wrap only this captured backend, restoring the factory before any graph runs."""
    from triton.experimental.graph_fusion import _model_inductor as engine
    from triton.experimental.graph_fusion._model import compile_model
    if (os.environ.get('F06_ACCEPTANCE_POLICY') != 'a100_task_score'
            or os.environ.get('F06_OPERATOR_PROVIDER') != 'f06_bucket14'
            or os.environ.get('F06_BUCKET_TRIAL') != 'after_strict_rejection'):
        return compile_model(model, **kwargs)
    # The historical factory is imported inside compile_model. This private,
    # single-task process never updates the installed wheel or a shared worker.
    with _create_lock:
        original = engine.inductor_backend
        def factory(**options):
            return partial(_attach, original(**options), log)
        engine.inductor_backend = factory
        try:
            return compile_model(model, **kwargs)
        finally:
            engine.inductor_backend = original
