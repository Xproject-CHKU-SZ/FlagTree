# KL3 组合回归的复现方法

使用本批整合补丁编译 XPU Release，选择 Python 3.10 环境。先确认实际导入的 triton、libtriton.so、XPU 设备库和 jit.py 属于同一构建。散列与版本见 [回执摘要](../results.json)。在隔离的工作目录中使用空编译缓存，各版本和各组分开运行。

运行以下各组前，显式设置 `export FLAGTREE_BACKEND=xpu`。本次实卡包继承了原环境的后端标记，省略该变量时离线探测无法激活 XPU 驱动。[新旧包的文件核验](../equivalence.json) 包含该项差异。

## #2044

在本目录的 `2044` 子目录执行。第一条测试仅做主机编译。在主机检查成功、P800 独占且原生自检正常后，执行后两条。请勿在旧故障基线上重放设备测试。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_row_window.py
python3 -m pytest -q test_pitched_row_softmax.py
python3 -m pytest -q -s test_rows_observed.py
```

依次核对 6 个写入窗口、24 个物理行距和 24 个原地写回。行距输出使用 FP32。原地测试对 FP16、BF16 另用相同输入观测写回前的 FP32 值，主机舍入后须与公开输出逐位相同。基线反例仅做主机编译。

## #2046 与 #1998

在 `2046` 子目录运行。`warm.py` 用于无设备主机对照，启用只编译的目标。请在当前构建的独立目录中运行，结果写入 `results.json`。该副本仅增加独立环境缺少项目日志模块时的路径导入兼容。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
TRITON_LIB="$(python3 -c 'from triton._C import libtriton as lib; print(lib.__file__)')" CUDA_VISIBLE_DEVICES='' XPU_VISIBLE_DEVICES='' python3 warm.py
```

以下为 P800 路径。每个组合重复发射 4 次，`test_bounds.py` 会在当前目录追加 `extra.json`，需从独立空目录开始。请使用已通过健康检查的整合版。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_callable_grid_cache.py test_jit.py::test_callable_grid_reuses_resolved_dimensions
python3 -m pytest -q test_bounds.py
```

网格套件含 7 项。边界回归采用 FP16、BF16、FP32 和 16、32、64、128 四种宽度。每次核对源张量、输出、头尾保护区，并确认重复使用同一网格不会新增缓存项。

## 类型扩展

下表列出其他补测目录。各项单独启用空缓存，命令在相应的编号子目录执行。仅运行已经合并的 KL3 包。实际测试使用受控的卡租约和每组前后原生自检，发现设备异常应停止。

| PR | pytest 命令 | 覆盖 |
|---|---|---|
| #1997 | `python3 -m pytest -q test_integer.py` | INT32 描述符零填充 |
| #2008 | `python3 -m pytest -q test_integer.py` | INT8 至 INT64 的长入口名 |
| #2034 | `python3 -m pytest -q test_integer.py` | INT32 目标选择和边界 |
| #2037 | `python3 -m pytest -q test_tutorial_low.py` | 低精度存储的 LayerNorm 前向 |
| #2016、#2021、#2036、#2038 | `python3 -m pytest -q test_promoted.py` | 从指定低精度输入升至 FP32 的数学运算 |

其他主套件的复现附件、命令和适用范围保留在相应 PR 正文。历史包内的截图与计时均对应当时版本。
