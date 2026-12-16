# [XPU] XPU 分析目标缺少生成步骤依赖

**问题定位**　【构建问题】从空目录并行构建时，编译器有时会在所需头文件生成前就开始工作。 `NewAnalysis/CMakeLists.txt` 漏列 TritonXPUAnalysis 所需的 TableGen 头文件依赖。

**问题后果**　并行冷构建可能在 `CTAEncodingAttr.h.inc` 生成前开始编译。

**如何修复**　为分析目标显式添加 TritonTableGen 和五个 TritonGPU 生成目标。

**修复的依赖关系**　依赖核心和 GPU 两组 TableGen 生成头文件。仅声明核心目标时，冷构建仍可能找不到 `CTAEncodingAttr.h.inc`。本修复包含两组声明。

**复现包**　`M189-repro.zip`。按 `README.md` 检查 Ninja 依赖和冷构建。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。仅补 TritonTableGen 仍缺头文件。补齐 GPU 依赖后，10 个分析对象冷编译及完整链接通过。未测竞态概率。
