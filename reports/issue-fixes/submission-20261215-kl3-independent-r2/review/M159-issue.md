# [XPU] 历史运行库在长序列双归约的展开阶段拒绝收窄操作数

> 历史四组长输入在 16×32 分块报展开错误。当前 c4133920e + U12 同输入均选择 64×64，生成并发射含两次 tl.sum 的单个池化融合核，无两个独立求和绕行。原分块的 8 份 TTIR 在两套重建环境逐阶段一致，历史原库缺失，不能把换块通过认定为旧故障根修。保留 Issue 待复核。 [逐长度核对](../evidence/remaining/M159.json)

**错误定位**　`UnrollControl.cpp · hoisted operand #0`　历史运行库在展开阶段拒绝收窄被外提的操作数，报错要求 splat 常量。

**影响**　历史运行库的四个长序列输入没有产生可用候选。

**复核缺口**　需取回原库或在同分块重现展开错误。当前选路见 [MiniLM](../MiniLM.md)。

**对照结果**　历史 c85deb785 运行库配 late 源码，短输入 4/4，长度 151、119、164、112 均报 cannot narrow hoisted operand。c4133920e 加 U12 后四个长输入的最终输出通过，实测分块 64×64，双求和融合核已生成并发射，未走独立求和绕行。 裸基线 8 个输入均先被 xpu86 目标错误阻断。加 U12 且对错误候选增加计时惩罚后，8 个输入的最终输出通过。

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

**验证依据**　[M159](../evidence/M159.json)　·　[分项记录](../results.csv)　·　[原模型回放](../MiniLM.md)

</details>
