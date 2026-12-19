import pytest
import torch
import triton
import triton.language as tl
import triton.experimental.tle.language as tle
from triton.language.extra.xpu import libdevice
from triton.tools.tensor_descriptor import TensorDescriptor


@triton.jit
def _regular(src, dst, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    tl.store(dst + i, libdevice.tanh(tl.load(src + i)))


@triton.jit
def _local(src, dst, ROWS: tl.constexpr, COLS: tl.constexpr):
    buf = tle.gpu.alloc([ROWS, COLS], dtype=tl.float32, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, ROWS)[:, None], (ROWS, COLS))
    cols = tl.broadcast_to(tl.arange(0, COLS)[None, :], (ROWS, COLS))
    ptr = tle.gpu.local_ptr(buf, (rows, cols))
    start = tl.program_id(0) * ROWS
    tle.gpu.copy(src, buf, [ROWS, COLS], [start, 0])
    tl.store(ptr, libdevice.tanh(tl.load(ptr)))
    tle.gpu.copy(buf, dst, [ROWS, COLS], [start, 0])


def _inputs():
    # Cover both zeros, the subnormal/normal transition, and both neighbors
    # of each branch threshold, even when not representable in binary16.
    edges = torch.tensor([0, 1, 0x007fffff, 0x00800000, 0x33800000,
                          0x397fffff, 0x39800000, 0x39800001,
                          0x3d7fffff, 0x3d800000, 0x3d800001,
                          0x417fffff, 0x41800000, 0x41800001,
                          0x7f7fffff, 0x7f800000, 0x7fc12345],
                         dtype=torch.int32).view(torch.float32)
    edges = torch.cat((edges, -edges))
    block = edges.repeat(triton.cdiv(1024, edges.numel()))[:1024]
    half_patterns = torch.arange(65536, dtype=torch.int32).short().view(torch.float16)
    near_zero = torch.linspace(-0.125, 0.125, 8192)
    moderate = torch.linspace(-16., 16., 8192)
    bits = torch.randint(-2**31, 2**31, (8192,), dtype=torch.int32,
                         generator=torch.Generator().manual_seed(61))
    return torch.cat((half_patterns.float(), block, near_zero, moderate, bits.view(torch.float32)))



def test_direct_half():
    x=torch.arange(-32768,32768,dtype=torch.int32).short().view(torch.float16)
    xx=x.cuda()
    y=torch.full((x.numel()+128,),-73,dtype=torch.float16,device='cuda')
    _regular[(x.numel()//256,)](xx,y[64:-64],256,num_warps=4,num_stages=1)
    z=y.cpu()
    assert torch.equal(xx.cpu().view(torch.int16),x.view(torch.int16))
    assert (z[:64]==-73).all() and (z[-64:]==-73).all()
    out=z[64:-64]
    expected=x.float().tanh()
    torch.testing.assert_close(out.float(),expected,atol=.003,rtol=.003,equal_nan=True)
    assert torch.equal(torch.signbit(out[x==0]),torch.signbit(x[x==0]))
    assert torch.equal(out[x.abs()>=16],x[x.abs()>=16].sign())
