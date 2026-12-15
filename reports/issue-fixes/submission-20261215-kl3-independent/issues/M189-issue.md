# [XPU] XPU 分析目标缺少生成步骤依赖

> 关联 PR 的独立验证范围为 Ninja 图前后核对，分析目标冷编译 10 个对象并链接，无设备项。修正冷构建依赖后独立验证 Ninja 图、冷分析目标、完整链接和库加载。无设备改动。 [独立回执](../evidence/pr-verification/M189/receipt.json)

**错误定位**　`CMakeLists.txt`　TritonXPUAnalysis 未直接声明其传递引用的核心及 GPU TableGen 头生成依赖。

**影响**　冷构建时可能先编译再生成所需头文件。

**修复建议**　在 NewAnalysis/CMakeLists.txt 声明 TritonTableGen 及五个 TritonGPU 生成目标，使分析对象等待核心、布局和类型头。

**对照结果**　原补丁只加 TritonTableGen，隔离冷编译仍报 CTAEncodingAttr.h.inc 缺失。修订后从空分析目标构建 10 个对象，核对 Ninja 依赖图，完整链接并加载 libtriton.so。未统计旧版竞态概率。



[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 官方独立主机构建

<details>
<summary>复现步骤</summary>

在新配置的 XPU 构建目录，将 `BUILD_DIR` 设为该目录后检查依赖并重新构建。

```bash
ninja -C "$BUILD_DIR" -t query cmake_object_order_depends_target_obj.TritonXPUAnalysis
ninja -C "$BUILD_DIR" TritonXPUAnalysis
ninja -C "$BUILD_DIR" triton
```

**验证依据**　[M189](../evidence/M189.json)　·　[分项记录](../results.csv)

完整命令、依赖查询与原补丁失败日志分别见 [构建](../evidence/pr-verification/M189/success.json)、[依赖图](../evidence/pr-verification/M189/host.json) 和 independent-logs.zip 中的 build/native-M189-prior.log。

</details>
