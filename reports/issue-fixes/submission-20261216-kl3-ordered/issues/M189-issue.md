# [XPU] XPU 分析目标缺少生成步骤依赖

**问题定位**　`NewAnalysis/CMakeLists.txt` 漏列 TritonXPUAnalysis 所需的 TableGen 头文件依赖。

**问题后果**　并行冷构建可能在 `CTAEncodingAttr.h.inc` 生成前开始编译。

**如何修复**　为分析目标显式添加 TritonTableGen 和五个 TritonGPU 生成目标。

**修复的依赖关系**　冷编译依赖核心和 GPU 两类生成头文件。两项可一起声明，无需前置源码修复。先提交“分析目标缺生成头文件” Issue，再提交“补齐 TableGen 构建依赖” PR。

**复现包**　`M189-repro.zip`。按 `README.md` 检查 Ninja 依赖和冷构建。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。仅补 TritonTableGen 仍缺头文件。补齐 GPU 依赖后，10 个分析对象冷编译及完整链接通过。未测竞态概率。
