"""FP32 row kernels for the guarded local scoring templates."""
import triton
import triton.language as tl


@triton.jit
def masked_pool_l2(X, Mask, Out, T: tl.constexpr, H: tl.constexpr, BH: tl.constexpr,
                   FLOOR: tl.constexpr, EPS: tl.constexpr):
    row = tl.program_id(0)
    h = tl.arange(0, BH)
    total = tl.full((BH,), 0, tl.float32)
    count = tl.full((), 0, tl.float32)
    # KL3 supports a vector reduction along its innermost axis. Accumulate
    # contiguous embedding rows and reduce the hidden dimension only for L2.
    for t in range(T):
        w = tl.load(Mask + row*T + t).to(tl.float32)
        x = tl.load(X + (row*T + t)*H + h, mask=h < H, other=0)
        total += x * w
        count += w
    mean = tl.div_rn(total, tl.where(count < FLOOR, FLOOR, count))
    norm = tl.sqrt(tl.sum(tl.where(h < H, mean * mean, 0.), 0))
    tl.store(Out + row*H + h, tl.div_rn(mean, tl.where(norm < EPS, EPS, norm)), mask=h < H)


@triton.jit
def standardized_linear_sigmoid(X, Mean, Scale, Weight, Bias, Out, K: tl.constexpr, N: tl.constexpr,
                                BK: tl.constexpr, BN: tl.constexpr):
    row = tl.program_id(0)
    k = tl.arange(0, BK)
    n = tl.arange(0, BN)
    x = tl.load(X + row*K + k, mask=k < K, other=0)
    center = tl.load(Mean + k, mask=k < K, other=0)
    scale = tl.load(Scale + k, mask=k < K, other=0)
    features = (x - center) * scale
    w = tl.load(Weight + n[:, None]*K + k[None, :], mask=(n[:, None] < N) & (k[None, :] < K), other=0)
    bias = tl.load(Bias + n, mask=n < N, other=0)
    logits = tl.sum(w * features[None, :], 1) + bias
    tl.store(Out + row*N + n, tl.sigmoid(logits), mask=n < N)
