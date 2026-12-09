"""Write the product tile at its consumer's physical strides."""
import torch
import triton
import triton.language as tl
from torch._inductor.lowering import fallback_handler, register_lowering


@triton.jit
def _direct_product(A, B, C, H:tl.constexpr, M:tl.constexpr, K:tl.constexpr, N:tl.constexpr,
                    A0:tl.constexpr, A1:tl.constexpr, A2:tl.constexpr, A3:tl.constexpr,
                    B0:tl.constexpr, B1:tl.constexpr, B2:tl.constexpr, B3:tl.constexpr,
                    C0:tl.constexpr, C1:tl.constexpr, C2:tl.constexpr,
                    BM:tl.constexpr, BK:tl.constexpr, BN:tl.constexpr):
    tile = tl.program_id(0)
    heads = tile // (triton.cdiv(M,BM)*triton.cdiv(N,BN))
    batch, head = heads // H, heads % H
    rows = (tile // triton.cdiv(N,BN) % triton.cdiv(M,BM))*BM + tl.arange(0,BM)
    cols = tile % triton.cdiv(N,BN)*BN + tl.arange(0,BN)
    inner = tl.arange(0,BK)
    left = tl.load(A + batch*A0 + head*A1 + rows[:,None]*A2 + inner[None,:]*A3,
                   (rows[:,None]<M) & (inner[None,:]<K),other=0.)
    right = tl.load(B + batch*B0 + head*B1 + inner[:,None]*B2 + cols[None,:]*B3,
                    (inner[:,None]<K) & (cols[None,:]<N),other=0.)
    value = tl.dot(left,right,input_precision="ieee")
    tl.store(C + batch*C0 + head*C1 + rows[:,None]*C2 + cols[None,:],value,
             (rows[:,None]<M) & (cols[None,:]<N))


def _output(x,y,order):
    shape = (*x.shape[:-1],y.shape[-1])
    return x.new_empty(tuple(shape[a] for a in order))

def can_emit(x, y, order, *, ranks=(4,)):
    if (sorted(order) != list(range(4)) or order[-1] != 3 or
            not all(isinstance(v, torch.Tensor) and v.ndim in ranks and v.dtype == torch.float32
                    and v.device.type == 'cuda' and v.layout == torch.strided
                    and not v.is_neg() and not v.is_conj()
                    and all(type(s) is int and s > 0 for s in v.shape)
                    and all(type(s) is int and s >= 0 for s in v.stride())
                    and sum((n-1)*s for n,s in zip(v.shape,v.stride())) < 2**31
                    for v in (x, y))):
        return False
    k = x.size(-1)
    return (x.device == y.device and x.shape[:-2] == y.shape[:-2] and k == y.size(-2)
            and 2 <= k <= 256 and 16 <= y.size(-1) <= 256 and (x.numel()//k)*y.size(-1) < 2**31)


@torch.library.custom_op('flagtree_p800::matrix_output_layout', mutates_args=())
def _product(x:torch.Tensor,y:torch.Tensor,order:list[int])->torch.Tensor:
    from ._p800_inductor_gelu import _on_p800
    if not can_emit(x,y,order) or not _on_p800(x.device):
        return torch.matmul(x,y).permute(order).contiguous()
    b,h,m,k = x.shape
    n = y.shape[-1]
    out = _output(x,y,order)
    stride = [out.stride(order.index(i)) for i in range(4)]
    bm = max(16, min(256 if b*h >= 12 else 32, triton.next_power_of_2(m)))
    bk, bn = max(16,triton.next_power_of_2(k)), min(64,triton.next_power_of_2(n))
    total = b*h*triton.cdiv(m,bm)*triton.cdiv(n,bn)
    _direct_product[(total,)](x,y,out,h,m,k,n,*x.stride(),*y.stride(),*stride[:3],bm,bk,bn,
                              num_warps=4,num_stages=1)
    return out


_product.register_fake(_output)
product = torch.ops.flagtree_p800.matrix_output_layout.default
register_lowering(product,type_promotion_kind=None)(fallback_handler(product,add_to_fallback_set=False))
