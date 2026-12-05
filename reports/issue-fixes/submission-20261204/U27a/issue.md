FP32 64×256 归约，将每核 tile 宽度设为 32/64 字节，各测试一、二、三阶段，保持输入和参考值相同。

## 预期结果

六种配置都应成功编译，并让 64 行结果逐项等于 CPU 参考。

## P800 实际结果

仅 32 字节、三阶段失败，packLLElements 报 expected !llvm.ptr<2> but got !llvm.ptr。另五组均正确。

## 问题如何发生

```mermaid
flowchart LR
    A["32 字节每核、三阶段流水"] --> B["共享槽基址为 ptr2，GEP 产生 ptr0"] --> C["XPU→LLVM 打包时拒绝指针类型"]
```


轮转流水槽的实际基址位于共享地址空间 2，后备 GEP 用硬编码的地址空间 0 构造结果类型。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L4859)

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

"""Exercise the streamed K loop, descriptor clamping and tail padding on KL3."""
from pathlib import Path
import json, torch, triton
import triton.language as tl
import triton.experimental.tle.language as tle
from triton.tools.tensor_descriptor import TensorDescriptor
import os

@triton.jit
def row_sum(ad, od, N, ROWS: tl.constexpr, COLS: tl.constexpr, DTYPE: tl.constexpr, MODE: tl.constexpr, STAGES: tl.constexpr):
    row = tl.program_id(0) * ROWS
    buf = tle.gpu.alloc([ROWS, COLS], dtype=DTYPE, scope=tle.gpu.lmem)
    dst = tle.gpu.alloc([ROWS], dtype=tl.float32, scope=tle.gpu.lmem)
    r = tl.broadcast_to(tl.arange(0, ROWS)[:, None], (ROWS, COLS))
    c = tl.broadcast_to(tl.arange(0, COLS)[None, :], (ROWS, COLS))
    p = tle.gpu.local_ptr(buf, (r, c))
    op = tle.gpu.local_ptr(dst, (tl.arange(0, ROWS),))
    acc = tl.zeros([ROWS], tl.float32)
    for k in tl.range(0, N, COLS, num_stages=STAGES):
        tle.gpu.copy(ad, buf, [ROWS, COLS], [row, k])
        v = tl.load(p)
        acc += tl.sum(v.to(tl.float32), 1)
    tl.store(op, acc)
    tle.gpu.copy(dst, od, [ROWS], [row])

def run():
    os.environ['TRITONXPU_TLE_PIPELINE'] = '1'
    rows = []
    for m, n, rt, ct, spec in [(64, 256, 64, 8, 'thin'), (64, 256, 64, 16, 'normal')]:
        for dt in [torch.float32]:
            x = (torch.arange(n) % 5 + 1).repeat(m, 1)
            x[:, 0] = torch.arange(m) % 11
            want = x.sum(1).float()
            xd = x.to(dt).cuda()
            ad = TensorDescriptor.from_tensor(xd, block_shape=[rt, ct])
            for mode, stages in [(0, 1), (0, 2), (0, 3)]:
                y = torch.full((m,), -999.0, device='cuda')
                od = TensorDescriptor.from_tensor(y, block_shape=[rt])
                row = dict(m=m, n=n, cols=ct, dtype=str(dt), mode=mode, stages=stages)
                try:
                    row_sum[triton.cdiv(m, rt),](ad, od, n, rt, ct, {torch.float32: tl.float32, torch.bfloat16: tl.bfloat16, torch.float16: tl.float16}[dt], mode, stages, num_warps=4, num_stages=stages)
                    got = y.cpu()
                    row.update(bad=int((got != want).sum()), first=float(got[0]), expected=float(want[0]))
                except Exception as e:
                    row.update(error=str(e)[-1800:])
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
pre-LLVM.mlir:49  %row_6 = ttg.local_alloc {allocation.offset = 16384 : i32, xpu.tile_layout = #cluster1} : () -> !ttg.memdesc<64x8xf32, #shared, #smem, mutable>
pre-LLVM.mlir:50  %row_7 = ttg.local_alloc {xpu.tile_layout = #cluster1} : () -> !ttg.memdesc<64x8xf32, #shared, #triton_xpu.smem, mutable>
pre-LLVM.mlir:51  %row_8 = ttg.local_alloc {allocation.offset = 16640 : i32, xpu.tile_layout = #cluster1} : () -> !ttg.memdesc<64x8xf32, #shared, #smem, mutable>
pack-error.txt:12  invalid element type in packLLElements. Expected '!llvm.ptr<2>' but got '!llvm.ptr'
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/pre-LLVM.mlir` · `evidence/pack-error.txt` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)
