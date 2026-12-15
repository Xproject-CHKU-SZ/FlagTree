### 问题定位
KL3 公开的 FP32 exp2 在常用区间执行软件双精度运算，正溢出分支也有误。

### 错误后果
SiLU 明显变慢，正溢出返回零。

### 如何解决
建议常用区间改用 FP32 多项式，正溢出返回正无穷，边界继续查表。普通 `tl.exp2` 另见 #1248。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 同进程切换原版与组合版设备库，交替测量 20 轮。589,848 个输入中的分类错误从 9,218 降至 0，最大有限误差 1 ULP。419 万元素 SiLU 中位耗时 15.573 → 0.794 ms，20/20 轮更快。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U24-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_public_exp2.py
```

配对计时前，将 `FLAG_FILL_BASE_BC` 和 `FLAG_FILL_CANDIDATE_BC` 指向两版设备库，`FLAG_FILL_RESULT` 指向新的 JSON 文件，再执行 `python -m pytest -q test_silu_same_process.py`。

</details>
