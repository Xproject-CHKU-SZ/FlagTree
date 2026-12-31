"""Guard and calibrate expression programs on the installed P800 compiler."""
from statistics import median
from time import perf_counter_ns
import math
import os

import torch
import triton

import ft_tiles
from f06_edge_program import build, decode, dot_bytes, source, vector_ok


from f06_bound_guard import row_extent

def extent(p, xs, eps, out):
    if p.dual:
        return row_extent(p, xs, eps, out, vector_ok)
    x = xs[0]
    if (x.dtype not in (torch.float16, torch.float32) or str(x.dtype) != "torch." + p.dtype
            or not 2 <= x.ndim <= 8 or torch.is_grad_enabled() or torch.is_autocast_enabled("cuda")
            or any(not t.is_cuda or t.device != x.device or t.dtype != x.dtype
                   or not t.is_contiguous() or not t.numel() or t.data_ptr() % 16
                   or t.is_conj() or t.is_neg() for t in (*xs, out))):
        raise ValueError("Invalid tensor program layout")
    k = x.size(-1)
    m, n = x.numel() // k, out.size(-1)
    out_storage = out.untyped_storage().data_ptr()
    if out.shape != (*x.shape[:-1], n) or any(t.untyped_storage().data_ptr() == out_storage for t in xs):
        raise ValueError("Invalid output shape or alias")
    if p.root == "dot":
        if (len(xs) != p.count + 2 or x.ndim != 2 or xs[1].shape != (n, k)
                or xs[2].shape != (n,) or k % 16 or n % 16 or n > 65535
                or max((ft_tiles.row_class(m) + 1024)*max(k, n), k*n) >= 2**31-1024
                or any(t.shape != out.shape for t in xs[3:])):
            raise ValueError("Unproven dot geometry")
    elif (len(xs) != p.count + 2*(p.root == "row") or not vector_ok(p, n, m)
          or any(t.shape != out.shape for t in xs[:p.count])
          or any(t.shape != (n,) for t in xs[p.count:])
          or p.root == "row" and (not math.isfinite(eps) or eps <= 0)):
        raise ValueError("Unproven vector geometry")
    return m, n, k


def schedules(p, xs, dims):
    target = triton.runtime.driver.active.get_current_target()
    if (target.backend, target.arch, target.warp_size) != ("cuda", 3, 1):
        raise ValueError("Not a verified P800 target")
    m, n, k = dims
    if p.root == "dot":
        menu, _ = ft_tiles.proposals(xs[0], xs[1].t(), m, n, k, True, "linear_bias")
        for stages in (1, 2):
            for tile in menu:
                bm, bn, bk = (tile.kwargs["BLOCK_" + axis] for axis in "MNK")
                if p.unroll:
                    if k // bk > 4:
                        continue
                    # Count each unrolled input tile, alignment and cast scratch.
                    # A smaller M extent keeps the same exact K/N divisibility.
                    bm = min(bm, 160)
                    bn = min(bn, 128)
                    full = dot_bytes(p, bm, bn, bk, stages) + 2*(bm+bn)*(k-bk) + 8*bm*bn
                    if full > 1605632:
                        continue
                if (bm > 1024 or n % bn or k % bk or dot_bytes(p, bm, bn, bk, stages) > 1605632):
                    continue
                yield stages, (bm, bn, bk, tile.num_warps)
                break
    else:
        for stages in (1, 2):
            yield stages, ()


def dispatch(p, variant, xs, out, side, dims, eps):
    stages, tile = variant
    m, n, k = dims
    from f06_full_tile import coverage
    kernel = build(p, stages, 0, 8)[0] if p.root=="dot" else build(p, stages, tile[2], tile[0])[0]
    if p.root == "dot":
        bm, bn, bk, warps = tile
        grid = (triton.cdiv(m, bm), n//bn, 1)
        return kernel[grid](*xs, out, m, n, k, bm, bn, bk, num_warps=warps, num_stages=stages)
    from f06_row_grid import vector_grid, ROWS_PER_PROGRAM
    rows, groups, whole = tile
    if whole and (p.root!="row" or m%rows or not vector_ok(p,n,m)):
        raise ValueError("Unproven full extent")
    grid = (m + rows - 1)//rows
    args = (*xs, out, side) if p.dual else (*xs, out)
    from p0_loop_grid import launch_vector
    return launch_vector(kernel, grid, (*args, m, n, triton.next_power_of_2(n), eps, rows), groups)


def compile_guarded(p, variant, xs, dims, eps, regions):
    def run():
        return dispatch(p, variant, xs, regions[0], regions[1] if p.dual else None, dims, eps)
    if not p.unroll:
        return run()
    # The external P800 table provider handles the SDNN activation ABI.
    # Never replace the image's compiler or affect other compilation threads.
    from threading import get_ident
    from unittest.mock import patch
    from triton.backends.xpu.compiler import XPUBackend
    from triton.experimental.graph_fusion._p800_tables import make_ewtable
    prior = XPUBackend.make_ewtable
    thread = get_ident()

    def scoped(mod, metadata, options):
        fn = make_ewtable if get_ident() == thread and options.arch == 3 else prior
        return fn(mod, metadata, options)

    with patch.object(XPUBackend, "make_ewtable", staticmethod(scoped)):
        return run()


def verify(p, variant, xs, dims, eps, expected):
    m, n, _ = dims
    extra = variant[1][0] if p.root == "dot" else 8
    # Red zones around the logical output, even for a partially active final tile.
    buffers = [xs[0].new_full((m + extra + 1, n), 73.) for _ in expected]
    regions = [t[1:m+1].view_as(r).fill_(float("nan")) for r, t in zip(expected, buffers)]
    image = compile_guarded(p, variant, xs, dims, eps, regions)
    tol = .003 if p.dtype == "float16" else .0003
    for t in buffers:
        if not bool((t[:1] == 73).all() & (t[m+1:] == 73).all()):
            raise RuntimeError("P800 tensor program output guard overwritten")
    if p.dual and not torch.equal(regions[1], expected[1]):
        return None
    ref = expected[0].float()
    y = regions[0].float()
    ok = torch.isfinite(y) & torch.isfinite(ref) & ((y-ref).abs() <= tol * (1 + ref.abs()))
    if not bool(ok.all()):
        return None
    return image.hash


def qualify(p, xs, dims, eps, out, side, log, prior=None, *, plan, launches=None, slot=None):
    from f06_joint_cost import authorized
    target=triton.runtime.driver.active.get_current_target()
    if (target.backend,target.arch,target.warp_size)!=("cuda",3,1):
        raise ValueError("Unverified target")
    from f06_dynamic_plan import refresh
    candidates = refresh(p,plan,xs,dims,eps,log)
    log["admitted"]=candidates
    if prior not in candidates:prior=None
    ref = p.evaluate(xs, eps)
    valid, samples = {}, {}
    from triton.runtime.errors import OutOfResources
    for variant in candidates:
        if prior is not None and prior != variant:
            continue
        tag = str(variant)
        try:
            t0=perf_counter_ns()
            image = verify(p, variant, xs, dims, eps, ref)
            dt=perf_counter_ns()-t0
        except OutOfResources as exc:
            samples[tag] = dict(resource_rejected=str(exc)[:170])
            continue
        except RuntimeError as exc:
            # Only compiler rejection before any launch is recoverable.
            if not str(exc).startswith("PassManager::run failed:") or "does not dominate" not in str(exc):
                raise
            samples[tag] = dict(compile_rejected=str(exc)[:170])
            continue
        samples[tag] = dict(image=image, ns=[], guards=True, compile_and_verify_ns=dt)
        if image is not None:
            valid[variant] = image
    if p.root!="dot":
        log["actual_sources"]={str(v): source(p,v[0],v[1][2],v[1][0]) for v in valid}
    log.update(rows=dims[0], measurements=samples)
    if not valid:
        return None
    if len(valid) > 1:
        torch.cuda.synchronize()
        for i in range(4):
            for variant in (list(valid) if i % 2 == 0 else reversed(valid)):
                t = perf_counter_ns()
                image = dispatch(p, variant, xs, out, side, dims, eps)
                torch.cuda.synchronize()
                samples[str(variant)]["ns"].append(perf_counter_ns()-t)
                if image.hash != valid[variant]:
                    raise RuntimeError("P800 binary changed after validation")
        winner = min(valid, key=lambda v: median(samples[str(v)]["ns"]))
    else:
        winner = next(iter(valid))
    log.update(winner=winner, image=valid[winner])
    if p.root!="dot":log["tile"]=winner[1][2]
    if launches is not None:
        from f06_edge_replay import prepare
        launches[slot] = prepare(p, winner, xs, dims, eps, ref, valid[winner], log, dispatch)
    return winner, valid[winner]


def execute(rt, serial, eps, xs, out):
    from f06_joint_cost import unpack
    p, ref_dims, variants = unpack(serial)
    dims = extent(p, xs, eps, out)
    m, n, k = dims
    side = torch.empty_like(out) if p.dual else None
    key = (serial, eps, out.device, torch._C._cuda_getCurrentRawStream(out.device.index), n, k)
    if not hasattr(rt, "edge_variants"):
        rt.edge_variants, rt.edge_families = {}, {}
        rt.edge_launches = {} if os.getenv("F06_EDGE_REPLAY") == "1" else None
        rt.report["expressions"] = {}
    slot = key, m
    if slot not in rt.edge_variants:
        if getattr(rt.state, "_f06_frozen", False):
            raise ValueError("Unseen tensor program after calibration")
        family = key, ft_tiles.row_class(m)
        with rt.state.calibration():
            log = rt.report["expressions"].setdefault(str(key), dict(
                program=p.encode(), schedule=variants, sources={s: source(p, s) for s in (1, 2)}, checks={}))
            proof = log["checks"][m] = {}
            decision = qualify(p, xs, dims, eps, out, side, proof, rt.edge_families.get(family),
                               plan=(ref_dims,variants), launches=rt.edge_launches, slot=slot)
            if decision is not None:
                rt.edge_families[family] = decision[0]
            rt.edge_variants[slot] = decision
    choice = rt.edge_variants[slot]
    if choice is None:
        rt.counts["expression_fallback"] += 1
        result = p.evaluate(xs, eps)
        out.copy_(result[0])
        return (out, result[1]) if p.dual else out
    variant, image = choice
    replay = rt.edge_launches[slot] if rt.edge_launches is not None else None
    if replay is not None and replay.launch(xs, out, side, key[3], image):
        rt.counts["expression_replay"] += 1
    elif dispatch(p, variant, xs, out, side, dims, eps).hash != image:
        raise RuntimeError("Unvalidated tensor executable")
    rt.counts["expression_" + p.root + "_" + str(variant[0])] += 1
    return (out, side) if p.dual else out
