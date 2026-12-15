**冷构建时可能先编译再生成所需头文件。**

**定位**　TritonXPUAnalysis 没有显式依赖 TritonTableGen（CMakeLists.txt）。

**修复方向**　声明目标依赖，保证生成步骤先于分析目标。

**验证范围**　重跑补齐 12 个生成步骤，目标对象与实测版本哈希一致。
