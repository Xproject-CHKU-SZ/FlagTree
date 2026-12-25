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