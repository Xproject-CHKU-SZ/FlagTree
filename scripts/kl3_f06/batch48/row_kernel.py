"""No shape padding. Match F06's template ABI including a partial final program."""
import torch
import triton
import triton.language as tl
import triton.experimental.tle as tle
from triton.experimental.graph_fusion._p800_model_layernorm import kl3_model_layernorm
from triton.experimental.graph_fusion._p800_residual import kl3_residual_layernorm


@triton.jit(do_not_specialize=['M'])
def triton_residual_ln(A, B, W, S, Y, R, M, N: tl.constexpr, EPS: tl.constexpr,
                       DUAL: tl.constexpr, CLUSTERS: tl.constexpr):
    # XPUOptions includes grid in its JIT key. Partition the live extent
    # inside the program so even a one-row tail uses the same binary.
    span = (M + CLUSTERS - 1) // CLUSTERS
    first = tl.program_id(0) * span
    count = tl.maximum(0, tl.minimum(span, M - first))
    if DUAL:
        tle.raw.call(kl3_model_layernorm, (A, B, W, S, Y, R, first, count, tl.full((), N, tl.int32),
            M, tl.full((), EPS, tl.float32), tl.full((), 1, tl.int32), tl.full((), 1, tl.int32),
            tl.full((), A.dtype.element_ty == tl.float16, tl.int32)))
    else:
        # The equal-shape single-consumer ABI never stores the residual
        # and addresses both input rows directly, without a broadcast modulo.
        tle.raw.call(kl3_residual_layernorm, (A, B, W, S, Y, first, count,
            tl.full((), N, tl.int32), tl.full((), 768, tl.int32), tl.full((), EPS, tl.float32),
            tl.full((), 1, tl.int32), tl.full((), A.dtype.element_ty == tl.float16, tl.int32)))


def launch(x, y, w, b, result, residual, eps, dual):
    clusters = 12
    n = x.shape[-1]
    return triton_residual_ln[(clusters,)](
        x, y, w, b, result, residual, x.numel()//n,n,eps,int(dual),clusters,
        num_warps=4, num_stages=1)


def verify(n, dtype, eps, dual):
    """Check real device writes, including empty programs and an incomplete final wave."""
    tests=[]
    images=set()
    for rows in (1,13,65,1025):
        ids = torch.arange(n*rows,device='cpu').reshape(rows,n)
        x=((ids%17-8)/4).to(dtype)
        y=((ids%13-6)/8).to(dtype)
        w=torch.ones(n,dtype=dtype,device='cpu')
        b=torch.zeros_like(w)
        ref=torch.nn.functional.layer_norm(x.float()+y.float(),(n,),w.float(),b.float(),eps)
        buf=torch.full((rows+2,n),73.,dtype=dtype,device='cpu').cuda()
        side=buf.clone() if dual else None
        kernel=launch(x.cuda(),y.cuda(),w.cuda(),b.cuda(),buf[1:-1],side[1:-1] if dual else None,eps,dual)
        images.add(kernel.hash)
        cpu=buf.cpu()
        error=(cpu[1:-1].float()-ref).abs()
        tol=.003 if dtype==torch.float16 else .0003
        if (not torch.all(cpu[[0,-1]]==73) or not torch.all(error<=tol*(1.+ref.abs()))):
            raise AssertionError('Residual LayerNorm write or tail verification failed')
        if dual:
            cpu=side.cpu()
            if not torch.all(cpu[[0,-1]]==73) or not torch.equal(cpu[1:-1],x+y):
                raise AssertionError('Live residual write or tail verification failed')
        tests.append(dict(rows=rows,max_error=error.max().item(),guards=True,dual=dual))
    if len(images)!=1:
        raise AssertionError('Row extent specialized the XPU kernel')
    return dict(tests=tests,image=next(iter(images)),width=n,dtype=str(dtype),epsilon=eps)


def execute(x, y, w, b, eps, dual):
    n = x.shape[-1]
    if (n not in range(64, 769, 64) or not 0 < x.numel() < 2**31 - 64*n or y.shape != x.shape
            or w.shape != (n,) or b.shape != w.shape or torch.is_grad_enabled()
            or not all(t.is_cuda and t.device == x.device and t.dtype == x.dtype
                       and t.dtype in (torch.float32, torch.float16) and t.layout == torch.strided
                       and t.is_contiguous() and not t.is_neg() for t in (x, y, w, b))):
        raise ValueError('ineligible P800 residual tensors')
    result = torch.empty_like(x)
    residual = torch.empty_like(x) if dual else None
    launch(x,y,w,b,result,residual,eps,dual)
    return result, residual if dual else None
