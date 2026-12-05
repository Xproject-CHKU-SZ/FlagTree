在活动设备为 P800 的同一进程，对前 33 个正整数求和。一次显式传 CUDA SM86、warp 32，另一次取实际驱动目标 KL3、warp 1。

## 预期结果

XPU 后端在活动 P800 上应把已知的兼容层目标解析到真实设备。两次求和都应为 561。

## P800 实际结果

显式目标被保留为 arch=86，LLVM 19 报找不到 xpu86-baidu-none-gnu。实际目标 arch=3 的对照结果为 561。

## 问题如何发生

```mermaid
flowchart LR
    A["P800 上显式请求 SM86"] --> B["目标解析保留 arch=86"] --> C["LLVM 19 无法选择 xpu86"]
```


XPUBackend 直接接收调用方传入的 GPUTarget，make_elf 用 arch 拼接 triple 并传给 llc。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/backend/compiler.py#L813)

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
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault("TRITON_CACHE_DIR", tempfile.mkdtemp(prefix="flagtree-repro-"))

"""Compile and launch the same reduction on a CUDA facade target and on the active driver target."""
import triton
import torch
import triton.language as tl

@triton.jit
def gm_mask(a, o, N: tl.constexpr, B: tl.constexpr, CLAMP: tl.constexpr):
    i = tl.arange(0, B)
    if CLAMP:
        addr = tl.where(i < N, i, 0)
    else:
        addr = i
    v = tl.load(a + addr, mask=i < N, other=0.0)
    tl.store(o, tl.sum(v, 0))

def probe():
    from triton.backends.compiler import GPUTarget
    from triton.backends.xpu.compiler import XPUBackend
    from triton.compiler.compiler import ASTSource
    from triton.runtime import driver
    rows = []
    for target in (GPUTarget('cuda', 86, 32), driver.active.get_current_target()):
        row = {'requested': str(target), 'resolved': str(XPUBackend(target).target)}
        try:
            src = ASTSource(gm_mask, {'a': '*fp32', 'o': '*fp32', 'N': 'constexpr', 'B': 'constexpr', 'CLAMP': 'constexpr'}, {'N': 33, 'B': 64, 'CLAMP': False})
            kernel = triton.compile(src, target=target, options={'num_warps': 4, 'num_stages': 1})
            x = torch.arange(1, 65, dtype=torch.float32, device='cuda')
            y = torch.zeros(1, device='cuda')
            kernel[1, 1, 1](x, y)
            row['sum'] = float(y.item())
        except Exception as e:
            row['error'] = str(e)
        rows.append(row)
    return rows


if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(61)
    print(json.dumps(probe(), indent=2, default=str))
```

</details>

## 关键中间产物

```text
llc.txt:5  subprocess.CalledProcessError: Command '['<run>/rt-ir/triton/backends/xpu/llvm19/bin/llc', '/tmp/tmpn34ttgfa/kernel.ll', '--mtriple=xpu86-baidu-none-gnu', '--mcpu=xpu86', '-O2', '--xpu-ensure-ieee754-semantic', '-filetype=asm', '-o', '/tmp/tmpn34ttgfa/kernel.s']' returned non-zero exit status 1.
llc.txt:24  unable to get target for 'xpu86-baidu-none-gnu', see --version and --triple.
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/llc.txt` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)
