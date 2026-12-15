# [XPU] 短行 FP16 向量化产生零宽张量

**错误定位**　`TileAnalysis.cpp`　把多行元素总数当作单行可用宽度。

**影响**　3840×15 掩码 Softmax 生成 128×0 向量，无法编译。

**修复建议**　按最后一维核实完整向量，并保留每核计数检查。

**对照结果**　短行编译检查 18/21 → 21/21。独立版、含跨列搬运的组合版和累计构建 P72 的短行数值检查均为 0/9。

仅修正编译。宽度 15 和 17 的写回结果仍与参考不一致，不能据此关闭正确性问题。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁

<details>
<summary>复现步骤</summary>

解压 `M197-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_row_loads.py -k short_row
```

</details>
