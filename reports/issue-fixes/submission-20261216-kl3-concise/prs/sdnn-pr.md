# [BACKEND] XPU 匹配 SDNN 位码并统一行缓冲区的布局与同步

**问题定位**　SDNN 的 `xpu3s` 位码、行缓冲布局、事件前驱及 INT64 传输宽度不匹配。

**问题后果**　`math_rsqrt` 链接失败，归一化可能跨行误读，整数复制无法降到 LLVM。

**如何修复**　匹配设备位码，在 `SDNNRowContracts.cpp` 统一行距和广播，按核及引擎同步事件，用两个 32 位字搬运 INT64。

**修复的依赖关系**　本 PR 提交 `rows-after-1643.patch`。验收顺序为 `F24 → rows-after-1643`。F24 修正 BF16 舍入与共享加载，行修订处理布局和同步。

**复现包**　`U06-repro.zip`、`U29c-repro.zip`、`sdnn-r3-repro.zip`。前两包分别运行 `reproduce.py`，第三包验证行处理。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。行契约 22/24 → 24/24，事件 12/12。实卡 BF16 两种形状 2/2、仿射 27/27、整数 84/84。空核归约另由 M175 验证。
