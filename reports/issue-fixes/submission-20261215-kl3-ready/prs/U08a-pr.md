# [BACKEND] XPU 用输出指针追踪在线 Softmax 循环后的行索引

**修改**　从写回指针追踪行索引来源，使循环结果的偏移和基址采用同一布局。

**原因与影响**　`CoreTiling · tt.addptr`　循环结果丢失行索引来源，指针与偏移布局不同。编译在 tt.addptr 的布局检查处中止。

**历史对照**　原版在 tt.addptr 报布局不一致。独立修订的原始 IR 通过 1/1，二维分母对照超差 0 项。

原始 IR 验证编译，二维变体验证数值。

FlagTree `c4133920e` · 2026-12-15 · KL3 原始 IR 编译及 P800 二维分母对照

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U08a.patch`。源码树为 `3bd8a9addb3fc4b46711381e967d21aa175f1590`。

原始 IR 通过，二维在线 Softmax 分母与 CPU FP64 对照超差 0 项。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

</details>
