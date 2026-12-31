"""Replay a checked P800 binary at one exact expression extent.

The parent slot fixes program, epsilon, device, stream and M/N/K. The parent
extent guard checks every live tensor before lookup. No tensor is retained.
"""
from dataclasses import dataclass


def geometry(p, variant, dims, eps):
    m, n, k = dims
    if p.root == "dot":
        bm, bn, bk, _ = variant[1]
        return ((m + bm - 1) // bm, n // bn, 1), (m, n, k, bm, bn, bk)
    from f06_row_grid import vector_grid, ROWS_PER_PROGRAM
    rows, groups, whole = variant[1]
    grid = (m+rows-1)//rows
    if whole and m%rows: raise ValueError("Replay coverage lost")
    return (grid, 1, 1), (m, n, 1 << (n - 1).bit_length(), eps, rows)


@dataclass(frozen=True)
class Launch:
    image: object
    runner: object
    scalars: tuple
    fn: object
    knobs: object
    config: tuple
    device: int

    def launch(self, xs, out, side, stream, digest):
        import torch
        if self.image.hash != digest:
            raise RuntimeError("Tensor executable changed after validation")
        if (self.fn.pre_run_hooks or self.fn.used_global_vals
                or self.knobs.runtime.disable_launch_fast_path
                or (self.fn.debug or self.knobs.runtime.debug,
                    self.knobs.compilation.instrumentation_mode) != self.config
                or torch.cuda.current_device() != self.device):
            return False
        if side is None:
            self.runner(*xs, out, *self.scalars, stream=stream)
        else:
            self.runner(*xs, out, side, *self.scalars, stream=stream)
        return True


def prepare(p, variant, xs, dims, eps, reference, digest, log, dispatch):
    """Check the ordinary launch and the prebound runner on distinct red-zoned buffers."""
    import torch
    import triton
    from f06_edge_program import build
    from triton.runtime import driver

    from f06_full_tile import coverage
    fn = (build(p, variant[0], 0, 8) if p.root=="dot" else
          build(p,variant[0],variant[1][2],variant[1][0]))[0]
    knobs = getattr(triton, "knobs", None)
    if (knobs is None or not hasattr(knobs.runtime, "disable_launch_fast_path")
            or knobs.runtime.disable_launch_fast_path or fn.pre_run_hooks or fn.used_global_vals):
        log["replay"] = "jit_only"
        return None
    target = driver.active.get_current_target()
    if (target.backend, target.arch, target.warp_size) != ("cuda", 3, 1):
        raise ValueError("Unverified replay target")
    device = xs[0].device.index
    stream = torch._C._cuda_getCurrentRawStream(device)
    if (driver.active.get_current_device() != device
            or driver.active.get_current_stream(device) != stream):
        log["replay"] = "stream_mismatch"
        return None
    grid, scalars = geometry(p, variant, dims, eps)
    m, n, _ = dims
    extra = variant[1][0] if p.root == "dot" else 8
    buffers = [xs[0].new_full((m + extra + 1, n), 73.) for _ in reference]
    views = [b[1:m + 1].view_as(r).fill_(float("nan")) for b, r in zip(buffers, reference)]
    out, side = views[0], views[1] if p.dual else None
    image = dispatch(p, variant, xs, out, side, dims, eps)
    if image.hash != digest:
        raise RuntimeError("Rebound executable does not match the selected variant")
    def check_guards():
        for b in buffers:
            if not bool((b[:1] == 73.).all() & (b[m+1:] == 73.).all()):
                raise RuntimeError("Tensor replay output guard overwritten")
    check_guards()
    originals = [x.clone() for x in views]
    for x in views:
        x.fill_(float("nan"))
    launch = Launch(image, image[grid], scalars, fn, knobs,
                    (fn.debug or knobs.runtime.debug, knobs.compilation.instrumentation_mode), device)
    if not launch.launch(xs, out, side, stream, digest):
        log["replay"] = "jit_only"
        return None
    check_guards()
    if any(not torch.equal(x.view(torch.int16), y.view(torch.int16)) for x, y in zip(views, originals)):
        raise RuntimeError("Bound tensor launch failed bitwise comparison")
    log["replay"] = dict(grid=grid, binary=digest, bitwise=True, guards=True)
    return launch
