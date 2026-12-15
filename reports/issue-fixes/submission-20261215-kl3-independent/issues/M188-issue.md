# [XPU] 旧 SDNN 依赖对 INT32 复制执行转换

> 问题与修订分开处理。关联 PR 待复核。复制及 ABI 正反例 7/7。P72 组合的整数 DMA 不能替代本 PR 的加载与读写。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/M188/receipt.json)

**错误定位**　`xpu.py · CMakeLists.txt`　旧对象包将等宽 INT32 搬运编码成带转换的 DMA。

**影响**　复制后第一次整数加法即出现错值。

**修复建议**　更新预编译对象的复制方式，校验 SDNN 降层对象和当前设备调用接口的 ABI 是否一致。

**对照结果**　主机文件复制检查 3/3。配置检查接受实际对象及按值传参样本，按预期拒绝旧引用 ABI 和损坏对象。P72 组合的 P800 整数搬运回归 84/84。

安装逻辑使变更对象具有新时间戳。只有找到对象且 CMAKE_NM 可用时才检查符号。补丁不重写对象内部指令，INT64 搬运转换另由行处理补丁覆盖。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 主机构建与 P800 组合回归

<details>
<summary>复现步骤</summary>

使用项目固定的 SDNN 对象，重新执行 XPU 配置。把 `BUILD_DIR` 指向配置目录，再运行以下命令。

```bash
ninja -C "$BUILD_DIR" triton
```

在带匹配依赖的 P72 组合中解压 `sdnn-repro.zip` 后执行整数回归。

```bash
python3 -m pytest -q test_sdnn_int_dma.py
```

**验证依据**　[M188](../evidence/M188.json)　·　[分项记录](../results.csv)

可在项目根目录执行 `python3 -B work/2026-12-15/issue-pr-summary/final-review/host.py` 复核两套隔离构建和配置对照。

</details>
