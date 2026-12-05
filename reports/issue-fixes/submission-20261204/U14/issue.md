64×1024 BF16 偏置加法和 GELU 共用局部缓冲，将同一结果分别用普通 BF16 指针和输出描述符写回。两个变体使用独立进程。

## 预期结果

两种写回均应编译，满足 rtol=0.003、atol=0.03，并保留前后两行哨兵。

## P800 实际结果

普通写回在 TritonXPUTLEDtypeConvert 报 tt.store value type matches ptr type。DMA 对照超差 0 个，最大绝对差 0.03125，前后哨兵完好。

## 问题如何发生

```mermaid
flowchart LR
    A["共享 BF16 计算结果写回全局内存"] --> B["dtype pass 提升值后遗漏 GM 写回边界"] --> C["tt.store 校验失败"]
```


进入 pass 时有合法的 FP32→BF16 截断；失败后的 store 目标为 BF16 指针，写入值却为 FP32。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/lib/Dialect/TritonXPU/Transforms/TLEDtypeConvert.cpp#L113)

## 最小复现

将下方文件以所示文件名保存在同一目录，或解压本条复现附件。在安装 FlagTree XPU 的 P800 环境中运行。脚本将普通写回和 DMA 写回放在独立进程中。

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

"""KL3 paired outputs on identical inputs"""
import triton
import torch
import triton.language as tl
import torch.nn.functional as F
import triton.experimental.tle.language as tle
from triton.tools.tensor_descriptor import TensorDescriptor

@triton.jit
def bf_output(ad, bd, od, out, N: tl.constexpr, R: tl.constexpr, DMA: tl.constexpr):
    row = tl.program_id(0) * R
    data = tle.gpu.alloc([R, N], dtype=tl.bfloat16, scope=tle.gpu.lmem)
    bias = tle.gpu.alloc([N], dtype=tl.bfloat16, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, R)[:, None], (R, N))
    cols = tl.broadcast_to(tl.arange(0, N)[None, :], (R, N))
    p = tle.gpu.local_ptr(data, (rows, cols))
    bp = tle.gpu.local_ptr(bias, (tl.arange(0, N),))
    tle.gpu.copy(ad, data, [R, N], [row, 0])
    tle.gpu.copy(bd, bias, [N], [0])
    x = tl.load(p).to(tl.float32) + tl.load(bp)[None, :].to(tl.float32)
    tl.store(p, x.to(tl.bfloat16))
    z = tl.load(p).to(tl.float32)
    u = 0.7978845608028654 * (z + 0.044715 * z * z * z)
    y = z * tl.sigmoid(2.0 * u)
    if DMA:
        tl.store(p, y.to(tl.bfloat16))
        tle.gpu.copy(data, od, [R, N], [row, 0])
    else:
        tl.store(out + (row + rows) * N + cols, y.to(tl.bfloat16))

def bfstore(dma):
    m, n, r = (64, 1024, 4)
    gen = torch.Generator().manual_seed(61)
    x = torch.randn(m, n, generator=gen).bfloat16()
    b = torch.randn(n, generator=gen).bfloat16()
    want = F.gelu((x + b).float(), approximate='tanh').bfloat16()
    ad = TensorDescriptor.from_tensor(x.cuda(), block_shape=[r, n])
    bd = TensorDescriptor.from_tensor(b.cuda(), block_shape=[n])
    rows = []
    for dma in [dma]:
        out = torch.full((m + 2, n), -777.0, dtype=torch.bfloat16, device='cuda')
        y = out[1:-1]
        od = TensorDescriptor.from_tensor(y, block_shape=[r, n])
        try:
            bf_output[m // r,](ad, bd, od, y, n, r, dma, num_warps=4, num_stages=1)
            torch.cuda.synchronize()
            got = y.cpu().float()
            err = abs(got - want.float())
            rows.append(dict(dma=dma, bad=int((~torch.isclose(got, want.float(), rtol=0.003, atol=0.03)).sum()), max_abs=float(err.max()), guard=bool((out[0].cpu() == -777).all() and (out[-1].cpu() == -777).all())))
        except Exception as e:
            rows.append(dict(dma=dma, error=str(e)[-1800:]))
    return rows
if __name__ == "__main__":
    import subprocess
    import sys

    torch.set_num_threads(1)
    torch.manual_seed(61)
    if len(sys.argv) == 2:
        if sys.argv[1] not in ("store", "dma"):
            raise SystemExit("Expected store or dma")
        row = bfstore(sys.argv[1] == "dma")[0]
        print("RESULT " + json.dumps(row), flush=True)
    else:
        rows = []
        for variant in ("store", "dma"):
            # A device launch fault can invalidate the CUDA-compatible context.
            # Keep the second writeback control independent of the first.
            child = subprocess.run([sys.executable, __file__, variant], text=True, capture_output=True)
            print(child.stderr, file=sys.stderr)
            result = next((line[7:] for line in child.stdout.splitlines() if line.startswith("RESULT ")), None)
            if result is None:
                raise RuntimeError(f"{variant} produced no result (exit {child.returncode}): {child.stdout[-600:]}")
            rows.append(json.loads(result))
        print(json.dumps(rows, indent=2))
```

</details>

## 关键中间产物

```text
dtype-pass.mlir:55  %2 = arith.truncf %x_35 : tensor<4x1024xf32, #cluster1> to tensor<4x1024xbf16, #cluster1>
dtype-pass.mlir:80  %12 = arith.truncf %y_48 : tensor<4x1024xf32, #cluster1> to tensor<4x1024xbf16, #cluster1>
dtype-pass.mlir:234  "tt.store"(%17, %y_45) <{boundaryCheck = array<i32>, cache = 1 : i32, evict = 1 : i32}> : (tensor<4x1024x!tt.ptr<bf16>, #cluster1>, tensor<4x1024xf32, #cluster1>) -> ()
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/dtype-pass.mlir` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)

## 补充对照

补齐 dtype 边界的候选已生成 xpubin，但在独立进程中执行普通写回时仍报设备 719。DMA 对照正常结束，哨兵完好。`candidate.patch` · `evidence/candidate.json` · `evidence/candidate.stderr.txt`
