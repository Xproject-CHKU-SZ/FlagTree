# KL3 组合回归的复现方法

使用本批整合补丁编译 XPU Release，选择 Python 3.10 环境。先确认实际导入的 triton、libtriton.so、XPU 设备库和 jit.py 属于同一构建。散列与版本见 [回执摘要](../results.json)。在隔离的工作目录中使用空编译缓存，各版本和各组分开运行。

使用本次 [运行环境](../runtime.json) 中指定的 9 月版 XPyTorch。Python 启动前设置 `export XMLIR_LAYER_NORM_ALIGN_GPU=1`，并显式设置 `export FLAGTREE_BACKEND=xpu`。本次实卡包继承了原环境的后端标记，省略该变量时离线探测无法激活 XPU 驱动。[新旧包的文件核验](../equivalence.json) 包含该项差异。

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

## 两项诊断

在 `1997` 中运行 `python3 -m pytest -q test_diagnostic_1997.py`，分开统计有效区、填充区和保护区。修订前的故障结果见 [首次实测](../before-fix.json)。在 `2037` 中运行 `python3 -m pytest -q test_diagnostic_2037.py`，比较相同输入的 CPU FP64、P800 eager FP32、编译前向和统计量互换。两条命令均从各自的全新目录开始，会把每组统计追加到 `extra.json`。

## #2037 的原始输入对照

在 `2037` 目录使用 Python 3.10。`SDK_BUNDLE` 指向含有 `torch_xmlir` 和 `xpytorch_import_hook.py` 的项目隔离目录，`PACKAGE_ROOT` 指向含有本轮 `triton` 的部署目录。先按共享队列分配单卡，`XPU_VISIBLE_DEVICES` 和 `CUDA_VISIBLE_DEVICES` 均设为该卡号。启动脚本会分别创建临时目录，仅修改子进程环境。

```bash
python3 -B run_layernorm.py --check
python3 -B run_layernorm.py --sdk "$SDK_BUNDLE" --package "$PACKAGE_ROOT"
python3 -B run_layernorm.py --sdk "$SDK_BUNDLE" --package "$PACKAGE_ROOT" --control
```

第一条只校验输入。第二条按 [profile.json](2037/profile.json) 核验 SDK 和编译库，在启动时开启对齐，预期 4/4。最后一条仅作反例，移除该开关，预期 4 个 eager 断言失败并返回非零。两次都使用相同的 `tutorial.py` 和 `test_tutorial_low.py`。3 月的旧库缺少对应支持，只设置开关不足以复现本轮环境。独立原生复算的代码见 [eager_only.py](2037/eager_only.py)。上卡回执来自共享队列的执行器，便携启动脚本在本地核对了输入和环境选择。

## 低精度和长输入实机补测

[25 项实测与执行方法](../physical.md) · [各组文件与节点](physical/plan.json)
