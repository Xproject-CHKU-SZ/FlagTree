# FlagTree 五项 PR 修订复测

2026 年 12 月 14 日　·　[上轮原始对照](../retest/复测.md)　·　[验证数据](evidence.json)　·　[组合补丁](patches/combined.patch)

**五个 PR 的修订版在 P800 KL3 通过两套专项。** 官方 c85deb785 叠加修订后 246/246，工作区编译器快照 249/249。另测自动调优和缓存，两版各 9 项及 8 个子检查、7 项缓存检查通过。缓存按原报错用例筛选，另 17 项未选中。GitHub 上未更新任何分支或审批。本轮不涉及整模计分。

| P800 同卡、独立缓存 | 原反例 | 官方加修订 · 41c8100c454c | 工作区 · 21412545753c |
| --- | --- | --- | --- |
| 周期 7，读无掩码，写 19 项 | 10 项读错或被编译器拒绝 | 0 错，尾部未改 | 0 错，尾部未改 |
| BF16 仿射两种参数，各 512 项 | 128、108 项舍入错误 | 0、0 | 0、0 |
| 名称含 _convert，特殊值和尾部 | 12 项均未写回 | 12/12 | 12/12 |
| SiLU，±40 | 52,222 项绝对误差超出 0.0003 | 0 | 0 |
| 双指数 · 实际 ELF 提取数 / exp 数 | 空 LLIR 无法验证 | 0/32、0/1024 | 0/32、0/1024 |
| Add + Softmax · 图回放中位 µs | 初轮 135.62，eager 77.37 | 114.53，eager 77.19 | 109.01，eager 77.07 |

[官方专项](../../../../work/2026-12-14/github-pr-review/fix/runs/slot0gh/fixedG/suite/receipt.json) · [工作区专项](../../../../work/2026-12-14/github-pr-review/fix/runs/slot0gh/fixedH/suite/receipt.json) · [原输入逐项核对](../../../../work/2026-12-14/github-pr-review/fix/checked-slot0gh.json) · [独立校验](../../../../work/2026-12-14/github-pr-review/fix/verify_device.py)

官方与工作区各自固定了 SDNN 依赖，工作区多 3 项取模用例。246 和 249 包含编译检查。两套库的边界输入与输出哈希逐项一致。SiLU 的 9 组 65,536 点相对设备 FP32 最大绝对差 1.967×10⁻⁵ 以内。独立取负的 512 项及共同写回通过，NaN 载荷和次正规数另外审计。

**Add + Softmax 仍慢于 eager。** 每次图回放含 8 次调用，各预热 5 轮后保留 31 组随机交错耗时，输入 2048×2048，行分块 16。实发程序剩下 384 条标量指数。初轮与终测在不同时段，单独列同轮 eager。详见[官方逐轮记录](../../../../work/2026-12-14/github-pr-review/fix/runs/slot0gh/fixedG/N01/result.json)与[工作区逐轮记录](../../../../work/2026-12-14/github-pr-review/fix/runs/slot0gh/fixedH/N01/result.json)。


![离线复测](compile.svg)

## 修复与单项证据

从官方 c85deb785 逐项编译。工作区使用本地指定的 v0.3.6.9.1，官方版使用 v0.3.6.9.2。旧版 143 项回执保留在上轮对照中。修订版补了原反例和扩展测试，更新了无掩码取模的预期，单列计数。

| 原始议题与补丁 | 根因与改动 | 本轮证据 |
| --- | --- | --- |
| [#1458](https://github.com/flagos-ai/FlagTree/issues/1458) · [#1465 F21](patches/PR-1465-F21.patch) | 周期读取缺少读掩码时仍应按整块计算源地址，尾部写回遵守独立写掩码。移植已有 Rank1Wrap 修复。 | [独立编译](../../../../work/2026-12-14/github-pr-review/fix/cpu/single/fixedS1F21/receipt.json) 126 项通过，含六个周期 × 三种块宽。两版含 F22、U43 各 129 项通过。 |
| [#1640](https://github.com/flagos-ai/FlagTree/issues/1640) · [#1641 F22](patches/PR-1641-F22.patch) | 保留广播折叠的元素类型判断。 | [原始 IR](../../../../work/2026-12-14/github-pr-review/fix/host-gh/mainline-allocate.json)、[缩减 IR](../../../../work/2026-12-14/github-pr-review/fix/host-gh/mainline-broadcast_splat_fold.json)，两套构建各 2/2。 |
| [#1642](https://github.com/flagos-ai/FlagTree/issues/1642) · [#1643 F24](patches/PR-1643-F24.patch) | 保留原 cluster 修复。KL3 SDNN 的 DMA 直接丢弃 FP32 低 16 位。新转换在写回前处理最近偶数舍入、进位、NaN 和回转。 | [提取算术](../../../../work/2026-12-14/github-pr-review/fix/ir/fixedG/cast/arithmetic.ll) 在主机遍历全部 4,294,967,296 种位型，无差异。实际 DMA 与算术分开验收。 |
| [#1645](https://github.com/flagos-ai/FlagTree/issues/1645) · [#1646 N01](patches/PR-1646-N01.patch) | 通用 LLVM 22 通过库接口加载插件。保留 XTDK 19 的 opt 检查。KL3 有序比较复用向量掩码，保留比较和 NaN 规则。 | 独立工具链和两个主工程的 KL3 与 KL2 对照通过。Add + Softmax [函数体](../../../../work/2026-12-14/github-pr-review/fix/tle/fixedG/16/target.s) 的 bneq 为 168 → 8，含辅助函数为 170 → 10。exp.f.rn 保持 384 条。 |
| [#1651](https://github.com/flagos-ai/FlagTree/issues/1651) · [#1652 U07](patches/PR-1652-U07.patch) | U39 乘负一让激活识别失效，默认 exp 表使负输入变成 x/2。仅改写激活输入，保留对外可见的取负。SiLU 用 sigmoid 乘原值，避免 U25 的尾部外推。 | [实际 IR](../../../../work/2026-12-14/github-pr-review/fix/ir/fixedG/0/pr.make_llir.repro.mlir) 生成 sigmoid 表再乘原值。按独立公式核对全部表节点。 |
| U43 · 随 F24 补充 | 旧步骤遇到名字中含 conv 的内核就清空指令，普通 _convert 也命中。KL3 取消这个名字判断。 | [单因素对照](../../../../work/2026-12-14/github-pr-review/fix/name-proof.json) 的设备程序与正式修订版逐字节一致。 |
| [U19 构建补充](patches/U19-build.patch) | 陈旧的转换对象仍按引用传递 ValueRange。更新时按内容原子替换，配置时检测旧符号。 | [旧对象与指定依赖对照](../../../../work/2026-12-14/github-pr-review/fix/abi-checked.json) 各 3/3。工作区备份后仅换一个过期对象。补丁不包含预编译对象。 |

## 验证方法

[补丁指纹和文件清单](patches/manifest.json) 记录各自的 Git 树。补丁按四种顺序应用后均得到 `87c984f02bc4864ec2d4d25bb3e8db21102226a0`。单独重编四个有新增实现的 PR 后还原组合，libtriton.so 与首次组合逐字节一致。F22 沿用已单测的原补丁。最终新增的 LLVM 检查用例不影响库文件。当前工作区修改见 [应用记录](../../../../work/2026-12-14/github-pr-review/fix/applied.json)。

按设备程序的实际表做主机线性插值，三版共 270 组，最大绝对误差 1.953×10⁻⁵ 以内。输入含 ±3、±8、±40、±128、±100000，每组 65,536 个 FP32 输入，计算参考使用 FP64。设备结果采用相同 FP32 操作数另行比较，未把主机插值算入设备验收。

审核材料未推送 GitHub。未改变 CI 审批、整模精度或整模运行结果。
