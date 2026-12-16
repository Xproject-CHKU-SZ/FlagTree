# [BACKEND] Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores

**问题定位**　`LoadStoreOpToLLVM.cpp` 用丢弃位判断 BF16 舍入中点，快速写回还会丢失 NaN 尾数。

**问题后果**　中点可能舍入到奇数，NaN 可能被写成无穷大。

**如何修复**　按保留位的奇偶性就近取偶，单独保留 NaN，并维持共享计算原有的舍入位置。

**修复的依赖关系**　可独立修复。共享加载和写回的舍入规则是后续 SDNN 行处理的基础。先在 Issue #1642 补充中点和 NaN 反例，再更新 PR #1643，修正 BF16 就近取偶及共享加载。

**复现包**　`F24-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。离线 2/2，实卡 57/57，覆盖中点舍入、NaN、SDNN 转换和共享加载。
