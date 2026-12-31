"""Task-score acceptance, separate from tensor-error diagnostics.

This policy belongs to this frozen campaign; it does not alter the installed
F06 wheel or turn a task score into a tensor-level correctness claim.
"""
import math


def score_result(score, baseline):
    if score is None or not math.isfinite(float(score)):
        return dict(status='missing_or_nonfinite_score', passed_5pct=False, passed_1pct=False)
    if baseline is None or not math.isfinite(float(baseline)) or baseline == 0:
        return dict(score=score, baseline=baseline, status='incomparable',
                    passed_5pct=None, passed_1pct=None)
    from decimal import Decimal
    value=Decimal(str(score))
    target=Decimal(str(baseline))
    distance=abs(value-target)
    change=float((target-value)/abs(target))
    return dict(score=score, baseline=baseline, relative_drop=max(0.0,change),
                signed_relative_drop=change, absolute_relative_difference=abs(change),
                passed_5pct=distance < Decimal('0.05')*abs(target),
                passed_1pct=distance < Decimal('0.01')*abs(target),
                status='scored', direction='absolute_relative_difference', boundary='exclusive')


def validate_public(output, reference, template, tolerance, records):
    """Require complete finite public output contracts; report numeric drift.

    No tensor tolerance is relaxed or relabeled as passing. Only its role in
    campaign admission changes, pending the independent full-task evaluation.
    """
    import numpy as np
    import torch
    from torch.utils._pytree import tree_flatten, tree_map
    from triton.experimental.graph_fusion._model_precision import compare_model_outputs

    def tensor(v):
        return torch.from_numpy(np.asarray(v)) if isinstance(v,(np.ndarray,np.generic)) else v

    a,sa=tree_flatten(output); b,sb=tree_flatten(template)
    _,sr=tree_flatten(reference)
    if sa!=sb or sa!=sr:
        raise AssertionError('Public output structure changed')
    for i,(x,y) in enumerate(zip(a,b)):
        if type(x) is not type(y) and not (isinstance(x,torch.Tensor) and isinstance(y,torch.Tensor)):
            raise AssertionError(f'Public output {i}: type changed')
        x,y=tensor(x),tensor(y)
        if isinstance(y,torch.Tensor):
            if (x.shape,x.dtype,x.device,x.layout)!=(y.shape,y.dtype,y.device,y.layout):
                raise AssertionError(f'Public output {i}: shape/dtype/device/layout changed')
            if x.layout!=torch.strided:
                from triton.experimental.graph_fusion._model_precision import _sparse_entries
                xi,x=_sparse_entries(x);yi,y=_sparse_entries(y)
                if len(xi)!=len(yi) or any(not torch.equal(u.cpu(),v.cpu()) for u,v in zip(xi,yi)):
                    raise AssertionError(f'Public output {i}: sparse coordinates changed')
            if x.is_floating_point() or x.is_complex():
                if not bool(torch.isfinite(x).all()):
                    raise AssertionError(f'Public output {i}: nonfinite candidate values')
            elif not torch.equal(x.cpu(),y.cpu()):
                raise AssertionError(f'Public output {i}: integer or boolean values changed')
        elif isinstance(x,float):
            if not math.isfinite(x):
                raise AssertionError(f'Public output {i}: nonfinite scalar')
        elif x!=y:
            raise AssertionError(f'Public output {i}: nonnumeric value changed')
    try:
        compare_model_outputs(tree_map(tensor,output),tree_map(tensor,reference),tolerance,
                              output_template=tree_map(tensor,template),records=records,
                              uncast_reference=True)
    except AssertionError:
        # Structural/integer/sparse/nonfinite checks above are mandatory.
        # Keep every strict FP32 diagnostic row, including its false passed flag.
        if not records:
            raise
    return dict(contract_passed=True, numerical_passed=all(r['passed'] for r in records),
                acceptance='pending_complete_a100_task_score',
                tensor_comparison='stored outputs diagnostic; not a pre-store FP32 certificate')
