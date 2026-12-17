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
        assert torch.equal(raw,ref.to(dtype))
        if dtype==torch.float16:
            # Bound every possible pre-rounding value, without inferring it from the midpoint.
            for v in (-torch.inf,torch.inf):
                neighbor=torch.nextafter(raw,torch.full_like(raw,v)).float()
                bound=(raw.float()+neighbor)*0.5
                assert torch.all((bound-ref).abs()<=0.003+0.003*ref.abs())
