在已分配的 64×1024 LM tile 上执行 tl.load(p, mask=k+c<N, other=0)。对比 BF16/FP16、短尾 1063 列及完整 2048 列。

## 预期结果

合法的带 mask 读取应能编译，无效 lane 贡献 0，各行结果等于 FP32 参考。

## P800 实际结果

两种精度和两种宽度的 masked 版本均在 CoreTiling 校验失败。同一脚本的显式清零、无 mask 读取在四种组合中均逐行正确。

## 问题如何发生

```mermaid
flowchart LR
    A["对 LM 指针执行 masked load"] --> B["CoreTiling 仅改指针与结果的布局"] --> C["四种组合均报 mask 与指针类型不匹配"]
```


pass 为局部指针和 load 结果设置 cluster 布局，mask 与 other 沿用原布局。检查布局成功后还需要验证 mask 真正参与了计算。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/lib/Dialect/TritonXPU/Transforms/TLECoreTiling.cpp#L942)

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

"""Replay a masked LM load and an explicitly zeroed unmasked load on streamed descriptor tails."""
import triton
import torch
import triton.language as tl
import torch.nn.functional as F
import triton.experimental.tle.language as tle
from triton.tools.tensor_descriptor import TensorDescriptor

@triton.jit
def row_sum(ad, od, N, ROWS: tl.constexpr, COLS: tl.constexpr, DTYPE: tl.constexpr, MODE: tl.constexpr):
    row = tl.program_id(0) * ROWS
    buf = tle.gpu.alloc([ROWS, COLS], dtype=DTYPE, scope=tle.gpu.lmem)
    dst = tle.gpu.alloc([ROWS], dtype=tl.float32, scope=tle.gpu.lmem)
    r = tl.broadcast_to(tl.arange(0, ROWS)[:, None], (ROWS, COLS))
    c = tl.broadcast_to(tl.arange(0, COLS)[None, :], (ROWS, COLS))
    p = tle.gpu.local_ptr(buf, (r, c))
    op = tle.gpu.local_ptr(dst, (tl.arange(0, ROWS),))
    acc = tl.zeros([ROWS], tl.float32)
    for k in tl.range(0, N, COLS):
        if MODE == 1:
            if k + COLS > N:
                tl.store(p, tl.zeros([ROWS, COLS], DTYPE))
        tle.gpu.copy(ad, buf, [ROWS, COLS], [row, k])
        if MODE == 2:
            v = tl.load(p, mask=k + c < N, other=0.0)
        else:
            v = tl.load(p)
        acc += tl.sum(v.to(tl.float32), 1)
    tl.store(op, acc)
    tle.gpu.copy(dst, od, [ROWS], [row])

def run():
    rows = []
    for n, pitch in [(1063, 1088), (2048, 2048)]:
        for dtype in (torch.bfloat16, torch.float16):
            host = torch.zeros((64, pitch), dtype=dtype)
            host[:, :n] = (torch.arange(n) % 5 + 1).to(dtype)
            host[:, 0] = (torch.arange(64) % 11).to(dtype)
            want = host[:, :n].float().sum(1)
            storage = host.pin_memory().cuda(non_blocking=True)
            desc = TensorDescriptor.from_tensor(storage[:, :n], [64, 1024], padding='zero')
            for mode in (2, 1):
                y = torch.full((64,), -999.0).pin_memory().cuda(non_blocking=True)
                out = TensorDescriptor.from_tensor(y, [64])
                row = dict(n=n, pitch=pitch, mode=mode, dtype=str(dtype))
                try:
                    torch.cuda.synchronize()
                    row_sum[1,](desc, out, n, 64, 1024, getattr(tl, str(dtype).split('.')[-1]), mode, num_warps=4, num_stages=1)
                    torch.cuda.synchronize()
                    got = y.cpu()
                    row.update(bad=int((got != want).sum()), first=float(got[0]), expected=float(want[0]))
                except Exception as exc:
                    row['error'] = str(exc)
                rows.append(row)
    return rows
probe = run


if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(61)
    print(json.dumps(probe(), indent=2, default=str))
```

</details>

## 关键中间产物

```text
masked-load-pass.mlir:52  %v_27 = tt.load %1, %v_26, %0 : tensor<64x1024x!tt.ptr<bf16, 0>>
masked-load-pass.mlir:169  %v_28 = "tt.load"(%5, %v_27, %1) : (tensor<64x1024x!tt.ptr<bf16, 0>, #cluster1>, tensor<64x1024xi1>, tensor<64x1024xbf16>) -> tensor<64x1024xbf16, #cluster1>
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/masked-load-pass.mlir` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)

## 补充对照

仅补齐 mask 和 other 布局的候选可以编译。使用不发生正负抵消的输入后，短尾 BF16 与 FP16 各错 64/64 行，首行实得 6140、期望 3185。完整块正确，说明还需验证掩码在后续降层中是否生效。`candidate.patch` · `evidence/candidate.json`
