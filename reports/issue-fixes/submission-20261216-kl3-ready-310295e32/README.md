# FlagTree P800 提交前复核 · 2026 年 12 月 16 日

**确认 29 组缺陷修复。** 36 份 Issue 与 29 份 PR，包含 6 份 Issue 更新和 4 份 PR 更新。按每组已验证的类型、形状及配置，交付树上的 49 个设备作业完成 1,072 次执行，跨树去重后 [1,009/1,009 个用例通过](evidence/distinct-cases.csv)，33 份主机、离线与构建检查通过。没有对未测精度作出保证。

[确认稿与结果](ready.md) · [按 Issue 和 PR 浏览](index.html) · [精度边界](precision.md) · [补丁和序列](pr-patches.csv) · [回执](results.csv) · [复现记录](reproduction.md)

使用官方主线冻结快照 `310295e328731443f3d56b6ee30ee1def30ec34b`，树 `80f56c0d27a8c8b0eaf0c06a26881200d6722483`。运行环境为 P800 KL3、Python 3.10、PyTorch 2.9.0+cu129、XPU Release。核对部署库和位码哈希，M189 另做冷构建。补丁、截图和测试附件均在包内。已有官方编号沿用原记录。新稿使用本地编号，离线页面可填入真实 Issue 号码和附件地址，未向 GitHub 发送任何内容。

本轮追加对照期间，官方基线运行 M124 扩展用例时发生 NoC 超时。全部设备工作已停止，不具备继续上机的健康确认。已完成回执均在中断前独立闭合。

## 包内资料

本包只收录确认组。原型测试、需求项、有条件结论及待复查稿件均在全量审核包中。正文保留实际修复依赖，分步对照、额外回归和计时证据见分组明细。已吸收的前置改动随同一组的补丁序列提供。

[逐项确认清单](ready.csv) · [修复与回归](dependency-refs.csv) · [验证结果](evidence/pr-verification.csv) · [用例参数](evidence/parameters.csv) · [计时](evidence/timing.csv) · [附件](evidence/attachments.csv)

工作目录内的原始回执路径相对于 `work/2026-12-16/issue-pr-summary/concise/grouped/official-final`。SHA256SUMS 按包内相对路径记录，清单不包含自身。
