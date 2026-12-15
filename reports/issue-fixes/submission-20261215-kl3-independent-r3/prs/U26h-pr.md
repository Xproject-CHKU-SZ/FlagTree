# [XPU] 同步私有 LM 写入的谓词布局并逐元素保护写回

> 关联 PR 通过。先取 U26e 的 LM 64 字节对齐，已有完整 U26e 则跳过对齐片。 基线 select 编译 6/6、掩码写 0/6。完整 U26e 已过按轴归约 138/138。对齐增量配原 U26h 实卡 10/12。 U26h 转换写谓词并逐元素保护，单片编译 12/12、实卡 4/12。R3 增补 U26i，保持按列选择的 BF16 通道顺序，同步复制前排空私有 LM 写入。 编译 12/12。实卡原用例 12/12、行诊断 20/20、尾部边界 24/24。另有连续换输入 8/8 组，每组 20 次。输入与保护区均正确。 [R3 回执](../evidence/dependencies/claims/U26h/receipt.json)

| 验收项 | 核对记录 |
|---|---|
| 最小前置与配套 | 先取 U26e 的 LM 64 字节对齐，已有完整 U26e 则跳过对齐片 |
| 前置结果 | 基线 select 编译 6/6、掩码写 0/6。完整 U26e 已过按轴归约 138/138。对齐增量配原 U26h 实卡 10/12。 |
| 本片贡献 | U26h 转换写谓词并逐元素保护，单片编译 12/12、实卡 4/12。R3 增补 U26i，保持按列选择的 BF16 通道顺序，同步复制前排空私有 LM 写入。 |
| 组合结果 | 编译 12/12。实卡原用例 12/12、行诊断 20/20、尾部边界 24/24。另有连续换输入 8/8 组，每组 20 次。输入与保护区均正确。 |

从官方基线 `c4133920e` 按 [U26e-lm64 → U26h → U26h-ordered-select → U26h-sync-lm](../series/r3-sync.series) 应用。目标树 `4b16e17dab153d288fbb06e8b5490a58f98df55c`。

移除对齐、选择顺序或同步后原套件分别为 4/12、10/12、11/12。完整 U26e 代替对齐片时树为 47d65e3faa2e，独立通过 56/56。原 U26h 单片仍不通过。早期超时探针未计入验收。

**实测与对照**　[r3sync-verified](../evidence/dependencies/r3sync-verified/receipt.json) · [r3sync-stability](../evidence/dependencies/r3sync-stability/receipt.json) · [U26h-device](../evidence/closeout/main/U26h-device/receipt.json) · [U26h-rowtrace](../evidence/dependencies/U26h-rowtrace/receipt.json) · [r3copy-tile](../evidence/dependencies/r3copy-tile/receipt.json) · [r3fonly-tile](../evidence/dependencies/r3fonly-tile/receipt.json) · [r3tle-tile](../evidence/dependencies/r3tle-tile/receipt.json) · [r3align-tile](../evidence/dependencies/r3align-tile/receipt.json) · [r3align-rowtrace](../evidence/dependencies/r3align-rowtrace/receipt.json) · [r3sel-tile](../evidence/dependencies/r3sel-tile/receipt.json) · [r3fixed-verified](../evidence/dependencies/r3fixed-verified/receipt.json) · [r3ordered-verified](../evidence/dependencies/r3ordered-verified/receipt.json) · [r3syncall-verified](../evidence/dependencies/r3syncall-verified/receipt.json) · [r3nopad-tile](../evidence/dependencies/r3nopad-tile/receipt.json) · [r3nomask-tile](../evidence/dependencies/r3nomask-tile/receipt.json) · [cases.xml](../evidence/dependencies/isolation/r3sync/cases.xml) · [cases.xml](../evidence/dependencies/isolation/r3syncall/cases.xml) · [tile-fingerprints.json](../evidence/dependencies/isolation/tile-fingerprints.json) · [observation.json](../evidence/dependencies/incident/observation.json) · [STOP.json](../evidence/dependencies/incident/STOP.json) · [U26h](../evidence/pr-verification/U26h/receipt.json)

## U26h 与 U26i

**位置**　TLECoreTiling.cpp、Vectorize.cpp、LoadStoreOpToLLVM.cpp。测试采用 8 行、宽 128 / 256 / 512，覆盖 FP16 和 BF16。

**编译问题 U26h**　写入值和指针分块后，谓词仍沿用旧布局，tt.store 校验失败。转换谓词并逐元素保护后，两种写法都能编译。[原始编译](../evidence/remaining/base/guardstore/cases.xml) · [单片编译](../evidence/pr-verification/U26h/guardstore/cases.xml)

**实卡问题 U26i**　先写哨兵再整块复制时，行和可能包含旧值。复用 U26e 的私有 LM 64 字节对齐。在有按通道索引选择的路径保留 BF16 加载顺序，即使归约结果直接写回全局内存。仅在同步的全局至私有 LM 复制前加入写屏障，共享和异步路径保持原样。屏障的性能影响未测。

**验证步骤**　按上方顺序从官方基线独立构建 XPU Release。若已有 U26e，改用[完整 U26e 序列](../series/r3-syncall.series)。解压[原用例与新增诊断](../repro/U26h-r3-repro.zip)。取得空闲 P800 租约并通过原生自检后，在对应构建中运行。完成后再次自检并释放租约。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_local_store.py -k test_binary
python3 -m pytest -q test_local_store.py test_tile_rows.py test_edges.py -k 'not test_binary'
python3 -m pytest -q test_repeat_rows.py
~~~

原用例保留两端各 4 个哨兵。新增用例保留两端各 32 个哨兵，并检查原输入、每行和、尾部 1、5、13 列。详见[逐项对照与中断现场](../dependencies.md)。此结论不外推至 U26a。

**补丁顺序与指纹**　第一片为 U26e 的前置增量，后三片合为本 PR。

- [U26e-lm64.patch](../patches/U26e-lm64.patch) SHA-256 `7a4c9e048330443d2a74206d6e93259cc4994b71edcd18c90b7277e500c1d815`
- [U26h.patch](../patches/U26h.patch) SHA-256 `90220526a514ba937a8bedecd9371594f28f24f0c36d30509d8f922979d58f90`
- [U26h-ordered-select.patch](../patches/U26h-ordered-select.patch) SHA-256 `423c00800d7771222c19a011cacd62f809da0b5ab3aa49425cebfb156d942b28`
- [U26h-sync-lm.patch](../patches/U26h-sync-lm.patch) SHA-256 `a95d7377b7218ea3b9c115e0b25be3cff92365e695648daecc548519ddef5744`
