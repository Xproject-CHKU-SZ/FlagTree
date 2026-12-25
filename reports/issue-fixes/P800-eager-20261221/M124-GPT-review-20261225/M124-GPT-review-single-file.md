# M124-GPT-review 单文件版（含 U12 / 实卡更新）

> 供无法解压 ZIP 或只能粘贴文本时使用。包含最新 README、U12/#2044 与实卡复核报告、关键回执摘录，以及较早阶段报告和原始回执。完整原始文件在 ZIP 的 evidence/ 下。

---

# M124 / Jina 标量写回与 ALiBi 行址：U12 / #2044 独立复核包

更新：2026-12-25 晚（Asia/Shanghai）
阅读顺序：本 README → `reports/04-u12-cpp-recheck.md` → `reports/03-oncard-followup.md`。
`reports/01-offline-scalar-reproduction.md` 与 `reports/02-official-fullmodel.md` 是当天较早阶段的快照，保留作历史记录；其中一般化的整模通过、布局归因等表述已被本包后续材料限定。

## 0. 一句话判断

**正式 U12 目标判断不能消除本次发现的两处代码生成问题：历史原生库加上 U12 后仍逐字节生成历史故障 xpubin。直接处理这两处问题的是 #2044 中 `LoadStoreOpToLLVM.cpp` 的单文件改动；但该改动只在官方快照上离线验证，尚未在实卡运行修正后的整模，历史 NoC 的首次异常原因仍未确定。**

```text
历史 TTIR（XBLOCK 128，144×12）
  ├─ 历史原生库 78ec7a11… + U12 判断
  │     → TTXIR / LLVM / ELF / xpubin 与归档逐字节一致
  │     → 历史程序仍有两组读、一组写各 16/32 局部越界；无异常 PC
  ├─ 官方 4a8c1aeea + U12
  │     → 默认最大分块 128：向量写回，ALiBi 行起点 72/144 错误
  │     → 固定历史标量布局：写回 16/32 越界（读侧由官方转换得到 0/32）
  └─ 官方 4a8c1aeea + U12 + #2044 的 LoadStoreOpToLLVM.cpp 单文件差异
        → 写回 16/32 → 0/32，偏置行起点 72/144 → 0/144
        → 尚未做实卡整模复测；修正状态只覆盖上述离线检查
```

## 1. 当前结论与关键证据

1. **U12 不能关闭 M124。** 历史内核元数据已记录 `target=(cuda,3,1)`、`arch=3`；U12 只改 `compiler.py` 的目标判断，历史编译器也有旧的目标判断。把目标判断换成正式 U12 后，用历史原生库（`78ec7a11…`）从归档 TTIR 重编，TTXIR、LLVM IR、ELF、完整 xpubin 仍与归档逐字节一致，xpubin 为 5888 字节、SHA-256 `f4be60d1a6df782aefe186c2a659b0b0aa32b6532578914766e16dadd27bd073`，历史 `.text` 为 5092 字节。官方快照 `4a8c1aeea` 加 U12 后，默认最大分块为向量写回且偏置第二行取错，固定为历史标量布局时仍能生成越界写回。证据：`evidence/u12-20261225/u12/archived-u12.json`、`archived-recorded.json`、`archived-u12.xpubin`、`u12-results.json`。
2. **两处独立的 C++ 地址计算错误已在离线对照中定位。**
   - 局部标量写回：多行窗口基址步长/元素指针布局计算错误，历史标量布局的最后循环有 16/32 个写回位置越出 32 槽局部数组。官方加 U12 后从历史 TTXIR 重编，读侧已是 0/32，但写侧仍为 16/32；历史归档程序本身则有两组读和一组写各越界 16/32。
   - GM2LM 偏置错行：把有效列数 12 当作指针表的物理行宽，而实际指针表每行 16 槽，导致 144 个有效行中有 72 个起点错误，首个双行窗口起点是 `0,12` 而不是 `0,8192`。这是错行取数，不能直接等同于显存越界。
   - 只应用 #2044 的 `LoadStoreOpToLLVM.cpp` 单文件差异并重链（保留 U12，未加 `TileAnalysis.cpp`），所查标量写回变为 0/32、偏置行起点变为 0/144；官方历史 TTXIR 路径的写侧也降到 0/32。证据：`evidence/u12-20261225/u12-results.json`、`u12-cpp/`、`u12-cpp/build.json`、`patches/2044-full.patch`。
3. **这解释了整模候选间的不一致。** 实际整模的 4 个注意力候选已与两轮缓存中的 xpubin 匹配：XBLOCK 1/8/32 为标量；XBLOCK 128 为两行向量且有上述偏置错行。上次成功的选优记录指向 32/4/1 标量。此前直接 JIT 的 757/1728 超差（旧 i64 掩码、XBLOCK 128）与整模的 FP32 加性掩码不是同一份函数输入。其余 3 个候选只核查了布局和写回模式，尚未逐个做实卡算子精度验收。证据：`reports/04-u12-cpp-recheck.md`、`reports/03-oncard-followup.md`、`evidence/u12-20261225/prior-cache-check.json`、`evidence/u12-20261225/winner-*.best_config`。
4. **整模实卡目前是“一次通过、一次带观测超时”。** 两条都使用官方构建和两项测试侧处理（SM86 target 映射、Hydrax `_del_state` 置空），都不是零适配入口：
   - `4d878f30dd28723fd736-float32-1798202628486270822`：未加进程内观测。单次前向返回并同步；1 个 FP32 输出相对同输入 eager 最大绝对误差 `2.5064e-05`、0/1 超差；前后原生自检通过；未见 NoC 记录。选优缓存指向 XBLOCK 32。
   - `4d878f30dd28723fd736-float32-1798211592401718925`：在相同入口上加了进程内观测。9 次周期栈采样都停在 `torch.cuda.synchronize()` 调优路径，600 秒后终止（`rc=124`）；驱动窗口记录 `get_cluster_clock` 任务超时、`KL_XID_KERNEL_EXCEPTION`，但没有历史 NoC 标记。该次的 `model-result.json` 中 `device_error=false` 只反映进程日志检查，未包含驱动窗口事件；终止后未做原生后检，现场已保留、租约已释放，没有新增发射。观测代码、计时状态与候选缓存都可能影响该次行为，不能指定超时的是哪个候选，也不能把它与历史 NoC 合并归因。证据：`evidence/oncard-20261225/`、`evidence/official/`。
5. **历史 NoC 的归因仍未闭合。** 现在可以逐字节重建历史 xpubin，说明历史编译产物身份可信；但历史 LLIR 在最终写回前已有局部数组越界读取，官方重编标量在对应位置使用不同读地址；既有异常记录没有可用异常 PC（`recorded_exception_pc=null`），历史同款程序也尚未成功在实卡发射。因此只能确认历史程序同时含越界读和越界写，不能确认首次异常来自写指令、读指令或队列/恢复过程。证据：`evidence/historical-failure/triton_unk__1.llir`、`.asm`、`.xpubin`、`fault-location.json`、`evidence/offline/historical-replay/verified-results.json`。
6. **驱动与产物的边界。** 已知的驱动版本、内核对象 SHA、主机文件时间和容器镜像 ID 保持一致；driver object 在两台主机上的 SHA 仍为 `9c7c0319…`。这支持“所查磁盘对象未变”，不能排除其他环境、设备状态或时序差异。本次 U12 目标选择是在 CPU 上模拟驱动返回与 Torch 可用性后验证的；历史重放也没有完全重建历史容器的路径和辅助代码。证据：`evidence/driver/`、`evidence/u12-20261225/u12/sources.json`、`reports/04-u12-cpp-recheck.md`。

## 2. 必须保留的边界

- #2044 的完整补丁改动 `TileAnalysis.cpp`、`LoadStoreOpToLLVM.cpp` 和两项测试；本轮只应用了 `LoadStoreOpToLLVM.cpp` 差异，未验证完整补丁。修正后的官方快照没有实卡运行；历史原生库也没有打这处 C++ 补丁。
- 当前工作区的 `third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp` 仍保留旧公式（写回和指针表行距两处），服务器部署未修改；本轮没有把 #2044 修复合入工作区。
- 之前直接 JIT 的 757/1728 已有与 GM2LM 偏置行址错误一致的 CPU 复算和源码级解释，但现有材料仍缺完整设备输出的逐元素/SHA 对照，以及同输入修复前后 A/B；单看“757”或最大误差不是唯一指纹。
- 初次试跑时复制目录保留了后端软链接，U12 曾短暂作用于本地暂存的 `compiler.py`；已逆向恢复并校验原 SHA，后续使用独立临时目录。这项过程偏差保留了日志，不应当成当前状态。
- 旧的“官方整模通过”“默认路径未命中越界写回”“某些 pass 是首嫌”等一般化表述不再适用；后续判断以本 README 及 03/04 报告为准。
- 今天较早阶段还出现过一次直接改 Inductor 设备能力的整模超时（标签 `4d878f30dd28723fd736-float32-1798201233548221376`，Layernorm 12×384 归约）；它改变了 Inductor 配置且与本次带观测的整模超时、历史 NoC 均不可合并归因。
- 修正后的整模稳定性、正式精度任务和任何硬件 NoC 因果都还没有新结果。所有本轮离线验证的 `hardware_launches=0`。

## 3. 请 GPT 重点复核的问题

1. U12 不能关闭 M124 的证据是否充分？历史原生库加 U12 得到的逐字节一致结果、元数据已有 `arch=3`、以及本轮 CPU 模拟目标选择，是否足以支撑该结论？还有哪些必须补的对照？
2. #2044 单文件 `LoadStoreOpToLLVM.cpp` 对照能否证明两个地址错误是根因？只改单文件、不加 `TileAnalysis.cpp`、不重建历史原生库、不做实卡复测，分别会削弱哪些表述？下一步应怎样验证完整补丁？
3. “候选间差异”能否解释整模为何一次通过、一次带观测超时？面对新运行时的 `get_cluster_clock` 任务超时和缺失后检，合理措辞是什么？是否应把这个超时与历史 NoC 完全分开？
4. 历史 NoC 归因现在能说到什么程度？历史 xpubin 已可逐字节重建并且 LLIR 有越界读取，如何在报告中限定“写回缺陷”为已知代码生成问题，而不把它写成历史故障的首因？
5. 757/1728 的解释还缺哪些实卡或输入哈希证据？整模的四个候选中，三个标量候选的逐算子精度尚未验证，这会怎样影响结论？
6. 请列出最小、按优先级的补证清单，并为每项给出判定标准；同时指出本包 README 和 03/04 报告中仍然过强、含糊或链接不一致的表述。

## 4. 文件地图

| 路径 | 内容 |
|---|---|
| `reports/04-u12-cpp-recheck.md` | 最新 U12 / #2044 单文件 C++ 对照报告 |
| `reports/03-oncard-followup.md` | 整模候选、选优缓存和带观测超时的实卡复核 |
| `reports/02-official-fullmodel.md` | 较早的官方整模一次通过快照（含边界说明） |
| `reports/01-offline-scalar-reproduction.md` | 较早的离线分阶段报告 |
| `evidence/u12-20261225/` | U12/历史重放、四候选、`u12` 与 `u12-cpp` 生成 IR/xpubin、补丁、脚本、结果 JSON 与日志 |
| `evidence/oncard-20261225/` | 带观测整模超时的状态、退出、驱动窗口、候选核验、现场保留与收尾回执 |
| `evidence/official/` | 较早一次未加观测整模通过的回执、测试脚本、Inductor 封装与构建校验 |
| `evidence/historical-failure/` | 历史故障 TTIR/TTXIR/LLIR/ASM/xpubin、元数据、故障与驱动窗口 |
| `evidence/offline/` | 原始算子与历史重放离线结果、默认向量单算子数值对照 |
| `evidence/scalar-oncard/` | 官方标量单算子实卡异常与同卡后检 |
| `evidence/driver/` | 驱动历史与当前主机核对 |
| `PROMPT.txt` | 给 GPT 的完整复核指令 |
| `M124-GPT-review-single-file.md` | 包含最新报告与回执摘录的单文件版本 |

`MANIFEST.sha256` 给出包内文件校验值。原报告中的绝对路径来自原工作区，在外部环境无法解析时，使用本包 `evidence/` 下对应副本。报告内 `u12/...`、`u12-cpp/...` 等相对路径对应本包 `evidence/u12-20261225/` 下同名目录或文件；`prior-cache-check.json` 也位于同一目录；U12 报告提到的 `60-restore.log.zst` 等日志以解压后的 `.log` 形式放在 `evidence/u12-20261225/logs/`。

---

# 附录 0：最新 U12 / #2044 与实卡复核

## 0.1 最新报告：U12 / #2044 单文件复核

# M124 · U12 与 Jina FP32 注意力 softmax

**结论（高置信度）**　U12 处理目标架构选择。历史原生库配上 U12 的完整目标判断，仍逐字节生成原故障程序。官方 `4a8c1aeea` 加 U12 时，默认最大分块转为向量写回，第二行偏置仍取错。固定为历史标量布局时仍可生成错误写回。**NoC 的因果关系与新版整模稳定性待验证。**

```mermaid
flowchart TD
  T["历史 TTIR · 144×12 · XBLOCK 128"] --> O["历史库 + U12 目标判断"]
  O --> S["旧标量程序完全一致 · 两组读和一组写超界"]
  T --> N["官方库 + U12"]
  N --> V["默认向量 · 72/144 行偏置起点错误"]
  N --> F["关闭向量化 · 标量写超界"]
  M["实际整模的 FP32 加性掩码版本"] --> C["官方 + U12 · 4/4 匹配两轮缓存"]
  C --> D["1、8、32 标量 · 128 向量"]
  D --> V
  V --> P["只改 LoadStoreOpToLLVM.cpp 对照"]
  F --> P
  P --> R["所查行地址与窗口写回均符合预期 · 尚无新实卡运行"]
```

## 1　架构和镜像

- [历史内核元数据](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code/triton_unk__1.json) 已记录 `target=(cuda,3,1)`、`arch=3`、`xpu_arch=3`。这证明编译目标正确，无法反推历史上是否曾走过 86 分支。[历史编译器摘录](u12/history-init.txt) 和[工作区入口](../../../third_party/xpu/backend/compiler.py#L355) 已含映射。[U12 补丁](../../../reports/issue-fixes/submission-20261216-kl3-ready-310295e32/patches/U12.patch) 与本地 #2034 的补丁逐字节一致，只改 `compiler.py`。正式版还检查 `_torch` 和 `cuda.is_available()`。
- 三次运行的 [容器镜像 ID](u12/sources.json) 相同，均为 `sha256:63580d62f783f62be7c6b3e2ad55ab59992653792024270389f5cbd6f92eaa55`。[镜像清单](../../../work/2026-11-19/p800-usb-backup/p800-152-docker-inventory.json#L9270) 的标签为 `zhaoweiming/f06-p800:shapes-v51e` 和 `zhaoweiming/f06-p800:shapes-v51trial`。以 [实际 ID](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/before.json#L23) 为准，不能从 ID 区分启动时使用的别名。镜像之外加载的编译器不同。
- 本次在 CPU 离线模拟驱动返回与 Torch 可用性。关闭可用性时正式 U12 保留 86，开启时 86/32 解析到 3/1，原生 3/1 原样保留。上次[实卡入口](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/official_main_probe.py#L1357) 的测试侧架构替换与 U12 门控不同，另有 Hydrax `_del_state` 置空。复现二进制只证明这组输入的编译结果相同。

## 2　保持历史原生库，只换目标选择

[重放脚本](u12_history.py) 校验历史包与编译器、原生库、DMA 工具哈希，使用归档 TTIR 和元数据参数，从 TTXIR 生成运行到 xpubin。历史包自身已有旧目标判断，因此第二组用打过正式 U12 的构造函数目标判断替换旧判断。两组共用离线驱动返回值、工具链和辅助文件，路径及辅助代码与历史容器未完全重建。对照直接比较生成字节。

| 从原 TTIR 开始 | 原生库 SHA 前缀 | TTXIR / LLIR / ELF / xpubin 与归档一致 | xpubin SHA 前缀 |
|---|---|---|---|
| [历史判断](u12/archived-recorded.json) | 78ec7a11 | 4/4 | f4be60d1a6df |
| [换成 U12 判断](u12/archived-u12.json) | 78ec7a11 | 4/4 | f4be60d1a6df |
| [官方 4a8c1aeea 加 U12](u12/rebuild.json) | 25603efb | 最终 xpubin 已变，默认向量 | 891150cef89f |

历史 `.text` 长度 5092 B，[xpubin](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code/triton_unk__1.xpubin) 长度 5888 B。归档 [TTXIR 第 239 行](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code/triton_unk__1.ttxir#L239) 的存储值是 128×2，每核 2×2，目标每行 16 列。[历史 LLIR](u12/archived-u12.ll#L718) 的 %68 和 %32 各分配 32 个 float。第 571–582 行归约已发生相同模式的读取。第 718–776 行最后一个循环中，每次处理一个双行窗口的索引 k 为 0 到 7。

```text
每核局部槽号         k=0              k=7             在 0…31 之外
原读写 k+16e        0,16,32,48       7,23,39,55       每组 16/32
按行列映射          0, 1,16,17      14,15,30,31       每组  0/32
```

此处计数为每个活跃双行分块最后一个循环的两组 FP32 读取和一组 FP32 写入，各自 32 次。[检查结果](u12-results.json#L4) 仅判定相对各自局部数组的边界。没有由此证明超出整个设备地址空间、命中某条故障指令或必然报 NoC。

## 3　官方加 U12 的整模候选

[整模生成函数](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-cache/torchinductor_cache_dir/ys/cysobgj737p3unxaz5v42i7gsmqffyzmiwzerr3l4k3ozvaqavpd.py#L17) 使用 FP32 加性掩码。历史函数使用 i64 掩码。对整模函数做离线编译，用前次与本次两份缓存校验完整 xpubin，取编译过程中最后一个 triton_xpu.store 的值类型。这里的标量和向量表示写入局部暂存区的方式，随后是 LM2GM 搬运。

| XBLOCK / warps / stages | 缓存 | U12 编译 SHA 前缀 | 最终 LM 写回 | 只换 C++ 的对照 |
|---|---|---|---|---|
| 1 / 2 / 1 | BJPD | 06309c4521e6 | [标量](u12/model1.ll#L202) | 字节相同 |
| 8 / 2 / 1 | UGA3 | 2b65da36daad | [标量](u12/model8.ll#L180) | 字节相同 |
| 32 / 4 / 1 | IILT | c6d321184ced | [标量](u12/model32.ll#L291)，上次选优 | 字节相同 |
| 128 / 8 / 1 | 4AFZ | b88e3bd64ccd | [两行各 16 个 FP32 的向量](u12/model128.ll#L227) | 94e26237ba… |

[两轮缓存比对](u12-results.json#L458) · [成功轮胜者](prior-cache-check.json#L8) · [实卡运行复核](oncard-review.md) · [四候选编译脚本](u12_replay.py)

**本次官方缓存的四个默认候选都没有证据命中历史标量模式。** 最大分块出现另一处确定的偏置输入地址错误。其余三个候选只核查了布局和上述写回模式，没有逐项通过实卡算子精度验收。成功轮选优记录指向 32，历史 JIT 的 757/1728 超差出现在 128 且掩码不同。最终输出的小误差无法代表调优中全部候选。

## 4　具体 C++ 位置与单文件实验

1. **局部标量写回**　官方 [XPUStoreOpConversion](../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/FlagTree/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L2418) 将多行窗口的基址步长设为 1，[元素指针](../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/FlagTree/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L2493) 用 `elemIdx * stride`，此时 stride=16。每窗含每行两列，正确索引为 `2*k + (e/2)*16 + e%2`，其中除法取整。[官方读侧](../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/FlagTree/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L1977) 已有窗口判断和[按行取槽](../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/FlagTree/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L2109)。把[历史 TTXIR 交给官方加 U12](u12/from-ttxir.ll#L780) 时读侧这两组均为 0/32 越界，写侧仍为 16/32。对[整模源关闭向量化](u12/model128-forced.ll#L331) 同样如此。这一开关只用于离线对照。
2. **GM2LM 偏置错行**　[XPUGM2LMOpConversion](../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/FlagTree/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L2936) 在分行分支用 `i * tensorColSize` 从指针表选源行，实际指针张量每行有 16 个槽，只有 12 列有效。选源行应按 16 个槽跨行，传输仍为 12×4 B。偏置张量本身相邻查询步距为 8192 个 float。[原 IR](u12/model128.ll#L93) 得到首对行起点 0、12。按 144 个有效行枚举，72 个起点错误。这是语义上的错行取数，不能把它直接计作显存越界。
3. **控制变量**　只应用本地 [#2044 的 LoadStoreOpToLLVM.cpp 差异](../../../reports/issue-fixes/pr-review-20261217-kl3-310295e32/2044/full.patch#L25)，重编一个目标文件后重链，未加 TileAnalysis.cpp。保持 U12、其他对象及单项配置不变。[构建回执](u12-cpp/build.json) · [构建脚本](u12_cpp_ab.py) · [12 组配对](u12-results.json) · [逐地址核验](verify_u12.py)。[修正后偏置](u12-cpp/model128.ll#L93) 首对为 0、8192，错误起点 0/144。[标量回写](u12-cpp/model128-forced.ll#L312) 与读侧共用正确位置，重放历史 TTXIR 的官方写侧也降为 0/32。未在历史原生库上直接打 C++ 补丁。
4. **工作区**　现有文件与官方快照哈希不同。[本地读侧](../../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L3165) 依赖 [UnrollControl 写入的切片属性](../../../third_party/xpu/lib/Dialect/TritonXPU/Transforms/UnrollControl.cpp#L2305)。[本地标量写回](../../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L3577) 和[指针表行距](../../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L4085) 仍有上述旧公式。若进入相同分支，问题仍在。未将工作区其他改动或 M124 候选过滤等同于编译器根修。

## 5　运行时关系和下一步

[读取选优缓存](../../../work/2026-12-15/issue-pr-summary/independent/pydeps/torch/_inductor/runtime/triton_heuristics.py#L245) 可以把候选缩减为一个。[多候选入口](../../../work/2026-12-15/issue-pr-summary/independent/pydeps/torch/_inductor/runtime/triton_heuristics.py#L1271) 会[逐项计时](../../../work/2026-12-15/issue-pr-summary/independent/pydeps/torch/_inductor/runtime/triton_heuristics.py#L1022)，冲突可发生在最终未胜出的候选。编译缓存里存在某个程序并不证明它实际发射过。固定二进制及有效窗口后，读写偏移由指令决定。运行时决定是否进入该窗口，超差大小还依赖偏置内容。同步报错与超时也可能受设备状态及计时任务影响，现有记录没有把它们分离。

1. 先用已核验的 U12 加单文件修正产物，在健康且有租约的 P800 上逐项对照真实操作数和独立 FP32 参考。校验每个候选的 xpubin、非有限值和逐元素误差。若地址全部正确仍有偏差，查掩码、归约和上游输入。
2. 固定模型、输入、Hydrax 设置及正式 U12，分别执行新调优缓存与命中已知胜者缓存的整模。将每个候选的配置、二进制哈希、提交前后、同步和计时边界即时落盘。只在多候选时异常会缩小排查范围。若仅时钟任务卡住，需要分离设备计时与计算同步。即使修正后整模成功，也不能倒推出历史 NoC 的唯一原因。
3. [1 号卡此前因超时保留现场](../../../review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/hold.json)，本轮新增实卡发射数为 0。判定 U12 是否改变旧程序已有字节级结果，无需重放已知错误程序或强制整模走该标量路径。未取得修正后整模实测与正式任务精度，M124 保持待验证。

## 可追溯性

[历史重放日志](64-historic.log.zst) · [正式 U12](65-u12.log.zst) · [单文件对照](66-cpp.log.zst) · [结果复核](67-verify.log.zst)。初次试跑时复制目录保留了后端软链接，U12 一度作用于本地暂存的 compiler.py。确认仅有该补丁后已[逆向还原并校验原 SHA](60-restore.log.zst)。后续使用独立临时目录，核验了路径、链接和原文件 SHA。官方检出、工作区后端源码和服务器部署均未改动。编译工具的 libtinfo 版本提示保留在日志内，最终字节匹配按原文件核验。


## 0.2 实卡复核：两轮整模

# M124 · Jina FP32 整模实卡复核

2026-12-25　物理 P800 1 号卡　PCI `0000:16:00.0`　修订 `aca45de6945b5dc6399abcd2a9c55ded5dc9111f`

**结论**　当前 P800 栈中，未适配的官方入口有明确编译失败记录。用官方未改文件加两项兼容处理，之前成功过一次，本次整模超时。复现了整模不能完成，未复现历史 NoC 错误签名。不能据此认定 FlagTree 本身无法运行 Jina 或 #2043 导致本次失败。

```mermaid
flowchart TD
  A["官方 4a8c1aeea · Jina FP32 整模"] --> B["旧记录 · 未加两项适配"]
  B --> C["LLVM 无法识别 xpu86"]
  A --> D["target 映射到 3，Hydrax 删除操作置空"]
  D --> E["上次完成 · 选优缓存指向标量 32 / 4 / 1"]
  D --> F["本次加观测 · 调优 144×12 softmax"]
  F --> G["9 次采样都在同步，600 秒超时"]
  G --> H["退出窗口记录 get_cluster_clock 任务超时"]
```

## 本次直接证据

1. [整模原始日志](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/model/run.log.zst) 的 9 次周期栈采样都经过 [Inductor 封装第 192 行](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-cache/torchinductor_cache_dir/ek/cek6mojvnuegrdb6hc3wz5n24lttwyq7b63t5qicwclxax77z2pm.py#L192)，随后是 `autotune_to_one_config → benchmark_all_configs → benchmark_gpu → torch.cuda.synchronize()`。[实际运行库第 291 行](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/monitor-snapshot-1798212032.json) 位于一批计时事件之后，等待的工作可能包括事件、缓冲区和待测内核。栈本身无法指向具体指令。
2. [退出回执](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/exit.json) 为 124，启动到退出约 606.56 秒，含 600 秒预算及结束进程的时间。[最后状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/model/status.json.zst) 仍为 `running`，整模没有返回可比输出。进程被终止前没有保存内存中的提交序列，不能把空列表解读成没有发射。
3. [本次驱动日志](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/driver-window-1798212262.json#L87) 中，同卡主机 PID 2714024 报 `KL_XID_KERNEL_EXCEPTION`。错误任务为 `_Z17get_cluster_clockPVy`，168 字节，cluster 9 和 11 报 `reason[29] task timeout`。事件在退出窗口才出现。journal 与 dmesg 各 67 条，是同源记录，两种时间戳有偏移，不能判定异常相对终止信号的先后或首因。[默认汇总](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/model-result.json) 的 `device_error=false` 只检查进程日志，漏掉了驱动异常。
4. [历史驱动窗口](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/device-window-1798104317.json#L24) 有 `kl3_wait_for_noc_idle() timeout`、原因 4 和 23。本次两份内核日志都没有这些标记，应用日志也没有 721 或 700。另一次 [旧超时](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798201233548221376/model/run.log.zst) 的栈指向 12×384 的 `triton_red__0`，不能与本次合并归因。
5. [最终缓存核验](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-cache/verified.json) 和上次成功运行的全部四个注意力候选逐一匹配内核源码、xpubin 和 ELF 代码段。本次未产生该注意力内核的 `.best_config`。唯一的一份选优文件属于更早的其他内核。不能指定本次超时的是向量或标量候选。

[跨运行核验结果](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/full-model-verification.json) · [核验脚本](verify_run.py)

## 怎样判断“官方能否跑通”

| 条件 | 实测结果 | 可核对的原始材料 |
|---|---|---|
| 旧试验，官方构建，没有两项测试侧替换 | LLVM 19 报无法识别 `xpu86-baidu-none-gnu`。在这套软件组合上，未适配的整模入口失败。 | [测试入口](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798172192364233896/official_main_probe.py#L1356) · [失败日志](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798172192364233896/model/run.log.zst) |
| 旧试验，目标映射后仍调用 Hydrax 原逻辑 | Dynamo 追踪在 `_tensor_state` 处报 AttributeError。该包装还尝试了异常捕获。 | [入口](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202129782690401/official_main_probe.py#L1376) · [状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202129782690401/model/status.json.zst) |
| 旧试验，目标映射和 Hydrax `_del_state` 无条件返回 | 整模一次前向返回且同步成功，1 个 FP32 输出相对同输入 P800 eager 的绝对误差为 `2.5063753e-5`。没有完整任务分数。 | [旧结果](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model-result.json) · [原始状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model/status.json.zst) |

本次独立运行沿用第三行的入口，在全新的运行目录执行 `torch.compile(adapter.forward, backend='inductor', dynamic=False, fullgraph=False)` 并传入原输入。它包含整模前向，可分图编译。没有强制某个 XBLOCK，没有关闭向量化。相较上次通过的入口，增加了[进程内观测代码](observe.py)，跟踪 TTXIR、二进制、发射和选优返回，可能干扰计时。两项兼容处理仍然存在。因此不能把本次运行称为零适配原生路径，也不能排除观测代码改变运行行为。

[本次启动回执](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/launch.json) · [入口及观测位置](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/official_main_probe.py#L1357) · [文件校验](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/assets.json) · [进程映射](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/loaded.json) · [上卡前自检](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/native-before.json)

## 从整模缓存恢复注意力内核

在上次运行和本次运行中，先匹配调用实参 `buf3, arg3_1, arg4_1, 144, 12`，再用内核源码、汇编 `.file` 与 `.loc 1 55` 对应到最后一行 `tl.store`。同时验证 ELF 的 `.text.triton_per__0` 在同目录 xpubin 中只出现一次。排除了同名的 12×384 LayerNorm。这里的标量或向量指结果进入本地缓冲区时的指令，随后均有 `s_lm2gm` 搬运到全局内存。

| 缓存键前缀 | warps | xpubin SHA-256 前缀 | 写回局部缓冲的指令 |
|---|---:|---|---|
| 4AFZVTKK | 8 | b88e3bd64ccd | `vstore_mask16.mz` × 2 |
| BJPD7RR7 | 2 | 06309c4521e6 | `storeli.w` |
| IILTHE46 | 4 | c6d321184ced | 循环中两条 `storeli.w` |
| UGA3PBUP | 2 | 2b65da36daad | 两条 `storeli.w` |

[上次选优记录](model-cache/torchinductor_cache_dir/ys/927695a544d171a297a457723adf57f0b5f22720d5ef32a271d084e6a278931e.best_config) 的 `triton_cache_hash` 指向 `IILTHE46…`，即 32 / 4 / 1。其 [ASM 第 691–749 行](model-cache/triton_cache_dir/IILTHE46ORRLGPYK5EOGWNMDMJK5LRRNXS3L4VDVTZVU5BOVA6DA/triton_per__0.asm#L691) 使用相对偏移 0、4，再按 8 字节递增，循环上界 32。结果写入 0 至 28 字节处的 8 个 FP32 位置，没有历史 5092 字节程序中的 +128 / +192 写回模式。仅此局部循环无法证明整段访存安全。上次缓存提供强选优证据，缺逐次发射记录。

[上次二进制核验](prior-cache-check.json) · [本次运行中的快照](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-in-progress/verified.json) · [核验逻辑](audit_card.py)

不同结果之间没有数值上的直接矛盾。此前直接 JIT 的 757/1728 是融合整型掩码、XBLOCK 128 的历史算子对照 CPU FP64。本次整模使用预先处理的 FP32 加性掩码。上次整模最终输出只核对一个数，不能代替逐元素 softmax 比较。

## 运行完整性和安全收尾

- 第一次启动协调器和第一次复查短时查询均在模型发射前结束。实际只发射一个新整模运行。运行中本地协调进程收到终止信号，项目租约有中断，[恢复进程](p800-03/reservation-1/lease.json) 只接收原运行的回执。远端原有监督持续运行，[占用回执](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/host-occupancy-receipt.json) 覆盖 148 个采样，1 号卡未观察到外来计算进程。抽样不能保证连续排他。
- 只对 1 号卡发出[交接请求](p800-01/transfer.json)。6 号卡原控制器随后在[待命复查](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/pr32-f06-749-20261224-build13-reunion/fleet/slot-1-6-1798208424631801885/idle-1798211689283910735.json) 发现本次进程的设备句柄，自行[释放](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/pr32-f06-749-20261224-build13-reunion/fleet/slot-1-6-1798208424631801885/release.json)。该次 6 号卡显存和利用率均为零，不能据句柄推断在此卡有计算。
- 1 号卡发生超时后[保留现场](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/hold.json)并[释放租约](p800-03/reservation-1/release.json)。未发射事后原生自检，不能称卡健康或掉卡。[只读复查](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/closure-1798212255006755072.json) 时两卡都没有计算句柄和项目锁。本次没有执行设备复位或新一轮上卡。
- 最小后续实验应在调度和健康状态恢复后，用相同原输入和整模入口重跑，在每个候选计时前和同步返回后立即持久化候选哈希、配置及阶段，在正式调用后另记胜者。保留一轮去掉观测的原入口对照。若只在观测开启时超时，应先检查观测扰动。若稳定指向同一候选，再分离事件计时和内核执行。出现设备故障则停止，单次超时不能直接归因于标量写回。


## 0.3 关键回执摘录

### archived-u12.json（节选）
```json
{
  "mode": "u12",
  "native": "78ec7a11511fc69dd100557ffe034514293029804503ab1afa8c859673da9979",
  "compiler": "161cce076397f8e5153dee0780b245b3aa3ecec650719a89dcd4faa4a55cfbff",
  "recovered_target": "GPUTarget(backend='cuda', arch=3, warp_size=1)",
  "ttxir_equal": true,
  "llvm_sha": "0a2288eb4feb00d50943d32607034c313e87f38419ff193d5b8da6aab9d8c05d",
  "archive_llvm_sha": "0a2288eb4feb00d50943d32607034c313e87f38419ff193d5b8da6aab9d8c05d",
  "elf_equal": true,
  "xpubin_sha": "f4be60d1a6df782aefe186c2a659b0b0aa32b6532578914766e16dadd27bd073",
  "expected_sha": "f4be60d1a6df782aefe186c2a659b0b0aa32b6532578914766e16dadd27bd073",
  "xpubin_equal": true,
  "launches": 0
}
```

### u12/sources.json
```json
{
  "image": "sha256:63580d62f783f62be7c6b3e2ad55ab59992653792024270389f5cbd6f92eaa55",
  "patch_sha256": "754967a2df3866fe2fecec14732a0c1ae4472e1fe4b1ed5369901408e40dabe9",
  "original": "cab688a727b5ba235acd1c0b180a9048b0e2b43e3e49d9b2ab76d83c90915a9a",
  "native": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",
  "hist_target": {
    "backend": "cuda",
    "arch": 3,
    "warp_size": 1
  },
  "hist_arch": 3,
  "hist_native": "78ec7a11511fc69dd100557ffe034514293029804503ab1afa8c859673da9979",
  "hist_archive": "a76f6e15737cdd094fd07eb2bbc441b108a8358121eebeda76f7aed6a6a20096",
  "hist_compiler": "92690adccd8909c6987a571cf1e2f57cd05a94c56b18f26b6349244be1598e45",
  "kernel": "c44c3bde3506e4eed2943823b93d3d9e16ef14afd900d0da38d5575197634b7e",
  "source": "review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-cache/torchinductor_cache_dir/ys/cysobgj737p3unxaz5v42i7gsmqffyzmiwzerr3l4k3ozvaqavpd.py",
  "patched": "44e365197eb3917617249fec8bfa270bfa4374c7681227a4eb999df1aa0c7d01"
}
```

### u12-results.json（节选）
```json
{
  "hardware_launches": 0,
  "pairs_equal": {
    "model128": false,
    "model32": true,
    "model8": true,
    "model1": true,
    "model128-forced": false,
    "history128": false,
    "history32": true,
    "history8": true,
    "history1": true,
    "history128-forced": false,
    "from-ttir": false,
    "from-ttxir": false
  },
  "bias_selected": {
    "u12/model128": {
      "n": 144,
      "first_pair": [
        0,
        12
      ],
      "incorrect_row_starts": 72
    },
    "u12/history128": {
      "n": 144,
      "first_pair": [
        0,
        12
      ],
      "incorrect_row_starts": 72
    },
    "u12-cpp/model128": {
      "n": 144,
      "first_pair": [
        0,
        8192
      ],
      "incorrect_row_starts": 0
    },
    "u12-cpp/history128": {
      "n": 144,
      "first_pair": [
        0,
        8192
      ],
      "incorrect_row_starts": 0
    }
  },
  "final_loop_selected": {
    "archived-u12": {
      "load %68": {
        "k0": [
          0,
          16,
          32,
          48
        ],
        "k7": [
          7,
          23,
          39,
          55
        ],
        "n": 32,
        "out": 16,
        "missing": 16
      },
      "load %32": {
        "k0": [
          0,
          16,
          32,
          48
        ],
        "k7": [
          7,
          23,
          39,
          55
        ],
        "n": 32,
        "out": 16,
        "missing": 16
      },
      "store %32": {
        "k0": [
          0,
          16,
          32,
          48
        ],
        "k7": [
          7,
          23,
          39,
          55
        ],
        "n": 32,
        "out": 16,
        "missing": 16
      }
    },
    "u12/from-ttxir": {
      "load %80": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "load %32": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "store %32": {
        "k0": [
          0,
          16,
          32,
          48
        ],
        "k7": [
          7,
          23,
          39,
          55
        ],
        "n": 32,
        "out": 16,
        "missing": 16
      }
    },
    "u12/model128-forced": {
      "load %24": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "load %21": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "store %21": {
        "k0": [
          0,
          16,
          32,
          48
        ],
        "k7": [
          7,
          23,
          39,
          55
        ],
        "n": 32,
        "out": 16,
        "missing": 16
      }
    },
    "u12-cpp/from-ttxir": {
      "load %80": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "load %32": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "store %32": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      }
    },
    "u12-cpp/model128-forced": {
      "load %24": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "load %21": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      },
      "store %21": {
        "k0": [
          0,
          1,
          16,
          17
        ],
        "k7": [
          14,
          15,
          30,
          31
        ],
        "n": 32,
        "out": 0,
        "missing": 0
      }
    }
  }
}
```

### u12-cpp/build.json
```json
{
  "original": "c508a01a668fbd99445c1d360f096e9a3f132c716b005da8d4014ac64e8c546d",
  "hunk": "154e45814565d71f8755ecc60354aea50f53c004c012643988ea7c12d41ffab2",
  "patched": "046cb18ab4ef76e9abec3a8941b3b08f3c4d22e335b102f223b17dd2d5296f87",
  "object_file": "third_party/xpu/lib/Conversion/TritonXPUToLLVM/CMakeFiles/TritonXPUToLLVM.dir/LoadStoreOpToLLVM.cpp.o",
  "native": "87252fb8d5abb543c8131427ad0fae4d26361c4cf9e46b67d8acc4162cd5c7f5",
  "baseline": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc"
}
```

### 带观测整模超时 model-result.json
```json
{
  "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "models_equal": true,
  "state": "running",
  "phase": "stock_inductor_forward",
  "kind": null,
  "model": "jinaai/jina-reranker-v1-tiny-en",
  "precision": "float32",
  "input_matches": true,
  "source_matches": true,
  "compiler_mapped": true,
  "noc": false,
  "device_error": false,
  "rc": 124,
  "occupancy_passed": true
}
```

### 带观测整模超时驱动窗口（计数摘要）
```text
get_cluster_clock: 2, task timeout: 4, KL_XID_KERNEL_EXCEPTION: 2, NoC markers: 0
```

原始驱动窗口、状态、退出、候选核验、现场保留等在 `evidence/oncard-20261225/`；U12 生成 IR/xpubin 在 `evidence/u12-20261225/`。

---

# 附录 A：关键原始回执摘录

## A.1 官方 FlagTree 整模成功运行（标签 4d878f30dd28723fd736-float32-1798202628486270822）

### model-result.json
```json
{
  "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "models_equal": true,
  "state": "passed",
  "phase": "done",
  "kind": null,
  "model": "jinaai/jina-reranker-v1-tiny-en",
  "precision": "float32",
  "input_matches": true,
  "source_matches": true,
  "compiler_mapped": true,
  "noc": false,
  "device_error": false,
  "rc": 0,
  "occupancy_passed": true
}
```

### experiment.json
```json
{
  "at": "2026-12-25T20:45:08+08:00",
  "card": 1,
  "comparator": "4d878f30dd28723fd736-float32-1798104225719888009",
  "ip": "43.179.154.78",
  "label": "4d878f30dd28723fd736-float32-1798202628486270822",
  "native_after_passed": true,
  "official_commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "official_installed": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",
  "pci": "0000:16:00.0",
  "phase": "finished",
  "result": {
    "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
    "compiler_mapped": true,
    "device_error": false,
    "input_matches": true,
    "kind": null,
    "model": "jinaai/jina-reranker-v1-tiny-en",
    "models_equal": true,
    "noc": false,
    "occupancy_passed": true,
    "phase": "done",
    "precision": "float32",
    "rc": 0,
    "source_matches": true,
    "state": "passed"
  }
}
```

### exit.json
```json
{
  "rc": 0,
  "ended": 1798202691.9826152
}
```

### model/status.json（节选）
```json
{
  "state": "passed",
  "phase": "done",
  "harness_compat": {
    "cc_override": null,
    "backend_target_remap_86_to_3": true,
    "official_flagtree_unmodified": true,
    "hydrax_del_state_safe": true
  },
  "compiled_measurement": {
    "kernels_initial": 0,
    "returned_and_synchronized": true,
    "kernels_final": 18,
    "stats": {
      "calls_captured": 124,
      "unique_graphs": 28
    },
    "inductor": {
      "fxgraph_cache_miss": 16,
      "extern_calls": 10,
      "async_compile_cache_miss": 22,
      "triton_bundler_save_kernel": 171,
      "benchmarking.InductorBenchmarker.benchmark_gpu": 35,
      "pattern_matcher_count": 26,
      "pattern_matcher_nodes": 38,
      "fxgraph_cache_hit": 7
    },
    "cache_extensions": {
      ".so": 12,
      ".source": 19,
      ".ttir": 19,
      ".ttxir": 19,
      ".llir": 19,
      ".asm": 19,
      ".elf": 19,
      ".xpubin": 19,
      ".json": 38,
      ".cpp": 5,
      ".lock": 5,
      ".py": 24,
      "": 32,
      ".best_config": 6
    }
  },
  "numerical_validation": {
    "tensors": [
      {
        "path": "output",
        "shape": [
          1
        ],
        "actual_dtype": "torch.float32",
        "reference_dtype": "torch.float32",
        "actual_layout": "torch.strided",
        "reference_layout": "torch.strided",
        "numerical_analysis_device": "cpu",
        "elements": 1,
        "all_finite": true,
        "max_absolute_error": 2.5063753128051758e-05,
        "max_error_over_allowed_bound": 0.06255413591861725,
        "elements_outside_tolerance": 0,
        "actual_sha256": "d9f2c65dcfd2e42c20465b3dd7820ae2d11ac789c0dcc46a3893f81316d147f7",
        "reference_sha256": "4d9ea6423c6e84afecbbdeb48f19cb288ae9eadffd2bbdc65efce279eeb1b9d2"
      }
    ],
    "reference": "P800 eager FP32 features, same input",
    "atol": 0.0003,
    "rtol": 0.0003,
    "passed": true
  },
  "local_flag_gems": {
    "before_eager": {
      "enabled": false,
      "module_loaded": false
    },
    "after_eager": {
      "enabled": false,
      "module_loaded": false
    }
  },
  "versions": {
    "torch": "2.9.0+cu129",
    "transformers": "4.44.2",
    "sentence-transformers": "5.7.0"
  },
  "compiler": {
    "path": "/data2/zhaoweiming/f06-all-models-20261119/validation/FlagTree-upstream-4a8c1aeea679-jina/site/triton/__init__.py",
    "version": "3.6.0",
    "origin": "flagos-ai/FlagTree",
    "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
    "lib": "/data2/zhaoweiming/f06-all-models-20261119/validation/FlagTree-upstream-4a8c1aeea679-jina/site/triton/_C/libtriton.so",
    "backend_source": "/data2/zhaoweiming/f06-all-models-20261119/validation/FlagTree-upstream-4a8c1aeea679-jina/site/triton/backends/xpu/compiler.py",
    "backend_sha256": "cab688a727b5ba235acd1c0b180a9048b0e2b43e3e49d9b2ab76d83c90915a9a",
    "overlay_modules": {},
    "f06_modules": [],
    "backend": "inductor",
    "dynamic": false,
    "fullgraph": false
  },
  "single_card_execution": {
    "host": "43.179.154.78",
    "physical_card": 1,
    "cards_per_model": 1,
    "visible_count": 1
  },
  "runtime_settings_selected": {
    "physical_card": "1",
    "pci": "0000:16:00.0",
    "visible_device": "1",
    "seed": 17,
    "float32_matmul_precision": "highest",
    "xmlir_dynamo_workaround": "0"
  }
}
```

### native-before.json
```json
{
  "checked_at": 1798202638.2558653,
  "rc": 0,
  "health_progress_selected": {
    "state": "passed",
    "physical_card": "1",
    "pci_actual": "0000:16:00.0",
    "pci_expected": "0000:16:00.0"
  }
}
```

### native-after.json
```json
{
  "checked_at": 1798202705.396031,
  "rc": 0,
  "health_progress_selected": {
    "state": "passed",
    "physical_card": "1",
    "pci_actual": "0000:16:00.0",
    "pci_expected": "0000:16:00.0"
  }
}
```

### model/run.log 末尾
```text
nctions.py:1598: UserWarning: Dynamo does not know how to trace the builtin `hydrax.Hydra.pybind11_detail_function_record_v1_system_libstdcpp_gxx_abi_1xxx_use_cxx11_abi_1.lookup_or_create.` This function is either a Python builtin (e.g. _warnings.warn) or a third-party C/C++ Python extension (perhaps created with pybind).
If it is a Python builtin, please file an issue on GitHub so the PyTorch team can add support for it and see the next case for a workaround.
If it is a third-party C/C++ Python extension, please either wrap it into a PyTorch-understood custom operator (see https://pytorch.org/tutorials/advanced/custom_ops_landing_page.html for more details) or, if it is traceable, use `torch.compiler.allow_in_graph`.
  torch._dynamo.utils.warn_once(explanation + "\n" + "\n".join(hints))
--------------------------------------------------------------------------------
/data2/zhaoweiming/f06-all-models-20261119/validation/FlagTree-upstream-4a8c1aeea679-jina/torch-v2.9.0-record/torch/_inductor/compile_fx.py:312: UserWarning: TensorFloat32 tensor cores for float32 matrix multiplication available but not enabled. Consider setting `torch.set_float32_matmul_precision('high')` for better performance.
  warnings.warn(
--------------------------------------------------------------------------------
W1225 20:44:41.755000 682974 site-packages/torch/_inductor/utils.py:1558] [52/0] Not enough SMs to use max_autotune_gemm mode
stock_inductor_features
stock_inductor_compare
{"model": "jinaai/jina-reranker-v1-tiny-en", "dtype": "float32", "state": "passed", "speedup": null, "routes": null}

```

### Inductor 生成封装中的注意力 softmax
```text
FILE cqivnoly5aymadww3uxgfknae3bleovzoel3kkkogg6utm6jovfm.py
  # Topologically Sorted Source Nodes: [attention_scores, attention_scores_1, attention_scores_2, add_1, attention_probs], Original ATen: [aten.view, aten.div, aten.add, prims.prepare_softmax_online, aten.sub, aten.exp, aten._softmax]
  kernel triton_per__0
  # Topologically Sorted Source Nodes: [context_layer, permute_2, context_layer_1], Original ATen: [aten.view, aten.permute, aten.clone]
  kernel triton_poi__1
```

Inductor 缓存里 `triton_per__0` 的 5 个编译变体元数据可见 `evidence/official/triton_per__0_metadata/`；全部显示 `isCloseVectorization=false`、`per_op_decision=true`、`target={backend:cuda,arch:86,warp_size:32}`、`arch=3`。

## A.2 官方纯净版离线编译：原始 Jina 算子

```json
{
  "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "source": "minimal_jit.py",
  "source_sha256": "cbfa371ed062020100e83b15b0dd9370317b6b34ae8768a60f596d256b232473",
  "historical_intermediates_used": false,
  "new_device_runs": 0,
  "options": {
    "default": {
      "num_warps": 8,
      "num_stages": 1,
      "debug": true,
      "sanitize_overflow": false,
      "is_sdnn": false,
      "grid": [
        2,
        1,
        1
      ]
    },
    "scalar": {
      "num_warps": 8,
      "num_stages": 1,
      "debug": true,
      "sanitize_overflow": false,
      "is_sdnn": false,
      "grid": [
        2,
        1,
        1
      ],
      "isCloseVectorization": true
    }
  },
  "matches": {
    "on_card_direct_jit_status": "/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/model/status.json",
    "prior_direct_full": {
      "text_sha256": "5f3ab194d22bcfca810a54cd5b5db38865404011d0cc4ca2304c2fd93eb82129",
      "size": 2740,
      "file": "dcf446d375b01395fd9bb8f7f824362bcdc36f19ae88130b86e26676be53442a",
      "payload": "891150cef89f91a761ede3a9bf4e685a8c4b062609377cb53f5cdb5443f8052f",
      "in_payload": true
    },
    "prior_scalar_regression": {
      "receipt": "repeat-dec-scalar-regression/stage.json",
      "layout": {
        "mode": "scalar",
        "elements": 32,
        "outside": 16,
        "unique_in_bounds": 16,
        "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
        "llvm_hash": "f9139d052698629131665aa83ee64aa8432353f1fa9ab135b857277c8bac3356",
        "source_lines": [
          356,
          358,
          360,
          362
        ]
      },
      "bytes": 2020,
      "text_hash": "0af751c77525d0cc63cbce01fb6a639f6469a11448c05e2293629cd7760b67a8",
      "image_hash": "0af121e700ed6994bd57627b4d681de9c514f12210b6ac09180c54c4526524e3",
      "archive_equal": false,
      "options_changed": {
        "isCloseVectorization": [
          true,
          false
        ]
      }
    }
  },
  "results": {
    "default": {
      "isCloseVectorization": false,
      "layout": {
        "mode": "vector",
        "elements": 32,
        "outside": 0,
        "unique_in_bounds": 32,
        "layout_sha256": "015920948330a3fce868a3118162c25d86a1f9627848dc0c6f5629dc00963173",
        "llvm_hash": "83ea8152f2856f280cea8ba8a29e633b67d0ae50f9a283d23f7285a6e4bae439",
        "offsets": [
          0,
          4,
          8,
          12,
          16,
          20,
          24,
          28,
          32,
          36,
          40,
          44,
          48,
          52,
          56,
          60,
          64,
          68,
          72,
          76,
          80,
          84,
          88,
          92,
          96,
          100,
          104,
          108,
          112,
          116,
          120,
          124
        ],
        "source_lines": [
          275,
          276
        ]
      },
      "stage": "default-stage/stage.json"
    },
    "scalar": {
      "isCloseVectorization": true,
      "layout": {
        "mode": "scalar",
        "elements": 32,
        "outside": 16,
        "unique_in_bounds": 16,
        "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
        "llvm_hash": "5e29fa2c3ee74794213845aa460b46ea4ee2997de36ec0fa00af208ff7cfd8de",
        "offsets": [
          0,
          64,
          128,
          192,
          4,
          68,
          132,
          196,
          8,
          72,
          136,
          200,
          12,
          76,
          140,
          204,
          16,
          80,
          144,
          208,
          20,
          84,
          148,
          212,
          24,
          88,
          152,
          216,
          28,
          92,
          156,
          220
        ],
        "source_lines": [
          356,
          358,
          360,
          362
        ]
      },
      "stage": "scalar-stage/stage.json"
    }
  }
}
```

## A.3 官方纯净版重编历史 TTIR/TTXIR/LLIR

```json
{
  "source": "https://github.com/flagos-ai/FlagTree.git",
  "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "patches": {},
  "new_device_runs": 0,
  "recorded_exception_pc": null,
  "prior_no_noc": true,
  "prior_after_passed": true,
  "labels": [
    "4d878f30dd28723fd736-float32-1795954390874040294",
    "4d878f30dd28723fd736-float32-1798104225719888009"
  ],
  "comparison": {
    "ttir": {
      "dec24": {
        "receipt": "repeat-dec-ttir/stage.json",
        "layout": {
          "mode": "vector",
          "elements": 32,
          "outside": 0,
          "unique_in_bounds": 32,
          "layout_sha256": "015920948330a3fce868a3118162c25d86a1f9627848dc0c6f5629dc00963173",
          "llvm_hash": "026ad86b7fdc67ebadb2d651fa6f497e6a9f4585e510a40204f748d709258a86",
          "source_lines": [
            275,
            276
          ]
        },
        "bytes": 2740,
        "text_hash": "5f3ab194d22bcfca810a54cd5b5db38865404011d0cc4ca2304c2fd93eb82129",
        "image_hash": "891150cef89f91a761ede3a9bf4e685a8c4b062609377cb53f5cdb5443f8052f",
        "archive_equal": false,
        "options_changed": {}
      },
      "nov29": {
        "receipt": "repeat-nov-ttir/stage.json",
        "layout": {
          "mode": "vector",
          "elements": 32,
          "outside": 0,
          "unique_in_bounds": 32,
          "layout_sha256": "015920948330a3fce868a3118162c25d86a1f9627848dc0c6f5629dc00963173",
          "llvm_hash": "945e246508478e29d46632450b61c686f470a9041cba82702545d5d85fe30e71",
          "source_lines": [
            275,
            276
          ]
        },
        "bytes": 2740,
        "text_hash": "5f3ab194d22bcfca810a54cd5b5db38865404011d0cc4ca2304c2fd93eb82129",
        "image_hash": "891150cef89f91a761ede3a9bf4e685a8c4b062609377cb53f5cdb5443f8052f",
        "archive_equal": false,
        "options_changed": {}
      }
    },
    "ttxir": {
      "dec24": {
        "receipt": "repeat-dec-ttxir/stage.json",
        "layout": {
          "mode": "scalar",
          "elements": 32,
          "outside": 16,
          "unique_in_bounds": 16,
          "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
          "llvm_hash": "43ae8cf7e50f7b0e031636896fdfb123760da6bae69c7bf35ef09f893c4499eb",
          "source_lines": [
            833,
            835,
            837,
            839
          ]
        },
        "bytes": 5852,
        "text_hash": "2957e4441b51bc0e02e5993556217b4c5f5bafaa03122fa1e8cf5124c8473196",
        "image_hash": "1e366cc42c5ed41a490d00a1a64bb2cb97b6d847311e1b9ed10779f5282456a7",
        "archive_equal": false,
        "options_changed": {}
      },
      "nov29": {
        "receipt": "repeat-nov-ttxir/stage.json",
        "layout": {
          "mode": "scalar",
          "elements": 32,
          "outside": 16,
          "unique_in_bounds": 16,
          "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
          "llvm_hash": "39ee5458f6cf1d91e66b82dbb92b21122a8f118d262f5f6e18cb8cd7a2dd9194",
          "source_lines": [
            833,
            835,
            837,
            839
          ]
        },
        "bytes": 5852,
        "text_hash": "2957e4441b51bc0e02e5993556217b4c5f5bafaa03122fa1e8cf5124c8473196",
        "image_hash": "1e366cc42c5ed41a490d00a1a64bb2cb97b6d847311e1b9ed10779f5282456a7",
        "archive_equal": false,
        "options_changed": {}
      }
    },
    "llir": {
      "dec24": {
        "receipt": "repeat-dec-llir/stage.json",
        "layout": {
          "mode": "scalar",
          "elements": 32,
          "outside": 16,
          "unique_in_bounds": 16,
          "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
          "llvm_hash": "110992f0cae3ec27c6e6635b5721fec4f3d59623366981d427cde4686dc60d15",
          "source_lines": [
            770,
            771,
            772,
            773
          ]
        },
        "bytes": 5092,
        "text_hash": "5850e2a434c61afebe80974b5f0d12e0ebd4077cea60ac401ce4088f15fc6b19",
        "image_hash": "f4be60d1a6df782aefe186c2a659b0b0aa32b6532578914766e16dadd27bd073",
        "archive_equal": true,
        "options_changed": {}
      },
      "nov29": {
        "receipt": "repeat-nov-llir/stage.json",
        "layout": {
          "mode": "scalar",
          "elements": 32,
          "outside": 16,
          "unique_in_bounds": 16,
          "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
          "llvm_hash": "d278558d83d3b770277f55dd6f6b945cf0dfb564e4b02b50fbe3ed751f7ec224",
          "source_lines": [
            770,
            771,
            772,
            773
          ]
        },
        "bytes": 5092,
        "text_hash": "5850e2a434c61afebe80974b5f0d12e0ebd4077cea60ac401ce4088f15fc6b19",
        "image_hash": "f4be60d1a6df782aefe186c2a659b0b0aa32b6532578914766e16dadd27bd073",
        "archive_equal": true,
        "options_changed": {}
      }
    },
    "scalar-regression": {
      "dec24": {
        "receipt": "repeat-dec-scalar-regression/stage.json",
        "layout": {
          "mode": "scalar",
          "elements": 32,
          "outside": 16,
          "unique_in_bounds": 16,
          "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
          "llvm_hash": "f9139d052698629131665aa83ee64aa8432353f1fa9ab135b857277c8bac3356",
          "source_lines": [
            356,
            358,
            360,
            362
          ]
        },
        "bytes": 2020,
        "text_hash": "0af751c77525d0cc63cbce01fb6a639f6469a11448c05e2293629cd7760b67a8",
        "image_hash": "0af121e700ed6994bd57627b4d681de9c514f12210b6ac09180c54c4526524e3",
        "archive_equal": false,
        "options_changed": {
          "isCloseVectorization": [
            true,
            false
          ]
        }
      },
      "nov29": {
        "receipt": "repeat-nov-scalar-regression/stage.json",
        "layout": {
          "mode": "scalar",
          "elements": 32,
          "outside": 16,
          "unique_in_bounds": 16,
          "layout_sha256": "638a2f2b73a3e4d5c0b06d99c205632bc3e22ffa2115f161ea4471f01e4a6f1d",
          "llvm_hash": "4add9e38955ff6bf26640e21e8e1837e48b1bc21c6076dec3c972b9f259a4e35",
          "source_lines": [
            356,
            358,
            360,
            362
          ]
        },
        "bytes": 2020,
        "text_hash": "0af751c77525d0cc63cbce01fb6a639f6469a11448c05e2293629cd7760b67a8",
        "image_hash": "0af121e700ed6994bd57627b4d681de9c514f12210b6ac09180c54c4526524e3",
        "archive_equal": false,
        "options_changed": {
          "isCloseVectorization": [
            true,
            false
          ]
        }
      }
    }
  }
}
```

分阶段回执文件：

- `repeat-dec-ttir.stage.json`：`{   "input_dir": "/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code",   "kind": "ttir",   "offline": true,   "launches": 0,   "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",   "lib": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",   "input_sha": "8030839e73054fdcd55935583810c4183b08230be2f3e6ef3217dd75bbbc4266",   "changes": {},   "shared": -1,   "files": {     "replayed.elf": "65568b98d71e4691e619aaa6193eddb62da9bb914d61974e62691366311cdef9",     "final.target_ll": "026ad86b7fdc67ebadb2d651fa6f497e6a9f4585e510a40204f748d709258a86",     "replayed.asm": "aa76e169b53e5150fe1cb9614f59cba9df13cdafcf8259f41509331fa88fae51",     "replayed.xpubin": "891150cef89f91a761ede3a9bf4e685a8c4b062609377cb53f5cdb5443f8052f",     "generated.llir": "6221ad96a918ab084e52dd32349b48007d89e03f3929ceaace8ab3196a637980"   } }`
- `repeat-dec-scalar-regression.stage.json`：`{   "input_dir": "/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code",   "kind": "scalar-regression",   "offline": true,   "launches": 0,   "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",   "lib": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",   "input_sha": "8030839e73054fdcd55935583810c4183b08230be2f3e6ef3217dd75bbbc4266",   "changes": {     "isCloseVectorization": [       true,       false     ]   },   "shared": -1,   "files": {     "replayed.elf": "22f479018186e071d649b77c26b17b0c97519d52aaab4a731e64f419ddd1ccdc",     "final.target_ll": "f9139d052698629131665aa83ee64aa8432353f1fa9ab135b857277c8bac3356",     "replayed.asm": "45627826a0dae9f6f27f93687323b3662146c80e796def4fb5ac03e9764bb7d8",     "replayed.xpubin": "0af121e700ed6994bd57627b4d681de9c514f12210b6ac09180c54c4526524e3",     "generated.llir": "065e55b0cbb78727562b8e5e9fd0ff43f1a6980d8f5186ea94bad3c7ac7a1861"   } }`
- `repeat-dec-ttxir.stage.json`：`{   "input_dir": "/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code",   "kind": "ttxir",   "offline": true,   "launches": 0,   "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",   "lib": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",   "input_sha": "4da7e8a270c3b717a9c0f946e0d0f55cb1b1b8639185a73e881b55f082cc38b9",   "changes": {},   "shared": -1,   "files": {     "replayed.elf": "96f08b1799adeba8d2088ecb92840577ed28e2a86758dd0bb1fd6fba45ee1a35",     "final.target_ll": "43ae8cf7e50f7b0e031636896fdfb123760da6bae69c7bf35ef09f893c4499eb",     "replayed.asm": "803178ff7328368991b5348f3ea4c03e03ba8eac29de3ec386577b7ce36e3f37",     "replayed.xpubin": "1e366cc42c5ed41a490d00a1a64bb2cb97b6d847311e1b9ed10779f5282456a7",     "generated.llir": "c4eb58e68f48b501b6f8a28bab33736b486676ebafd29b314119f4a59c5a460d"   } }`
- `repeat-dec-llir.stage.json`：`{   "input_dir": "/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code",   "kind": "llir",   "offline": true,   "launches": 0,   "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",   "lib": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",   "input_sha": "0a2288eb4feb00d50943d32607034c313e87f38419ff193d5b8da6aab9d8c05d",   "changes": {},   "shared": -1,   "files": {     "replayed.elf": "ba2e289936f3664db3b1d1a016f6c45297f19ba42cb67119177a369e32ee72fe",     "final.target_ll": "110992f0cae3ec27c6e6635b5721fec4f3d59623366981d427cde4686dc60d15",     "replayed.asm": "24ca0f28cbd0ad1bf9a84a0ae3fd7464a7f7c846c9d65038660733a1f2de7028",     "replayed.xpubin": "f4be60d1a6df782aefe186c2a659b0b0aa32b6532578914766e16dadd27bd073"   } }`

## A.4 默认向量单算子直接 JIT 的数值对照

```json
{
  "checked": 1728,
  "first_layer": true,
  "FP64": {
    "max_abs": 1.0886175683122445e-08,
    "over": 0,
    "sha256": "d4a27f5888b7c0d2e8fbf71a66b3241d8050d526249eaf60fd446d29a86db133",
    "same_hash_as_device": false
  },
  "FP32": {
    "max_abs": 1.1024928658898148e-07,
    "over": 0,
    "sha256": "7359c9817dfe746a6feaf98b58748816ae4c44ea0a29cab108fff99cc9c469f8",
    "same_hash_as_device": false
  },
  "max_row_sum_deviation": 4.440892098500626e-16,
  "mask": [
    1,
    1,
    1,
    1,
    1,
    1,
    1,
    1,
    1,
    1,
    1,
    1
  ],
  "slopes": [
    -0.5,
    -0.25,
    -0.125,
    -0.0625,
    -0.03125,
    -0.015625,
    -0.0078125,
    -0.00390625,
    -0.3535533845424652,
    -0.1767766922712326,
    -0.0883883461356163,
    -0.04419417306780815
  ],
  "device": {
    "reference": "CPU float64 softmax, same FP32 input operands",
    "n": 1728,
    "bad": 757,
    "nonfinite": 0,
    "max_abs": 0.8851522322515621,
    "atol": 0.0003,
    "rtol": 0.0003,
    "sha256": "6060cdf888b56d7a186d058ecba7250a271d9f13a8fafa53309e31f0d4c4449c"
  },
  "baseline": "Python scalar math.fsum, 144 rows x 12, bias indexed per original stride. FP32 has explicit rounding per step. No device used."
}
```

## A.5 官方标量单算子实卡（标签 m124-jit-scalar-4a8c1aeea-float32-1798199556755824218，卡 7）

### model-result.json
```json
{
  "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "checkpoint_match": true,
  "state": "failed",
  "phase": "error",
  "failed_at": "synchronize",
  "model": "jinaai/jina-reranker-v1-tiny-en",
  "precision": "float32",
  "inputs_match": true,
  "source_matches": true,
  "compiler_mapped": true,
  "noc": false,
  "device_error": true,
  "rc": 1,
  "occupancy_passed": true,
  "compiled": true,
  "launch_attempts": 1,
  "returned": true,
  "synced": false,
  "readback": null
}
```

### experiment.json
```json
{
  "at": "2026-12-25T19:53:08+08:00",
  "card": 7,
  "comparator": "4d878f30dd28723fd736-float32-1798104225719888009",
  "ip": "43.179.154.78",
  "label": "m124-jit-scalar-4a8c1aeea-float32-1798199556755824218",
  "official_commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
  "official_installed": "25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc",
  "pci": "0000:bb:00.0",
  "phase": "checking_after_exit",
  "result": {
    "checkpoint_match": true,
    "commit": "4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2",
    "compiled": true,
    "compiler_mapped": true,
    "device_error": true,
    "failed_at": "synchronize",
    "inputs_match": true,
    "launch_attempts": 1,
    "model": "jinaai/jina-reranker-v1-tiny-en",
    "noc": false,
    "occupancy_passed": true,
    "phase": "error",
    "precision": "float32",
    "rc": 1,
    "readback": null,
    "returned": true,
    "source_matches": true,
    "state": "failed",
    "synced": false
  }
}
```

### device-exception.json（关键字段）
```json
{
  "host": "43.179.154.78",
  "card": 7,
  "pci": "0000:bb:00.0",
  "window": "2026-12-25 19:52:30..19:54:30 +08:00",
  "kernel": "triton_unk__1",
  "process_host_pid": 3923727,
  "process_container_pid": 678412,
  "driver_reason": "load/store operation exceed memory size",
  "xid": "KL_XID_KERNEL_EXCEPTION",
  "process_sync_error": "cudaErrorIllegalAddress / status=700",
  "noc_timeout": false,
  "native_after_passed": true,
  "hits_head": [
    "Dec 25 19:53:00 VM-20-169-ubuntu kernel: KLRM: (PCI:0000:bb:00): [INFO] mark sess error(errno= XPUERR_KEXCEPTION), sess= 1, pid= 3923727, comm= python ...",
    "Dec 25 19:53:00 VM-20-169-ubuntu kernel: KLRM: (PCI:0000:bb:00): [INFO] mark sess error(errno= XPUERR_EVENTWAIT), sess= 2, pid= 3923727, comm= python ...",
    "Dec 25 19:53:00 VM-20-169-ubuntu kernel: KLRM: (PCI:0000:bb:00): [INFO] mark sess error(errno= XPUERR_EVENTWAIT), sess= 3, pid= 3923727, comm= python ..."
  ]
}
```

### scalar model/status.json（节选）
```json
{
  "state": "failed",
  "phase": "error",
  "model": "jinaai/jina-reranker-v1-tiny-en",
  "dtype": "float32",
  "compiled": true,
  "failed_at": "synchronize",
  "error": "AcceleratorError(\"CUDA error: an illegal memory access was encountered\\nSearch for `cudaErrorIllegalAddress' in https://docs.nvidia.com/cuda/cuda-runtime-api/group__CUDART__TYPES.html for more information.\\nCUDA kernel errors might be asynchronously reported at some other API call, so the stacktrace below might be incorrect.\\nFor debugging consider passing CUDA_LAUNCH_BLOCKING=1\\nCompile with `TORCH_USE_CUDA_DSA` to enable device-side assertions.\\n\")",
  "error_kind": "AcceleratorError",
  "xpubin_sha256": "0af121e700ed6994bd57627b4d681de9c514f12210b6ac09180c54c4526524e3",
  "historical_xpubin_equal": false,
  "launch_attempts": 1,
  "returned": true,
  "synced": false,
  "grid": [
    2,
    1,
    1
  ],
  "config": {
    "XBLOCK": 128,
    "num_warps": 8,
    "num_stages": 1,
    "debug": true,
    "sanitize_overflow": false
  },
  "metadata": {
    "name": "triton_unk__1",
    "num_warps": 8,
    "num_stages": 1,
    "arch": 3,
    "debug": true,
    "grid": [
      2,
      1,
      1
    ],
    "xpu_arch": 3,
    "cluster_num": 12,
    "core_num": 64
  }
}
```

### 同卡后检摘要
```json
{
  "at": "2026-12-25T19:53:52+08:00",
  "card": 7,
  "gate_after": true,
  "gate_after_error": "RuntimeError(('after-native', {'pci': True, 'memory_empty': True, 'utilization_zero': True, 'no_processes': True, 'device_node_pci': True, 'no_compute_openers': False, 'owned_running_container': True}))",
  "gate_before": true,
  "gate_before_error": null,
  "native_after": true,
  "node": "/dev/xpu6",
  "pci": "0000:bb:00.0"
}
```

## A.6 历史故障（标签 4d878f30dd28723fd736-float32-1798104225719888009）

### model/status.json（节选）
```json
{
  "model": "jinaai/jina-reranker-v1-tiny-en",
  "dtype": "float32",
  "state": "failed",
  "phase": "a100_public_protocol",
  "error": "AcceleratorError(\"CUDA error: wait for noc idle timeout\\nSearch for `cudaErrorNocIdleTimeout' in https://docs.nvidia.com/cuda/cuda-runtime-api/group__CUDART__TYPES.html for more information.\\nCUDA kernel errors might be asynchronously reported at some other API call, so the stacktrace below might be incorrect.\\nFor debugging consider passing CUDA_LAUNCH_BLOCKING=1\\nCompile with `TORCH_USE_CUDA_DSA` to enable device-side assertions.\\n\")",
  "runtime_settings": {
    "physical_card": "0",
    "pci": "0000:03:00.0",
    "xmlir_dynamo_workaround": "0",
    "visible_device": "0"
  }
}
```

### 归档内核元数据（节选）
```json
{
  "hash": "6a3d74f68ebb20faecd830b59fb83467868686fff79a00d1a937cbe7d6a762be",
  "name": "triton_unk__1",
  "target": {
    "backend": "cuda",
    "arch": 3,
    "warp_size": 1
  },
  "arch": 3,
  "xpu_arch": 3,
  "grid": [
    1,
    1,
    1
  ],
  "debug": true,
  "per_op_decision": true,
  "isCloseVectorization": false,
  "isCloseTLESmemVec": false,
  "isCloseTLEVec": false,
  "num_warps": 8,
  "num_stages": 1,
  "cluster_num": 12,
  "core_num": 64,
  "launch_clusters": 12,
  "launch_cores": 64
}
```

## A.7 驱动对照

```json
{
  "label": "4d878f30dd28723fd736-float32-1798104225719888009",
  "driver": "/usr/src/kunlun-5.0.21.47",
  "driver_version": "5.0.21.47",
  "driver_object": "/usr/src/kunlun-5.0.21.47/kunlun/kl-kernel.o_binary",
  "driver_sha256": "9c7c0319e3f5c6201ebfc5f3dfe11ddec5a174dac4ee31e7c155ed42318202ce"
}
```

当前只读核查（SHA-256 行）：
```text
--- current-host1.txt
host 43.179.154.78
9c7c0319e3f5c6201ebfc5f3dfe11ddec5a174dac4ee31e7c155ed42318202ce  /usr/src/kunlun-5.0.21.47/kunlun/kl-kernel.o_binary
drwxr-xr-x 9 root root    4096 Aug 11 10:56 /usr/src/kunlun-5.0.21.47
-rw-r--r-- 1 root root 3823728 Aug 11 10:56 /usr/src/kunlun-5.0.21.47/kunlun/kl-kernel.o_binary
--- current-host0.txt
host 81.70.153.29
9c7c0319e3f5c6201ebfc5f3dfe11ddec5a174dac4ee31e7c155ed42318202ce  /usr/src/kunlun-5.0.21.47/kunlun/kl-kernel.o_binary
drwxr-xr-x 9 root root    4096 Aug 11 10:56 /usr/src/kunlun-5.0.21.47
-rw-r--r-- 1 root root 3823728 Aug 11 10:56 /usr/src/kunlun-5.0.21.47/kunlun/kl-kernel.o_binary
```

## A.8 两份报告全文

### 02-official-fullmodel.md

# M124 · 官方 FlagTree 上的 Jina 整模实卡复测

2026-12-25　`jinaai/jina-reranker-v1-tiny-en`　P800 KL3　FP32　TorchInductor 整模

**使用官方未打补丁的 FlagTree `4a8c1aeea` 跑完整模，未复现掉卡；模型数值和前后原生自检都通过。** 测试过程只在 Python 测试脚本中做了两项运行时兼容处理，未改动官方 FlagTree 文件：把 Torch CUDA 兼容层上报的 SM86 目标映射到实际 XPU arch=3（等价于项目已有的 U12 兼容处理），以及让 Hydrax 状态清理在 Dynamo/FakeTensor 下跳过（官方 Torch 2.9 在删除 FakeTensor 属性时报 `AttributeError`）。

## 运行与结果

| 项 | 值 |
|---|---|
| 官方 FlagTree | `flagos-ai/FlagTree` `4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2`，`libtriton.so` SHA-256 `25603efb…`，无补丁 |
| PyTorch 记录 | 官方 `torch-v2.9.0-record`，Triton 3.6.0 |
| 主机/卡 | 1 号机 43.179.154.78，物理卡 1，PCI `0000:16:00.0` |
| 运行标签 | `4d878f30dd28723fd736-float32-1798202628486270822` |
| 结果 | `state=passed`，`rc=0`，`noc=false`，`device_error=false` |
| 内核 | 整模实际编译 18 个 Triton 内核，含注意力 softmax（`triton_per__0`：`aten.view/div/add/prepare_softmax_online/sub/exp/aten._softmax`） |
| 数值 | 与 P800 eager FP32 参考比较：最大绝对误差 `2.5064e-05`，超差元素 0，容差 `atol=rtol=0.0003` |
| 健康检查 | 执行前后同卡原生自检均通过，占用门禁通过 |

完整回执：
- [模型状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model/status.json)
- [模型结果](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model-result.json)
- [测试记录](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/experiment.json)
- [测试脚本](/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/official-fullmodel-noop/fullmodel_worker.py)

## 之前单算子实卡结果

在卡 7 上单独运行官方 FlagTree 从原始 Jina Triton 算子生成的标量写回内核（`xpubin` `0af121e7…`，离线检查 16/32 写回越界）时，内核首次提交即触发设备异常：进程同步时报 `cudaErrorIllegalAddress` / `status=700`，驱动日志记录 `load/store operation exceed memory size` 和 `KL_XID_KERNEL_EXCEPTION`；但同卡原生自检随后通过，没有出现历史那种 NoC 超时或持久掉卡。其结果目录：[标量内核实跑](/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/scalar-jit/m124-jit-scalar-4a8c1aeea-float32-1798199556755824218) · [同卡后检](/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/scalar-jit/postcheck-1798199622567406154/native-after.json)。

## 边界说明

- 官方 FlagTree 从 Jina 原始 Triton 源码默认生成的是向量写回（离线检查 0/32 越界），官方整模也走这个默认路径，因此没有触发历史故障中的标量写回越界。
- 历史故障归档的 5092 字节标量内核（`f4be60d1…`）可以由官方后端从历史 LLVM IR 逐字节重放，但它不是当前官方 FlagTree 面向原始 Triton 源码的默认编译产物；本次没有把它作为“官方默认整模”结果计入。
- 之前一次把 Torch 设备能力直接改成 3 的变体曾让 Inductor 调优的 layernorm `triton_red__0` 在同步处任务超时（驱动记录 `task timeout`、`XPUERR_KEXCEPTION`）；该变体改变了 Inductor 配置，不能作为官方 FlagTree 整模掉卡证据。


### 01-offline-scalar-reproduction.md

# M124 · Jina 在官方纯净 FlagTree 上的分阶段复现

2026-12-25　`jinaai/jina-reranker-v1-tiny-en`　P800 KL3　FP32　注意力 softmax

**纯净版可以重新生成错误的标量写回。使用历史 LLVM IR 还可以逐字节重建故障内核。现有资料无法将历史掉卡归因到某一条写回指令。** 本次只做离线编译与验证，未发射设备任务，637 项队列保持停止。

## 从不同位置开始重编

```text
历史 TTIR（前端中间代码）
   ├─ 默认选型 → 向量写回 → 通过本次写回位置检查 → 与纯净版实卡程序相同
   └─ 仅关闭向量化 → 标量写回 → 复现写回越界

历史 TTXIR（已确定设备布局）
   └─ 重新经过 LoadStoreOpToLLVM.cpp → 复现写回越界 → 指令段与现场不同

历史 LLVM IR（已经完成上述转换）
   └─ 只重新生成机器码 → 指令段与现场相同 → 无法单凭此步判定上游根因
```

| 编译起点 | 是否重新执行相关转换 | 越出目标范围的写回位置 | 指令段长度 | 与故障指令段一致 |
|---|---|---:|---:|---|
| [历史 TTIR，默认选型](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-ttir/stage.json>) | 是 | 0 / 32 | 2,740 字节 | 否 |
| [历史 TTIR，仅关闭向量化](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-scalar-regression/stage.json>) | 是 | 16 / 32 | 2,020 字节 | 否 |
| [历史 TTXIR，保留原布局](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-ttxir/stage.json>) | 是 | 16 / 32 | 5,852 字节 | 否 |
| [历史 LLVM IR](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-llir/stage.json>) | 否 | 16 / 32，输入中已有 | 5,092 字节 | 是 |

[11 月 29 日任务](</home/f/Documents/FlagTree/work/2026-11-29/f06-749-routes1/failure-retests/fault-jina/driver-match.json>)和[12 月 24 日任务](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/experiment.json>)的归档分别重编，四种条件的结果逐组一致。静态检查逐项核算 128 字节局部输出区的 32 个 FP32 写回位置。三组标量路径的位置序列一致。该统计只覆盖最后的写回，不能用来判断是否读错行、设备是否实际执行了全部写回或整模精度是否达标。

**编译器归属。** [官方源校验](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/git-proof.json>)和[构建记录](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/verified-build.json>)对应 `flagos-ai/FlagTree` 提交 `4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2`，构建无自有补丁。归档中间代码来自历史任务。纯净版编译器使用原有转换流程，没有应用 #2044。重新编译历史 TTXIR 和切换标量写回得到的结果均支持 [#2043](https://github.com/flagos-ai/FlagTree/issues/2043) 的标量写回问题。未独立验证行距问题是否参与此次故障。

## 实卡记录和证据边界

- **历史故障。** 12 月 24 日记录有 NoC 超时，[同卡原生后检](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/native-after.json>)未通过。由该次归档 LLVM IR 重建的汇编文件、ELF、内核指令段和设备程序均逐字节相同。[驱动快照核查](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code/kl-kernel-5.0.21.47/verification.json>)确认内核身份，无法确定异常 PC，不能确认最后执行或最先出错的指令。
- **纯净版直接 JIT。** [已完成的实卡运行](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/model-result.json>)只发射一次，成功同步并读回，[退出后自检](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/native-after.json>)通过。当次没有 NoC 超时。[算子数值核对](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/reference-crosscheck.json>)对照相同输入的 CPU FP64，有 757 / 1,728 个值超差。该数字是单算子误差计数。默认 TTIR 重编、原编译网格重编和直接 JIT 配置重编的设备程序均与这次实卡记录一致。
- **纯净版整模。** [原生 Inductor 整模记录](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798172192364233896/model-result.json>)在 LLVM 目标选择阶段失败，未完成可比的故障内核执行。该记录不能证明纯净版整模不会掉卡。

## 可复核材料

[全部对照与 SHA-256](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/verified-results.json>) · [分阶段离线编译脚本](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/verify_stages.py>) · [独立校验脚本](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/verify_results.py>) · [原始内核身份对照](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/kernel-identity.json>)

直接从 TTXIR 调用通用封装时缺少早期阶段写入的运行元数据。表中 TTXIR 行使用官方分阶段接口，先由同一份 TTIR 初始化编译选项，再输入归档 TTXIR。校验涵盖生成的目标文件及设备程序，未将封装报错算作成功运行。校验脚本只读取已有产物。

