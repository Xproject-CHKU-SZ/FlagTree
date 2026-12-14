# MLU 固定视觉规格适配候选

`specialize_evie` 为匹配的 EVIE/Qwen3.5 视觉模型预计算固定网格和位置常量。该 API 会修改传入模型，应使用独立候选模型实例与原始参考实例，不用于通用动态视觉输入。

准备固定 features 后显式调用 `specialize_evie(encoder, features)`，再创建 `FixedEvie(encoder, keys, features)`。每次原生、回读或编译执行前均须在图外调用 `validate_inputs(*values)`；执行入口必须按 keys 顺序传参。必须保持 Shape、dtype、grid、attention mask、模态标签和图像/视频占位位置一致。校验不会自动嵌入 PT2 图。

本候选依赖匹配的 Transformers Qwen3.5 视觉 API、Torch MLU 和可用设备。输入合同单测使用模拟设备，不代表模型数值或实卡编译通过。它不解决或替代 BGE-M3 动态复用修复。

设置 PYTHONPATH=model_import_adapters/src 后运行 `python -m pytest model_import_adapters/tests/test_evie_mlu_contract.py`。实卡验收仍须核对原权重、回读输出、完整编译及任务指标。
