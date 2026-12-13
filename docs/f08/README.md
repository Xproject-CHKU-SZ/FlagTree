# F08 · 实现边界与复跑手册

[当前任务](../../STATUS.md) · [工作约定](../../AGENTS.md)

## 先找编译对象

当前任务是单个 Triton 编译单元内的内存功能迁移，主要实现层为 FlagTree 的 MLIR Analysis、Dialect Transform 和 Conversion。TTIR、TTGIR、TTXIR 是不同阶段或后端的 IR。不能把通用 TTGIR 路径强加给所有后端。Python 在此用于确认选路、绑定和验证。已有模型可以提供输入和回归样本。

| 问题 | 实现位置与证据 | 范围 |
|---|---|---|
| 哪些值同址、活到哪里、何时干涉 | 通用 [Alias](../../lib/Analysis/Alias.cpp) 和 [Allocation](../../lib/Analysis/Allocation.cpp)，找 resolveLiveness、resolveAliasBufferLiveness、buildInterferenceGraph | 当前，先读 |
| 目标如何计算 scratch 和写偏移 | [XPU 分配 Pass](../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/AllocateXPUSharedMemory.cpp) 调 ModuleAllocation，再由[通用工具](../../lib/Conversion/TritonGPUToLLVM/AllocateSharedMemoryUtility.cpp) 写 allocation.offset 和 ttg.shared | 当前，先核实目标差异 |
| 后端局部存储何时安全复用 | [Alloca](../../third_party/xpu/lib/Dialect/TritonXPU/Transforms/Alloca.cpp) 和 [MemoryInplace](../../third_party/xpu/lib/Dialect/TritonXPU/Transforms/MemoryInplace.cpp) 的 lmInplace。核对存取顺序、循环、掩码和异步完成约束 | 独立功能，不用共享分配结果代替 |
| 设备是否消费结果 | 跟踪目标 lowering、生成产物及内核数值。运行库问题只定位和移交 | 验证范围 |
| 模型级执行拓扑、跨 kernel Buffer 与峰值显存 | 在有整图和实际调度信息的层次处理，例如 Inductor 的 scheduler、memory planner、wrapper | 暂停，仍属旧验收差异 |
| 融合后内存生存期如何变化 | 后续学习不同融合方案的 IR 变化和资源约束 | 本轮不做融合优化 |

### 先核对构建，再改源文件

在本分支起点 7380acad7，[通用 CMake](../../lib/Analysis/CMakeLists.txt) 将 Alias.cpp、Allocation.cpp 编入 TritonAnalysis。[XPU CMake](../../third_party/xpu/lib/CMakeLists.txt) 进入 Analysis/NewAnalysis，[其源文件表](../../third_party/xpu/lib/Analysis/NewAnalysis/CMakeLists.txt) 未列 XPU 目录下的同名 Alias.cpp、Allocation.cpp。后端头文件存在优先搜索规则。不能根据文件名推断最终链接，需查实际 compile_commands.json、链接命令及加载的 libtriton。

沿 [compiler.py](../../third_party/xpu/backend/compiler.py) 的 add_stages、make_ttxir 和 make_llir 检查。普通 cluster 路径按配置可能经过 Alloca、异步调度、UnrollControl、MemoryInplace。TLE、SDNN 有独立分支。make_llir 的非 SDNN 分支通过 [C++ 绑定](../../third_party/xpu/triton_xpu.cc) 注册目标分配 Pass。查看分配后、转 LLVM 之前的 IR。早期 dump 缺少 offset 不能证明功能缺失。后端 metadata 中的 shared 可能只是占位值。

## 从仓库根目录复跑

本地静态核查与工具自测只需 Python 3.10+ 和 Git。

```sh
git status --short --branch
git rev-parse HEAD
python3 -B -m unittest discover -s tools/f08 -v
python3 -B tools/f08/check.py --source-only --out ../experiments
```

在已经配置好 XPU 绑定的 FlagTree 构建环境执行下列命令。无需启动模型或申请设备来调用这两个独立 Pass。存在实际构建数据库时追加 `--compdb /实际构建目录/compile_commands.json`。未提供时编译单元列表为 null。

```sh
python3 -B tools/f08/check.py --out ../experiments
```

每次打印一个全新运行目录。run.json 保存版本、工作区状态、源码哈希和接线提示。各用例的 generic、xpu 子目录保留输入、标准输出、错误日志、命令和判定。载入成功时保存实际绑定路径及哈希，执行成功时保存 after.mlir 与 observed.json。matrix.csv、groups.json、pairs.json 和 summary.md 用于按功能回归。完整检查只在所有对照可判读且满足不变量时返回 0。工具自测和源码标记检查不代表 IR 通过。

两侧都在当前环境直接调用单个 Pass。generic 是同一构建里的通用实现，并非独立的上游 Triton 安装。XPU 使用 add_allocate_xpu_shared_memory。二者都跳过前端与整条设备流水线。检查结果最高为 E1。仅使用获准查看 IR 的构建，缺少输出记 unobserved。

| 输入 | 先自己判断 | 判定依据 |
|---|---|---|
| [disjoint](../../tools/f08/cases/disjoint.mlir) | a 释放后才创建 b，是否有复用机会 | 两个 512 B 分配偏移相同表示观察到复用。不同只记复用未观察到，不判越界 |
| [overlap](../../tools/f08/cases/overlap.mlir) | a 与 b 同时活跃时怎样排布 | 两段各 512 B 不得重叠，且都在模块声明大小内 |
| [alias](../../tools/f08/cases/alias.mlir) | a 不再被直接引用，但 view 稍后被读，能否复用 | view 的最后使用在 b 创建之后，a 仍需保留。若只看 a 的直接使用会提前释放 |

用例只做内存分析，不启动设备，不读取未初始化数据做数值比较。保留后端合法的对齐差异。blocked 表示缺绑定或环境，error 需查第一个诊断，unobserved 表示缺少可判读属性。若复用行为不同，先确认实现策略及正确性。只有产生非法重叠、越界或其他可复现语义差异才直接作为缺陷候选。

## 如何决定下一步

- 参考也失败，先查输入合法性、版本和绑定。只有目标失败，保存最小 IR，对照调度与构建，把问题定位到具体函数。
- 两侧都通过，确认真实目标流水线确实运行对应 Pass，再做算卡回归。不要为了增加修改量重写已有能力。
- 若只在其他层出现问题，给出最小复现、目标模块和依赖。无 F08 证据的卷积展开失败不列入本轮。
- 记录一条结论时写清输入及版本、触发条件、预期、首个差异、反例、证据目录和后续动作。后续优化另立实验，不用分配次数替代实际峰值。
