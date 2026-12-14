# Triton 3.6 XPU TLE - DSA (backend-specific) buffer allocation (`tle.dsa`)
#
# Mirrors the `tle.dsa` surface the Ascend backend exposes, mapped onto the
# TritonSDNN memory hierarchy. See `spaces.py` for the address spaces.
from .semantic import alloc as _sdnn_alloc, copy, fill, subview, to_buffer, to_tensor
from .spaces import L1D, L1W, TM, UNI_SRAM
from .types import address_space, buffer, buffer_type

from triton.language.core import builtin as _builtin
from .. import gpu as _gpu

# The portable DSA local scope denotes per-core memory on XPU. The SDNN
# address spaces continue to use the opaque buffer API.
local = _gpu.lmem
_sdnn_buffer = buffer


@_builtin
def alloc(shape, dtype, mem_addr_space=None, num_buffers=None, _semantic=None, _generator=None, *, scope=None,
          layout=None):
    """Allocate in a named SDNN address space or an explicitly selected cluster scope."""
    if scope is not None:
        if mem_addr_space is not None or num_buffers is not None:
            raise ValueError("cluster scope cannot be combined with SDNN mem_addr_space or num_buffers")
        return _gpu.alloc(shape, dtype, layout=layout, scope=scope, _semantic=_semantic, _generator=_generator)
    if mem_addr_space is None or layout is not None:
        raise ValueError("specify an SDNN mem_addr_space or use scope=tle.dsa.local for cluster storage")
    return _sdnn_alloc(shape, dtype, mem_addr_space, num_buffers, _semantic=_semantic, _generator=_generator)


@_builtin
def local_ptr(buffer, indices=None, _semantic=None, _generator=None):
    """Index a cluster buffer allocated with scope=tle.dsa.local or tle.gpu.alloc."""
    if isinstance(buffer, _sdnn_buffer):
        raise TypeError("SDNN buffers use dsa.subview, dsa.copy and dsa.to_tensor. "
                        "Use dsa.alloc(..., scope=tle.dsa.local) for load/store pointers.")
    return _gpu.local_ptr(buffer, indices, _semantic=_semantic, _generator=_generator)


__all__ = [
    "UNI_SRAM",
    "L1D",
    "L1W",
    "TM",
    "alloc",
    "local",
    "local_ptr",
    "copy",
    "fill",
    "subview",
    "to_buffer",
    "to_tensor",
    "address_space",
    "buffer",
    "buffer_type",
]
