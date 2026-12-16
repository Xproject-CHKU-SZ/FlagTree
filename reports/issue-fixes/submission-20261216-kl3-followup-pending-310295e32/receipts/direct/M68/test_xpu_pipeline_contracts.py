"""KL3 compiler checks for row layouts, staged buffers and activation rounding."""
import pytest

import triton
import triton.language as tl
from triton._C import libtriton
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu"), reason="XPU build required")

if hasattr(libtriton, "xpu"):
    import triton.experimental.tle.language as tle
    from triton.language.extra.xpu import libdevice


def _compile(fn, types, constants, **options):
    source = ASTSource(fn, types, constexprs=constants)
    opts = dict(is_sdnn=False, num_warps=8, num_stages=1)
    opts.update(options)
    kernel = triton.compile(source, target=GPUTarget("cuda", 3, 1), options=opts)
    assert not kernel.metadata.is_sdnn
    assert kernel.asm["xpubin"]
    return kernel.asm["xpubin"]


@triton.jit
def _row_sum(ad, od, N, ROWS: tl.constexpr, COLS: tl.constexpr, DTYPE: tl.constexpr, STAGES: tl.constexpr):
    row = tl.program_id(0) * ROWS
    buf = tle.gpu.alloc([ROWS, COLS], dtype=DTYPE, scope=tle.gpu.lmem)
    dst = tle.gpu.alloc([ROWS], dtype=tl.float32, scope=tle.gpu.lmem)
    r = tl.broadcast_to(tl.arange(0, ROWS)[:, None], (ROWS, COLS))
    c = tl.broadcast_to(tl.arange(0, COLS)[None, :], (ROWS, COLS))
    p = tle.gpu.local_ptr(buf, (r, c))
    op = tle.gpu.local_ptr(dst, (tl.arange(0, ROWS), ))
    acc = tl.zeros([ROWS], tl.float32)
    for k in tl.range(0, N, COLS, num_stages=STAGES):
        tle.gpu.copy(ad, buf, [ROWS, COLS], [row, k])
        acc += tl.sum(tl.load(p).to(tl.float32), 1)
    tl.store(op, acc)
    tle.gpu.copy(dst, od, [ROWS], [row])


@pytest.mark.parametrize("dt, ty", [("fp32", tl.float32), ("fp16", tl.float16), ("bf16", tl.bfloat16)])
@pytest.mark.parametrize("cols", [8, 16])
@pytest.mark.parametrize("stages", [1, 2, 3])
def test_staged_row_pointer(monkeypatch, dt, ty, cols, stages):
    monkeypatch.setenv("TRITONXPU_TLE_PIPELINE", "1")
    types = dict(ad=f"tensordesc<{dt}[64, {cols}]>", od="tensordesc<fp32[64]>", N="i32")
    kw = dict(ROWS=64, COLS=cols, DTYPE=ty, STAGES=stages)
    _compile(_row_sum, types, kw, num_warps=4, num_stages=stages)


@triton.jit
def _reuse(x, y, OP: tl.constexpr, BLK: tl.constexpr, FORCE: tl.constexpr):
    idx = tl.arange(0, BLK)
    v = tl.load(x + idx)
    tmp = v.to(tl.float32) if FORCE else v
    if OP == 0:
        u = libdevice.tanh(tmp)
    else:
        u = libdevice.erf(tmp)
    if FORCE:
        u = u.to(v.dtype)
    tl.store(y + idx, u.to(tl.float32) + v.to(tl.float32))


@pytest.mark.parametrize("dt, op", [("bf16", 0), ("fp16", 1), ("bf16", 1)])
@pytest.mark.parametrize("scalar", [False, True])
def test_activation_rounds_before_reuse(dt, op, scalar):
    types = dict(x="*" + dt, y="*fp32")
    # A final narrow store would hide a missing intermediate rounding.
    direct, explicit = [
        _compile(_reuse, types, dict(OP=op, BLK=1024, FORCE=force), isCloseVectorization=scalar)
        for force in (False, True)
    ]
    assert direct == explicit


@triton.jit
def _thin(x, y, R: tl.constexpr, C: tl.constexpr, CAST: tl.constexpr):
    row = tl.program_id(0) * R + tl.arange(0, R)
    col = tl.arange(0, C)
    i = row[:, None] * C + col[None, :]
    v = tl.load(x + i)
    if CAST:
        v = v.to(tl.float32)
    tl.store(y + i, v + v)


@pytest.mark.parametrize("dt, cast", [("fp32", False), ("fp16", False), ("bf16", False), ("fp16", True), ("bf16", True)])
@pytest.mark.parametrize("cols", [2, 8, 16, 32, 64])
def test_short_row_distribution(monkeypatch, tmp_path, dt, cast, cols):
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "pr"))
    monkeypatch.setenv("TRITON_ALWAYS_COMPILE", "1")
    _compile(_thin, dict(x="*" + dt, y="*" + dt), dict(R=64, C=cols, CAST=cast))
    layout = (tmp_path / "pr.make_llir.repro.mlir").read_text()
    groups = 64 if cols < 64 else 1
    assert f"groupsPerCluster = [{groups}, 1]" in layout
