# [BACKEND] XPU 按行分派二维短行逐点计算

**修改**　同宽逐点短行按行分派核心，保留显式设置和其他布局。

**原因与影响**　`CoreTiling.cpp`　默认按列分配核心时，部分核心超出了短行的逻辑宽度。二维短行逐点核可能越界写入。

**历史对照**　短行核编译和分工检查 5/25 → 25/25。

尚未根据这组编译检查推算吞吐收益。

FlagTree `c4133920e` · 2026-12-15 · KL3 编译分工及实卡保护区回归

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `M68.patch`。源码树为 `6b70eecdf45308568b80120dab282f66f9232408`。

编译与分工 25/25，实卡短行、类型转换和输入输出保护区 25/25。

<details>
<summary>验证步骤</summary>

解压 `M68-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_pipeline_contracts.py -k short_row_distribution
```

</details>
