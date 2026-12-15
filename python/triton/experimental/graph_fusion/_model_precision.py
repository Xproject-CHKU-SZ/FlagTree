"""One complete-output precision contract for graph and model route admission."""
from collections.abc import Mapping
import math

import torch
from torch.utils._pytree import tree_flatten

from ._resource_benchmark import assert_close


def _dense_for_comparison(value):
    if value.layout == torch.strided:
        return value
    return value.detach().cpu().to_dense()


def _sparse_entries(value):
    if value.layout == torch.sparse_coo:
        return (value._indices(),), value._values()
    if value.layout in (torch.sparse_csr, torch.sparse_bsr):
        return (value.crow_indices(), value.col_indices()), value.values()
    if value.layout in (torch.sparse_csc, torch.sparse_bsc):
        return (value.ccol_indices(), value.row_indices()), value.values()
    raise AssertionError(f'unsupported sparse output layout {value.layout}')


def _matching_entries(tensor, indices):
    other, values = _sparse_entries(tensor)
    for a, b in zip(indices, other, strict=True):
        torch.testing.assert_close(a.detach().cpu(), b.detach().cpu(), atol=0, rtol=0)
    return values


def _check_uncast_reference(actual, reference, tolerance, row, *, rounded_exit=False):
    # CPU FP64 here only evaluates the inequality on the stored output values.
    x = actual.detach().to(device='cpu', dtype=torch.float64)
    y = reference.detach().to(device='cpu', dtype=torch.float64)
    finite = x.isfinite() & y.isfinite()
    special_mismatch = ~(finite | (x == y) | (x.isnan() & y.isnan()))
    error = (x[finite] - y[finite]).abs()
    bound = tolerance['atol'] + tolerance['rtol'] * y[finite].abs()
    outside = int((error > bound).sum())
    special = int(special_mismatch.sum())
    row.update(comparison='direct comparison to unrounded eager FP32',
               elements_outside_uncast_tolerance=outside, nonfinite_mismatches=special,
               max_finite_absolute_error=error.max().item() if error.numel() else 0.)
    if special or outside and not rounded_exit:
        raise AssertionError(f'{outside} finite elements exceed eager FP32 tolerance, '
                             f'{special} nonfinite mismatches')
    if rounded_exit:
        # A finite half value within the raw interval is itself a witness.
        # Consult the device's final cast only if the raw check found outliers.
        row['comparison'] = 'eager FP32 with one verified FP16 subgraph output store'
        if outside:
            from ._resource_benchmark import _assert_final_round
            check_mask = finite.clone()
            check_mask[finite] = error > bound
            _assert_final_round(actual, reference, tolerance, report=row, check_mask=check_mask)
        else:
            row['elements_outside_final_round_tolerance'] = 0


def _leaf_paths(spec, prefix='output'):
    """Label the existing tree without requiring a separate keyed flattener.

    Transformers ModelOutput registers ordinary PyTree flattening, but some
    versions do not register flatten_with_keys_fn. Labels must not reject an
    otherwise supported public output type or change its flattening contract.
    """
    if spec.is_leaf():
        return [prefix]
    keys = range(len(spec.children_specs))
    if (isinstance(spec.type, type) and issubclass(spec.type, Mapping)
            and isinstance(spec.context, (tuple, list))
            and len(spec.context) == len(spec.children_specs)):
        keys = spec.context
    return [path for key, child in zip(keys, spec.children_specs)
            for path in _leaf_paths(child, prefix+'['+repr(key)+']')]


def _eager_error_metrics(actual, reference, baseline, tolerance):
    """Compare each leaf to the same FP32 oracle, using no added error margin."""
    if not isinstance(baseline, torch.Tensor) or (
            baseline.shape, baseline.dtype, baseline.layout, baseline.device) != (
            actual.shape, actual.dtype, actual.layout, actual.device):
        raise AssertionError('eager baseline output contract differs')
    if reference.dtype != torch.float32:
        raise AssertionError('eager error budget requires the original FP32 reference')
    atol, rtol = tolerance['atol'], tolerance['rtol']
    if not (math.isfinite(atol) and math.isfinite(rtol) and atol > 0 and rtol >= 0):
        raise ValueError('eager error normalization requires finite atol > 0 and rtol >= 0')
    values = [_dense_for_comparison(x) for x in (actual, reference, baseline)]
    value, ref, eager = [x.detach().to(device='cpu', dtype=torch.float64) for x in values]
    # Nonfinite values cannot turn into an infinite error budget. Preserve
    # NaN locations and both infinity signs exactly as in the FP32 reference.
    for name, x in (('candidate', value), ('eager baseline', eager)):
        if not all(torch.equal(test(x), test(ref))
                   for test in (torch.isnan, torch.isposinf, torch.isneginf)):
            raise AssertionError(name + ' nonfinite propagation differs from FP32')
    finite = ref.isfinite()
    scale = atol + rtol * ref[finite].abs()

    def metrics(x):
        error = (x[finite] - ref[finite]).abs()
        if not error.numel():
            return dict(rmse=0., max_abs=0., max_normalized_abs=0.)
        return dict(rmse=error.square().mean().sqrt().item(),
                    max_abs=error.max().item(),
                    max_normalized_abs=(error / scale).max().item())

    observed, allowed = metrics(value), metrics(eager)
    return dict(candidate_error_metrics=observed, eager_error_metrics=allowed,
                error_metric_regressions=[name for name in observed if observed[name] > allowed[name]],
                error_normalization=dict(atol=atol, rtol=rtol,
                                         formula='abs(error)/(atol+rtol*abs(original_fp32))'),
                error_budget_margin=0., comparison='per-output error no worse than eager against original FP32')


def compare_model_outputs(actual, reference, tolerance, *, output_template=None,
                          allow_boxed_sequence=False, records=None, eager_baseline=None,
                          uncast_reference=False):
    """Check every output leaf against FP32, allowing only the final dtype cast.

    A public output template additionally fixes structure, dtype, device and
    layout. AOT's outer list/tuple convention is allowed only for graph calls.
    Records describe all leaves, even when one fails; they are never timed.
    An explicit eager_baseline opts into a different contract: each output's
    RMSE, maximum absolute error and maximum normalized error against the
    original FP32 reference must all be no greater than that baseline's.
    With uncast_reference=True, compare each value directly to its eager FP32
    reference. The original model dtype and layout belong to output_template.
    """
    return _compare_output_leaves(actual, reference, tolerance, output_template=output_template,
                                  allow_boxed_sequence=allow_boxed_sequence, records=records,
                                  eager_baseline=eager_baseline, uncast_reference=uncast_reference,
                                  rounded_exits={}, widened_stores={})


def compare_fp16_subgraph_outputs(actual, reference, tolerance, *, output_template, rounded_exits,
                                  widened_stores, records):
    """Use F39 only for proven graph exits ahead of a separate raw public FP32 gate."""
    return _compare_output_leaves(actual, reference, tolerance, output_template=output_template,
                                  allow_boxed_sequence=True, records=records, eager_baseline=None,
                                  uncast_reference=True, rounded_exits=rounded_exits, widened_stores=widened_stores)


def _compare_output_leaves(actual, reference, tolerance, *, output_template, allow_boxed_sequence,
                           records, eager_baseline, uncast_reference, rounded_exits, widened_stores):
    if uncast_reference:
        if eager_baseline is not None:
            raise ValueError('choose either direct FP32 comparison or an eager error budget')
        if any(not math.isfinite(tolerance[k]) or tolerance[k] < 0 for k in ('atol', 'rtol')):
            raise ValueError('FP32 reference tolerances must be finite and nonnegative')
    if allow_boxed_sequence and isinstance(actual, (tuple, list)) and isinstance(reference, (tuple, list)):
        actual, reference = tuple(actual), tuple(reference)
        if uncast_reference and isinstance(output_template, (tuple, list)):
            output_template = tuple(output_template)
    leaves, structure = tree_flatten(actual)
    expected, expected_structure = tree_flatten(reference)
    if structure != expected_structure:
        raise AssertionError('whole-model output structure changed')
    baselines = None
    if eager_baseline is not None:
        if allow_boxed_sequence and isinstance(eager_baseline, (tuple, list)):
            eager_baseline = tuple(eager_baseline)
        baselines, baseline_structure = tree_flatten(eager_baseline)
        if structure != baseline_structure:
            raise AssertionError('eager baseline output structure differs')
    templates = None
    if output_template is not None:
        templates, template_structure = tree_flatten(output_template)
        if structure != template_structure:
            raise AssertionError('public model output structure changed')
    failures = []
    for index, (path, value, want) in enumerate(zip(_leaf_paths(structure), leaves, expected)):
        row = dict(path=path, passed=False)
        try:
            if isinstance(want, torch.Tensor):
                if not isinstance(value, torch.Tensor):
                    raise AssertionError('tensor output replaced by a non-tensor')
                if value.shape != want.shape or value.layout != want.layout:
                    raise AssertionError('output shape or layout changed')
                if templates is not None:
                    template = templates[index]
                    if not isinstance(template, torch.Tensor) or (
                            value.shape, value.dtype, value.device, value.layout) != (
                            template.shape, template.dtype, template.device, template.layout):
                        raise AssertionError('public output dtype, shape, device or layout changed')
                row.update(shape=list(value.shape), actual_dtype=str(value.dtype),
                           reference_dtype=str(want.dtype), elements=value.numel())
                if value.layout != torch.strided:
                    # Dense equality can hide moved explicit zeros, reordered
                    # coordinates and cancelling differences in duplicate entries.
                    indices, stored = _sparse_entries(value)
                    expected_values = _matching_entries(want, indices)
                    row['stored_values'] = stored.numel()
                    if uncast_reference:
                        value, want = stored, expected_values
                    else:
                        stored_baseline = None
                        if baselines is not None:
                            baseline = baselines[index]
                            if not isinstance(baseline, torch.Tensor) or (
                                    baseline.shape, baseline.dtype, baseline.layout, baseline.device) != (
                                    value.shape, value.dtype, value.layout, value.device):
                                raise AssertionError('eager baseline output contract differs')
                            stored_baseline = _matching_entries(baseline, indices)
                        # Keep the original aggregate comparison below as well.
                        compare_model_outputs(stored, expected_values, tolerance, eager_baseline=stored_baseline)
                if uncast_reference and value.is_floating_point():
                    if want.dtype != torch.float32:
                        raise AssertionError('expected an unrounded eager FP32 reference')
                    boundary = rounded_exits.get(index)
                    if boundary is not None and (value.dtype != torch.float16 or value.device != want.device):
                        raise AssertionError('verified FP16 storage requires a same-device eager FP32 operand reference')
                    if boundary is not None:
                        row['subgraph_output_rounding'] = boundary
                    if index in widened_stores:
                        # A plain FP16 -> FP32 export (possibly viewed) cannot
                        # contain a value between half bins. Use the candidate's
                        # own values, so upstream arithmetic may vary legally.
                        row['widened_storage'] = widened_stores[index]
                        if value.dtype != torch.float32:
                            raise AssertionError('widened FP16 storage must be returned as FP32')
                        rounded = value.half().float().detach().cpu()
                        original = value.detach().cpu()
                        same = (rounded == original) | (rounded.isnan() & original.isnan())
                        if not torch.all(same & ((original != 0) | (rounded.signbit() == original.signbit()))):
                            raise AssertionError('FP32 export contains values not representable by its FP16 source')
                    _check_uncast_reference(value, want, tolerance, row, rounded_exit=boundary is not None)
                elif value.is_floating_point():
                    # Sparse outputs are analyzed densely, preserving the public
                    # tensors and their layout. The same final-cast gate applies.
                    got = _dense_for_comparison(value)
                    ref = _dense_for_comparison(want)
                    if records is not None:
                        x, y = got.detach().float().cpu(), ref.detach().float().cpu()
                        finite = x.isfinite() & y.isfinite()
                        error = (x[finite]-y[finite]).abs()
                        bound = tolerance['atol']+tolerance['rtol']*y[finite].abs()
                        row.update(max_finite_absolute_error=error.max().item() if error.numel() else 0.0,
                                   elements_outside_uncast_tolerance=int((error>bound).sum().item()),
                                   comparison='FP32 reference with one final output cast')
                    if baselines is None:
                        assert_close(got, ref, tolerance, output_dtype=value.dtype)
                    else:
                        row.update(_eager_error_metrics(value, want, baselines[index], tolerance))
                        if row['error_metric_regressions']:
                            raise AssertionError('error exceeds eager budget: ' + ', '.join(
                                f'{name}={row["candidate_error_metrics"][name]:.12g} > '
                                f'{row["eager_error_metrics"][name]:.12g}'
                                for name in row['error_metric_regressions']))
                else:
                    torch.testing.assert_close(value.detach().cpu(), want.detach().cpu(), rtol=0, atol=0)
                    if baselines is not None:
                        torch.testing.assert_close(value, baselines[index], rtol=0, atol=0)
            elif uncast_reference and type(want) is float and type(value) is float:
                if templates is not None and type(templates[index]) is not float:
                    raise AssertionError('public scalar output type changed')
                row.update(elements=1, actual_dtype='float', reference_dtype='float')
                _check_uncast_reference(torch.tensor(value, dtype=torch.float64, device='cpu'),
                                        torch.tensor(want, dtype=torch.float64, device='cpu'), tolerance, row)
            elif type(value) is not type(want) or value != want:
                raise AssertionError('non-tensor output changed')
            elif baselines is not None and (type(value) is not type(baselines[index]) or value != baselines[index]):
                raise AssertionError('non-tensor eager output changed')
            row['passed'] = True
        except AssertionError as error:
            row['error'] = str(error)
            failures.append(row['path']+': '+str(error))
        if records is not None:
            records.append(row)
    if failures:
        raise AssertionError('Complete output validation failed: '+'; '.join(failures))
