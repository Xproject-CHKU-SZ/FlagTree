# [BACKEND] Reduce lane extracts in KL3 FP32 vector exp

> 官方独立验证通过。向量 exp 回归 2/2，另有 5 项数值检查和指令计数通过。图回放融合核中位 113.39 µs，同轮 eager 77.46 µs。 [逐 PR 回执](../evidence/pr-verification/N01/receipt.json) 下文旧版和组合数据仅供对照。

关联 #1645。

**修改**　经核私有内存成组搬运，保留逐元素指数运算。

**原因与影响**　`KL3GroupedExp.cpp`　KL3 逐个提取 16 个 FP32 通道，再拼回向量。2048 × 2048 Add + Softmax 含 1,138 条提取指令，增加数据搬运。

**历史对照**　5 项正确性检查均通过。图回放 31 次的融合核中位耗时 186.85 → 115.97 µs。改动后仍慢于同轮 eager 的 77.27 µs。另有 2 项回归通过。

仅比较这一形状和图回放路径。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

使用支持 XPU 的构建。解压 `N01-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_grouped_exp.py
```

另用同版 LLVM 19 工具链检查指令和图回放。

```bash
python3 repro_n01.py --out "$(mktemp -d)"
```

**验证依据**　[N01](../evidence/N01.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `N01.patch`。

[应用清单](../series/N01.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [N01.patch](../patches/N01.patch) SHA-256 `48794e90a31af2ca389eed2cf0611ba22c2d8a75204fda6b4a47df510d74e6b3`

仅更新已有 PR #1646。

</details>
