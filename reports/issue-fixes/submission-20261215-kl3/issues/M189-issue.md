# [XPU] XPU 分析目标缺少生成步骤依赖

**错误定位**　`CMakeLists.txt`　TritonXPUAnalysis 没有显式依赖 TritonTableGen。

**影响**　冷构建时可能先编译再生成所需头文件。

**修复建议**　声明目标依赖，保证生成步骤先于分析目标。

**对照结果**　干净构建完成，Ninja 图中 obj.TritonXPUAnalysis 已显式依赖 TritonTableGen。

验证依赖图和冷构建。单次编译无法统计旧版并行竞态的概率。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 主机构建 · P72 组合版

<details>
<summary>复现步骤</summary>

在配置好的 XPU 构建目录，将 `BUILD_DIR` 设为该目录后检查依赖并重新构建。

```bash
ninja -C "$BUILD_DIR" -t query cmake_object_order_depends_target_obj.TritonXPUAnalysis
ninja -C "$BUILD_DIR" TritonXPUAnalysis
```

</details>
