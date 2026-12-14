"""Per-load predicates must not narrow a later, broader global store."""
import pytest
import torch
import triton
import triton.language as tl


@triton.jit
def masked_select_store(X, S, Y, ROWS: tl.constexpr, COLS: tl.constexpr,
                        MODE: tl.constexpr, BARRIER: tl.constexpr,
                        XB: tl.constexpr, YB: tl.constexpr):
    row = tl.program_id(1) * YB + tl.arange(0, YB)[:, None]
    col = tl.program_id(0) * XB + tl.arange(0, XB)[None, :]
    lane = row % 128
    block = row // 128
    valid = (row < ROWS) & (col < COLS)
    offset = 128 * col + 128 * COLS * block
    base = tl.load(X + offset + lane, valid, other=0.0)
    if MODE == 1:
        first = tl.load(X + offset + lane + 64, valid & (lane < 64), other=0.0)
        last = tl.load(X + offset + lane - 64, valid & (lane >= 64), other=0.0)
        rotated = tl.where(lane < 64, -first, last)
        value = base + rotated * tl.load(S)
    elif MODE == 2:
        index = tl.where(lane < 64, lane + 64, lane - 64)
        other = tl.load(X + offset + index, valid, other=0.0)
        rotated = tl.where(lane < 64, -other, other)
        value = base + rotated * tl.load(S)
    else:
        value = base
    if BARRIER:
        tl.debug_barrier()
    tl.store(Y + row * COLS + col, value, valid)


CASES = [(mode, barrier, scale, 256, 192)
         for mode in [0, 1, 2] for barrier in [False, True] for scale in [0.0, 1.0]]
CASES += [(1, False, 1.0, rows, 17) for rows in [1, 63, 64, 65, 127, 129, 255]]


@pytest.mark.parametrize("mode,barrier,scale,rows,columns", CASES)
def test_complementary_load_masks_preserve_store_domain(tmp_path, monkeypatch, mode, barrier, scale, rows, columns):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().backend != "xpu":
        pytest.skip("Requires a real XPU CUDA-compatible device")
    monkeypatch.setenv("TRITON_CACHE_DIR", str(tmp_path / "triton-cache"))
    blocks = triton.cdiv(rows, 128)
    source = torch.arange(blocks * columns * 128, device="cuda", dtype=torch.float32).reshape(blocks, columns, 128)
    expected = source.transpose(1, 2).contiguous()
    if mode:
        rotated = torch.cat((-source[..., 64:], source[..., :64]), -1).transpose(1, 2)
        expected = expected + scale * rotated
    expected = expected.reshape(-1, columns)[:rows]
    output = torch.full((rows + 3, columns), -777.0, device="cuda")
    kernel = masked_select_store[(triton.cdiv(columns, 32), triton.cdiv(rows, 32))](
        source, torch.tensor(scale, device="cuda"), output, rows, columns, mode, barrier, 32, 32,
        num_warps=4, num_stages=1)
    torch.cuda.synchronize()
    assert kernel.metadata.is_sdnn is False
    torch.testing.assert_close(output[:rows], expected, atol=0, rtol=0)
    assert bool((output[rows:] == -777).all()), "The store wrote outside its original mask"
