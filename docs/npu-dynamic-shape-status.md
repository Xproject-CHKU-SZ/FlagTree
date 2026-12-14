# 昇腾统一 IR 动态 Shape 故障边界与复现

当前尚未交付动态 Shape 修复。已有历史 910B4 验证中，MiniLM 官方 ONNX 和 TensorFlow 静态路径完成检索；两条动态路径只通过首批，变长失败。本分支只保存工程说明，不携带实验补丁，也不标记实卡修复通过。

历史环境为 ARM64 Ascend910B4、CANN 9.0.0、Torch 2.9.0、TorchNPU 2.9.0.post2、FlagTree 0.7.0+ascend3.5。测试使用同卡参考，不建立 CPU 模型推理基线。

## 最小复现条件

从固定 revision 准备 sentence-transformers/all-MiniLM-L6-v2 与 BAAI/bge-m3 的动态 Core ATen/PT2 和真实 tokenizer 输入。使用同一 PT2、同一编译对象及独立冷缓存，分别调用 `torch.compile(ep.module().to("npu:0"), fullgraph=True, dynamic=True)`。

MiniLM 按 `(16,18) → (16,16)` 执行并同步，核对两批输出有限值和同卡参考；历史第二批出现 2304 个 NaN。BGE-M3 按 `(16,19) → (16,15)` 执行并同步；历史第二批出现 507035 向量核异常。单规格新进程成功不能代替变长复用通过。

保留每批输入、生成包装器、kernel 参数、完整 stdout/stderr、退出码及 plog。历史包装器包含首批推导的常数，符号拆分实验又触发 CantSplit，因此二者都不属于已完成修复。复现必须使用已锁定的运行兼容环境；缺少该环境时先记录环境阻塞，不将本说明当作可独立执行脚本。

后续修复需覆盖正反向变长、回访、宽窄域、越界拒绝及静态路径非回归。设备异常后按既有服务窗口流程恢复，不在共享服务运行时直接重放故障序列。
