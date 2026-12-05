以同一组 ±100、±∞、±16、带符号零、极小值、NaN 及普通值，测试普通/TLE 内核及默认/强制标量路径。

## 预期结果

与 CPU float64 tanh 转 FP32 一致。饱和输入返回对应的 ±1，NaN 传播。普通有限值按脚本容差与参考比较。带符号零和极小值的逐位检查另存于扩展对照。

## P800 实际结果

四路中三路失败。普通默认与普通标量各错 32/128，TLE 标量错 256/1024。默认 TLE 通过。

## 问题如何发生

```mermaid
flowchart LR
    A["FP32 饱和或无穷输入"] --> B["标量 tanhf 形成无穷相除"] --> C["应为 ±1 的元素得到 NaN"]
```


标量 tanhf 计算 (eˣ − 1/eˣ)/(eˣ + 1/eˣ)。LLVM 中可见 exp2f、倒数和最终除法，极端输入会形成无穷相除。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/device/trigonometric.xpu#L1211)

## 最小复现

将下方文件以所示文件名保存在同一目录，或解压本条复现附件。在安装 FlagTree XPU 的 P800 环境中运行。

```bash
export CUDA_VISIBLE_DEVICES=0 XPU_VISIBLE_DEVICES=0 TRITON_XPU_DEVICE=0
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

<details>
<summary>repro.py</summary>

```python
import pytest
import torch
import triton
import triton.language as tl
import triton.experimental.tle.language as tle
from triton.language.extra.xpu import libdevice
from triton.tools.tensor_descriptor import TensorDescriptor


@triton.jit
def _regular(src, dst, N: tl.constexpr):
    i = tl.arange(0, N)
    tl.store(dst + i, libdevice.tanh(tl.load(src + i)))


@triton.jit
def _local(src, dst, M: tl.constexpr, N: tl.constexpr):
    buf = tle.gpu.alloc([M, N], dtype=tl.float32, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, M)[:, None], (M, N))
    cols = tl.broadcast_to(tl.arange(0, N)[None, :], (M, N))
    ptr = tle.gpu.local_ptr(buf, (rows, cols))
    tle.gpu.copy(src, buf, [M, N], [0, 0])
    tl.store(ptr, libdevice.tanh(tl.load(ptr)))
    tle.gpu.copy(buf, dst, [M, N], [0, 0])


@pytest.mark.parametrize("local", [False, True], ids=["regular", "tle"])
@pytest.mark.parametrize("scalar", [False, True], ids=["default", "scalar"])
def test_kl3_tanh_saturation(local, scalar):
    if not torch.cuda.is_available():
        pytest.skip("requires P800")
    target = triton.runtime.driver.active.get_current_target()
    if target.arch != 3 or target.warp_size != 1:
        pytest.skip("requires KL3")
    values = [-float("inf"), -100., -16., -1., -0., 0., 1., 16., 100., float("inf"),
              float("nan"), -(2. ** -26), 2. ** -26, -(2. ** -12), 2. ** -12, 0.125]
    n = 1024 if local else 128
    x = torch.tensor(values, dtype=torch.float32).repeat(n // len(values))
    xpu = x.cuda()
    out = torch.full_like(xpu, -7.)
    if local:
        src, dst = [TensorDescriptor.from_tensor(t.reshape(8, 128), [8, 128]) for t in (xpu, out)]
        _local[(1,)](src, dst, 8, 128, isCloseVectorization=scalar, num_warps=8, num_stages=1)
    else:
        _regular[(1,)](xpu, out, n, isCloseVectorization=scalar, num_warps=4)
    got = out.cpu()
    expected = x.double().tanh().float()
    torch.testing.assert_close(got, expected, rtol=2e-6, atol=1e-7, equal_nan=True)


if __name__ == "__main__":
    import sys
    torch.manual_seed(61)
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "--tb=short", *sys.argv[1:]]))
```

</details>

## 关键中间产物

```text
scalar-tanh.ll:32  %22 = call noundef float @llvm.xpu.exp2f(float %19)
scalar-tanh.ll:33  %div.i = fdiv float 1.000000e+00, %22
scalar-tanh.ll:34  %sub.i = fsub float %22, %div.i
scalar-tanh.ll:35  %add.i = fadd float %22, %div.i
scalar-tanh.ll:36  %div2.i = fdiv float %sub.i, %add.i
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/scalar-tanh.ll` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)

## 补充对照

用与修复版相同的 SDK 及命令重编原始设备库，再运行同一脚本，仍有 3 项失败、1 项通过。`evidence/rebuilt-before.json` · `evidence/rebuilt-before.stdout.txt` · `evidence/bitcode.txt`
