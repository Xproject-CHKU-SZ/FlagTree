### 问题定位
切片后的条件分支曾使用不一致的结果布局。

### 错误后果
Add + LayerNorm 的分支合流无法通过校验。

### 如何解决
保留 #1797 的分支布局修复，用原始分支与互换分支分别回归。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 复测。两版各自的 3 份原始和 3 份交换分支测试均通过全网格比对，哨兵未被改写。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_branches_full_grid.py
```

</details>
