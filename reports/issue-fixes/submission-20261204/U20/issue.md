运行官方教程的前向内核。输入为 512×1024 的高偏置 FP32 张量，eps=0.001，分别采用单位和随机仿射参数，与 CPU float64 LayerNorm 对照。

## 预期结果

输出应满足 rtol=atol=3e-4，存储的行均值应接近 FP64 行均值。

## P800 实际结果

无仿射配置有 191 个输出超差，行均值最大误差为 3.55482e-4。带仿射对照在相同输出容差下通过。

## 问题如何发生

```mermaid
flowchart LR
    A["高公共偏置与小幅波动"] --> B["先合计大数，再相减求残差"] --> C["前向无仿射配置有 191 个输出超差"]
```


TTIR 的均值路径直接对带约 1000 公共偏置的 FP32 值求和，再从每个元素减去该均值。残差与偏置量级悬殊。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/python/tutorials/05-layer-norm.py#L73)

## 最小复现

将下方文件以所示文件名保存在同一目录，或解压本条复现附件。在安装 FlagTree XPU 的 P800 环境中运行。附件中的 `tutorial.py` 是基线前向函数。比较另一份源码时，先用 `extract_forward.py` 从该检出的 `python/tutorials/05-layer-norm.py` 重新提取。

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

"""Compare the original and centered official tutorial with independent CPU float64 statistics."""
import triton
import torch
import triton.language as tl
import torch.nn.functional as F

def tutorial():
    from tutorial import _layer_norm_fwd_fused
    m, n = (512, 1024)
    rows = []
    for affine in (False, True):
        torch.manual_seed(61)
        w = (torch.randn(n) * 0.1 if affine else torch.ones(n)).cuda()
        b = (torch.randn(n) * 0.1 if affine else torch.zeros(n)).cuda()
        gen = torch.Generator().manual_seed(61)
        a = torch.randn((m, n), generator=gen).cuda()
        bias = torch.randn((n,), generator=gen).cuda()
        x = 1000 + 0.1 * a + bias
        out = torch.empty_like(x)
        mu = torch.empty(m, device='cuda')
        rs = torch.empty_like(mu)
        _layer_norm_fwd_fused[m,](x, out, w, b, mu, rs, n, n, 0.001, BLOCK_SIZE=n, num_warps=4, num_stages=1)
        want = F.layer_norm(x.cpu().double(), (n,), w.cpu().double(), b.cpu().double(), 0.001)
        mean_err = (mu.cpu().double() - x.cpu().double().mean(1)).abs().max().item()
        got = out.cpu().double()
        rows.append(dict(affine=affine, max_mean_error=mean_err, bad=int((~torch.isclose(got, want, atol=0.0003, rtol=0.0003)).sum()), max_abs=float((got - want).abs().max())))
    return rows
probe = tutorial


if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(61)
    print(json.dumps(probe(), indent=2, default=str))
```

</details>

<details>
<summary>tutorial.py</summary>

```python
import triton
import triton.language as tl

@triton.jit
def _layer_norm_fwd_fused(
    X,  # pointer to the input
    Y,  # pointer to the output
    W,  # pointer to the weights
    B,  # pointer to the biases
    Mean,  # pointer to the mean
    Rstd,  # pointer to the 1/std
    stride,  # how much to increase the pointer when moving by 1 row
    N,  # number of columns in X
    eps,  # epsilon to avoid division by zero
    BLOCK_SIZE: tl.constexpr,
):
    # Map the program id to the row of X and Y it should compute.
    row = tl.program_id(0)
    Y += row * stride
    X += row * stride
    # Compute mean
    mean = 0
    _mean = tl.zeros([BLOCK_SIZE], dtype=tl.float32)
    for off in range(0, N, BLOCK_SIZE):
        cols = off + tl.arange(0, BLOCK_SIZE)
        a = tl.load(X + cols, mask=cols < N, other=0.).to(tl.float32)
        _mean += a
    mean = tl.sum(_mean, axis=0) / N
    # Compute variance
    _var = tl.zeros([BLOCK_SIZE], dtype=tl.float32)
    for off in range(0, N, BLOCK_SIZE):
        cols = off + tl.arange(0, BLOCK_SIZE)
        x = tl.load(X + cols, mask=cols < N, other=0.).to(tl.float32)
        x = tl.where(cols < N, x - mean, 0.)
        _var += x * x
    var = tl.sum(_var, axis=0) / N
    rstd = 1 / tl.sqrt(var + eps)
    # Write mean / rstd
    tl.store(Mean + row, mean)
    tl.store(Rstd + row, rstd)
    # Normalize and apply linear transformation
    for off in range(0, N, BLOCK_SIZE):
        cols = off + tl.arange(0, BLOCK_SIZE)
        mask = cols < N
        w = tl.load(W + cols, mask=mask)
        b = tl.load(B + cols, mask=mask)
        x = tl.load(X + cols, mask=mask, other=0.).to(tl.float32)
        x_hat = (x - mean) * rstd
        y = x_hat * w + b
        # Write output
        tl.store(Y + cols, y, mask=mask)
```

</details>

<details>
<summary>extract_forward.py</summary>

```python
"""Extract the unmodified forward kernel from an official 05-layer-norm.py checkout."""
import argparse
import ast
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("--out", type=Path, default=Path(__file__).with_name("tutorial.py"))
args = parser.parse_args()
source = args.source.read_text()
kernel = next(node for node in ast.parse(source).body
              if isinstance(node, ast.FunctionDef) and node.name == "_layer_norm_fwd_fused")
lines = source.splitlines()[kernel.decorator_list[0].lineno - 1:kernel.end_lineno]
args.out.write_text("import triton\nimport triton.language as tl\n\n" + "\n".join(lines) + "\n")
```

</details>

## 关键中间产物

```text
original.ttir:40  %mean = "tt.reduce"(%_mean) <{axis = 0 : i32}> ({
original.ttir:57  %x_22 = arith.subf %x_21, %x_8 : tensor<1024xf32>
original.ttir:63  %var = "tt.reduce"(%_var) <{axis = 0 : i32}> ({
centered.ttir:39  %_mean_25 = arith.subf %a_24, %_mean : tensor<1024xf32>
centered.ttir:44  %relative_mean = "tt.reduce"(%_mean_4) <{axis = 0 : i32}> ({
centered.ttir:62  %x_25 = arith.subf %x_24, %x_9 : tensor<1024xf32>
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/original.ttir` · `evidence/centered.ttir` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)
