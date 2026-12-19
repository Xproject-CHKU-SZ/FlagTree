关联 Issue　#2045

XPU 在网格回调求值前就构造了缓存键。每次创建一个新回调，即使它返回相同维度，也会增加缓存项，预热后仍可能重复编译。

## 修改内容

- 在 XPU 的 jit.py 中先绑定实参和默认值，再求值一次网格回调。将维度转为元组，供缓存和实际发射共用。
- 回调绕过按对象保存的快捷启动路径。测试核对等值网格复用、尺寸改变后重新编译及回调对象释放。

## 验证结果

历史对照使用基线 `310295e32`。在原补丁的实卡回归中，网格缓存测试从 0/7 提升至 7/7。另查出宽 32 时两种网格都可能多写 32 项。

短块保护区写入依赖 #1998 的 DMA 边界检查，不能仅归因于缓存修改。计时只代表当前配置下的同步启动耗时。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 32/32 通过。主机 1/1 通过。另有 2 项补测通过，包含重复覆盖时单独计数。

首轮离线对照中等值回调复用静态网格缓存从 0/12 提升到 12/12。实卡网格套件 7/7，另 25 次同步启动的中位耗时为 45.08 µs。与 #1998 组合的 24 种配置各发射 4 次，结果、缓存及前后保护区全部通过。

## 复现方法

以下命令在整合版源码根目录运行。旧附件保留原缓存套件，未包含最新组合保护区结果。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q third_party/xpu/python/test/unit/runtime/test_jit.py::test_callable_grid_reuses_resolved_dimensions
```

**离线复现材料**　[D03-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/repro/D03-repro.zip) · [分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/results.csv) · [文件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/SHA256SUMS)

<details>
<summary>历史基线与原补丁的验证截图</summary>

![D03 回归结果](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/screenshots/D03.png)

</details>
