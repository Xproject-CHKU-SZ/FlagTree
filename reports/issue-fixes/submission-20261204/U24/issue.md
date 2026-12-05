同一份 4,194,304 元素的 FP32 SiLU 输入与同一分块，按 ABBA 顺序交替测试 libdevice.exp2(-x·log₂e) 和 tl.exp(-x)。

## 预期结果

两种写法应满足 SiLU 精度要求，并能识别适合此输入与硬件的高效路径。

## P800 实际结果

公开 exp2 路径两轮为 15.577 和 15.576 ms，内建表达式为 0.150 和 0.147 ms。两路相对 Torch 的最大绝对差分别是 4.77e-7 和 0。

## 问题如何发生

```mermaid
flowchart LR
    A["FP32 SiLU 写为公开 exp2"] --> B["进入 double 中间值和 32 项查表"] --> C["约 15.58 ms 对 0.15 ms"]
```


公开 exp2 的 LLVM 显示 float 延伸到 double、32 项 i64 查表和再截回 float。结果定位到该库路径，计时包含整个 SiLU 内核。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/device/trigonometric.xpu#L1509)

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

"""Compare the public scalar exp2 path and the built-in natural exponential in FP32 SiLU."""
import triton
import torch
import triton.language as tl
import math, statistics, time
from triton.language.extra.xpu import libdevice

def measured(fn):
    for _ in range(5):
        fn()
    torch.cuda.synchronize()
    wall = []
    device = []
    for _ in range(11):
        s, e = (torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True))
        a = time.perf_counter_ns()
        s.record()
        fn()
        e.record()
        torch.cuda.synchronize()
        host = (time.perf_counter_ns() - a) / 1000
        t = s.elapsed_time(e) * 1000
        if math.isfinite(t) and 0 < t < host + 10:
            device.append(t)
        wall.append(host)
    return dict(device_us=statistics.median(device) if device else None, wall_us=statistics.median(wall))

@triton.jit
def silu(x, out, B: tl.constexpr, SLOW: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    v = tl.load(x + i)
    if SLOW:
        e = libdevice.exp2(-v * 1.4426950408889634)
    else:
        e = tl.exp(-v)
    tl.store(out + i, v / (1.0 + e))

def ex():
    x = torch.randn((2048 * 2048,), generator=torch.Generator().manual_seed(61)).cuda()
    ref = torch.nn.functional.silu(x)
    y = torch.empty_like(x)
    rows = []
    for mode in (True, False, False, True):

        def fire():
            return silu[512,](x, y, 8192, mode, num_warps=8, num_stages=1)
        kernel = fire()
        torch.cuda.synchronize()
        rows.append(dict(public_exp2=mode, max_abs=float((y.cpu() - ref.cpu()).abs().max()), time=measured(fire)))
    return rows
probe = ex


if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(61)
    print(json.dumps(probe(), indent=2, default=str))
```

</details>

## 关键中间产物

```text
libdevice-exp2.ll:6  @__const._ZN3xpu5exp2fEf.T = private unnamed_addr addrspace(1) constant [32 x i64] […]
libdevice-exp2.ll:46  %conv1.i = fpext float %30 to double
libdevice-exp2.ll:88  %conv30.i = fptrunc double %mul29.i to float
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/libdevice-exp2.ll` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)
