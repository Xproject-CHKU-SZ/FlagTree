"""FlagTree row pipeline. A new program may only be validated during warm preflight."""
import torch
import triton
import triton.language as tl


@triton.jit
def _produce(A, B, i, col, M, WIDTH: tl.constexpr, OP: tl.constexpr):
    ix = i * WIDTH + col
    a = tl.load(A + ix, (col < WIDTH) & (i < M), 0.).to(tl.float32)
    b = tl.load(B + ix, (col < WIDTH) & (i < M), 0.).to(tl.float32)
    if OP == 0:
        z = a + b
    elif OP == 1:
        z = a - b
    else:
        z = a * b
    # Respect the producer's store boundary even if its other users are dead.
    return z.to(A.dtype.element_ty).to(tl.float32)


@triton.jit
def _finish(cur, scale, bias, Y, R, rows, col, M, WIDTH: tl.constexpr,
            EPS: tl.constexpr, DUAL: tl.constexpr):
    mask = (rows < M) & (col < WIDTH)
    mean = tl.sum(cur, 1)[:, None] / WIDTH
    d = tl.where(mask, cur - mean, 0.)
    var = tl.sum(d * d, 1)[:, None] / WIDTH
    y = (d * tl.rsqrt(var + EPS)) * scale + bias
    ix = rows * WIDTH + col
    if DUAL:
        tl.store(R + ix, cur, mask)
    tl.store(Y + ix, y, mask)


@triton.jit(do_not_specialize=["M"])
def _stream(A, B, W, S, Y, R, M, WIDTH: tl.constexpr, BLOCK: tl.constexpr,
            EPS: tl.constexpr, OP: tl.constexpr, DUAL: tl.constexpr, GRID: tl.constexpr):
    # Coalesce the producer and both reductions into a single eight-row tile.
    col = tl.arange(0, BLOCK)[None, :]
    scale = tl.load(W + col, col < WIDTH, 0.).to(tl.float32)
    bias = tl.load(S + col, col < WIDTH, 0.).to(tl.float32)
    row = tl.program_id(0) * 8 + tl.arange(0, 8)[:, None]
    current = _produce(A, B, row, col, M, WIDTH, OP)
    _finish(current, scale, bias, Y, R, row, col, M, WIDTH, EPS, DUAL)


@triton.jit(do_not_specialize=["M"])
def _double(A, B, W, S, Y, R, M, WIDTH: tl.constexpr, BLOCK: tl.constexpr,
            EPS: tl.constexpr, OP: tl.constexpr, DUAL: tl.constexpr, GRID: tl.constexpr):
    # Request two software pipeline stages for independent four-row waves.
    # Lowering may serialize them. Compare the actual programs during preflight.
    col = tl.arange(0, BLOCK)[None, :]
    scale = tl.load(W + col, col < WIDTH, 0.).to(tl.float32)
    bias = tl.load(S + col, col < WIDTH, 0.).to(tl.float32)
    for wave in tl.range(0, 2, num_stages=2):
        row = (wave * GRID + tl.program_id(0)) * 4 + tl.arange(0, 4)[:, None]
        current = _produce(A, B, row, col, M, WIDTH, OP)
        _finish(current, scale, bias, Y, R, row, col, M, WIDTH, EPS, DUAL)


def reference(x, y, w, bias, eps, op):
    src = (torch.add, torch.sub, torch.mul)[op](x, y)
    result = torch.nn.functional.layer_norm(src.float(), (w.numel(),), w.float(), bias.float(), eps)
    return result, src


def check(out, src, ref, value, guards):
    tol = .003 if out.dtype == torch.float16 else .0003
    m = out.numel() // out.shape[-1]
    for buf in guards:
        if not ((buf[0].cpu() == 73).all() and (buf[m+1:].cpu() == 73).all()):
            raise RuntimeError("Pipeline guard overwritten")
    if src is not None and not torch.equal(src.cpu(), value.cpu()):
        raise ValueError("Pipeline residual mismatch")
    actual, ref = out.detach().cpu().float(), ref.detach().cpu()
    error = (actual - ref).abs()
    if not (torch.isfinite(ref).all() and torch.isfinite(actual).all()
            and (error <= tol * (1 + ref.abs())).all()):
        raise ValueError("Pipeline normalization mismatch at %d rows, max %g" % (m, error.max()))
    return float(error.max())


def grid_size(rows):
    # The XPU executable is grid-specialized. Group positive row counts so a
    # symbolic graph does not trigger a compilation for each sequence length.
    return max(32, 1 << (((rows - 1) // 8).bit_length()))


def launch(kernel, x, y, w, bias, eps, op, dual, out, side):
    width = w.numel()
    grid = grid_size(x.numel() // width)
    return kernel[(grid,)](x, y, w, bias, out, side, x.numel() // width,
                            width, triton.next_power_of_2(width), eps, op, dual, grid,
                            num_warps=4, num_stages=1)


def guarded(kernel, x, y, w, b, eps, op, dual):
    n = w.numel()
    m = x.numel() // n
    shape = (grid_size(m)*8 + 2, n)  # check even completely inactive programs
    buf = torch.full(shape, 73., dtype=x.dtype, device=x.device)
    rb = torch.full_like(buf, 73.) if dual else None
    out = buf[1:m+1].view_as(x)
    side = rb[1:m+1].view_as(x) if dual else None
    ref, value = reference(x, y, w, b, eps, op)
    image = launch(kernel, x, y, w, b, eps, op, dual, out, side)
    err = check(out, side, ref, value, [buf, rb] if dual else [buf])
    return dict(rows=m, max_error=err, image=image.hash, guards=True)


SCHEDULES = {'packed': _stream, 'two_stage': _double}


def qualify(grid, x, y, w, b, eps, op, dual):
    from time import perf_counter_ns

    # Exercise offset, residue and near-full tails for this exact executable.
    # Two complete passes of the same live operands in opposite order then
    # decide only the local implementation of this secondary graph.
    n = w.numel()
    capacity = grid * 8
    first = 1 if grid == 32 else capacity//2 + 1
    checks = {name: [] for name in SCHEDULES}
    for rows in (first, first + 24, capacity - 1):
        t = torch.arange(rows*n, dtype=torch.int32).reshape(rows, n)
        a = ((t % 17 - 8) / 4).to(x)
        c = ((t % 13 - 6) / 8).to(x)
        for name, kernel in SCHEDULES.items():
            checks[name].append(guarded(kernel, a, c, torch.ones_like(w), torch.zeros_like(b), eps, op, dual))
    proofs = {}
    for name, kernel in SCHEDULES.items():
        actual = guarded(kernel, x, y, w, b, eps, op, dual)
        if any(t['image'] != actual['image'] for t in checks[name]):
            raise ValueError('Unexpected row specialization')
        proofs[name] = dict(tails=checks[name], sample=actual, ns=[])
    out, side = torch.empty_like(x), torch.empty_like(x) if dual else None
    torch.cuda.synchronize(x.device)
    for order in (list(SCHEDULES), list(reversed(SCHEDULES))):
        for name in order:
            start = perf_counter_ns()
            image = launch(SCHEDULES[name], x, y, w, b, eps, op, dual, out, side)
            torch.cuda.synchronize(x.device)
            proofs[name]['ns'].append(perf_counter_ns() - start)
            if image.hash != proofs[name]['sample']['image']:
                raise ValueError('Changed schedule during calibration')
    name = min(proofs, key=lambda k: sum(proofs[k]['ns']))
    sample = proofs[name]['sample']
    return dict(schedule=name, schedules=proofs, image=sample['image'],
                tails=checks[name], live={str(sample['rows']): sample})


def execute(x, y, w, b, eps, op, dual):
    from live_extent import active
    from f06_pipe_ir import resources
    import math

    rt = active.get()
    n = w.numel()
    if (not resources(n) or not math.isfinite(eps) or eps <= 0 or op not in (0, 1, 2)
            or x.ndim < 2 or x.shape != y.shape or n != x.shape[-1] or w.shape != (n,)
            or b.shape != w.shape or not 0 < x.numel() < 2**31 - 192*n
            or x.dtype not in (torch.float16, torch.float32) or torch.is_grad_enabled()
            or torch.is_autocast_enabled('cuda')
            or any(not (v.is_cuda and v.is_contiguous() and v.dtype == x.dtype
                        and v.device == x.device and v.data_ptr() % 16 == 0)
                   or v.is_neg() or v.is_conj() for v in (x, y, w, b))):
        raise ValueError('Unproven row-pipeline layout or index')
    grid = grid_size(x.numel() // n)
    if grid * 8 * n > 2**25:
        raise ValueError("Pipeline qualification workspace limit")
    context = triton.runtime.driver.active.get_current_target()
    if (context.backend, context.arch, context.warp_size) != ('cuda', 3, 1):
        raise ValueError('Unverified pipeline target')
    cache = rt.report.setdefault('pipelines', {})
    key = str((x.device, n, x.dtype, op, eps, dual, grid))
    extent = str(x.numel() // n)
    if key not in cache or extent not in cache[key]['live']:
        if getattr(rt.state, '_f06_frozen', False):
            raise ValueError('Cannot tune unseen pipeline during replay')
        with rt.state.calibration():
            if key not in cache:
                cache[key] = qualify(grid, x, y, w, b, eps, op, dual)
            else:
                kernel = SCHEDULES[cache[key]['schedule']]
                proof = guarded(kernel, x, y, w, b, eps, op, dual)
                if proof['image'] != cache[key]['image']:
                    raise ValueError('Inconsistent pipeline binary')
                cache[key]['live'][extent] = proof
    kernel = SCHEDULES[cache[key]['schedule']]
    out, side = torch.empty_like(x), torch.empty_like(x) if dual else None
    image = launch(kernel, x, y, w, b, eps, op, dual, out, side)
    if image.hash != cache[key]['image']:
        raise ValueError('Pipeline changed after qualification')
    rt.counts['pipeline_pair' if dual else 'pipeline_single'] += 1
    return (out, side) if dual else out

