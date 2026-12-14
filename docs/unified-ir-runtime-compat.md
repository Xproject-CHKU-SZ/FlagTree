# 统一 IR 运行兼容说明

这些接口分别处理输入 Shape 合同、注意力辅助输出 dtype 和特定 PyTorch 2.7 GraphModule 执行问题，不代表所有平台或所有动态规格均已通过验收。

`build_input_shape_constraints` 只把绑定到输入轴的符号范围写入输入合同。原始 ExportedProgram 的范围与守卫不修改；内部或孤立符号仍可由原始图级元数据溯源。

语义规则按 fused attention 各输出的角色校验 dtype，不能把辅助 Philox 状态误当作浮点主输出。

`pt2_execution_module(ep.module())` 显式创建受影响 Torch 2.7 版本的执行视图；其他版本返回原模块。视图共享参数和 buffer，保留输入 hooks，不用于独立训练或权重修改。

从源码运行测试前设置 PYTHONPATH 为 model_import_adapters/src 和 python。运行 `python -m pytest model_import_adapters/tests/test_shape_constraints.py model_import_adapters/tests/test_pt2_compile_compat.py model_import_adapters/tests/test_pt2_execution_state.py`。语义规则测试单独运行 `python -m pytest --confcutdir=python/test/unit/tools python/test/unit/tools/test_sdpa_auxiliary_dtypes.py`，以免加载要求原生 Triton 库的父级测试配置。MLU 编译测试需要真实 MLU 环境；本地通过的单元测试不代表设备编译验收。
