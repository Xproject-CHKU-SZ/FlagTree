# [XPU] 在布局分配和循环切片时同步索引、初值与循环状态

> PR 待复核，暂缓提交。suite3 离线编译或 IR 24/24。loops 21/21，pool 16/16。同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/loops/receipt.json)

**修改**

- 在合法化时等价折叠单元素范围，按目标秩重建索引。
- 按实际插入轴和切片后的形状重建升维与关联布局。
- 只在目标使用点重建去掉单维的索引，不改变其他使用者。
- 按实际使用片段重建常量，保留原值供未切片的使用者读取。
- 同步映射循环初值、区域参数和结果，确保定义支配使用点。
- 按实际使用点同步切分初值、循环状态和合并结果。
- 同步切分循环状态、条件和退出值，保持原始布尔语义。
- 统一切分循环参数、条件转交的值和退出结果。

**问题与影响**

- `Legalize.cpp`　退化维度的单元素范围在广播后保留了错误形状。三维 bias、mask 和 Softmax 的索引相加出现类型冲突。
- `UnrollControl.cpp`　展开后继续沿用切片前的来源维度和布局。三维索引升维、广播发生形状冲突。
- `TritonToTritonXPUPass.cpp`　共享行号或布尔掩码被直接 reshape，原布局仍被另一使用点依赖。二维加载与一维写回并存时编译失败。
- `UnrollControl.cpp`　循环展开缩小使用者后仍复用原宽度的常量。16×32 的 Welford 在编译期类型检查失败。
- `UnrollControl.cpp`　展开循环后值映射跨越了有效支配范围。32×64 分块在 SSA 校验阶段被拒绝。
- `UnrollControl.cpp`　同一循环中均值、中心平方和和计数按不同宽度切片。后续 Welford 合并时参数形状不同。
- `UnrollControl.cpp`　循环携带的布尔累加器未随区域内的值一起缩小。isinf 与 any 组合在大分块编译失败，被迫回退。
- `UnrollControl.cpp`　while 内部值已切片，条件和循环参数仍用整宽张量。bucketize 无法通过类型检查。

**原稿验证记录**

- 三维单轴索引编译 0/12 → 12/12。
- 原版 reshape 变体编译失败 16/16。循环与索引修订后，短输入实卡 8/8，长输入只生成二进制 8/8。无 reshape 的原版对照分别为 8/8 和 8/8。
- 带条件的归约与共享索引编译 0/12 → 12/12。
- 同一组循环与保护区用例 3/6 → 6/6。
- 同一组循环与保护区用例 5/15 → 15/15。

前两组索引和 Welford 检查只编译。循环状态与保护区另做设备验证。已有窄块与扫描完整修订时，仅补其余循环改动，避免重复修改 UnrollControl.cpp。合成用例不能替代完整模型。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译检查和 P800 设备回归分别计分

<details>
<summary>验证步骤</summary>

解压 `loops-repro.zip` 后在两版构建中分别运行。



```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py test_xpu_region_tiles.py
python3 -m pytest -q test_masked_pool.py test_pool_without_reshape.py
```

**验证依据**　[M31](../evidence/M31.json)、[M141](../evidence/M141.json)、[M169](../evidence/M169.json)、[M103](../evidence/M103.json)、[M119](../evidence/M119.json)、[M140](../evidence/M140.json)、[M32](../evidence/M32.json)、[M135](../evidence/M135.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `loops.patch`。

[应用清单](../series/loops.series)　·　[原稿对照顺序](../series/loops.series)　·　[其他基线与兼容关系](../compatibility.md)

- [loops.patch](../patches/loops.patch) SHA-256 `a486ece9babce40808611b283aa9d57a20e0a8d79892b5693859a940ea56abdc`

</details>
