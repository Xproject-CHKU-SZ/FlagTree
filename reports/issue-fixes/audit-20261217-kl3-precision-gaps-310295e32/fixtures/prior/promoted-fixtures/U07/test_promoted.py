"""Storage-to-FP32 guard regressions. Run only after site qualification."""
import torch,pytest,triton
import triton.language as tl
from triton.language.extra.xpu import libdevice

@triton.jit
def _activation(src, dst, N: tl.constexpr, BLOCK: tl.constexpr, MODE: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    x = tl.load(src + i, i < N, 0.).to(tl.float32)
    if MODE == 0:
        y = x / (1. + tl.exp(-x))
    elif MODE == 1:
        y = tl.sigmoid(x)
    elif MODE == 2:
        y = x * tl.sigmoid(x)
    elif MODE == 3:
        y = x * tl.sigmoid(x * 1.702)
    else:
        y = 1. / (tl.exp(-x) + 1.)
    tl.store(dst + i, y, i < N)

@triton.jit
def _silu_kernel(src, dst, BLOCK: tl.constexpr):
    offsets = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    x = tl.load(src + offsets).to(tl.float32)
    tl.store(dst + offsets, x / (1.0 + tl.exp(-x)))

GROUP='U07'
CASES=[('_silu_kernel', 'fp16', {'BLOCK': 8192}, {'num_stages': 1, 'num_warps': 8, 'is_sdnn': True}), ('_activation', 'fp16', {'N': 8192, 'BLOCK': 8192, 'MODE': 1}, {'num_stages': 1, 'num_warps': 8, 'is_sdnn': True}), ('_activation', 'fp16', {'N': 8192, 'BLOCK': 8192, 'MODE': 2}, {'num_stages': 1, 'num_warps': 8, 'is_sdnn': True}), ('_silu_kernel', 'bf16', {'BLOCK': 8192}, {'num_stages': 1, 'num_warps': 8, 'is_sdnn': True}), ('_activation', 'bf16', {'N': 8192, 'BLOCK': 8192, 'MODE': 1}, {'num_stages': 1, 'num_warps': 8, 'is_sdnn': True}), ('_activation', 'bf16', {'N': 8192, 'BLOCK': 8192, 'MODE': 2}, {'num_stages': 1, 'num_warps': 8, 'is_sdnn': True})]

@pytest.mark.parametrize("name,ty,constants,options",CASES)
def test_fp32_math(name,ty,constants,options):
    dtype={"fp16":torch.float16,"bf16":torch.bfloat16}[ty]
    n=8192
    host=torch.linspace(-8.,8.,n).to(dtype)
    host[:4]=torch.tensor([0.,-0.,.25,-.25],dtype=dtype)
    src=host.cuda()
    padded=torch.full((n+128,),-979.,device="cuda",dtype=torch.float32)
    args=[src,padded[64:-64]]
    if GROUP=="M139":
        args.append(n)
    width=constants.get("BLOCK",constants.get("B"))
    assert n%width==0
    globals()[name][(n//width,)](*args,**constants,**options)
    result=padded.cpu()
    assert (result[:64]==-979.).all() and (result[-64:]==-979.).all()
    assert torch.equal(src.cpu().view(torch.int16),host.view(torch.int16))
    actual=result[64:-64]
    x=host.double()
    if GROUP in ("F17","U24"):
        ref=torch.exp2(x)
    elif GROUP=="M139":
        ref=x.erf()
    elif GROUP=="U05":
        ref=x.tanh()
    else:
        plain=constants.get("MODE")==1 or constants.get("op")==0
        ref=x.sigmoid() if plain else x*x.sigmoid()
    if GROUP in ("M139","U05"):
        assert torch.equal(actual[:2].view(torch.int32),host[:2].float().view(torch.int32))
    assert torch.isfinite(actual).all()
    torch.testing.assert_close(actual,ref.float(),atol=3e-4,rtol=3e-4)
