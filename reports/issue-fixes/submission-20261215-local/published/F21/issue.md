**内核正常结束，最后两项却读到了填充区。** 在 P800 上以 `BLOCK=16` 循环读取 17 个元素，输出 19 项。

| 输出位置 | 16 | 17 | 18 |
|---|---:|---:|---:|
| 预期值 | 116 | 100 | 101 |
| 原版实测 | 116 | −1017 | −1018 |

**定位**　预编译的 [SDNN 转换](https://github.com/flagos-ai/FlagTree/blob/6380a8882c7baf29e932801a9e908a67c31c53d0/third_party/xpu/backend/compiler.py#L465)将 `src[x % 17]` 错编为 `src[x]`。`x < 19` 对最后两项仍然成立，掩码挡不住错误读取。

**修复**　#1465 在转换前记录周期，融合后按周期边界拆分数据搬运，让下标 17、18 回到 0、1。修订后 19 项全部正确。厂商更新预编译包后仍需复核。

[最小用例](https://github.com/f-zhaoweiming/FlagTree/blob/8a78ee595490073cf48092a443c641b0a8d03d3b/third_party/xpu/python/examples/repro_rank1_wrap.py#L14-L18) · [原始复现包](https://github.com/user-attachments/files/34063204/p800_sdnn_modulo_bug_minimal_20261025_concise_20261028_v2.zip) · [适用范围与复测步骤](https://github.com/f-zhaoweiming/FlagTree/blob/8a78ee595490073cf48092a443c641b0a8d03d3b/third_party/xpu/docs/rank1-wrap.md)
