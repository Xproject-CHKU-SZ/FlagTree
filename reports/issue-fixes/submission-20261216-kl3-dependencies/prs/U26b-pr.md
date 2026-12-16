# [BACKEND] Preserve masks and fallback values on private-LM loads

**问题定位**　`TLECoreTiling.cpp` 中，本地指针变换布局时，掩码和回填值仍保留旧布局。

**问题后果**　编译可能失败，或在无效位置返回错误值。

**如何修复**　随指针同步转换掩码和回填值，逐元素保留条件选择。

**修复的依赖关系**　掩码读取只依赖指针、谓词和回填值的布局一致。写入保护与同步复制屏障不参与该加载路径。

**复现包**　`U26b-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。掩码读取从 0/13 提升至 13/13，原例 8 种配置均无错行。
