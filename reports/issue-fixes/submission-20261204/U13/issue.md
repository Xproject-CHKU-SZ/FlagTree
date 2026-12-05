在内核中构造源/目标描述符，行距 144/160，以非零列偏移复制 15×128 个 BF16 元素。目标外围预填 −17。

## 预期结果

复制区逐位等于对应源切片，未覆盖的行和列仍为 −17。

## P800 实际结果

ConvertTritonXPUToLLVM 报 failed to legalize operation tt.make_tensor_descriptor，内核未发射。

## 问题如何发生

```mermaid
flowchart LR
    A["核内生成两个带行距的描述符"] --> B["DMA 降层保留 tt.make_tensor_descriptor"] --> C["LLVM 合法化失败"]
```


最后一个 pass 输入中，DMA 已经另外携带基址以外的行距、范围和偏移，但核内构造描述符的操作仍缺少匹配的 LLVM 降层。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/lib/Conversion/TritonXPUToLLVM/TritonXPUToLLVM.cpp#L192)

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


@triton.jit
def _copy_tile(source, destination):
    src = tl.make_tensor_descriptor(source, shape=[16, 144], strides=[144, 1], block_shape=[1, 128])
    dst = tl.make_tensor_descriptor(destination, shape=[16, 160], strides=[160, 1], block_shape=[1, 128])
    row = tl.program_id(0)
    data = tle.gpu.alloc([1, 128], dtype=tl.bfloat16, scope=tle.gpu.lmem)
    tle.gpu.copy(src, data, [1, 128], [row + 1, 8])
    tle.gpu.copy(data, dst, [1, 128], [row, 16])


def test_pitched_in_kernel_descriptor():
    if not torch.cuda.is_available() or type(triton.runtime.driver.active).__module__ != 'triton.backends.xpu.driver':
        pytest.skip("requires XPU")
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires P800")
    src = torch.randn((16, 144), dtype=torch.bfloat16).cuda()
    out = torch.full((16, 160), -17, dtype=torch.bfloat16, device="cuda")
    expected = out.cpu()
    expected[:15, 16:144] = src.cpu()[1:, 8:136]
    _copy_tile[(15,)](src, out, num_warps=4, num_stages=1)
    torch.testing.assert_close(out.cpu(), expected, rtol=0, atol=0)


if __name__ == "__main__":
    import sys
    torch.manual_seed(61)
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "--tb=short", *sys.argv[1:]]))
```

</details>

## 关键中间产物

```text
descriptor-pass.mlir:33  %src = tt.make_tensor_descriptor %source, [%c16_i32, %c144_i32], [%c144_i64, %c1_i64] : <bf16>, <tensor<1x128xbf16>>
descriptor-pass.mlir:34  %dst = tt.make_tensor_descriptor %destination, [%c16_i32, %c160_i32], [%c160_i64, %c1_i64] : <bf16>, <tensor<1x128xbf16>>
descriptor-pass.mlir:37  "triton_xpu.tle_copy_g2l"(%src, %12, %c8_i32, %row, %c144_i64, %c1_i64, %c16_i32, %c144_i32) <{is_sync = true, operandSegmentSizes = array<i32: 1, 2, 1, 2, 2>}> : (!tt.tensordesc<tensor<1x128xbf16>>, i32, i32, !ttg.memdesc<1x128xbf16, #shared, #smem, mutable>, i64, i64, i32, i32) -> () loc(#loc)
```

可读 IR 来自同一官方提交的诊断构建。Release 复测记录另附。 `evidence/descriptor-pass.mlir` · `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)
