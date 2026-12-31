"""FlagTree XPU-owned lowering and candidate generation. No graph or model policy."""
import triton
import triton.language as tl
from triton.runtime.autotuner import block_size_candidates


@triton.jit(do_not_specialize=['M', 'N', 'K'])
def product(A, B, C, Bias, M, N, K, TRANSPOSED: tl.constexpr, WITH_BIAS: tl.constexpr, ROUND_MM: tl.constexpr,
            BLOCK_M: tl.constexpr, BLOCK_N: tl.constexpr, BLOCK_K: tl.constexpr):
    # One plane for mm, independent packed planes for bmm. M is the *actual*
    # row count on every launch, including a short last batch. N and K divide
    # their tiles by construction, so neither requires speculative tail reads.
    if tl.program_id(0) * BLOCK_M >= M:
        return
    plane = tl.program_id(2)
    x = tl.program_id(0) * BLOCK_M + tl.arange(0, BLOCK_M)
    y = tl.program_id(1) * BLOCK_N + tl.arange(0, BLOCK_N)
    z = tl.arange(0, BLOCK_K)
    acc = tl.zeros((BLOCK_M, BLOCK_N), tl.float32)
    for t in range(0, K, BLOCK_K):
        aa = tl.load(A + plane * M * K + x[:, None] * K + (z + t)[None, :],
                     mask=x[:, None] < M, other=0.0)
        if TRANSPOSED:
            bb = tl.load(B + plane * N * K + (z + t)[:, None] + y[None, :] * K)
        else:
            bb = tl.load(B + plane * N * K + (z + t)[:, None] * N + y[None, :])
        acc += tl.dot(aa, bb, input_precision='ieee')
    if ROUND_MM:
        acc = acc.to(tl.float16).to(tl.float32)
    if WITH_BIAS:
        acc += tl.load(Bias + y).to(tl.float32)[None, :]
    tl.store(C + plane * M * N + x[:, None] * N + y[None, :], acc, mask=x[:, None] < M)


def row_class(m):
    return 1 << (m - 1).bit_length()


def proposals(a, b, m, n, k, transposed, kind, *, frontier=False):
    """Use the deployed KL3 generator, including its SRAM and bias model."""
    op = 'addmm' if kind in ('addmm', 'linear_bias') else 'bmm' if kind == 'bmm' else 'mm'
    args = dict(A=a, B=b, M=row_class(m), N=n, K=k, stride_ak=1, stride_bn=k if transposed else 1)
    candidates = block_size_candidates(args, op, '', '', '', '')
    names = {'mm': 'BLOCK_', 'bmm': 'TILE_', 'addmm': 'BLOCK_SIZE_'}
    configs = []
    seen = set()
    for cfg in candidates:
        bm, bn, bk = (cfg.kwargs[names[op]+axis] for axis in 'MNK')
        # Enforce the kernel contract before JIT. Work on the common layout
        # that can accept any M in the class without changing the launch ABI.
        if (bm % 16 or bn % 16 or bk % 16 or min(bm, bn, bk) < 16
                or n % bn or k % bk or (bm, bn, bk) in seen):
            continue
        seen.add((bm, bn, bk))
        configs.append(triton.Config(dict(BLOCK_M=bm, BLOCK_N=bn, BLOCK_K=bk),
                                     num_stages=cfg.num_stages, num_warps=cfg.num_warps))
    # Keep FlagTree's order, one candidate per M tile before admitting more
    # variants of the same row tile. The ceiling bounds cold compilation only.
    first = {}
    for cfg in configs:
        first.setdefault(cfg.kwargs['BLOCK_M'], cfg)
    shortlist = list(first.values())
    shortlist.extend(c for c in configs if c not in shortlist)
    return shortlist[:6 if frontier else 3], len(candidates)


def launch(a, b, out, bias, m, n, k, planes, transposed, config, *, family_grid=False, round_mm=False):
    bm, bn, bk = (config['BLOCK_'+axis] for axis in 'MNK')
    if n % bn or k % bk or m < 1 or planes < 1:
        raise ValueError('ineligible XPU tile')
    grid = (triton.cdiv(row_class(m) if family_grid else m, bm), n//bn, planes)
    return product[grid](a, b, out, bias if bias is not None else a, m, n, k,
                         TRANSPOSED=transposed, WITH_BIAS=bias is not None, ROUND_MM=round_mm, **config)
