"""An inner masked read must not drop stores guarded by a row predicate."""
import pytest
import torch

import triton
import triton.language as tl
from triton._C import libtriton

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu") or not torch.cuda.is_available(),
                                reason="requires a visible XPU")


@triton.jit
def _rotate(X, Y, rows, WIDTH: tl.constexpr, SPLIT: tl.constexpr):
    row = tl.program_id(0) + tl.arange(0, 1)[:, None]
    col = tl.arange(0, WIDTH)[None, :]
    offset = row * WIDTH + col
    valid = row < rows
    left = tl.load(X + offset + (WIDTH - SPLIT), valid & (col < SPLIT), other=0.)
    right = tl.load(X + offset - SPLIT, valid & (col >= SPLIT), other=0.)
    tl.store(Y + offset, tl.where(col < SPLIT, -left, right), valid)


@pytest.mark.parametrize("width, split", [(256, 128), (256, 127), (128, 64)])
@pytest.mark.parametrize("dtype", [torch.float16, torch.float32])
def test_independent_store_mask(width, split, dtype):
    rows = 17
    src = (torch.arange(rows * width).reshape(rows, width) % 257 + 1).to(dtype)
    expected = torch.cat((-src[:, -split:], src[:, :-split]), dim=1)
    dst = torch.full((rows + 2, width), -999., dtype=dtype, device="cuda")
    _rotate[(rows + 1,)](src.cuda(), dst[1:], rows, width, split)
    result = dst.cpu()
    torch.testing.assert_close(result[1:-1], expected, rtol=0, atol=0)
    assert (result[[0, -1]] == -999.).all()
