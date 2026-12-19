# FlagTree · 26 份 PR 评审回执

北京时间 2026-12-18 09:06:46 回读，**26/26 已正式发起评审**。所有 PR 仍为打开状态，均未合并。远端提交、标题、正文和新增的兼容性结果已逐一核对。#2001 在这批操作前已转正式，未修改。

```mermaid
flowchart LR
 A["官方 main 2f003bd86"] --> B["20 个分支追加独立修订"]
 A --> C["6 个分支仅同步主线"]
 B --> D["26 个分支保留历史"]
 C --> D
 D --> E["更新标题和正文<br/>附兼容结果"]
 E --> F["26/26 正式评审"]
```

[原始回执汇总](../../work/2026-12-17/pr-draft-review/integrated/publish31/verified.json) · [兼容测试记录](pr-review-20261217-kl3-310295e32/history.html) · [25 项追加实测](pr-review-20261217-kl3-310295e32/integrated/physical.md) · [实测版本交付包](FlagTree-KL3-26-PR-20261218-P800.zip)

每份 PR 基于同一 [官方主线](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d)，分支代码逐份匹配交付包的独立补丁。表中列出整合版对应的通过次数，点击第二列可查看已发布正文。原始交付包保留发布前快照。以下状态仅指 GitHub 评审就绪，不代表已批准、CI 通过或已合并。

| PR | 正文及最新兼容结果 | 当前提交 | P800 主计划 | 主机 | 原补测 | 状态 |
|---|---|---|---:|---:|---:|---|
| [#1993](https://github.com/flagos-ai/FlagTree/pull/1993) | [短行向量宽度与 DMA 边界](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/1993.md) | [`37395b823`](https://github.com/f-zhaoweiming/FlagTree/commit/37395b82314396075182396d188a2cf19374ce4b) | 31 | 42 | — | 已就绪 |
| [#1994](https://github.com/flagos-ai/FlagTree/pull/1994) | [私有 LM 掩码写入与同步顺序](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/1994.md) | [`fc7c362a5`](https://github.com/f-zhaoweiming/FlagTree/commit/fc7c362a5f531681eb22fe82f2cc0f7270aeeb6a) | 94 | 12 | — | 已就绪 |
| [#1995](https://github.com/flagos-ai/FlagTree/pull/1995) | [设备库选择与低精度数学重载](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/1995.md) | [`2dcf0f4c8`](https://github.com/f-zhaoweiming/FlagTree/commit/2dcf0f4c80ba32a1441a3f21a5f45f642437a000) | 11 | 9 | — | 已就绪 |
| [#1996](https://github.com/flagos-ai/FlagTree/pull/1996) | [SDNN 预编译对象与 ABI 检查](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/1996.md) | [`caeef1831`](https://github.com/f-zhaoweiming/FlagTree/commit/caeef1831710b06dfa2c2fe52e380825acc3e108) | 3 | 1 | — | 已就绪 |
| [#1997](https://github.com/flagos-ai/FlagTree/pull/1997) | [主机描述符展开与发射参数](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/1997.md) | [`9688085c4`](https://github.com/f-zhaoweiming/FlagTree/commit/9688085c4ad9d0b227e7fa44fa89856cef177134) | 40 | 6 | 2 | 已就绪 |
| [#1998](https://github.com/flagos-ai/FlagTree/pull/1998) | [窄块写回与周期掩码](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/1998.md) | [`1fabf39f0`](https://github.com/f-zhaoweiming/FlagTree/commit/1fabf39f020313c783f0bfe91cd84e3b91b6d2f8) | 89 | — | — | 已就绪 |
| [#2008](https://github.com/flagos-ai/FlagTree/pull/2008) | [超长内核名与 ELF 转换](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2008.md) | [`e744c348a`](https://github.com/f-zhaoweiming/FlagTree/commit/e744c348a05128b6603ef6d0e9f028f2b787e2ee) | 5 | 3 | 8 | 已就绪 |
| [#2010](https://github.com/flagos-ai/FlagTree/pull/2010) | [掩码读取复用与物理行距](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2010.md) | [`46b97f5af`](https://github.com/f-zhaoweiming/FlagTree/commit/46b97f5afec5c86739d5442d62685a5b74305f05) | 245 | 90 | — | 已就绪 |
| [#2016](https://github.com/flagos-ai/FlagTree/pull/2016) | [标量 erf 精度与负零](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2016.md) | [`bc14942ed`](https://github.com/f-zhaoweiming/FlagTree/commit/bc14942ed1ff57ec39770c9d8f8954525ca2bce4) | 3 | 1 | 2 | 已就绪 |
| [#2017](https://github.com/flagos-ai/FlagTree/pull/2017) | [IR 重试与缓冲预算下限](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2017.md) | [`08bef6f1f`](https://github.com/f-zhaoweiming/FlagTree/commit/08bef6f1fe08ed6a89cfa8e761ab871fd65e0550) | 3 | 8 | — | 已就绪 |
| [#2018](https://github.com/flagos-ai/FlagTree/pull/2018) | [多结果归约与空核计数](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2018.md) | [`93f7905aa`](https://github.com/f-zhaoweiming/FlagTree/commit/93f7905aa52b37a1de7cbd3dc70569e11d41ffc4) | 60 | 6 | 18 | 已就绪 |
| [#2019](https://github.com/flagos-ai/FlagTree/pull/2019) | [并行冷构建的 TableGen 依赖](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2019.md) | [`88684c244`](https://github.com/f-zhaoweiming/FlagTree/commit/88684c244d68453ed8f4f467fb3fc8daba056a1f) | 3 | — | — | 已就绪 |
| [#2020](https://github.com/flagos-ai/FlagTree/pull/2020) | [短行逐点核分工](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2020.md) | [`e4b8bd01b`](https://github.com/f-zhaoweiming/FlagTree/commit/e4b8bd01b017a3af6b353fd5cf4b44b3d8a778ad) | 25 | 25 | — | 已就绪 |
| [#2021](https://github.com/flagos-ai/FlagTree/pull/2021) | [FP32 tanh 饱和与极小输入](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2021.md) | [`0d7472a4d`](https://github.com/f-zhaoweiming/FlagTree/commit/0d7472a4d689bdfab74fd08307cca5d0fa108b85) | 5 | 1 | 1 | 已就绪 |
| [#2033](https://github.com/flagos-ai/FlagTree/pull/2033) | [循环归约后的写回索引](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2033.md) | [`40f91c220`](https://github.com/f-zhaoweiming/FlagTree/commit/40f91c22017362e64767c9fedc5c8974ce5010c2) | 3 | 1 | — | 已就绪 |
| [#2034](https://github.com/flagos-ai/FlagTree/pull/2034) | [SM86 兼容目标解析](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2034.md) | [`fb02e6f1d`](https://github.com/f-zhaoweiming/FlagTree/commit/fb02e6f1ddde0c47dc1e189c2dd861477dc752f6) | 5 | 2 | 4 | 已就绪 |
| [#2035](https://github.com/flagos-ai/FlagTree/pull/2035) | [核内描述符与 BF16 暂存](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2035.md) | [`519b3daec`](https://github.com/f-zhaoweiming/FlagTree/commit/519b3daecea8070501bf05452333f9ea13b91bfc) | 11 | 16 | — | 已就绪 |
| [#2036](https://github.com/flagos-ai/FlagTree/pull/2036) | [连续 FP32 激活双缓冲](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2036.md) | [`e0a698869`](https://github.com/f-zhaoweiming/FlagTree/commit/e0a69886927e01618f3743e9cf72e7e5ea726050) | 44 | 5 | 6 | 已就绪 |
| [#2037](https://github.com/flagos-ai/FlagTree/pull/2037) | [LayerNorm 教程的均值误差](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2037.md) | [`3092b4a8b`](https://github.com/f-zhaoweiming/FlagTree/commit/3092b4a8b6b81fdd2103ba861506ece1c9955e40) | 1 | 1 | 4 | 已就绪 |
| [#2038](https://github.com/flagos-ai/FlagTree/pull/2038) | [FP32 exp2 溢出与性能](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2038.md) | [`44ce3b504`](https://github.com/f-zhaoweiming/FlagTree/commit/44ce3b504bf70ec724e0b5805a78732abf99e9a7) | 3 | 1 | 2 | 已就绪 |
| [#2039](https://github.com/flagos-ai/FlagTree/pull/2039) | [短 DMA 后的描述符填充](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2039.md) | [`2db55f566`](https://github.com/f-zhaoweiming/FlagTree/commit/2db55f566bb89cf2831945c35f79494b50a0b83c) | 30 | 2 | — | 已就绪 |
| [#2040](https://github.com/flagos-ai/FlagTree/pull/2040) | [普通与 TLE 逐列归约](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2040.md) | [`594bc7dd6`](https://github.com/f-zhaoweiming/FlagTree/commit/594bc7dd6a0781859c5ec0bcb2265a298f446e97) | 138 | 8 | — | 已就绪 |
| [#2041](https://github.com/flagos-ai/FlagTree/pull/2041) | [流水缓冲区地址空间](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2041.md) | [`3783cfaa2`](https://github.com/f-zhaoweiming/FlagTree/commit/3783cfaa28e029bd087c3ce5e85dd0f871abad55) | 13 | 6 | — | 已就绪 |
| [#2042](https://github.com/flagos-ai/FlagTree/pull/2042) | [布局分配与循环状态切片](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2042.md) | [`322116a4b`](https://github.com/f-zhaoweiming/FlagTree/commit/322116a4b170aedd9f7b7c6fc17ac58e86608045) | 53 | 24 | — | 已就绪 |
| [#2044](https://github.com/flagos-ai/FlagTree/pull/2044) | [Softmax 物理行距与写回窗口](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2044.md) | [`bd61f2359`](https://github.com/f-zhaoweiming/FlagTree/commit/bd61f2359f356a9a871f36ed4ef18850818e3983) | 48 | 6 | 24 | 已就绪 |
| [#2046](https://github.com/flagos-ai/FlagTree/pull/2046) | [按实际网格维度复用 JIT 缓存](../../work/2026-12-17/pr-draft-review/integrated/publish31/bodies/2046.md) | [`67e60d678`](https://github.com/f-zhaoweiming/FlagTree/commit/67e60d678feca11eb1225462ace77fa44d0df9b2) | 32 | 1 | 2 | 已就绪 |

整合实测使用源码树 `b07735ed216512353d0409e50ad9eb09f6848770`。P800 主计划 998/998、补测 73/73、主机 277/277、构建专项 2/2。追加实机验证 25/25，其中 16 条由长输入预热扩展到数值验证。历史失败 704 条和原待测 110 条均有对应验收回执。#2037 的低精度结果依赖 9 月版 XPyTorch 及 `XMLIR_LAYER_NORM_ALIGN_GPU=1`，未开启时仍为 0/4。

三对独立 PR 同时合并时存在重叠。实测顺序是 #2018 → #1998 → #2010、#2035 → #2042 和 #2021 → #1995，冲突处理见相应正文和[实测增量序列](pr-review-20261217-kl3-310295e32/integrated/series/)。本次未修改上游主分支。
