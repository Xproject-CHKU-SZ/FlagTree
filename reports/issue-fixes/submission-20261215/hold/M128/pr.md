# [BACKEND] Separate local and global strides for masked XPU loads

**修改**  `Legalize` 和 `OffsetAnalysis` 统一识别 i1 谓词。全局地址逐项保留，本地读取按步幅 1。

`XPUGM2LMOpConversion` 在发起 DMA 前判断当前元素的谓词。无效位置不搬运，保留预填值。

**结果**  同一张 P800 上，固定 M124 补丁，单改步幅的对照为 0/42，加上条件搬运后为 42/42。测试覆盖 7 种步幅和 FP32、FP16、BF16、Int32、Int8、Bool，检查数据、填充值和输出尾部。两轮原生计算及同步均正常。这版补丁的另一组扩展用例有 27 项失败。后续修改仍在单独验证。

**复测**  在已修复的 KL3 后端执行 `python3 -m pytest -q third_party/xpu/python/test/unit/language/test_predicate_dma.py`。

**范围**  本补丁只处理带谓词的读取。多行输出写回需要另一个补丁。M128 早期的 Python 候选裁剪报错另有修复。
