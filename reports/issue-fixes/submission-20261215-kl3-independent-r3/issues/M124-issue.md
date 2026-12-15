# [XPU] 多行 Softmax 写回越界

> 关联 PR 的独立验证范围为 suite3 离线编译或 IR 6/6，extra 8/8，jina 6/6。行距 8/8 和 Jina 算子 6/6，Jina 的 9 份输入按 sources.zip 原始哈希核对。 [独立回执](../evidence/pr-verification/M124/receipt.json)

**错误定位**　`LoadStoreOpToLLVM.cpp`　标量写回把同一行的两列当作两行，带填充的指针还误用有效列数定位行首。

**影响**　原版的 128 字节本地缓冲区有 16/32 次写入越界，带偏置时也可能读错行。

**修复建议**　写回时按列窗口推进，输入行首按物理行宽定位。

**对照结果**　离线检查 0/6 → 6/6。独立版及适配 #1643 的版本均通过行距测试 8/8 和 Jina 算子 6/6。实卡使用已核对的候选镜像和合成输入。

原版只运行编译检查。归档模型 IR 不随公开复现包分发。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 两版独立编译，原故障镜像仅离线检查

<details>
<summary>复现步骤</summary>

解压 `M124-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_row_window.py
# 仅在修订版通过行窗口离线检查后运行
python3 -m pytest -q test_pitched_row_softmax.py
```

**验证依据**　[M124](../evidence/M124.json)　·　[分项记录](../results.csv)

</details>
