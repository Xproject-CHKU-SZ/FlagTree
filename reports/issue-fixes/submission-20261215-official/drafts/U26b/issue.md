### 问题定位
私有内存指针换布局后，掩码和回填值仍沿用旧布局。

### 错误后果
掩码读取可能编译失败，或为无效位置返回错误值。

### 如何解决
建议同步转换掩码和回填值，逐元素读取保留条件选择。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。掩码读取检查 0/13 → 13/13，原例 8 种配置均无错行。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26b-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

</details>
