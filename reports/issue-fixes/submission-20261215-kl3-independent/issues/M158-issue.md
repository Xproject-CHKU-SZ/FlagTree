# [XPU] MiniLM 掩码双归约在 XBLOCK=128 时返回错误分子和计数

**错误定位**　`Inductor 掩码双归约 · _row_host_bench 候选输出`　错误已定位到分块候选的两次求和，底层生成错误尚未隔离。

**影响**　即使最终选路通过，错误候选仍可参与计时。未加惩罚的 16×18 回放未通过输出校验。

**修复建议**　对该模式逐候选核对分子、分母，短非二次幂输入可先用已核对的 XBLOCK=32。

**对照结果**　同一批实际操作数对照 P800 eager FP32，XBLOCK=128 在 16×18 的分子超差 2835 项、分母不等 2880 项，在 16×13 分别为 2455 和 2496 项。CPU FP64 复算得到相同计数。XBLOCK=32 的四个短输入均无偏差超限。历史运行库和基线加 U12 的候选结果一致。 裸基线 8 个输入均先被 xpu86 目标错误阻断。加 U12 且对错误候选增加计时惩罚后，8 个输入的最终输出通过。

U12 只校正编译目标。未给出完整任务得分或根修结论。合成短输入 8/8 是实卡对照，合成长输入 8/8 仅生成二进制，均未复现原问题。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · MiniLM · late 快照 · P800 FP32 · 20261119 原输入抽样

<details>
<summary>复现步骤</summary>

使用 all-MiniLM-L6-v2 修订 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 的原评测批次，在池化计时钩子读取实际输入和两个求和结果，逐个比较 XBLOCK=1、8、32、128。原图环境和路径见附件 MiniLM.md。先用附件离线复核原始数据。下列 pytest 仅为独立阴性对照。

解压 `pool-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 check_minilm.py
python3 -m pytest -q test_pool_without_reshape.py
```

**验证依据**　[M158](../evidence/M158.json)　·　[分项记录](../results.csv)　·　[原模型回放](../MiniLM.md)

</details>
