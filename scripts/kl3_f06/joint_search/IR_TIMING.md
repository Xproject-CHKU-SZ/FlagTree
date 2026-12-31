# P800 上 Inductor 生成核的同步计时

```mermaid
flowchart LR
  A[Inductor 已编译的多个分块] --> B[检查寄存器溢出和流]
  B --> C[按原规则克隆和恢复参数]
  C --> D[同步主机时钟取中位数]
  D --> E[FlagTree 选取发射配置]
  E --> F[完整任务双向计时和精度验收]
```

问题表按 **F41** 追踪无效计时。旧资料中 2026-12-12 的计时隔离记录使用 U19 标签。P800 上的 Torch 事件计时在重试后仍可能得到 0 ms。这里仅处理选路时的计时来源，设备时间戳问题仍需运行库独立跟进。

在独立 IR 运行包上显式调用 `f06_ir_sync.overlay(files)`。输入与返回值均为文件名到完整 Python 文本的字典。输入应为 `ir_release.build` 输出或等价的已封存 IR 源。将新增文件以及两个被改动的文件一同纳入包签名。该函数不会改写原包。缓存身份包含计时器文件摘要。

仅当 `F06_INDUCTOR_IR=1` 或 `native`，且活动驱动报告 KL3，才用同步时钟计时。两组都要启用同一份计时器。PyTorch 2.9 的 `CachingAutotuner.bench` 保留了溢出拒绝、参数恢复和流选择。计时器在单次调用的独立命名空间内替换，预热 3 次，再取 7 次同步耗时的中位数。记录位于 `flagtree-tuning.json` 的 `generated[].sync_samples_ms`，包含调用和参数处理时间。无效时间、资源拒绝和设备错误都不会写成有效缓存。保持原有单配置路径和完整任务计时。

从项目根运行 `python3 scripts/kl3_f06/joint_search/check_ir_sync.py` 可离线检查独立打包、参数保护、异常传递和时钟有效性。
