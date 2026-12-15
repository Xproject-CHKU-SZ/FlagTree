# [XPU] 同址加载可能复用不同掩码或回填值

> Issue 保留，关联 PR 待复核。新组合的 12/12 只代表生成二进制。尚未上卡。 [独立回执](../evidence/pr-verification/M198/receipt.json)

**错误定位**　`MemoryCache.cpp`　仅凭相同地址复用不同谓词和回填值的读取。

**影响**　Nomic 的 FP16 旋转位置编码错误复用了先前的结果。

**修复建议**　核对掩码、回填、类型和搬运属性，只在中间无写入冲突时复用。

**对照结果**　基线缓存变换 20/78。独立补丁和最终 row-values 组合各为变换 78/78、二进制生成 12/12。历史单改缓存读写 0/12，旧组合 12/12。缺最终独立版及新组合的实卡读写。

新组合的两类离线结果见 [组合回执](../evidence/remaining/row-values/receipt.json)。旧 CombinedRows 使用 Short197 和修订展开前的 D05，不能代替当前组合或独立版。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 离线变换与 P800 KL3 读写分列

<details>
<summary>复现步骤</summary>

解压 `M198-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_cache_pass.py
python3 -m pytest -q test_row_loads.py -k predicated_binary
# 下项尚未执行，须先取得健康 P800 租约并做前后自检
python3 -m pytest -q test_row_loads.py -k predicated_values
```

**验证依据**　[M198](../evidence/M198.json)　·　[分项记录](../results.csv)

</details>
