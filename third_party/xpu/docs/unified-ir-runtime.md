# XPU 组合修复与统一 IR 运行

此候选将设备断言和访存修复与 arch=3 的 BF16 舍入、Rank1Wrap 接入组合，并保留对应 pass 顺序。构建依赖锁定的 LLVM19/SDNN 工具链与匹配的 Python、Torch 和原生绑定，不能只覆盖 Python 后端来代替原生构建。

设置 FLAGTREE_BACKEND=xpu 后，统一 IR 设备执行入口在作用域内使用实际 Triton 架构标识，退出后恢复 DeviceProperties.create。`xpu_inductor_runtime_context` 另为显式调用方提供进程级目标和数学函数绑定；只接受实现中限定的版本及目标，运行后须检查恢复状态，不允许并发使用冲突目标。

`migration_runtime` 提供运行身份和真实 Inductor 调用检查，只有驱动名、工具哈希和成功编译证据共同满足时才接受，设备名称本身不是资格证明。该接口不是模型性能验收入口。

源码测试使用 PYTHONPATH=model_import_adapters/src，运行 `python -m pytest model_import_adapters/tests/test_migration_runtime_identity.py model_import_adapters/tests/test_migration_xpu_inductor.py model_import_adapters/tests/test_xpu_inductor_arch_context.py`。BF16/Rank1Wrap IR 测试需要候选原生绑定，设备测试需要 P800。

本分支保存组合实现及回归，不因提交而自动继承历史模型通过状态。既有 run_exported_program_on_device 入口仍包含 CPU 参考逻辑，本轮不调用该入口做模型推理或性能实验；项目无 CPU 基线流程应使用已核实的同卡参考执行路径。
