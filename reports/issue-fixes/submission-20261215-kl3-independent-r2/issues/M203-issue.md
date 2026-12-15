# [XPU] FP64 写回 BF16 时发生二次舍入

> 官方独立验证通过。主机解释器 21/21。实卡存储 FP32 源 2/2。直接上传 FP64 会转成 FP32，两项在输入断言中止。按字节上传并还原 FP64 视图后输入逐位一致，缺失两项写回 2/2。算术由解释器执行。 [逐 PR 回执](../evidence/pr-verification/M202/receipt.json)

**错误定位**　`interpreter.py`　普通写回路径先把 FP64 转成 FP32，再编码为 BF16。

**影响**　跨越舍入中点，261,116 个样本中有 65,278 项不同。

**修复建议**　从原 FP64 值直接生成目标格式，保留相对中点的位置。

**对照结果**　舍入、位模式和写回检查 14/21 → 21/21。

仅覆盖解释器，使用 TRITON_INTERPRET=1。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 测试机 · Python 解释器

<details>
<summary>复现步骤</summary>

解压 `M202-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
TRITON_INTERPRET=1 python3 -m pytest -q test_interpreter_bits.py
```

**验证依据**　[M203](../evidence/M203.json)　·　[分项记录](../results.csv)

</details>

[设备写回补测输入](../repro/r2-storage.zip) 含直接上传与按字节上传两份脚本，算术均由解释器完成。原 FP64 直接上传的两项在输入检查时中止。
