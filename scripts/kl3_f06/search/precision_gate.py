"""Public-output checks for both calibration and the actual task binding."""
import numpy as np
import torch
from torch.utils._pytree import tree_flatten
from score_policy import validate_public
from segmented_execution import validate_eager_fp32_outputs


def store(value, template):
    from triton.experimental.graph_fusion._whole_model_selection import output_cast_like
    return output_cast_like(value, template)


def tensor(value):
    if isinstance(value, (np.ndarray, np.generic)):
        return torch.from_numpy(np.asarray(value))
    return value


def interval_passed(half, reference, tolerance):
    """Conservative proof for a stored value whose FP32 preimage is unknown."""
    x = half.detach().cpu()
    ref = reference.detach().cpu().double()
    y = x.double()
    low = (torch.nextafter(x, torch.full_like(x, -torch.inf)).double() + y) * .5
    high = (torch.nextafter(x, torch.full_like(x, torch.inf)).double() + y) * .5
    bound = tolerance['atol'] + tolerance['rtol'] * ref.abs()
    return bool(((low >= ref - bound) & (high <= ref + bound)).all())


def check_public(value, reference, template, tolerance, *, before=None):
    """Require a callable output contract and report local error separately."""
    rows = []
    proof = validate_public(value, reference, template, tolerance, rows)
    result = dict(proof, complete_outputs=rows, prestore_verified=False,
                  criterion='diagnostic only, pending x-bench')
    try:
        return diagnostic(result, value, reference, template, tolerance, before)
    except (AssertionError, ValueError) as exc:
        from model_policy import reject_or_raise
        reject_or_raise(exc)
        result.update(diagnostic_error=str(exc)[:500], prestore_verified=False)
        return result


def diagnostic(result, value, reference, template, tolerance, before):
    rows = result['complete_outputs']
    if not rows:
        return result
    stored, spec = tree_flatten(value)
    refs, gold_spec = tree_flatten(reference)
    original, pre_spec = tree_flatten(before if before is not None else value)
    if spec != gold_spec or spec != pre_spec:
        raise ValueError('Public output tree changed')
    if len(stored) != len(rows):
        raise ValueError('Incomplete public output comparison')
    pre_rows = []
    if before is not None:
        validate_eager_fp32_outputs(before, reference, before, tolerance, pre_rows)
        if len(pre_rows) != len(rows):
            raise ValueError('Incomplete pre-store comparison')
        result['stored_outputs'] = rows
        result['complete_outputs'] = pre_rows
        result['stored_numerical_passed'] = result['numerical_passed']
        result['numerical_passed'] = all(v.get('passed') is True for v in pre_rows)
    elif not result['numerical_passed']:
        return result
    else:
        # The historical diagnostic can catch an AssertionError and return
        # partial rows. Invoke the strict comparator, which cannot do so.
        validate_eager_fp32_outputs(value, reference, template, tolerance, [])
    for index, (out, ref, pre) in enumerate(zip(stored, refs, original)):
        out, ref, pre = map(tensor, (out, ref, pre))
        if not isinstance(out, torch.Tensor):
            continue
        if not isinstance(ref, torch.Tensor) or not isinstance(pre, torch.Tensor):
            raise ValueError('Missing tensor reference')
        if out.layout != torch.strided:
            from triton.experimental.graph_fusion._model_precision import _sparse_entries
            out, ref, pre = (_sparse_entries(x)[1] for x in (out, ref, pre))
        if not out.is_floating_point():
            if not torch.equal(out.detach().cpu(), ref.detach().cpu()):
                raise ValueError('Index or boolean mismatch')
            continue
        if ref.dtype != torch.float32 or not bool(torch.isfinite(ref).all()):
            raise ValueError('Missing finite FP32 reference')
        if out.dtype != torch.float16:
            if out.dtype != torch.float32 or pre.dtype != torch.float32:
                raise ValueError('Unreviewed store precision')
            continue
        if before is not None and pre.dtype == torch.float32:
            # Compare integer views to include signed zero.
            if not torch.equal(pre.detach().cpu().half().view(torch.int16),
                               out.detach().cpu().view(torch.int16)):
                raise ValueError('Final write differs from the observed pre-store value')
            pre_rows[index]['write'] = 'FP32 to FP16, bitwise verified'
        elif pre.dtype == torch.float16 and interval_passed(out, ref, tolerance):
            result['complete_outputs'][index]['write'] = 'entire FP16 preimage in tolerance'
        else:
            result['unresolved_store'] = index
            return result
    result['prestore_verified'] = True
    return result
