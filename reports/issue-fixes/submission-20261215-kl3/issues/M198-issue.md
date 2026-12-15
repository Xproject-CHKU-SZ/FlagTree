# [XPU] 同址加载合并使旋转后的 K 全零

**错误定位**　`MemoryCache.cpp`　仅凭相同地址复用不同谓词和回填值的读取。

**影响**　Nomic 的 FP16 旋转位置编码错误复用了先前的结果。

**修复建议**　核对掩码、回填、类型和搬运属性，只在中间无写入冲突时复用。

**对照结果**　缓存变换中等价与非等价读取 20/78 → 78/78。仅改缓存后带掩码的设备读写 0/12 → 0/12。与短行、扫描和跨列搬运改动合用后为 12/12。

只承诺修正缓存复用判定。实卡读写通过的是合用修订，短行 Softmax 仍有失败。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `M198-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_cache_pass.py
python3 -m pytest -q test_row_loads.py -k predicated
```

</details>
