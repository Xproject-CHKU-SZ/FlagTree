# [BACKEND] Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores

**关联 Issue**　#1642

**问题定位**　【精度问题】将数据写成 BF16 时，中点值可能舍入到错误一侧，表示无效数值的 NaN 也可能被写成无穷大。`LoadStoreOpToLLVM.cpp` 用丢弃位判断 BF16 舍入中点，快速写回还会丢失 NaN 尾数。

**问题后果**　中点可能舍入到奇数，NaN 可能被写成无穷大。

**如何修复**　按保留位的奇偶性就近取偶，单独保留 NaN，并维持共享计算原有的舍入位置。

**修复的依赖关系**　无

**复现包**　`F24-repro.zip`。解压后按包内 `README.md` 运行。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。离线 2/2，实卡 57/57，覆盖中点舍入、NaN、SDNN 转换和共享加载。

![执行结果（历史验证回执摘录）](../screenshots/F24.png)
