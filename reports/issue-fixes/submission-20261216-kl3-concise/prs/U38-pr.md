# [BACKEND] XPU 展开主机描述符并同步发射签名

**问题定位**　`KL3Storage.cpp` 和 `backend/driver.py` 未同步展开主机张量描述符。

**问题后果**　发射实参与内核签名不一致，直接读写、嵌套参数和带步幅的边界访问失败。

**如何修复**　在非 TLE 路径将描述符展开为基址和布局参数，同步生成发射参数及越界填充。

**修复的依赖关系**　`F24.patch → U38-after-rounding.patch`。单独应用缺少构建上下文，不依赖 rounding。

**复现包**　`U38-repro.zip`。解压后运行 `pytest -q test_xpu_coverage.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。F24 专项 57/57 另计。组合实卡边界 12/12、单行复制 12/12、嵌套参数 16/16，发射和写回共 40/40。
