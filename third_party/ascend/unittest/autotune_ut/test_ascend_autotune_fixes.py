# Copyright (c) 2026 FlagOS Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Regression tests for the Ascend native auto-tiling on x86_64.

They cover the three root causes that made the Ascend auto-tiling unusable:

F1  the tiling axes were parsed with a single AST walk that only understood
    3-argument ``range()``, so ``BLOCK_K`` was never claimed and matmul
    kernels failed with "Missing required arguments: ['BLOCK_K']";
F2  a candidate that failed to compile aborted the whole search;
F3  the surviving candidate therefore depended on the order of the list;
F4  ``FLAGTREE_USE_BACKEND_AUTOTUNING=1`` did not reach the Ascend native
    auto-tiling because the backend runtime was never imported.
"""
import os
import subprocess
import sys
import tempfile

import pytest
import torch
import triton
import triton.language as tl

from triton.backends.ascend.runtime.autotuner import autotune as at_autotune

DEV = "npu"

# 4M elements in one tile, which exceeds TRITON_MAX_TENSOR_NUMEL and makes the
# candidate fail at compile time.
GOOD = triton.Config({"BLOCK_SIZE": 1024}, num_warps=8, num_stages=2)
BAD = triton.Config({"BLOCK_SIZE": 4 * 1024 * 1024}, num_warps=8, num_stages=2)


@triton.jit
def _copy_k(x_ptr, o_ptr, n, BLOCK_SIZE: tl.constexpr):
    pid = tl.program_id(0)
    offs = pid * BLOCK_SIZE + tl.arange(0, BLOCK_SIZE)
    mask = offs < n
    tl.store(o_ptr + offs, tl.load(x_ptr + offs, mask=mask), mask=mask)


@triton.jit
def _matmul_k(a_ptr, b_ptr, c_ptr, M, N, K, sam, sak, sbk, sbn, scm, scn,
              BLOCK_M: tl.constexpr, BLOCK_N: tl.constexpr, BLOCK_K: tl.constexpr):
    """``arange`` before the loop plus ``range(0, tl.cdiv(K, BLOCK_K))``.

    The axis parser used to reject this shape, which is what made the matmul
    auto mode unusable.
    """
    pid_m = tl.program_id(0)
    pid_n = tl.program_id(1)
    offs_m = pid_m * BLOCK_M + tl.arange(0, BLOCK_M)
    offs_n = pid_n * BLOCK_N + tl.arange(0, BLOCK_N)
    offs_k = tl.arange(0, BLOCK_K)
    mask_m = offs_m < M
    mask_n = offs_n < N
    a_ptrs = a_ptr + offs_m[:, None] * sam + offs_k[None, :] * sak
    b_ptrs = b_ptr + offs_k[:, None] * sbk + offs_n[None, :] * sbn
    acc = tl.zeros((BLOCK_M, BLOCK_N), dtype=tl.float32)
    for k in range(0, tl.cdiv(K, BLOCK_K)):
        kmask = offs_k < K - k * BLOCK_K
        a = tl.load(a_ptrs, mask=mask_m[:, None] & kmask[None, :], other=0.0)
        b = tl.load(b_ptrs, mask=kmask[:, None] & mask_n[None, :], other=0.0)
        acc += tl.dot(a, b, out_dtype=tl.float32)
        a_ptrs += BLOCK_K * sak
        b_ptrs += BLOCK_K * sbk
    c_ptrs = c_ptr + offs_m[:, None] * scm + offs_n[None, :] * scn
    tl.store(c_ptrs, acc.to(c_ptr.dtype.element_ty), mask=mask_m[:, None] & mask_n[None, :])


def _run(tuner, grid, *args):
    tuner[grid](*args)
    torch.npu.synchronize()


def test_f1_matmul_auto_mode_is_usable():
    """The tiling axes are parsed, so BLOCK_K is claimed and candidates are generated."""
    torch.manual_seed(0)
    M = N = K = 256
    a = torch.randn(M, K, dtype=torch.float16, device=DEV)
    b = torch.randn(K, N, dtype=torch.float16, device=DEV)
    c = torch.empty(M, N, dtype=torch.float16, device=DEV)

    tuner = at_autotune(configs=[], key=["M", "N", "K"])(_matmul_k)
    tuner[lambda m: (triton.cdiv(M, m["BLOCK_M"]), triton.cdiv(N, m["BLOCK_N"]))](
        a, b, c, M, N, K, a.stride(0), a.stride(1), b.stride(0), b.stride(1),
        c.stride(0), c.stride(1))
    torch.npu.synchronize()

    assert tuner.tiling_params == {"z": "BLOCK_K"}
    assert tuner.split_params == {"x": "BLOCK_M", "y": "BLOCK_N"}
    assert len(tuner.gen_configs) > 0

    ref = (a.float() @ b.float()).to(torch.float16)
    assert torch.allclose(c.float(), ref.float(), rtol=1e-2, atol=1e-2)


@pytest.mark.parametrize("factory", [at_autotune, triton.autotune],
                         ids=["ascend_native", "stock"])
@pytest.mark.parametrize("order", ["good_first", "bad_first"])
def test_f2_f3_broken_candidates_are_skipped(factory, order):
    """A candidate that fails to compile is skipped, and the result does not depend on the order."""
    torch.manual_seed(0)
    n = 1024 * 1024
    x = torch.randn(n, dtype=torch.float32, device=DEV)
    o = torch.empty(n, dtype=torch.float32, device=DEV)
    grid = (triton.cdiv(n, 1024),)

    configs = [GOOD, BAD] if order == "good_first" else [BAD, GOOD]
    tuner = factory(configs=list(configs), key=["n"])(_copy_k)
    _run(tuner, grid, x, o, n)

    assert abs(x - o).max().item() < 1e-3


@pytest.mark.parametrize("factory", [at_autotune, triton.autotune],
                         ids=["ascend_native", "stock"])
def test_all_candidates_broken_raises(factory):
    """When every candidate fails to compile, the error is raised instead of being swallowed."""
    n = 1024 * 1024
    x = torch.randn(n, dtype=torch.float32, device=DEV)
    o = torch.empty(n, dtype=torch.float32, device=DEV)
    grid = (triton.cdiv(n, 1024),)

    tuner = factory(
        configs=[BAD, triton.Config({"BLOCK_SIZE": 8 * 1024 * 1024})],
        key=["n"])(_copy_k)
    with pytest.raises(Exception):
        _run(tuner, grid, x, o, n)


def _probe_autotune(flag):
    """Ask a fresh interpreter which autotuner triton.autotune resolves to."""
    with tempfile.TemporaryDirectory() as tmpdir:
        probe = os.path.join(tmpdir, "probe.py")
        with open(probe, "w") as fh:
            fh.write("import triton, triton.language as tl\n"
                     "@triton.jit\n"
                     "def _k(x_ptr, n, BLOCK: tl.constexpr):\n"
                     "    pass\n"
                     "t = triton.autotune(configs=[], key=['n'])(_k)\n"
                     "print(type(t).__module__ + '.' + type(t).__name__)\n")
        env = dict(os.environ)
        env["FLAGTREE_USE_BACKEND_AUTOTUNING"] = flag
        out = subprocess.run([sys.executable, probe], capture_output=True, text=True, env=env)
    if out.stdout.strip():
        return out.stdout.strip().splitlines()[-1]
    return "ERROR: " + out.stderr.strip().splitlines()[-1][:100]


def test_f4_backend_autotuning_knob():
    """FLAGTREE_USE_BACKEND_AUTOTUNING=1 routes triton.autotune to the native implementation."""
    assert "AutoTilingTuner" in _probe_autotune("1")
    assert "AutoTilingTuner" not in _probe_autotune("0")
    assert "Autotuner" in _probe_autotune("0")
