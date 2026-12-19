关联 Issue　#1992

主机张量描述符在编译和发射时展开成不同的参数序列。直接 `load`、`store` 和嵌套参数因此可能无法发射，带步幅的边界读写也可能得到错误结果。

## 修改内容

- `compiler.py` 仅在 KL3 非 TLE 内核使用主机描述符时启用指针改写，并用 `expanded_descriptors` 标记展开后的签名。
- `KL3Storage.cpp` 标记描述符读写，保留单行复制的元素顺序和存储类型，并为受掩码保护的读取补齐越界值。SDNN 路径对 INT32 描述符读取显式选择填充值，防止短读后宽写将未初始化的尾部复制到输出。
- `driver.py` 根据展开标记传递基址、形状与步幅，按内核签名组织实际参数。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `1c67e2828`](https://github.com/f-zhaoweiming/FlagTree/commit/1c67e2828ccfa3eab3358059d7705914819bd524)。

- 描述符离线编译由 0/6 提升到 6/6。本轮直接在官方基线上应用独立补丁。
- 实卡发射和写回通过 40/40，覆盖 FP16、BF16、FP32、边界访问、单行复制和含 INT32 的嵌套参数。

原独立补丁的 40 项覆盖嵌套 INT32 参数，独立 INT32 零填充的新增测试见下文。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 40/40 通过。主机 6/6 通过。

原版的 INT32 补测在开启 SDNN 时失败。源宽 109 和 1、目标宽 128 的两组分别有 304 和 2,032 个填充值不符。显式补零后，原补测开启及关闭 SDNN 均通过，三组宽度、行距及偏移的有效区、填充区与保护区均无错误。交付版 `test_xpu_coverage.py` 另行直接运行 42/42，其中包含原套件，不能相加。

## 复现方法

新增 INT32 用例在交付树根目录运行 `python3 -m pytest -q python/test/unit/runtime/test_xpu_coverage.py`。下列历史附件仅覆盖修改前的用例。

[U38-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U38-repro.zip)

在 `U38-repro.zip` 解压目录中分别加载基线和候选 XPU 构建，每版使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U38` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![主机描述符展开与发射参数的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U38.png)

</details>
