**写回值可能偏差一个 BF16 间隔，NaN 变成无穷还会让 `isnan` 漏报。** 以下结果在 P800 上以块宽 2048 复现。

| 路径 | FP32 输入 | 原版结果 | 预期结果 |
|---|---|---|---|
| 转 BF16 再转回 FP32 | 1.01171875 | 1.01171875 | 1.015625 |
| 默认写回 | 1.01171875 | 1.0078125 | 1.015625 |
| 快速写回 | `0x7f800001`（NaN） | `0x7f80`（+∞） | NaN |

**定位**　寄存器往返可能跳过舍入。[默认写回](https://github.com/flagos-ai/FlagTree/blob/6380a8882c7baf29e932801a9e908a67c31c53d0/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L1654-L1674)用将被丢弃的第 0 位判断中点奇偶。快速写回可能丢掉区分 NaN 和无穷的尾数位。

**修复**　#1643 在原转换点按保留的第 16 位执行就近取偶，写回前单独处理 NaN。默认和快速写回各通过 9 项回归。

[边界用例](https://github.com/f-zhaoweiming/FlagTree/blob/725fa477f915c4fe9fc82a8cdea800d2b28a6fdf/third_party/xpu/python/test/unit/language/test_kl3_bf16_rounding.py) · [原始实测图](https://github.com/f-zhaoweiming/FlagTree/blob/6bafc772e0daee62e1cf27597c36bd6523c22acd/review-evidence/issue-1642/p800-results.png)
