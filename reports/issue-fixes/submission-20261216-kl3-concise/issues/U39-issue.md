# [XPU] 逐元素取负丢失零符号

**问题定位**　`semantic.py` 中，用正零减输入，在标量与向量路径得到不同的零符号。

**问题后果**　改变分块可能改变浮点输出的符号位。

**如何修复**　cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。

**修复的依赖关系**　`F24 → U38-after-rounding → words-after-U38 → jit-after-typed`。末片用于正负零。

**复现包**　`words-r3-repro.zip`。运行 `test_kl3_elementwise_words.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。取负位型 7/24 → 24/24。正负零常量测试在补齐 JIT 增量后 0/12 → 12/12。
