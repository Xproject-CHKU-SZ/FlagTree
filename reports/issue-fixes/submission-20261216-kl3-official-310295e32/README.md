# FlagTree P800 KL3 · 官方主线实测版

[浏览 Issue 和 PR](index.html) · [逐组结果](audit.md) · [修复关系](fix-vs-tests.md) · [补丁](pr-patches.csv) · [复现命令](reproduction.md) · [失败定位](evidence/diagnosis.md)

官方 main `310295e328731443f3d56b6ee30ee1def30ec34b`，基线树 `80f56c0d27a8c8b0eaf0c06a26881200d6722483`，2026-12-16。与上一版相比，仅两份 NVIDIA CI 工作流发生变化。[版本核对](evidence/base.json) · [原始回执索引](results.csv)

本包共 43 份 Issue 稿、36 份 PR 稿，另附 2 份补充稿。保留既有的 7 份 Issue、5 份 PR 的官方编号，其他以本地编号标识。全部为本地材料，未提交或更新 GitHub。

## 验证结果

本轮从该提交生成 56 棵树，含 36 棵独立交付树。重新完成 112 份 P800 运行、61 份主机套件、52 份离线编译、3 份构建核验，共 228 份回执。各套件独立列示。62 组设备作业全过，其余包含官方基线错误、依赖对照和下列已知限制。

|实卡范围|作业|全过|含失败|
|---|---:|---:|---:|
|官方基线|40|3|37|
|交付补丁|51|49|2|
|依赖对照|17|6|11|
|回归对照|4|4|0|

|逐 PR 结论|份数|
|---|---:|
|自身范围通过|27|
|整合范围通过|2|
|主机通过，整数另测|1|
|仅主机通过|3|
|整合范围通过，空核另列|1|
|保真上传通过，直传受限|1|
|回归用例通过|1|

```mermaid
flowchart LR
 B["官方 main 310295e32"] --> T["36 份交付补丁"]
 B --> C["官方基线及依赖对照"]
 T --> H["主机编译与构建检查"]
 T --> P["P800 实测"]
 C --> P
 H --> E["逐 PR 回执"]
 P --> E
```

## 需单独看待的结果

- #1642 / #1643 本地稿的统计和填充套件为 78/78，取负和位型等为 60/60，按文件摘要与用例名排除 12 项交集后为 126/126。混合套件 30/45，含仿射 27/27、非 SDNN [空核](evidence/empty.md) 3/18。15 项错误与官方基线相同，仅加 M175 后空核 18/18。
- [M202](checks/M202.md) 解释器通过 21/21，保真上传 4/4，原设备套件仍为 4/6。FP64 直接上传会降精度。U09 属于测试补充，未以基线通过宣称修复数值问题。
- F22、M168、M189 仅核验主机或构建。M188 的复制和 ABI 分别为 3/3、4/4，整数搬运 84/84 在额外包含 M190 的回归树上验证。M158 仅核对历史附件，缺 MiniLM 原始输入，未重放整模。
- 本轮曾因 SSH 查询超时暂停。测试机 3 当时尚未获得租约。测试机 0 上正在进行的 U24 请求未收到完整回执，原记录保留并排除计数。恢复连接并完成独立自检后，U24 在新租约下实测 1/1。[中断、复核与补测记录](evidence/transport.json)
- [M174 的旧版 716 现场](evidence/M174.md)单独保存，未重放历史故障内核。新基线重新验证修复后的常规路径 8/8、直接调用 3/3。

## 环境和证据

XPU Release，LLVM 22，XTDK 19，Python 3.10，P800 KL3，PyTorch 2.9.0+cu129。按编译参数、源文件与头文件内容匹配的对象缓存用于构建，M189 分析目标的 10 个对象单独冷编译。每次计入结果的实卡运行均留存空闲检查、协调器预留、原生预检、前后自检及释放证明，自检结果均为 2080。

- [实卡回执](evidence/device-checks.csv) · [输入清单](evidence/test-inputs.csv) · [分项数值](evidence/measurements.csv) · [性能样本](evidence/timing.csv) · [构建记录](evidence/builds.json)
- [逐 PR 验证](evidence/pr-verification.csv) · [编号映射](evidence/aliases.csv) · [对应 Issue](issue-links.csv) · [外部修复依赖](dependency-refs.csv)
- [交付补丁顺序](evidence/plan.json)与[对照树](evidence/comparison-plan.json)分列。主目录的 patches 和 series 仅含交付内容。独立对照所需的其他补丁单独封存在 evidence/comparison-sources.zip。
- 39 个[复现附件](evidence/attachments.csv)都已核对输入文件。原始回执目录为 `work/2026-12-16/issue-pr-summary/concise/grouped/official-final`，压缩日志以原名解压并核对 SHA-256。包内清单为 `SHA256SUMS`。
