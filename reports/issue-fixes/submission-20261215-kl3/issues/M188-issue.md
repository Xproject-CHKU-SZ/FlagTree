# [XPU] 旧 SDNN 依赖对 INT32 复制执行转换

**错误定位**　`xpu.py · CMakeLists.txt`　旧对象包将等宽 INT32 搬运编码成带转换的 DMA。

**影响**　复制后第一次整数加法即出现错值。

**修复建议**　更新预编译对象的复制方式，校验 SDNN 降层对象和当前设备调用接口的 ABI 是否一致。

**对照结果**　已完成带 ABI 检查的 XPU 构建。含匹配依赖的累计构建 P72 整数搬运 84/84。

此补丁只处理安装和配置检查。INT64 搬运转换另由 SDNN 行处理修订覆盖。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 主机构建与 P800 组合回归

<details>
<summary>复现步骤</summary>

使用项目固定的 SDNN 对象，重新执行 XPU 配置。把 `BUILD_DIR` 指向配置目录，再运行以下命令。

```bash
ninja -C "$BUILD_DIR" triton
```

</details>
