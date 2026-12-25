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
