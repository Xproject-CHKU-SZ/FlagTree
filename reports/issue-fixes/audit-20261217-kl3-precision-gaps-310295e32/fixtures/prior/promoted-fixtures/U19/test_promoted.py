"""Storage-to-FP32 guard regressions. Run only after site qualification."""
import torch,pytest,triton
import triton.language as tl
from triton.language.extra.xpu import libdevice

@triton.jit
def _activation(x, y, B: tl.constexpr, op: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    a = tl.load(x + i).to(tl.float32)
    if op == 0:
        out = tl.sigmoid(a)
    elif op == 1:
        out = a * tl.sigmoid(a)
    elif op == 2:
        out = tl.sigmoid(a) * a
    elif op == 3:
        out = a / (1. + tl.exp(-a))
    else:
        out = 1. / (2. + tl.exp(-a))
    tl.store(y + i, out)

GROUP='U19'
CASES=[('_activation', 'fp16', {'B': 8192, 'op': 0}, {'num_stages': 1, 'num_warps': 4, 'is_sdnn': False}), ('_activation', 'fp16', {'B': 8192, 'op': 1}, {'num_stages': 1, 'num_warps': 4, 'is_sdnn': False}), ('_activation', 'fp16', {'B': 8192, 'op': 2}, {'num_stages': 1, 'num_warps': 4, 'is_sdnn': False}), ('_activation', 'bf16', {'B': 8192, 'op': 0}, {'num_stages': 1, 'num_warps': 4, 'is_sdnn': False}), ('_activation', 'bf16', {'B': 8192, 'op': 1}, {'num_stages': 1, 'num_warps': 4, 'is_sdnn': False}), ('_activation', 'bf16', {'B': 8192, 'op': 2}, {'num_stages': 1, 'num_warps': 4, 'is_sdnn': False})]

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
