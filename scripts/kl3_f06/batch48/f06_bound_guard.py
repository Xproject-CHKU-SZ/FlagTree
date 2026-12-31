"""Cache only value-independent proofs. No tensor, pointer, stream or launch is memoized here."""
from functools import lru_cache
import math
import torch

@lru_cache(maxsize=512)
def contract(p, shape, eps, vector_ok):
    n = shape[-1]
    m = math.prod(shape[:-1])
    if (not p.dual or p.root != "row" or not 2 <= len(shape) <= 8 or min(shape) <= 0
            or not math.isfinite(eps) or eps <= 0 or not vector_ok(p, n, m)):
        raise ValueError("Unproven row geometry")
    return (m, n, n), (shape,)*p.count + ((n,), (n,)), getattr(torch,p.dtype)

def row_extent(p, xs, eps, out, vector_ok):
    # Exact, immutable extent proof, followed by a single live validation
    # pass. A positive matched shape proves numel > 0 for every operand.
    if (torch.is_grad_enabled() or torch.is_autocast_enabled("cuda")
            or len(xs) != p.count + 2 or not 2 <= out.ndim <= 8):
        raise ValueError("Invalid row execution context")
    shape = out.shape
    dims, shapes, dtype = contract(p, shape, eps, vector_ok)
    if (not out.is_cuda or out.dtype != dtype or not out.is_contiguous()
            or out.data_ptr() % 16 or out.is_conj() or out.is_neg()):
        raise ValueError("Invalid row result")
    device = out.device
    base = out.untyped_storage().data_ptr()
    for t, expected in zip(xs,shapes):
        if (t.device != device or t.dtype != dtype or t.shape != expected
                or not t.is_contiguous() or t.data_ptr() % 16 or t.is_conj() or t.is_neg()
                or t.untyped_storage().data_ptr() == base):
            raise ValueError("Invalid row operand or alias")
    return dims
