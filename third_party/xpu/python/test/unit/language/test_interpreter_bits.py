"""Numerical regressions for the XPU interpreter. Run with TRITON_INTERPRET=1."""

import numpy as np
import pytest
import torch
import triton
import triton.language as tl
from triton._C.libtriton import ir
from triton.runtime.interpreter import _convert_float


def _values(dtype, source):
    # Positive normals, subnormals and adjacent halfway cases on both signs.
    limit = 0x7F80 if dtype == tl.bfloat16 else 0x7C00
    codes = np.arange(limit, dtype=np.uint16)
    grid = ((codes.astype(np.uint32) << 16).view(np.float32) if dtype == tl.bfloat16
            else codes.view(np.float16)).astype(np.float64)
    mid = ((grid[:-1] + grid[1:]) * .5).astype(source)
    down = np.nextafter(mid, source(0))
    up = np.nextafter(mid, source(np.inf))
    values = np.concatenate([grid.astype(source), down, mid, up, [np.finfo(source).max]]).astype(source)
    even = np.concatenate([codes, codes[:-1], codes[:-1] + (codes[:-1] & 1), codes[1:], [limit]]).astype(np.uint16)
    zero = np.concatenate([codes, codes[:-1], codes[:-1], codes[:-1], [limit - 1]]).astype(np.uint16)
    signed = lambda a: np.concatenate([a, a | 0x8000])
    return np.concatenate([values, -values]), signed(even), signed(zero)


@pytest.mark.parametrize('source', [np.float32, np.float64])
@pytest.mark.parametrize('target', [tl.bfloat16, tl.float16])
@pytest.mark.parametrize('mode', ['rtne', 'rtz'])
def test_adjacent_rounding(source, target, mode):
    values, even, zero = _values(target, source)
    t = tl.float32 if source == np.float32 else tl.float64
    flag = ir.ROUNDING_MODE.RTNE if mode == 'rtne' else ir.ROUNDING_MODE.RTZ
    bits = _convert_float(values, t, target, flag)
    np.testing.assert_array_equal(bits, even if mode == 'rtne' else zero)


@pytest.mark.parametrize('target', [tl.float8e5, tl.float8e4nv, tl.float8e4b8, tl.float8e5b16, tl.float8e4b15,
                                    tl.float16, tl.bfloat16])
def test_roundtrip_all_codes(target):
    codes = np.arange(1 << target.primitive_bitwidth, dtype=np.uint8 if target.primitive_bitwidth == 8 else np.uint16)
    wide = _convert_float(codes, target, tl.float32, None).view(np.float32)
    back = _convert_float(wide, tl.float32, target, ir.ROUNDING_MODE.RTNE)
    finite = np.isfinite(wide)
    np.testing.assert_array_equal(back[finite], codes[finite])
    if np.isnan(wide).any():
        decoded = _convert_float(back[np.isnan(wide)], target, tl.float32, None).view(np.float32)
        assert np.isnan(decoded).all()


@pytest.mark.parametrize('mode', [ir.ROUNDING_MODE.RTNE, ir.ROUNDING_MODE.RTZ])
def test_wide_to_float(mode):
    codes = np.arange(0, 0x7F7FFFFF, 65537, dtype=np.uint32)
    grid = codes.view(np.float32).astype(np.float64)
    mid = (grid + (codes + 1).view(np.float32).astype(np.float64)) * .5
    up = np.nextafter(mid, np.inf)
    x = np.concatenate([up, [np.finfo(np.float64).max, np.inf, 0.]])
    values = np.concatenate([x, -x])
    expected = np.concatenate([codes + int(mode == ir.ROUNDING_MODE.RTNE),
                               [0x7F800000 if mode == ir.ROUNDING_MODE.RTNE else 0x7F7FFFFF, 0x7F800000, 0]]).astype(np.uint32)
    y = _convert_float(values, tl.float64, tl.float32, mode)
    np.testing.assert_array_equal(y, np.concatenate([expected, expected | 0x80000000]))


@triton.jit
def _write_modes(source, stored, nearest, zero, n, B: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    live = i < n
    x = tl.load(source + i, live, 0.)
    tl.store(stored + i, x, live)
    tl.store(nearest + i, x.to(stored.dtype.element_ty, fp_downcast_rounding='rtne'), live)
    tl.store(zero + i, x.to(stored.dtype.element_ty, fp_downcast_rounding='rtz'), live)


@pytest.mark.skipif(not triton.knobs.runtime.interpret, reason="host execution requires TRITON_INTERPRET=1")
@pytest.mark.parametrize('source', [np.float32, np.float64])
@pytest.mark.parametrize('target', [tl.bfloat16, tl.float16])
def test_interpreted_store(source, target):
    x, nearest, zero = _values(target, source)
    dtype = torch.bfloat16 if target == tl.bfloat16 else torch.float16
    outs = [torch.full((len(x) + 7,), -3., dtype=dtype) for _ in range(3)]
    _write_modes[(triton.cdiv(len(x), 4096),)](torch.from_numpy(x), *outs, len(x), 4096)
    for actual, expected in zip(outs, (nearest, nearest, zero)):
        assert torch.all(actual[len(x):] == -3.)
        np.testing.assert_array_equal(actual[:len(x)].view(torch.int16).numpy().view(np.uint16), expected)
