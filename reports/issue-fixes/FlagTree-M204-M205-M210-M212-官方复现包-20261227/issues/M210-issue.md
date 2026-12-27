# [XPU] SDNN 预编译转换并发降低时共享片上内存分配状态互相污染

**问题定位**　【编译并发】预编译的 `TritonSDNNToLLVM.cpp.o` 使用进程级、非线程局部的片上内存分配偏移。Python 侧 `PassManager.run` 释放 GIL，多个线程同时降低带 SDNN 矩阵核时交错推进同一分配器状态，得到虚假的 `uni_sram/l1d allocation overflow` 或 `isKnownSentinel()` 断言。

**问题后果**　16 个从公开、无数据依赖的 SDNN 模块还原的 IR 各自串行编译均成功；四线程并发时 64 次中仅 3 次镜像与串行基准一致，16/16 个模块出现竞态。原整模任务的编译候选阶段也出现同类异常。

**如何修复**　仅对 `is_sdnn=True` 的 `make_llir` 阶段在 Python 后端加进程内互斥，使一次预编译 SDNN 转换的分配器生命周期不被其他线程穿插；普通 cluster 路径和后续 LLVM 代码生成仍并行。注册 `os.register_at_fork` 在子进程重置锁。

**修复的依赖关系**　无需改动厂商预编译对象。建议补丁见 `patches/M210.patch`。

**复现包**　`M210-repro.zip`。含 16 份 `inputs/mm00.mlir…mm15.mlir`、`repro.py`（原 `sdnn210.py`）、逐模块 JSON 与汇总。无需占用设备，在带 XPU 构建的 Python 环境运行 `python repro.py out --expect bug`；应用补丁重建后以 `--expect fixed` 复核。

**本地测试环境与结果**　官方纯净库 `4cb78fda4`，`libtriton.so` SHA-256 `25603efb9550…`，后端 `cab688a727b5…`。官方串行 16/16 正常；四线程仅 3/64 镜像一致，16/16 竞态。修复库保持同一 LLVM 库，仅改变 `compiler.py` 为 `71aaddd2a926…`；十六模块串行输出与官方逐个相同，四线程 64/64 与串行一致，0 竞态。回执见 `evidence/M210/`。
