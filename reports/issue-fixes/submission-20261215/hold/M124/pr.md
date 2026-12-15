# [BACKEND] Use the same column windows for XPU scalar loads and stores

**修改**  在 `LoadStoreOpToLLVM.cpp` 共用窗口宽度判定和行内位置公式。取切片宽度 w、原行宽 C，第 i 轮的元素 e 写入 `i*w + (e/w)*C + e%w`，除法为整数除法。向量和打包转换路径保持原处理。

**结果**  仅加该补丁，编译测试 0/6 → 6/6。三份 Jina 的强制标量和归档目标 IR 共 6 个对照由每核 16 次越界变为 0，默认向量对照 3/3 仍在界内。Granite 的最大写入字节下标从 447 降为 255，分配为 256 B。Jina 新镜像尚未完成真卡复测。

**复测**  在 KL3 后端构建后执行 `python3 -m pytest -q third_party/xpu/python/test/unit/language/test_row_window.py`。测试只编译，不发射。未在设备上重新执行旧故障镜像。

**范围**  原有 M197 四项 FP16 短行向量化失败仍在。未更改自动调优候选及历史镜像过滤器。
