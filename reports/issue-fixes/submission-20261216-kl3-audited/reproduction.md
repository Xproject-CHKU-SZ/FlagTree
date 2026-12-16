# 复现命令

各条目按 [补丁清单](pr-patches.csv) 选择 XPU Release 构建。基线为 `c4133920ea8851ec60f756f3c8b2a75425b7c778`，Python 3.10，LLVM 22，XTDK 19。每个附件解压到独立目录，每次切换构建使用新缓存。P800 KL3 运行前确认空闲、预留与原生自检，运行后自检并释放。离线项无需实卡。

[按稿件筛选并复制命令](index.html)

<a id="run-1"></a>

## [D03 Issue](issues/D03-issue.md)、[D03 PR](prs/D03-pr.md)

[D03-repro.zip](repro/D03-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
python3 -m pytest -q test_xpu_callable_grid_cache.py
python3 -m pytest -q test_jit.py::test_callable_grid_reuses_resolved_dimensions
```\n\n修订版输出应满足以下条件。8 条记录的 `cache_size` 均为 1，元组和回调解析到相同网格。脚本退出后仍需检查这些字段。

<a id="run-2"></a>

## [M09 Issue](issues/M09-issue.md)、[M09 PR](prs/M09-pr.md)

[M09-repro.zip](repro/M09-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `M09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```\n\n修订版输出应满足以下条件。3 条记录均有 `mismatches` 字段且为 0。脚本退出后仍需检查这些字段。

<a id="run-3"></a>

## [M103 Issue](issues/M103-issue.md)

[loops-repro.zip](repro/loops-repro.zip) · [empty-cores-repro.zip](repro/empty-cores-repro.zip)

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py
```

另在包含循环展开修订的 D05 组合解压 `empty-cores-repro.zip` 复核分支与空核。

```bash
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

<a id="run-4"></a>

## [M119 Issue](issues/M119-issue.md)、[M140 Issue](issues/M140-issue.md)、[M141 Issue](issues/M141-issue.md)、[M31 Issue](issues/M31-issue.md)

[loops-repro.zip](repro/loops-repro.zip)

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py
```

<a id="run-5"></a>

## [M124 Issue](issues/M124-issue.md)、[M124 PR](prs/M124-pr.md)

[M124-repro.zip](repro/M124-repro.zip)

解压 `M124-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_row_window.py
# 仅在修订版通过行窗口离线检查后运行
python3 -m pytest -q test_pitched_row_softmax.py
``` 

公开包提供合成对照。归档 Jina 的模型 IR 与历史运行镜像不随包分发。

<a id="run-6"></a>

## [M128 Issue](issues/M128-issue.md)、[M128 PR](prs/M128-pr.md)

[M128-repro.zip](repro/M128-repro.zip)

解压 `M128-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_dma_unknown_row_pitch.py test_gm_masked_reduction.py test_predicate_dma.py
python3 -m pytest -q test_xpu_masked_dma.py
```

<a id="run-7"></a>

## [M135 Issue](issues/M135-issue.md)、[M32 Issue](issues/M32-issue.md)

[loops-repro.zip](repro/loops-repro.zip)

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_region_tiles.py
```

<a id="run-8"></a>

## [M139 Issue](issues/M139-issue.md)、[M139 PR](prs/M139-pr.md)

[M139-repro.zip](repro/M139-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `M139-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_scalar_erf.py
```

配对计时可用 `python3 replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json`，前两个参数分别传入原版和候选版的设备库路径。

<a id="run-9"></a>

## [M158 Issue](issues/M158-issue.md)

[pool-repro.zip](repro/pool-repro.zip)

使用 all-MiniLM-L6-v2 修订 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 的原评测批次，在池化计时钩子读取实际输入和两个求和结果，逐个比较 XBLOCK=1、8、32、128。附件内的 MiniLM.md 说明原图环境和复核范围。附件只保存结果，无法重放模型输入。下列 pytest 仅为独立阴性对照。

解压 `pool-repro.zip`。首个 Python 命令只校验 5 份历史结果，无需设备。最后的 pytest 才需要已预留并通过原生自检的 P800。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 check_minilm.py
python3 -m pytest -q test_pool_without_reshape.py
```

<a id="run-10"></a>

## [M168 Issue](issues/M168-issue.md)、[M168 PR](prs/M168-pr.md)

[M168-repro.zip](repro/M168-repro.zip)

解压 `M168-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_ir_retry.py
```

<a id="run-11"></a>

## [M169 Issue](issues/M169-issue.md)

[loops-repro.zip](repro/loops-repro.zip)

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_pool.py
python3 -m pytest -q test_pool_without_reshape.py
```

<a id="run-12"></a>

## [M171 Issue](issues/M171-issue.md)、[U39 Issue](issues/U39-issue.md)、[U44 Issue](issues/U44-issue.md)

[words-r3-repro.zip](repro/words-r3-repro.zip)

解压 `words-r3-repro.zip`。首行 pytest 检查编译和位型，第二行检查实卡重解释与保护区，最后检查正负零。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_tensor_bitcast.py test_kl3_elementwise_words.py -k "tensor_bitcast or sign_word_exact"
python3 -m pytest -q test_reinterpret.py
python3 -m pytest -q test_xpu_signed_constant.py
~~~

<a id="run-13"></a>

## [M172 Issue](issues/M172-issue.md)、[M173 Issue](issues/M173-issue.md)、[M180 Issue](issues/M180-issue.md)、[U40 Issue](issues/U40-issue.md)、[U42 Issue](issues/U42-issue.md)、[rounding PR](prs/rounding-pr.md)

[rounding-r3-repro.zip](repro/rounding-r3-repro.zip)

解压 `rounding-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py test_xpu_signed_constant.py
```

<a id="run-14"></a>

## [M174 Issue](issues/M174-issue.md)、[M192 Issue](issues/M192-issue.md)、[M193 Issue](issues/M193-issue.md)、[M174 PR](prs/M174-pr.md)

[M174-repro.zip](repro/M174-repro.zip)

解压 `M174-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_math_overloads.py
# 仅在候选数学库构建上运行
python3 -m pytest -q test_kl3_tanh_saturation.py
# 本项使用按当前目标选择设备库的构建
python3 -m pytest -q test_raw_target_tanh.py
```

<a id="run-15"></a>

## [M175 Issue](issues/M175-issue.md)、[M175 PR](prs/M175-pr.md)

[M175-repro.zip](repro/M175-repro.zip) · [empty-cores-repro.zip](repro/empty-cores-repro.zip)

解压 `M175-repro.zip`，复用同一批实际操作数。诊断会保存计数、输出及哨兵差异到 `extra.json`。原版的失败是预期结果。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_d05_moments.py
```

另解压 `empty-cores-repro.zip`，在对应目录运行独立空核测试。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

<a id="run-16"></a>

## [M176 Issue](issues/M176-issue.md)

[sdnn-r3-repro.zip](repro/sdnn-r3-repro.zip)

解压 `sdnn-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_rows.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k affine_row_tiles
```

<a id="run-17"></a>

## [M179 Issue](issues/M179-issue.md)

[sdnn-r3-repro.zip](repro/sdnn-r3-repro.zip)

解压 `sdnn-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_event_order.py
```

<a id="run-18"></a>

## [M188 Issue](issues/M188-issue.md)、[M188 PR](prs/M188-pr.md)

[sdnn-repro.zip](repro/sdnn-repro.zip)

解压 `sdnn-repro.zip`。将 `FLAGTREE_SRC` 设为已应用对象复制与 ABI 修复、已安装匹配 SDNN 预编译对象的可信 FlagTree 源码根目录。Linux 主机需 CMake 3.20+、Ninja、nm 和 C++ 编译器，可用 `CMAKE`、`NINJA`、`NM`、`CXX` 指定工具路径。无需设备。

~~~bash
python3 check_m188.py --src "$FLAGTREE_SRC"
~~~

检查新增、未变化和旧时间戳替换三种复制行为。配置应接受真实对象与按值传参的样例，拒绝旧引用和损坏样例。预期复制 3/3、ABI 4/4。脚本在临时目录生成两份小型 C++ 对照对象。

另做 P800 整数回归时使用包含 INT64 搬运拆分修复的构建。此处的 84 项不计入主机 7 项。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_int_dma.py
~~~

<a id="run-19"></a>

## [M189 Issue](issues/M189-issue.md)、[M189 PR](prs/M189-pr.md)

[M189-repro.zip](repro/M189-repro.zip)

在官方基线 `c4133920e` 和应用 `M189.patch` 后的源码上分别使用全新的 XPU Release 构建目录。下列命令检查分析目标的 TableGen 依赖，随后冷编译并链接。基线竞态不保证每次都出现。

在新配置的 XPU 构建目录，将 `BUILD_DIR` 设为该目录后检查依赖并重新构建。

```bash
ninja -C "$BUILD_DIR" -t query cmake_object_order_depends_target_obj.TritonXPUAnalysis
ninja -C "$BUILD_DIR" TritonXPUAnalysis
ninja -C "$BUILD_DIR" triton
```

修订后应可查到核心和 GPU 生成目标的依赖。检查分析目标的 10 个对象、完整链接及运行库加载。无需设备。

<a id="run-20"></a>

## [M190 Issue](issues/M190-issue.md)

[sdnn-r3-repro.zip](repro/sdnn-r3-repro.zip)

解压 `sdnn-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_int_dma.py
```

<a id="run-21"></a>

## [M194 Issue](issues/M194-issue.md)、[M194 PR](prs/M194-pr.md)

[M194-repro.zip](repro/M194-repro.zip)

解压 `M194-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_raw_target_tanh.py
```

只修设备库选择时可链接并执行，三种精度的逐位检查均失败。逐位 3/3 来自同时含向量 tanh 修复的构建。

<a id="run-22"></a>

## [M197 Issue](issues/M197-issue.md)、[M197 PR](prs/M197-pr.md)

[M197-repro.zip](repro/M197-repro.zip)

解压 `M197-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_short_rows.py
python3 -m pytest -q test_row_loads.py -k short_row
python3 -m pytest -q test_short_probe.py
python3 check_trace.py
```

<a id="run-23"></a>

## [M198 Issue](issues/M198-issue.md)、[M198 PR](prs/M198-pr.md)

[M198-repro.zip](repro/M198-repro.zip)

解压 `M198-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_cache_pass.py
python3 -m pytest -q test_row_loads.py -k predicated_binary
# 实卡 12/12 对照使用同时含跨行 DMA 和逐列回填修复的构建。单改缓存判定时为 0/12
python3 -m pytest -q test_row_loads.py -k predicated_values
```

<a id="run-24"></a>

## [M202 Issue](issues/M202-issue.md)、[M203 Issue](issues/M203-issue.md)、[M202 PR](prs/M202-pr.md)

[M202-repro.zip](repro/M202-repro.zip)

解压 `M202-repro.zip`。第一条测试在主机解释器上执行，检查 21 项位型及舍入。后两条使用 P800 存储，算术仍由解释器执行。FP32 直接上传，FP64 按字节传入后恢复视图，各检查两种目标类型。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
TRITON_INTERPRET=1 python3 -m pytest -q test_interpreter_bits.py
# 以下两项仅在已预留、原生自检通过的 P800 上执行
TRITON_INTERPRET=1 python3 -m pytest -q test_backed_stores.py -k float32
TRITON_INTERPRET=1 python3 -m pytest -q test_fp64_bytes.py
~~~

历史输入对照可单独运行 `TRITON_INTERPRET=1 python3 -m pytest -q test_backed_stores.py -k float64`。直接上传会把 FP64 降为 FP32，原有两项在输入断言失败。该对照不计入字节上传结果。

<a id="run-25"></a>

## [M68 Issue](issues/M68-issue.md)、[M68 PR](prs/M68-pr.md)

[M68-repro.zip](repro/M68-repro.zip)

解压 `M68-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_pipeline_contracts.py -k short_row_distribution
# 仅在修订版编译检查通过、已预留且原生自检通过的 P800 上执行
python3 -m pytest -q test_short_device.py
```

<a id="run-26"></a>

## [U05 Issue](issues/U05-issue.md)、[U05 PR](prs/U05-pr.md)

[U05-repro.zip](repro/U05-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U05-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_tanh_saturation.py
```

<a id="run-27"></a>

## [U06 Issue](issues/U06-issue.md)

[U06-repro.zip](repro/U06-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U06-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

<a id="run-28"></a>

## [U08a Issue](issues/U08a-issue.md)、[U08a PR](prs/U08a-pr.md)

[U08a-repro.zip](repro/U08a-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```\n\n修订版输出应满足以下条件。`original[0].passed` 为真，`alternate.bad` 为 0。脚本退出后仍需检查这些字段。

<a id="run-29"></a>

## [U12 Issue](issues/U12-issue.md)、[U12 PR](prs/U12-pr.md)

[U12-repro.zip](repro/U12-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```\n\n修订版输出应满足以下条件。两条记录中的 `sum` 均为 561。脚本退出后仍需检查这些字段。

<a id="run-30"></a>

## [U13 Issue](issues/U13-issue.md)、[U13 PR](prs/U13-pr.md)

[U13-repro.zip](repro/U13-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U13-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

<a id="run-31"></a>

## [U14 Issue](issues/U14-issue.md)、[U14 PR](prs/U14-pr.md)

[U14-repro.zip](repro/U14-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U14-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

<a id="run-32"></a>

## [U19 Issue](issues/U19-issue.md)、[U19 PR](prs/U19-pr.md)

[U19-repro.zip](repro/U19-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U19-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python3 repro.py
```

```bash
python3 -m pytest -q test_dense_activation.py
```\n\n修订版输出应满足以下条件。`max_abs` 不超过 0.0003，`samples_us` 中每条路径至少有 16 次采样。耗时单独比较。脚本退出后仍需检查这些字段。

<a id="run-33"></a>

## [U20 Issue](issues/U20-issue.md)、[U20 PR](prs/U20-pr.md)

[U20-repro.zip](repro/U20-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python3 repro.py
```\n\n修订版输出应满足以下条件。两组仿射设置的 `bad` 均为 0。脚本退出后仍需检查这些字段。

<a id="run-34"></a>

## [U24 Issue](issues/U24-issue.md)、[U24 PR](prs/U24-pr.md)

[U24-repro.zip](repro/U24-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U24-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_public_exp2.py
```

配对计时前，将 `FLAG_FILL_BASE_BC` 和 `FLAG_FILL_CANDIDATE_BC` 指向两版设备库，`FLAG_FILL_RESULT` 指向新的 JSON 文件，再执行 `python3 -m pytest -q test_silu_same_process.py`。

<a id="run-35"></a>

## [U26b Issue](issues/U26b-issue.md)、[U26b PR](prs/U26b-pr.md)

[U26b-repro.zip](repro/U26b-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U26b-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

<a id="run-36"></a>

## [U26c Issue](issues/U26c-issue.md)、[U26c PR](prs/U26c-pr.md)

[U26c-repro.zip](repro/U26c-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U26c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 large.py result-fp16.json float16
python3 large.py result-bf16.json bfloat16
python3 -m pytest -q test_xpu_descriptor_lm_padding.py
```\n\n修订版输出应满足以下条件。FP16 与 BF16 两份 JSON 中均有 `wrong` 字段且为 0，没有 `error` 字段。脚本退出后仍需检查这些字段。

<a id="run-37"></a>

## [U26e Issue](issues/U26e-issue.md)、[U26e PR](prs/U26e-pr.md)

[U26e-repro.zip](repro/U26e-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

<a id="run-38"></a>

## [U26h Issue](issues/U26h-issue.md)、[U26h PR](prs/U26h-pr.md)

[U26h-repro.zip](repro/U26h-repro.zip)

解压 `U26h-repro.zip`。基线用首条 pytest 命令检查掩码写入的编译错误。其余命令依次验证行和与边界、新增的尾部 3 和 17 列、连续换输入。最后一组只在最小修订上有实测记录。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_local_store.py -k test_binary
python3 -m pytest -q test_local_store.py test_tile_rows.py test_edges.py -k 'not test_binary'
python3 -m pytest -q test_tle_masked_lm.py
python3 -m pytest -q test_repeat_rows.py
~~~

<a id="run-39"></a>

## [U27a Issue](issues/U27a-issue.md)、[U27a PR](prs/U27a-pr.md)

[U27a-repro.zip](repro/U27a-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U27a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```\n\n修订版输出应满足以下条件。6 种配置的 `bad` 均为 0。脚本退出后仍需检查这些字段。

<a id="run-40"></a>

## [U29c Issue](issues/U29c-issue.md)

[U29c-repro.zip](repro/U29c-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U29c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

<a id="run-41"></a>

## [U33 Issue](issues/U33-issue.md)、[U34 Issue](issues/U34-issue.md)、[U35 Issue](issues/U35-issue.md)、[U36 Issue](issues/U36-issue.md)、[U33 PR](prs/U33-pr.md)

[U33-repro.zip](repro/U33-repro.zip)

解压 `U33-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_callable_grid_cache.py test_xpu_jit_identity.py test_xpu_jit_launch.py
```

<a id="run-42"></a>

## [U37 Issue](issues/U37-issue.md)、[U37 PR](prs/U37-pr.md)

[U37-repro.zip](repro/U37-repro.zip)

解压 `U37-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_signed_constant.py
```

<a id="run-43"></a>

## [U38 Issue](issues/U38-issue.md)、[U38 PR](prs/U38-pr.md)

[U38-repro.zip](repro/U38-repro.zip)

解压 `U38-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

<a id="run-44"></a>

## [D05 Issue](updates/D05-issue.md)、[D05 PR](prs/D05-pr.md)

[D05-repro.zip](repro/D05-repro.zip) · [M128-repro.zip](repro/M128-repro.zip)

解压 `D05-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_expanded.py test_tile.py
python3 -m pytest -q test_d05_moments.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

另行核验跨列组合时，解压 `M128-repro.zip`，在加入跨列修订的构建上运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_predicate_dma.py test_gm_masked_reduction.py test_dma_unknown_row_pitch.py
```

<a id="run-45"></a>

## [F17 Issue](updates/F17-issue.md)、[F17 PR](prs/F17-pr.md)

[F17-repro.zip](repro/F17-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
python3 -m pytest -q test_xpu_exp2.py
```

<a id="run-46"></a>

## [U09 PR](prs/U09-pr.md)

[U09-repro.zip](repro/U09-repro.zip)

每例运行完整 2048 × 2048 网格，与同输入 P800 eager FP32、CPU FP32 分别比较，atol 和 rtol 均为 0.0003。

解压 `U09-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sliced_layer_norm_branches.py
```

<a id="run-47"></a>

## [U16 PR](prs/U16-pr.md)

[U16-repro.zip](repro/U16-repro.zip)

23 项编译、接口及错误诊断检查，19 项实机读写。新接口覆盖 FP32、FP16、BF16、INT32 各两种列宽，逐元素比较输出。

解压 `U16-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_dsa_local_ptr.py
```

<a id="run-48"></a>

## [loops PR](prs/loops-pr.md)

[loops-repro.zip](repro/loops-repro.zip)

解压 `loops-repro.zip` 后在两版构建中分别运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py test_xpu_region_tiles.py
python3 -m pytest -q test_masked_pool.py test_pool_without_reshape.py
```

<a id="run-49"></a>

## [sdnn PR](prs/sdnn-pr.md)

[U06-repro.zip](repro/U06-repro.zip) · [U29c-repro.zip](repro/U29c-repro.zip) · [sdnn-r3-repro.zip](repro/sdnn-r3-repro.zip)

在 KL3 环境中使用待测 XPU 构建，解压 `U06-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

在 KL3 环境中使用待测 XPU 构建，解压 `U29c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

解压 `sdnn-r3-repro.zip`。完整行布局测试使用含 BF16 舍入和共享加载修复（#1643）的构建。整数搬运只在候选环境运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_rows.py test_xpu_sdnn_event_order.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k affine_row_tiles
python3 -m pytest -q test_sdnn_int_dma.py test_bf16rows.py
```

<a id="run-50"></a>

## [words PR](prs/words-pr.md)

[words-r3-repro.zip](repro/words-r3-repro.zip)

解压 `words-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_elementwise_words.py test_xpu_signed_constant.py test_xpu_tensor_bitcast.py test_reinterpret.py
```

<a id="run-51"></a>

## [F21 Issue](updates/F21-issue.md)、[F21 PR](updates/F21-pr.md)

[F21-repro.zip](repro/F21-repro.zip)

使用支持 XPU 的构建。解压 `F21-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_rank1_wrap.py test_rank1_wrap_lowering.py test_xpu_wrapped_widen.py
```

<a id="run-52"></a>

## [F22 Issue](updates/F22-issue.md)、[F22 PR](updates/F22-pr.md)

[F22-repro.zip](repro/F22-repro.zip)

只需 XPU 编译器。无需上卡。解压 `F22-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_broadcast_splat_fold.py
```

<a id="run-53"></a>

## [F24 Issue](updates/F24-issue.md)、[F24 PR](updates/F24-pr.md)

[F24-repro.zip](repro/F24-repro.zip)

使用支持 XPU 的构建。解压 `F24-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_bf16_rounding.py test_kl3_store_precision.py test_sdnn_kernel_names.py test_sdnn_shared_bf16.py
```

<a id="run-54"></a>

## [N01 Issue](updates/N01-issue.md)、[N01 PR](updates/N01-pr.md)

[N01-repro.zip](repro/N01-repro.zip)

使用支持 XPU 的构建。解压 `N01-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_grouped_exp.py
```

指令检查使用 XPU 后端提供的 LLVM 19 工具。下列命令验证修订版的指令条数并回放计算图。基线对照将 `patched` 换为 `base`。

```bash
python3 repro_n01.py --out "$(mktemp -d)" --expect patched
```

<a id="run-55"></a>

## [U07 Issue](updates/U07-issue.md)、[U07 PR](updates/U07-pr.md)

[U07-repro.zip](repro/U07-repro.zip)

使用支持 XPU 的构建。解压 `U07-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_activation_precision.py test_sdnn_silu_lut.py
```
