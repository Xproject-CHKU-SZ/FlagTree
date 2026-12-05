2048×2048 个 FP32 元素、每块 8192 个，禁用 SDNN。预热后交错执行 16 组同输入的 Triton sigmoid 和 torch.sigmoid，以设备事件计时。

## 预期结果

两条路径应给出相同数值。性能目标是缩小独立 sigmoid 相对同设备 eager 的差距，绝对时延取决于设备负载。

## P800 实际结果

本轮设备中位数为 107.80 µs 和 69.62 µs，最大绝对差为 0。

## 问题如何发生

```mermaid
flowchart LR
    A["显式 FP32 sigmoid 表达式"] --> B["TTXIR 选择 vsigmoidf，LLVM 出现逐 lane 运算"] --> C["设备中位数 107.80 对 69.62 µs"]
```


TTXIR 已识别为 triton_xpu.vsigmoidf。LLVM 中可见拆分为多次 exp2f 和浮点除法。两条实现的总时延已经测出，各条指令的独立耗时仍待测量。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/device/trigonometric.xpu#L1267)

## 最小复现

将下方文件以所示文件名保存在同一目录，或解压本条复现附件。在安装 FlagTree XPU 的 P800 环境中运行。

```bash
export CUDA_VISIBLE_DEVICES=0 XPU_VISIBLE_DEVICES=0 TRITON_XPU_DEVICE=0
export TRITON_CACHE_DIR="$(mktemp -d)"
export XPU_EVENT_KL3_ENABLE=1
python repro.py
```

<details>
<summary>repro.py</summary>

```python
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault("TRITON_CACHE_DIR", tempfile.mkdtemp(prefix="flagtree-repro-"))

"""Interleave KL3 sigmoid and vendor eager timings on the same FP32 input."""
import statistics
import torch
import triton
import triton.language as tl


@triton.jit
def sigmoid(x, y, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    tl.store(y + i, 1.0 / (1.0 + tl.exp(-tl.load(x + i))))


def probe():
    x = torch.linspace(-3, 3, 2048 * 2048).cuda()
    y = torch.empty_like(x)
    def compiled():
        return sigmoid[(512,)](x, y, 8192, num_warps=8, num_stages=1, is_sdnn=False)
    def eager():
        return torch.sigmoid(x)
    for _ in range(5):
        compiled()
        eager()
    torch.cuda.synchronize()
    samples = {"kernel": [], "eager": []}
    for trial in range(16):
        order = [("kernel", compiled), ("eager", eager)]
        for name, fn in (order if trial % 2 == 0 else reversed(order)):
            a, b = [torch.cuda.Event(enable_timing=True) for _ in range(2)]
            a.record()
            fn()
            b.record()
            torch.cuda.synchronize()
            samples[name].append(a.elapsed_time(b) * 1000)
    return dict(max_abs=(y.cpu()-eager().cpu()).abs().max().item(), samples_us=samples,
                median_us={name: statistics.median(v) for name, v in samples.items()})



if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(61)
    print(json.dumps(probe(), indent=2, default=str))
```

</details>

## 关键中间产物

```text
sigmoid.ttxir:40  %22 = triton_xpu.vsigmoidf %21, : tensor<512xvector<16xf32>, #cluster2>
sigmoid.ll:324  %52 = call float @llvm.xpu.exp2f(float %48)
sigmoid.ll:325  %53 = call float @llvm.xpu.exp2f(float %49)
sigmoid.ll:326  %54 = call float @llvm.xpu.exp2f(float %50)
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/sigmoid.ttxir` · `evidence/sigmoid.ll` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)

## 补充对照

整条路径的性能差距已重现。现有证据尚不足以把时差分配到某条指令，也缺少同输入验证过的提速实现。
