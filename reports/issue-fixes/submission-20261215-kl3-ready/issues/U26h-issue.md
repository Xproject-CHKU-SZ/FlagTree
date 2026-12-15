# [TLE][XPU] Masked private LM stores fail verification and wide tiles can produce incorrect row sums on KL3

## 现象

先向私有 LM 写入初值，再从描述符同步复制 8 行数据。将每行尾部清零后做 FP32 求和，应当与只对有效列求和逐行相等。这里有两种等价写法。

- `tl.store(..., mask=cols >= valid)` 在分块后无法通过 `tt.store` 校验。基线的 6 个掩码写入用例全部失败，报错为 `'tt.store' op failed to verify that mask type matches ptr type`。
- `tl.where(cols < valid, values, 0)` 不写 LM 尾部，基线的 6 个对照均能编译。仅修正写入谓词布局和逐元素保护后，两种写法均能编译，但在宽 256 和 512 上仍会产生错误的行和。

## 环境与复现

FlagTree `c4133920ea8851ec60f756f3c8b2a75425b7c778`，XPU Release，LLVM 22，XTDK 19，Python 3.10，PyTorch 2.9.0+cu129，P800 KL3。使用 4 warps、1 stage，关闭 SDNN。解压 `U26h-repro.zip`，每个构建使用独立缓存。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_local_store.py -k test_binary
python3 -m pytest -q test_local_store.py -k test_device
python3 -m pytest -q test_tle_masked_lm.py
~~~

第一条命令可在基线上复现校验错误。下面的数值对照来自只修正掩码写入的中间版本 `740b0334acb7`。基线上未能生成的内核没有设备数值结果。

| 宽度 | 末 5 列清零 | 末 3 或 17 列清零 |
|---|---:|---:|
| 128 | 4/4 | 8/8 |
| 256 | 0/4 | 0/8 |
| 512 | 0/4 | 0/8 |

新增用例覆盖 FP16、BF16 及两种写法。16 个失败用例均在行和断言处失败，各用例的最大绝对误差介于 469 和 1925 之间。尾部每个元素设为 19，漏清零最多只会多出 323。输入和输出两端各 32 个保护元素在发生偏差时均保持不变。

## 预期行为

两种写法都能生成设备二进制。同步复制应覆盖原来的 LM 初值，掩码为假时保留相应元素。所有用例均须逐行精确等于主机 FP32 对照，输入和保护区不得改变。

<details>
<summary>可独立保存为 test_tle_masked_lm.py 的宽块回归</summary>

~~~python
"""KL3 regression for a synchronous descriptor copy followed by a masked LM update."""
import pytest
import torch
import triton
import triton.experimental.tle.language as tle
import triton.language as tl
from triton.tools.tensor_descriptor import TensorDescriptor


@triton.jit
def _masked_lm_rows(desc, out, WIDTH: tl.constexpr, VALID: tl.constexpr, STORE: tl.constexpr):
    buf = tle.gpu.alloc([8, WIDTH], dtype=desc.dtype, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, 8)[:, None], (8, WIDTH))
    cols = tl.broadcast_to(tl.arange(0, WIDTH)[None, :], (8, WIDTH))
    ptr = tle.gpu.local_ptr(buf, (rows, cols))
    tl.store(ptr, tl.full((8, WIDTH), 7, tl.float32).to(desc.dtype))
    tle.gpu.copy(desc, buf, [8, WIDTH], [0, 0])
    if STORE:
        tl.store(ptr, tl.full((8, WIDTH), 0, tl.float32).to(desc.dtype), mask=cols >= VALID)
    values = tl.load(ptr)
    if not STORE:
        values = tl.where(cols < VALID, values, 0.0)
    tl.store(out + tl.arange(0, 8), tl.sum(values.to(tl.float32), 1))


@pytest.mark.parametrize("width", [128, 256, 512])
@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16], ids=["fp16", "bf16"])
@pytest.mark.parametrize("tail", [3, 17])
@pytest.mark.parametrize("store", [False, True], ids=["select", "masked_store"])
def test_masked_lm_rows(width, dtype, tail, store):
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("Requires KL3")
    valid = width - tail
    x = torch.empty((8, width), dtype=dtype, device="cuda")
    desc = TensorDescriptor.from_tensor(x, [8, width])
    indices = torch.arange(8 * width).reshape(8, width)
    for shift in (0, 11, 29):
        host = ((indices * 13 + shift) % 61 - 30).to(dtype)
        host[:, valid:] = 19
        x.copy_(host)
        y = torch.full((72,), -137., dtype=torch.float32, device="cuda")
        _masked_lm_rows[(1,)](desc, y[32:40], width, valid, store, num_warps=4, num_stages=1, is_sdnn=False)
        result = y.cpu()
        assert torch.equal(x.cpu(), host)
        assert (result[:32] == -137).all() and (result[40:] == -137).all()
        torch.testing.assert_close(result[32:40], host[:, :valid].float().sum(1), atol=0, rtol=0)
~~~

</details>
