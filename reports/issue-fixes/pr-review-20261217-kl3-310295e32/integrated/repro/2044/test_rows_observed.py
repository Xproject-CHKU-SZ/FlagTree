"""Public in-place result, short rows, inactive programs and whole tiles. KL3 only."""
import torch
import triton
import triton.language as tl
import pytest

@triton.jit
def _row_softmax(x, ROWS: tl.constexpr, WIDTH: tl.constexpr, BLOCK: tl.constexpr, COLS: tl.constexpr):
    row = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    col = tl.arange(0, COLS)[None, :]
    valid = (row < ROWS) & (col < WIDTH)
    offsets = row * WIDTH + col
    v = tl.load(x + offsets, valid, other=-float('inf')).to(tl.float32)
    peak = tl.max(v, 1)
    num = tl.exp(v - peak[:, None])
    den = tl.sum(tl.where(valid, num, 0.), 1)
    tl.store(x + offsets, num / den[:, None], valid)

@triton.jit
def _full_softmax(x, ROWS: tl.constexpr, WIDTH: tl.constexpr, BLOCK: tl.constexpr, COLS: tl.constexpr):
    row = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    col = tl.arange(0, COLS)[None, :]
    offsets = row * WIDTH + col
    v = tl.load(x + offsets).to(tl.float32)
    peak = tl.max(v, 1)
    num = tl.exp(v - peak[:, None])
    den = tl.sum(num, 1)
    tl.store(x + offsets, num / den[:, None])

@triton.jit
def _row_pre(x, before, ROWS: tl.constexpr, WIDTH: tl.constexpr, BLOCK: tl.constexpr, COLS: tl.constexpr):
    row = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    col = tl.arange(0, COLS)[None, :]
    valid = (row < ROWS) & (col < WIDTH)
    offsets = row * WIDTH + col
    v = tl.load(x + offsets, valid, other=-float('inf')).to(tl.float32)
    peak = tl.max(v, 1)
    num = tl.exp(v - peak[:, None])
    den = tl.sum(tl.where(valid, num, 0.), 1)
    tl.store(before + offsets, num / den[:, None], valid)

@triton.jit
def _full_pre(x, before, ROWS: tl.constexpr, WIDTH: tl.constexpr, BLOCK: tl.constexpr, COLS: tl.constexpr):
    row = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    col = tl.arange(0, COLS)[None, :]
    offsets = row * WIDTH + col
    v = tl.load(x + offsets).to(tl.float32)
    peak = tl.max(v, 1)
    num = tl.exp(v - peak[:, None])
    den = tl.sum(num, 1)
    tl.store(before + offsets, num / den[:, None])

@pytest.mark.parametrize("dtype", [torch.float32,torch.float16,torch.bfloat16])
@pytest.mark.parametrize("cols,width", [(16,12),(32,28),(16,16),(32,32)])
@pytest.mark.parametrize("scalar", [False,True])
def test_rows(dtype,cols,width,scalar):
    assert triton.runtime.driver.active.get_current_target().arch == 3
    masked = cols != width
    rows = 144 if masked else 128
    op = _row_softmax if masked else _full_softmax
    # Data and guard values are exactly representable in all three formats.
    i=torch.arange(rows*width).view(rows,width)
    data=(((i*7+i//width*3)%17)-8).float()/8
    guard=128*width
    source=torch.full((rows*width+2*guard,),-73.,dtype=dtype)
    source[guard:-guard]=data.flatten().to(dtype)
    work=source.cuda()
    ref=work[guard:-guard].view(rows,width).float().softmax(1).cpu()
    op[(triton.cdiv(rows,128),)](work[guard:-guard],rows,width,128,cols,
                 is_sdnn=False,num_warps=8,num_stages=1,buffer_size_limit=512,isCloseVectorization=scalar)
    got=work.cpu()
    assert torch.equal(got[:guard],source[:guard]) and torch.equal(got[-guard:],source[-guard:])
    raw=got[guard:-guard].view(rows,width)
    assert raw.dtype==dtype and torch.isfinite(raw).all() and (raw>0).all()
    if dtype==torch.float32:
        assert torch.all((raw-ref).abs()<=0.0003+0.0003*ref.abs())
    else:
        observe = _row_pre if masked else _full_pre
        values=source.cuda()
        tmp=torch.full_like(values,-73.,dtype=torch.float32)
        observe[(triton.cdiv(rows,128),)](values[guard:-guard],tmp[guard:-guard],rows,width,128,cols,
                 is_sdnn=False,num_warps=8,num_stages=1,buffer_size_limit=512,isCloseVectorization=scalar)
        assert torch.equal(values.cpu(),source)
        x=tmp.cpu()
        assert (x[:guard]==-73).all() and (x[-guard:]==-73).all()
        pre=x[guard:-guard].view(rows,width)
        # Keep both diagnostics. Convert the observed value with the host reference rounding.
        rounded=pre.to(dtype)
        error=(pre-ref).abs()
        print("writeback",dtype,width,scalar,"peak",float(error.max()),
              "vs rounded eager",int((raw!=ref.to(dtype)).sum()),
              "vs rounded pre",int((raw!=rounded).sum()))
        assert torch.isfinite(pre).all()
        tol=0.003 if dtype==torch.float16 else 0.0003
        assert (error<=tol+tol*ref.abs()).all()
        assert torch.equal(raw.view(torch.int16),rounded.view(torch.int16))
        assert (raw.float()-ref).abs().max()<=tol*(1+ref.abs()).max()+(rounded.float()-pre).abs().max()
