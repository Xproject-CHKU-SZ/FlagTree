# [XPU] SDNN 无法降低掩码单样本 Welford

**问题定位**　【编译问题】在一次归约中同时计算均值、偏差平方和和计数时，后端无法生成可执行代码。 `SDNNRounding.cpp` 中，后端缺少对单位权重三结果归约的等价实现。

**问题后果**　同一归一化图在 tt.reduce 停止编译。

**如何修复**　限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。

**修复的依赖关系**　掩码统计修复直接修改 BF16 舍入修复（Issue #1642，PR #1643）新增的 `SDNNRounding.cpp`，需要该文件及其转换入口。

**复现包**　`rounding-r3-repro.zip`。运行 `test_sdnn_masked_welford.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。掩码统计基线 0/54。掩码统计配套行距和跨引擎同步修复（Issue 稿 U06，Issue 稿 M179，PR 稿 sdnn）后由 18/54 提升至 54/54。
