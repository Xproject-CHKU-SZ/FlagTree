关联 Issue　#2025、#2026、#2027、#2028、#2029、#2030、#2031、#2032。这 8 个问题共用同一组测试。

分块后继续复用整宽索引、常量或累加器，会让广播与循环参数的形状不一致。Welford 的分支还可能引用仅在另一分支中定义的值，导致 SSA 支配关系校验失败。

## 修改内容

- `Legalize.cpp` 将长度为 1 的索引范围折叠为保留原起点的常量。`TritonToTritonXPUPass.cpp` 在去掉单元素维度前检查使用关系，为需要不同秩的使用点分别构造索引。
- `UnrollControl.cpp` 按当前切片的类型重建常量和归约初值，保留共享来源，并限制跨分支的状态替换。
- 对含 `scf.while` 或嵌套整块 DMA 的区域保留整宽执行，避免仅缩小循环体而让条件、参数或传输范围保持原宽。

与 #2035 在同一转换入口添加逻辑。此处的单元素维度折叠仅用于 KL3 非 TLE 路径。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `f8670b42d`](https://github.com/f-zhaoweiming/FlagTree/commit/f8670b42d4219dcd790c02b6e97ba8caa842cdd7)。

- 8 个关联问题共用一组回归。主机测试从 0/24 提升到 24/24，设备环境中的测试从 24/53 提升到 53/53。
- 53 项中有 21 项循环状态及整块传输测试。两种掩码池化写法各有 8 项短输入结果核对和 8 项长输入编译预热。

该次历史验证的池化仅核对短输入的 FP32 结果和保护区，INT64 掩码是输入。长输入仅验证编译。未据此判定低精度池化或 INT64 输出通过。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 53/53 通过。主机 24/24 通过。

53 项中有 16 项长输入编译预热。短输入池化按 FP32 结果和保护区核对。

2026 年 12 月 18 日在同一整合版上继续发射原 16 项长输入，两种索引写法和两种分块全部通过。另用 FP16、BF16 短输入补测 8/8。两路 FP32 加权和与计数对照同输入 P800 eager FP32 和 CPU FP64，147,456 个加权和均在阈值内，计数精确相等，未改写输入和保护区。

## 复现方法

[loops-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/loops-repro.zip)

分别在基线和候选构建中运行同一组测试，将循环状态用例与两种池化写法分开核对。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py test_xpu_region_tiles.py
python3 -m pytest -q test_masked_pool.py test_pool_without_reshape.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `loops` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![布局分配与循环状态切片的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/loops.png)

</details>
