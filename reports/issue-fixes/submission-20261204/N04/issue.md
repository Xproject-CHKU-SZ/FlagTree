同一份 cluster-C 向量加法 payload，通过 tle.raw 调用。四种长度各以 Torch 和纯 Triton 核对一次，共八项。

## 预期结果

安装了该 SDK 的 XPU 工具包后，八个用例均可链接，设备输出逐元素等于参考。

## P800 实际结果

官方打包布局的 llvm19/bin 不含 llvm-link，八项均在合并 payload 时失败。该版 SDK 自带可执行的 LLVM 19 链接器。

## 问题如何发生

```mermaid
flowchart LR
    A["tle.raw 插入外部 payload"] --> B["wheel 工具目录缺少 SDK 的 llvm-link"] --> C["八个向量加法测试均在链接时失败"]
```


故障在 merge_raw_payloads 调用外部链接器时发生。SDK 二进制存在，但 staging 规则和 wheel 的 package_data 均未把它带到后端目录。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/python/setup_tools/utils/xpu.py#L1041)

## 最小复现

将下方文件以所示文件名保存在同一目录，或解压本条复现附件。在安装 FlagTree XPU 的 P800 环境中运行。

```bash
export CUDA_VISIBLE_DEVICES=0 XPU_VISIBLE_DEVICES=0 TRITON_XPU_DEVICE=0
export TRITON_CACHE_DIR="$(mktemp -d)"
TRITON_XPU_ARCH=3 python repro.py
```

<details>
<summary>repro.py</summary>

```python
import os
os.environ.setdefault("TRITON_ALLOW_NON_CONSTEXPR_GLOBALS", "1")
import pytest

torch = pytest.importorskip("torch")
import triton  # noqa: E402
import triton.language as tl  # noqa: E402
import triton.experimental.tle as tle  # noqa: E402

# The payload strides over the range in TILE-sized (64) chunks, so cover: an
# exact multiple of the tile, a partial tail, a size below one tile, and a size
# that leaves some cores with no work at all.
SIZES = [1024, 1000, 64, 257]

BLOCK = 256


# "xpu3" is the XPU stack (third_party/xpu); the same handle serves the SDNN and
# the cluster path, the arch comes from the backend compiling the kernel, so run
# with TRITON_XPU_ARCH=3.
@tle.raw.dialect("xpu3", file="vec_add.xpu")
def vec_add(x, y, out, n):
    ...


@triton.jit
def vec_add_raw_kernel(X, Y, Out, n):
    # The payload owns the whole range: it strides over it with core_id() /
    # core_num() and stages each tile through LM, which is what the cluster
    # memory model requires.
    tle.raw.call(vec_add, (X, Y, Out, n))


@triton.jit
def vec_add_triton_kernel(X, Y, Out, n, BLOCK_SIZE: tl.constexpr):
    pid = tl.program_id(0)
    offs = pid * BLOCK_SIZE + tl.arange(0, BLOCK_SIZE)
    mask = offs < n
    x = tl.load(X + offs, mask=mask)
    y = tl.load(Y + offs, mask=mask)
    tl.store(Out + offs, x + y, mask=mask)


def _require_device():
    if not torch.cuda.is_available() or torch.cuda.device_count() == 0:
        pytest.skip("no XPU device available")
    # Name the ordinal: with XPU_FORCE_SHARED_DEVICE_CONTEXT both `.cuda()` and
    # `set_device` fail with "invalid device ordinal", while "cuda:0" works.
    return "cuda:0"


def _operands(n, dev):
    """Host operands, their device copies, and the host reference.

    Everything except the launch stays on the CPU: on the simulator a device-side
    `x + y` would dominate the test.
    """
    torch.manual_seed(0)
    x = torch.randn(n, dtype=torch.float32)
    y = torch.randn(n, dtype=torch.float32)
    ref = x + y
    # NaN-filled output: an element the payload never wrote stays NaN, so a short
    # write cannot pass by accident.
    out = torch.full((n, ), float("nan"), dtype=torch.float32)
    return x.to(dev), y.to(dev), out.to(dev), ref


@pytest.mark.parametrize("n", SIZES)
def test_raw_vector_add_matches_torch(n):
    dev = _require_device()
    x, y, out, ref = _operands(n, dev)

    vec_add_raw_kernel[(1, )](x, y, out, n)
    torch.cuda.synchronize()

    got = out.cpu()
    assert torch.isfinite(got).all(), "payload left part of the output unwritten"
    torch.testing.assert_close(got, ref)


@pytest.mark.parametrize("n", SIZES)
def test_raw_vector_add_matches_triton(n):
    """Same arithmetic in the same order, so the two must agree exactly."""
    dev = _require_device()
    x, y, out_raw, _ = _operands(n, dev)
    out_tl = torch.full((n, ), float("nan"), dtype=torch.float32).to(dev)

    vec_add_raw_kernel[(1, )](x, y, out_raw, n)
    vec_add_triton_kernel[(triton.cdiv(n, BLOCK), )](x, y, out_tl, n, BLOCK_SIZE=BLOCK)
    torch.cuda.synchronize()

    torch.testing.assert_close(out_raw.cpu(), out_tl.cpu(), rtol=0, atol=0)


if __name__ == "__main__":
    import sys
    torch.manual_seed(61)
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "--tb=short", *sys.argv[1:]]))
```

</details>

<details>
<summary>vec_add.xpu</summary>

```cpp
// tle.raw payload for the xpu3 cluster path: out = x + y.
//
// The xpu3 cluster programming model is not CUDA-like: a core cannot dereference
// global memory, so every tile is staged through local memory with GM2LM/LM2GM.
// The core-strided loop makes the payload independent of the launch geometry.
//
// Requirements imposed by the toolchain (see XPUJITFunction):
//   - extern "C": the symbol has to match the Python name `triton_xpu.raw`
//     calls, so it must not be C++-mangled.
//   - __device__: without it --xpu-device-only emits an empty module and clang
//     still exits 0.
//   - _global_ptr_ (address_space(1)) on the pointer parameters: kernel pointer
//     arguments arrive as `ptr addrspace(1)` and the call is type-checked
//     exactly.
#include "xpu/kernel/xtdk.h"

#define TILE 64

extern "C" __device__ void vec_add(_global_ptr_ const float *x,
                                   _global_ptr_ const float *y,
                                   _global_ptr_ float *out, int n) {
  __local__ float lx[TILE];
  __local__ float ly[TILE];
  __local__ float lo[TILE];

  int cid = core_id();
  int ncores = core_num();
  for (int start = cid * TILE; start < n; start += ncores * TILE) {
    int len = n - start < TILE ? n - start : TILE;
    GM2LM(x + start, lx, len * sizeof(float));
    GM2LM(y + start, ly, len * sizeof(float));
    for (int i = 0; i < len; ++i) {
      lo[i] = lx[i] + ly[i];
    }
    LM2GM(lo, out + start, len * sizeof(float));
  }
  // The writes have to be visible to whatever the pipeline does after the call.
  mfence();
}
```

</details>

## 关键中间产物

```text
SDK bin/llvm-link                        present
triton/backends/xpu/llvm19/bin/llvm-link   absent in baseline
merge_raw_payloads → RuntimeError: LLVM 19 llvm-link missing
```

记录来自实际运行的 Release 脚本。 `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)

## 补充对照

验证 wheel 成员为 triton/backends/xpu/llvm19/bin/llvm-link，SHA-256 与 SDK 原件完全相同。`evidence/wheel.log`

早期的 XPU 同步说明记录了 20260916 工具包缺少链接器。这里验证的是版本文件标记为 20261012 的 SDK，其中包含可执行的 LLVM 19 链接器。关于下载归档摘要与源码固定值的差异，另有独立记录。[早期工具包说明 #1330](https://github.com/flagos-ai/FlagTree/pull/1330) · [归档身份核对 #1703](https://github.com/flagos-ai/FlagTree/issues/1703)
