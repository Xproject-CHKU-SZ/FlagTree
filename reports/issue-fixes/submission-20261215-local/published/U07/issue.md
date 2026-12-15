**P800 SDNN 首次编译 `x / (1 + exp(-x))` 时抛出 `KeyError: 'tt.silu'`，内核未启动。**

**定位**　SDNN 已识别出 SiLU，但 [make_ewtable](https://github.com/flagos-ai/FlagTree/blob/6380a8882c7baf29e932801a9e908a67c31c53d0/third_party/xpu/backend/compiler.py#L622-L638) 找不到对应函数。补齐函数后还需处理两种数值风险。

| 触发条件 | 后果 | #1652 的修复 |
|---|---|---|
| 首次生成 SiLU 表 | 缺键，编译中止 | 注册 `tt.silu` |
| 插值步长不同 | 可能复用错误的表 | 将 `interval` 加入缓存键 |
| FP32 输入超出表的范围 | 外推误差增大 | 用原输入乘 `sigmoid(x)` |

**复现**　设置 `is_sdnn=True`，使用空的 `TRITON_CACHE_DIR` 运行[独立用例](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/6bafc772e0daee62e1cf27597c36bd6523c22acd/review-evidence/issue-1651/repro_silu_host_reference.zip)。[原始报错栈](https://github.com/f-zhaoweiming/FlagTree/blob/6bafc772e0daee62e1cf27597c36bd6523c22acd/review-evidence/issue-1651/official-keyerror.log) · [早期双卡记录](https://github.com/f-zhaoweiming/FlagTree/blob/6bafc772e0daee62e1cf27597c36bd6523c22acd/review-evidence/issue-1651/dual-card-results.json)
