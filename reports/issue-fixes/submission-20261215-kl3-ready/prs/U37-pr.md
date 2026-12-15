# [BACKEND] XPU 显式构造浮点常量时保留负零

**修改**　在 U33 保留 JIT 常量类型与浮点位型后，本补丁在构造标量时保留负零符号。

**原因与影响**　`semantic.py`　按数值为零的判断将负零构造成正零。JIT 缓存键还会合并 0.0 与 -0.0。显式负零的符号在算术前丢失。

**历史对照**　同一网格反复传入正零和负零，原版 0/12，仅改常量 0/12，仅改缓存键 2/12，两者合用 12/12。

先修正 JIT 常量键，再保留浮点常量的符号。逐元素取负另测。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 组合补丁

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U33.patch → U37.patch`。源码树为 `4b71545f43e67905b36b62fb9cdef67306ad1000`。

先应用 `U33.patch`，本 PR 只提交 `U37.patch`。前置单独验证结果为 U33 通过 · suite1 主机 JIT 44/44 · launch 98/98。

按 U33 → U37 验证缓存键区分后的正负零和类型，12/12。只计 U37 自身用例。

<details>
<summary>验证步骤</summary>

解压 `U37-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_signed_constant.py
```

</details>
