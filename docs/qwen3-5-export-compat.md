# Qwen3.5 导出兼容候选

此候选只适用于独立导出进程中的 Qwen3.5 PyTorch gated-delta 参考实现，不修改权重 dtype，也不宣称通用视觉动态 Shape 支持。

调用方显式使用 `with canonical_qwen_export(model):` 包围导出，低精度激活使用 FP32 中间计算并在输出舍入。退出上下文时恢复模型方法及 Transformers 模块状态，异常退出同样恢复。禁止在同一进程并发使用原生模型和该全局兼容上下文。

需要与实际模型匹配的 Transformers Qwen3.5 接口。调用方必须单列原生 eager 差异，并独立完成任务评分；激活单测和导出成功不等于模型精度认证。

设置 PYTHONPATH=model_import_adapters/src 后运行 `python -m pytest model_import_adapters/tests/test_qwen3_5_export_compat.py model_import_adapters/tests/test_qwen3_5_export_context.py`。实卡测试需要 MLU 和对应 Transformers；离线 mock 测试只检查状态恢复。
