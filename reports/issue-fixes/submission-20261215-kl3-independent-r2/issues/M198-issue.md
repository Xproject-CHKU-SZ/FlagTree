# [XPU] 同址加载可能复用不同掩码或回填值

> 关联 PR 待复核。单补丁缓存变换 78/78、二进制生成 12/12，实卡读写 0/12。单用 M128 变换 20/78、读写 3/12。最小通过顺序 M128 → M198 和最终 row-values 四补丁各为 78/78、12/12、12/12。单补丁仍失败，PR 暂缓。 [逐 PR 回执](../evidence/pr-verification/M198/receipt.json)

**错误定位**　`MemoryCache.cpp`　仅凭相同地址复用不同谓词和回填值的读取。

**影响**　Nomic 的 FP16 旋转位置编码错误复用了先前的结果。

**修复建议**　核对掩码、回填、类型和搬运属性，只在中间无写入冲突时复用。

**对照结果**　单补丁缓存变换 78/78、二进制生成 12/12，实卡读写 0/12。单用 M128 变换 20/78、读写 3/12。最小通过顺序 M128 → M198 和最终 row-values 四补丁各为 78/78、12/12、12/12。单补丁仍失败，PR 暂缓。

[最小前置及四组对照](../M198.md) · [逐项回执](../evidence/remaining/M198.json)

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 离线变换与 P800 KL3 读写分列

<details>
<summary>复现步骤</summary>

解压 `M198-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_cache_pass.py
python3 -m pytest -q test_row_loads.py -k predicated_binary
# 仅在健康、已租用的 P800 上执行
python3 -m pytest -q test_row_loads.py -k predicated_values
```

**验证依据**　[M198](../evidence/M198.json)　·　[分项记录](../results.csv)

</details>
