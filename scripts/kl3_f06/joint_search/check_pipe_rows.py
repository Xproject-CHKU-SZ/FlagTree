"""Run in an isolated process with TRITON_INTERPRET=1. No hardware timing."""
import os
from types import SimpleNamespace
from unittest.mock import patch

import torch

if os.environ.get("TRITON_INTERPRET") != "1":
    raise RuntimeError("Set TRITON_INTERPRET=1 before loading Triton")

import f06_pipe_rows as rows


def expect_failure(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return
    raise AssertionError("Invalid result accepted")


def exercise(width, shape, dtype, op, dual):
    x, y = (torch.randn(*shape, width, dtype=dtype) for _ in range(2))
    w, bias = (torch.randn(width, dtype=dtype) for _ in range(2))
    ref, residual = rows.reference(x, y, w, bias, 1e-5, op)
    m = x.numel() // width
    g = rows.grid_size(m)
    for kernel in rows.SCHEDULES.values():
        buf = torch.full((8*g + 2, width), 73., dtype=dtype)
        out = buf[1:m+1].view_as(x)
        guards = [buf]
        side = None
        if dual:
            guards.append(torch.full_like(buf, 73.))
            side = guards[1][1:m+1].view_as(x)
        rows.launch(kernel, x, y, w, bias, 1e-5, op, dual, out, side)
        rows.check(out, side, ref, residual, guards)
        guards[-1][-1, 0] = 0
        expect_failure(RuntimeError, rows.check, out, side, ref, residual, guards)
        guards[-1][-1, 0] = 73
        if dual:
            side.flatten()[0] += 1
            expect_failure(ValueError, rows.check, out, side, ref, residual, guards)
        out.flatten()[0] = float("nan")
        expect_failure(ValueError, rows.check, out, None, ref, residual, guards)


def calibration():
    # The interpreter returns no binary. Inject identity and the clock only,
    # retaining both executable kernels and the actual guarded comparisons.
    launch = rows.launch

    def execute(kernel, *args):
        launch(kernel, *args)
        return SimpleNamespace(hash=str(id(kernel)))

    x, y = torch.randn(2, 7, 128)
    w, b = torch.ones(128), torch.zeros(128)
    ticks = [0, 6, 10, 15, 20, 22, 30, 40]
    with patch.object(rows, "launch", execute), patch.object(torch.cuda, "synchronize"), \
            patch("time.perf_counter_ns", side_effect=ticks):
        info = rows.qualify(rows.grid_size(7), x, y, w, b, 1e-5, 0, True)
    assert info["schedule"] == "two_stage"
    assert info["schedules"]["two_stage"]["ns"] == [5, 2]
    assert list(info["live"]) == ["7"]
    assert len(info["tails"]) == 3


if __name__ == "__main__":
    torch.manual_seed(937)
    torch.set_num_threads(1)
    for n in (1, 7, 8, 9, 255, 256, 257, 511, 512, 513, 8193):
        grid = rows.grid_size(n)
        assert grid >= 32 and grid & (grid - 1) == 0
        assert n <= grid*8 and (grid == 32 or n > grid*4)
    for case in [(64, (1,), torch.float32, 0, False),
                 (192, (3, 3), torch.float16, 2, True),
                 (768, (25,), torch.float16, 0, True),
                 (1024, (193,), torch.float32, 0, False),
                 (1024, (385,), torch.float16, 1, True),
                 (1024, (5,), torch.float16, 0, True)]:
        exercise(*case)
    calibration()
    print("PASS two schedules, grid boundaries, masked tails, live residuals, paired calibration")
