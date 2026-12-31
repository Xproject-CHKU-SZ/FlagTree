"""Masked row DMA must prove both packet boundaries and predicate uniformity."""
import re

import pytest
import torch
import triton
import triton.language as tl


@triton.jit
def _row(src, dst, n, WIDTH: tl.constexpr, MODE: tl.constexpr):
    row = tl.program_id(0) + tl.arange(0, 1)[:, None]
    col = tl.arange(0, WIDTH)[None, :]
    active = row < n
    if MODE == 1:
        active = active & (col % 3 != 1)
    if MODE == 2:
        offset = row * (2 * WIDTH) + 2 * col
    elif MODE == 3:
        offset = row * (WIDTH + 1) + col
    elif MODE == 4:
        offset = row * WIDTH + (WIDTH - 1 - col)
    else:
        offset = row * WIDTH + col
    val = tl.load(src + offset, active, other=-13.).to(tl.float32)
    res = val + tl.max(val, 1)[:, None]
    if MODE == 5:
        tl.store(dst + offset, res)
    else:
        tl.store(dst + offset, res, active)


@pytest.mark.parametrize("width,mode", [(512, 0), (1024, 0), (2048, 0), (1024, 1), (1024, 2), (1024, 3), (1024, 4)])
@pytest.mark.parametrize("dtype,size", [("fp16", 2), ("fp32", 4)])
def test_row_dma_lowering(tmp_path, monkeypatch, width, mode, dtype, size):
    from triton._C import libtriton
    from triton.backends.compiler import GPUTarget
    from triton.compiler import ASTSource
    if not hasattr(libtriton, "xpu"):
        pytest.skip("requires an XPU compiler")
    from triton.backends.xpu import compiler
    ir = []
    lower = compiler.llvm19_toolchain.llir_to_asm

    def capture(code, *args, **kwargs):
        ir.append(code)
        return lower(code, *args, **kwargs)

    monkeypatch.setattr(compiler.llvm19_toolchain, "llir_to_asm", capture)
    monkeypatch.setenv("TRITON_ALWAYS_COMPILE", "1")
    monkeypatch.setenv("TRITON_CACHE_DIR", str(tmp_path / "cache"))
    src = ASTSource(_row, {"src": "*" + dtype, "dst": "*" + dtype, "n": "i32"},
                    constexprs={"WIDTH": width, "MODE": mode})
    k = triton.compile(src, target=GPUTarget("cuda", 3, 1), options=dict(num_warps=8, num_stages=1, is_sdnn=False))
    assert k.asm["xpubin"] and len(ir) == 1
    lanes = width // 64
    for op in ("gm2lm", "lm2gm"):
        sizes = re.findall(r"call void @llvm\.xpu\." + op + r"_v3\([^\n]+i32 ([%0-9]+)\)", ir[0])
        assert sizes == ([str(size * lanes)] if mode == 0 else [str(size)] * lanes)


@pytest.mark.parametrize("width,mode", [(512, 0), (1024, 0), (2048, 0), (1024, 1), (1024, 2), (1024, 3),
                                        (1024, 4), (1024, 5)])
@pytest.mark.parametrize("dtype", [torch.float16, torch.float32, torch.bfloat16])
def test_row_dma_values(width, mode, dtype):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires a KL3 device")
    rows = 5
    col = torch.arange(width)
    pitch = {2: width * 2, 3: width + 1}.get(mode, width)
    offset = torch.arange(rows)[:, None] * pitch + (2 * col if mode == 2 else col)
    data = (torch.arange(pitch * rows + 16) % 37 - 18).to(dtype)
    src = data.cuda()
    for n in (0, 1, 3, rows):
        expected = torch.full_like(data, -73)
        active = torch.arange(rows)[:, None] < n
        if mode == 1:
            active = active & (col % 3 != 1)
        val = torch.where(active, data[offset].float(), -13.)
        res = val + val.amax(1, keepdim=True)
        expected[offset] = torch.where(active if mode != 5 else torch.ones_like(active), res, -73.).to(dtype)
        dst = torch.full_like(src, -73)
        _row[(rows, )](src, dst, n, width, mode, num_warps=8, num_stages=1, is_sdnn=False)
        assert torch.equal(dst.cpu(), expected)
        assert torch.equal(src.cpu(), data)
