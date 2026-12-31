"""KL3: a folded prefix and an aligned address proof are both required for block DMA."""
import pytest
import torch
import triton
import triton.language as tl


@triton.jit
def _read(src, out, n, MODE: tl.constexpr, PERIOD: tl.constexpr, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    active = i < n
    if MODE == 0:
        addr = i
    elif MODE == 1 or MODE == 2 or MODE == 10:
        addr = i // PERIOD
    elif MODE == 3:
        addr = i % PERIOD
    elif MODE == 4:
        addr = i * 3
    elif MODE == 5:
        addr = (i + 1) // PERIOD
    elif MODE == 6:
        addr = 2 * BLOCK - 1 - i
    elif MODE == 8:
        addr = i + 16
    elif MODE == 9:
        addr = tl.full((BLOCK,), 17, tl.int32)
    elif MODE == 11:
        addr = (i + 1) % PERIOD
    else:
        addr = i
        active = active & (i % 3 != 1)
    if MODE == 2 or MODE == 7 or MODE == 10:
        value = tl.load(src + addr, active, other=-13)
    else:
        value = tl.load(src + addr, active)
    if MODE == 10:
        tl.store(out + i, value + 1)
    else:
        tl.store(out + i, value + 1, i < n)


# Eight values per core. Only whole packets can share a quotient or
# advance without wrapping a remainder. A filled tail needs separate slots.
CASES = [(0, 24, 1), (1, 24, 0), (1, 23, -1), (2, 24, -1), (3, 24, 1), (3, 23, -1),
         (4, 24, -1), (5, 24, -1), (6, 24, -1), (7, 24, -1), (8, 24, 1), (9, 24, 0),
         (10, 24, -1), (11, 24, -1)]


@pytest.mark.parametrize("mode,period,state", CASES)
def test_prefix_read_lowering(tmp_path, monkeypatch, mode, period, state):
    from triton._C import libtriton
    from triton.backends.compiler import GPUTarget
    from triton.compiler import ASTSource
    if not hasattr(libtriton, "xpu"):
        pytest.skip("requires an XPU compiler")
    monkeypatch.setenv("TRITON_ALWAYS_COMPILE", "1")
    monkeypatch.setenv("TRITON_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "prefix"))
    src = ASTSource(_read, {"src": "*fp32", "out": "*fp32", "n": "i32"},
                    constexprs={"MODE": mode, "PERIOD": period, "BLOCK": 512})
    kernel = triton.compile(src, target=GPUTarget("cuda", 3, 1),
                            options=dict(num_warps=4, num_stages=1, is_sdnn=False))
    assert kernel.asm["xpubin"]
    ir = (tmp_path / "prefix.make_llir.repro.mlir").read_text()
    dmas = [s for s in ir.splitlines() if '"triton_xpu.gm2lm"' in s]
    loads = [s for s in ir.splitlines() if '"triton_xpu.load"' in s]
    assert len(dmas) == 1 and loads
    assert f"offsetState = {state} : si32" in dmas[0]
    assert f"fixedStride = {state if state >= 0 else -2147483648} : si32" in dmas[0]
    assert all(f"stride = {int(state != 0)} : si32" in s for s in loads)
    if mode == 7:
        assert "xi1," in dmas[0]


@pytest.mark.parametrize("mode,period", [(m, p) for m, p, _ in CASES])
@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
def test_prefix_read_values(mode, period, dtype):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires a KL3 device")
    data = (torch.arange(3072) % 113 + 1).to(dtype)
    x = data.cuda()
    out = torch.empty(1040, dtype=dtype, device="cuda")
    for n in (0, 1, 129, 512, 773):
        i = torch.arange(n)
        idx = (i, i // period, i // period, i % period, i * 3, (i + 1) // period, 1023 - i, i,
               i + 16, torch.full_like(i, 17), i // period, (i + 1) % period)[mode]
        expected = data[idx]
        if mode == 7:
            expected[i % 3 == 1] = -13
        out.fill_(-37)
        _read[(2, )](x, out, n, mode, period, 512, num_warps=4, num_stages=1, is_sdnn=False)
        actual = out.cpu()
        assert torch.equal(actual[:n], expected + 1)
        if mode == 10:
            assert (actual[n:1024] == -12).all()
        assert (actual[1024 if mode == 10 else n:] == -37).all()


@triton.jit
def _row_packets(x, m, y, N: tl.constexpr, R: tl.constexpr, D: tl.constexpr,
                 X: tl.constexpr, B: tl.constexpr, KIND: tl.constexpr):
    i = tl.program_id(0) * X + tl.arange(0, X)[:, None]
    lane = tl.arange(0, B)[None, :]
    a = tl.full((X, B), 0, tl.float32)
    b = tl.full((X, B), 0, tl.float32)
    for off in range(0, N, B):
        j = off + lane
        keep = (j < N) & (i < R)
        xval = tl.load(x + (i % D + D * j + (N * D) * (i // D)), keep, other=0).to(tl.float32)
        if KIND == 0:
            pos = j + (i // D) * N
        elif KIND == 1:
            pos = (j * 2) + (i // D) * N * 2
        elif KIND == 2:
            pos = j + (i // D) * N
            keep = keep & (j % 3 != 1)
        else:
            pos = (N - 1 - j) + (i // D) * N
        weight = tl.load(m + pos, keep, other=0).to(tl.float32)
        a = tl.where(keep, a + xval * weight, a)
        b = tl.where(keep, b + weight, b)
    idx = tl.program_id(0) * X + tl.arange(0, X)
    tl.store(y + idx, tl.sum(a, 1), idx < R)
    tl.store(y + R + idx, tl.sum(b, 1), idx < R)


@pytest.mark.parametrize("n", [119, 151])
@pytest.mark.parametrize("kind", range(4))
def test_prefix_row_packets_ir(tmp_path, monkeypatch, n, kind):
    from triton._C import libtriton
    from triton.backends.compiler import GPUTarget
    from triton.compiler import ASTSource
    if not hasattr(libtriton, "xpu"):
        pytest.skip("requires an XPU compiler")
    monkeypatch.setenv("TRITON_ALWAYS_COMPILE", "1")
    monkeypatch.setenv("TRITON_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "row"))
    src = ASTSource(_row_packets, {"x": "*fp16", "m": "*i64", "y": "*fp32"},
                    constexprs={"N": n, "R": 3 * 256, "D": 256, "X": 32, "B": 128, "KIND": kind},
                    attrs={(i,): [("tt.divisibility", 16)] for i in range(3)})
    triton.compile(src, target=GPUTarget("cuda", 3, 1),
                   options=dict(num_warps=16, num_stages=1, buffer_size_limit=512, is_sdnn=False))
    ir = (tmp_path / "row.make_llir.repro.mlir").read_text()
    dmas = [l for l in ir.splitlines() if '"triton_xpu.gm2lm"' in l]
    assert len(dmas) == 2
    assert not any("fixedStride = 1 :" in l for l in dmas if "ptr<f16>" in l)
    assert any("fixedStride = 1 :" in l and "ptr<i64>" in l for l in dmas) == (kind == 0)


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("n,d", [(31, 96), (119, 256), (151, 256), (195, 320)])
def test_prefix_row_packets_values(dtype, n, d):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires a KL3 device")
    rows = 3 * d - 5
    data = (torch.arange(3*n*d).reshape(3, n, d) % 13 - 6).to(dtype)
    mask = torch.arange(3*n).reshape(3, n) % 5
    mask[0].zero_()
    x, m = data.cuda(), mask.cuda()
    y = torch.full((2 * rows + 256,), -71., device="cuda")
    _row_packets[(triton.cdiv(rows, 32),)](x, m, y[128:-128], n, rows, d, 32, 128, 0,
                                            num_warps=16, num_stages=1, buffer_size_limit=512, is_sdnn=False)
    w = mask.unsqueeze(-1).expand_as(data).float()
    expected = torch.cat([(data.float() * w).sum(1).flatten()[:rows], w.sum(1).flatten()[:rows]])
    got = y.cpu()
    assert torch.equal(got[128:-128], expected)
    assert (got[:128] == -71).all() and (got[-128:] == -71).all()
    assert torch.equal(x.cpu(), data) and torch.equal(m.cpu(), mask)

@triton.jit
def _periodic(src, dst, n, PERIOD: tl.constexpr, BLOCK: tl.constexpr, FILL: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    if FILL:
        x = tl.load(src + i % PERIOD, i < n, other=-13)
        tl.store(dst + i, x)
    else:
        x = tl.load(src + i % PERIOD, i < n)
        tl.store(dst + i, x, i < n)


@pytest.mark.parametrize("period,run", [(12, 4), (24, 8), (48, 16), (96, None), (33, None)])
@pytest.mark.parametrize("fill", [False, True])
def test_periodic_prefix_ir(tmp_path, monkeypatch, period, run, fill):
    from triton._C import libtriton
    from triton.backends.compiler import GPUTarget
    from triton.compiler import ASTSource
    if not hasattr(libtriton, "xpu"):
        pytest.skip("requires an XPU compiler")
    monkeypatch.setenv("TRITON_ALWAYS_COMPILE", "1")
    monkeypatch.setenv("TRITON_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "periodic"))
    src = ASTSource(_periodic, {"src": "*fp32", "dst": "*fp32", "n": "i32"},
                    constexprs={"PERIOD": period, "BLOCK": 2048, "FILL": fill})
    kernel = triton.compile(src, target=GPUTarget("cuda", 3, 1),
                            options=dict(num_warps=4, num_stages=1, is_sdnn=False))
    assert kernel.asm["xpubin"]
    ir = (tmp_path / "periodic.make_llir.repro.mlir").read_text()
    if run:
        assert f"xpu.prefix_run = {run} : i32" in ir
    else:
        assert "xpu.prefix_run" not in ir


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("period", [12, 24, 48, 384])
@pytest.mark.parametrize("fill", [False, True])
def test_periodic_prefix_values(dtype, period, fill):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires a KL3 device")
    block = 32768 if period == 384 else 2048
    size = 2 * block
    data = ((torch.arange(period + 64) * 29) % 251).to(dtype)
    src = data.cuda()
    dst = torch.empty(size + 64, dtype=dtype, device="cuda")
    for n in (0, 1, period - 1, period, period + 1, block - 1, block + 1, size):
        dst.fill_(-37)
        _periodic[(2,)](src[32:], dst[32:], n, period, block, fill,
                        num_warps=4, num_stages=1, is_sdnn=False)
        expected = torch.full((size + 64,), -37, dtype=dtype)
        expected[32:32 + n] = data[32 + torch.arange(n) % period]
        if fill:
            expected[32 + n:32 + size] = -13
        assert torch.equal(dst.cpu(), expected)
        assert torch.equal(src.cpu(), data)


@triton.jit
def _offset_read(x, y, n, P: tl.constexpr, D: tl.constexpr, S: tl.constexpr,
                 KIND: tl.constexpr, B: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    row = (i + 1) // D if KIND == 3 else i // D
    index = i % P + S * row
    if KIND == 0:
        val = tl.load(x + index)
        tl.store(y + i, val)
    elif KIND == 1:
        val = tl.load(x + index, i < n, other=-13)
        tl.store(y + i, val)
    elif KIND == 4:
        keep = (i < n) & (i % 5 != 1)
        val = tl.load(x + index, keep, other=-13)
        tl.store(y + i, val)
    else:
        val = tl.load(x + index, i < n)
        tl.store(y + i, val, i < n)


@pytest.mark.parametrize("p,d,s,kind,run", [
    (24, 144, 24, 0, 8), (24, 144, 24, 1, 8), (24, 144, 24, 2, 8),
    (24, 144, 24, 3, None), (24, 144, 24, 4, None),
    (24, 145, 24, 2, None), (24, 144, 25, 2, None), (24, 144, 28, 2, 4),
])
def test_row_offset_ir(tmp_path, monkeypatch, p, d, s, kind, run):
    from triton._C import libtriton
    from triton.backends.compiler import GPUTarget
    from triton.compiler import ASTSource
    if not hasattr(libtriton, "xpu"):
        pytest.skip("requires an XPU compiler")
    monkeypatch.setenv("TRITON_ALWAYS_COMPILE", "1")
    monkeypatch.setenv("TRITON_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "offset"))
    src = ASTSource(_offset_read, {"x": "*fp32", "y": "*fp32", "n": "i32"},
                    constexprs={"P": p, "D": d, "S": s, "KIND": kind, "B": 2048})
    k = triton.compile(src, target=GPUTarget("cuda", 3, 1),
                       options=dict(num_warps=4, num_stages=1, is_sdnn=False))
    assert k.asm["xpubin"]
    ir = (tmp_path / "offset.make_llir.repro.mlir").read_text()
    if run:
        assert f"xpu.prefix_run = {run} : i32" in ir
    else:
        assert "xpu.prefix_run" not in ir


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16, torch.int64])
@pytest.mark.parametrize("p,d,s,kind", [(24, 144, 24, 0), (24, 144, 24, 1),
                                         (24, 144, 24, 2), (24, 144, 24, 3),
                                         (24, 144, 24, 4), (24, 144, 28, 2)])
def test_row_offset_values(dtype, p, d, s, kind):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires KL3")
    data = ((torch.arange(2048) * 31) % 227).to(dtype)
    x = data.cuda()
    y = torch.empty(4096 + 128, device="cuda", dtype=dtype)
    i = torch.arange(4096)
    idx = i % p + s * ((i + int(kind == 3)) // d)
    for n in ([4096] if kind == 0 else [0, 1, 7, 8, 143, 144, 145, 2067, 4096]):
        y.fill_(-37)
        _offset_read[(2, )](x, y[64:-64], n, p, d, s, kind, 2048,
                            num_warps=4, num_stages=1, is_sdnn=False)
        keep = i < n
        if kind == 4:
            keep &= i % 5 != 1
        ref = torch.where(keep, data[idx], -13 if kind in (1, 4) else -37)
        got = y.cpu()
        assert torch.equal(got[64:-64], ref)
        assert (got[:64] == -37).all() and (got[-64:] == -37).all()
        assert torch.equal(x.cpu(), data)
