# [XPU] XPU 分析目标缺少生成步骤依赖

**问题定位**　【构建问题】从空目录并行构建时，编译器有时会在所需头文件生成前就开始工作。`NewAnalysis/CMakeLists.txt` 漏列 TritonXPUAnalysis 所需的 TableGen 头文件依赖。

**问题后果**　并行冷构建可能在 `CTAEncodingAttr.h.inc` 生成前开始编译。

**如何修复**　为分析目标显式添加 TritonTableGen 和五个 TritonGPU 生成目标。

**修复的依赖关系**　无

**复现包**　`M189-repro.zip`。按 `README.md` 检查 Ninja 依赖和冷构建。补充验证见 `M189-precision.zip`。

**本地测试环境与结果**　官方基线 `310295e32`，XPU Release，Python 3.10，目标 P800 KL3，主机构建检查。修复后生成依赖 0/6 → 6/6，分析目标冷编译 10 个对象，链接和加载成功。新构建库与实卡加载库哈希一致，另测 FP16、BF16、FP32 三种浮点读写 3/3。
