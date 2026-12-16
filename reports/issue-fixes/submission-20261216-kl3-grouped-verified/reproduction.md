# 复现命令

## U26h

解压 `U26h-repro.zip`。基线用首条 pytest 命令检查掩码写入的编译错误。其余命令依次验证行和与边界、新增的尾部 3 和 17 列、连续换输入。最后一组只在最小修订上有实测记录。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_local_store.py -k test_binary
python3 -m pytest -q test_local_store.py test_tile_rows.py test_edges.py -k 'not test_binary'
python3 -m pytest -q test_tle_masked_lm.py
python3 -m pytest -q test_repeat_rows.py
~~~

## M174

基线的 FP16 tanh 发生过地址未对齐及运行后自检失败。低精度实卡复验只在数学修复版上进行。

解压 `M174-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_math_overloads.py
# 仅在候选数学库构建上运行
python3 -m pytest -q test_kl3_tanh_saturation.py
# 本项使用按当前目标选择设备库的构建
python3 -m pytest -q test_raw_target_tanh.py
```

## M194

解压 `M194-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_raw_target_tanh.py
```

只修设备库选择时可链接并执行，三种精度的逐位检查均失败。逐位 3/3 来自同时含向量 tanh 修复的构建。

## M198

解压 `M198-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_cache_pass.py
python3 -m pytest -q test_row_loads.py -k predicated_binary
# 实卡 12/12 对照使用同时含跨行 DMA 和逐列回填修复的构建。单改缓存判定时为 0/12
python3 -m pytest -q test_row_loads.py -k predicated_values
```

## sdnn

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
python3 -m pytest -q test_xpu_masked_moments_and_rows.py
python3 -m pytest -q test_sdnn_int_dma.py test_bf16rows.py
```

行契约回归使用共享加载修复。完整空核与仿射对照使用再含 M175 的构建，空核单独计数。

## M188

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

## U38

解压 `U38-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

直接验证版使用适配基线的独立补丁，无需加载舍入补丁。

## words

解压 `words-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_elementwise_words.py test_xpu_signed_constant.py test_xpu_tensor_bitcast.py test_reinterpret.py
```

只检查符号、指数和位型时使用独立版。完整 60 项对照另含 U33 常量缓存键修复。

## D03

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
python3 -m pytest -q test_xpu_callable_grid_cache.py
python3 -m pytest -q test_jit.py::test_callable_grid_reuses_resolved_dimensions
```\n\n修订版输出应满足以下条件。8 条记录的 `cache_size` 均为 1，元组和回调解析到相同网格。脚本退出后仍需检查这些字段。

## D05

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

## F17

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
python3 -m pytest -q test_xpu_exp2.py
```

## F21

使用支持 XPU 的构建。解压 `F21-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_rank1_wrap.py test_rank1_wrap_lowering.py test_xpu_wrapped_widen.py
```

## F22

只需 XPU 编译器。无需上卡。解压 `F22-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_broadcast_splat_fold.py
```

## F24

在 `F24` 子目录中运行

使用支持 XPU 的构建。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_bf16_rounding.py test_kl3_store_precision.py test_sdnn_kernel_names.py test_sdnn_shared_bf16.py
```

在 `rounding` 子目录中运行

各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py test_xpu_signed_constant.py
```

单独整合补丁实测为 18/78。完整 78 项的组合对照同时包含行缓冲同步、常量缓存键及负零修复。

## M09

在 KL3 环境中使用待测 XPU 构建，解压 `M09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```\n\n修订版输出应满足以下条件。3 条记录均有 `mismatches` 字段且为 0。脚本退出后仍需检查这些字段。

## M124

解压 `M124-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_row_window.py
# 仅在修订版通过行窗口离线检查后运行
python3 -m pytest -q test_pitched_row_softmax.py
``` 

公开包提供合成对照。归档 Jina 的模型 IR 与历史运行镜像不随包分发。

## M128

解压 `M128-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_dma_unknown_row_pitch.py test_gm_masked_reduction.py test_predicate_dma.py
python3 -m pytest -q test_xpu_masked_dma.py
```

## M139

在 KL3 环境中使用待测 XPU 构建，解压 `M139-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_scalar_erf.py
```

配对计时可用 `python3 replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json`，前两个参数分别传入原版和候选版的设备库路径。

## M168

解压 `M168-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_ir_retry.py
```

## M175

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

## M189

在官方基线 `19c3e5ba5` 和应用 `M189.patch` 后的源码上分别使用全新的 XPU Release 构建目录。下列命令检查分析目标的 TableGen 依赖，随后冷编译并链接。基线竞态不保证每次都出现。

在新配置的 XPU 构建目录，将 `BUILD_DIR` 设为该目录后检查依赖并重新构建。

```bash
ninja -C "$BUILD_DIR" -t query cmake_object_order_depends_target_obj.TritonXPUAnalysis
ninja -C "$BUILD_DIR" TritonXPUAnalysis
ninja -C "$BUILD_DIR" triton
```

修订后应可查到核心和 GPU 生成目标的依赖。检查分析目标的 10 个对象、完整链接及运行库加载。无需设备。

## M197

解压 `M197-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_short_rows.py
python3 -m pytest -q test_row_loads.py -k short_row
python3 -m pytest -q test_short_probe.py
python3 check_trace.py
```

## M202

解压 `M202-repro.zip`。第一项使用主机解释器。在已预留且原生自检通过的 P800 上执行后两项，设备只承载输入和输出。逐字节核对输入，并检查所有写回位型和末尾 7 个保护元素。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
TRITON_INTERPRET=1 python3 -m pytest -q test_interpreter_bits.py
TRITON_INTERPRET=1 python3 -m pytest -q test_exact_upload.py
TRITON_INTERPRET=1 python3 -m pytest -q test_fp64_bytes.py
~~~

原直传对照保留在 `test_backed_stores.py`。运行 `TRITON_INTERPRET=1 python3 -m pytest -q test_backed_stores.py` 时，FP32 两项通过，FP64 两项在调用解释器前已变为 FP32，预期输入断言失败。

## M68

解压 `M68-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_pipeline_contracts.py -k short_row_distribution
# 仅在修订版编译检查通过、已预留且原生自检通过的 P800 上执行
python3 -m pytest -q test_short_device.py
```

## N01

使用支持 XPU 的构建。解压 `N01-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_grouped_exp.py
```

指令检查使用 XPU 后端提供的 LLVM 19 工具。下列命令验证修订版的指令条数并回放计算图。基线对照将 `patched` 换为 `base`。

```bash
python3 repro_n01.py --out "$(mktemp -d)" --expect patched
```

## U05

在 KL3 环境中使用待测 XPU 构建，解压 `U05-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_tanh_saturation.py
```

## U07

使用支持 XPU 的构建。解压 `U07-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_activation_precision.py test_sdnn_silu_lut.py
```

## U08a

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```\n\n修订版输出应满足以下条件。`original[0].passed` 为真，`alternate.bad` 为 0。脚本退出后仍需检查这些字段。

## U09

每例运行完整 2048 × 2048 网格，与同输入 P800 eager FP32、CPU FP32 分别比较，atol 和 rtol 均为 0.0003。

解压 `U09-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sliced_layer_norm_branches.py
```

## U12

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```\n\n修订版输出应满足以下条件。两条记录中的 `sum` 均为 561。脚本退出后仍需检查这些字段。

## U13

在 `U13` 子目录中运行

使用待测 XPU 构建。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

在 `U14` 子目录中运行

使用待测 XPU 构建。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

## U16

23 项编译、接口及错误诊断检查，19 项实机读写。新接口覆盖 FP32、FP16、BF16、INT32 各两种列宽，逐元素比较输出。

解压 `U16-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_dsa_local_ptr.py
```

## U19

在 KL3 环境中使用待测 XPU 构建，解压 `U19-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python3 repro.py
```

```bash
python3 -m pytest -q test_dense_activation.py
```\n\n修订版输出应满足以下条件。`max_abs` 不超过 0.0003，`samples_us` 中每条路径至少有 16 次采样。耗时单独比较。脚本退出后仍需检查这些字段。

## U20

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python3 repro.py
```\n\n修订版输出应满足以下条件。两组仿射设置的 `bad` 均为 0。脚本退出后仍需检查这些字段。

## U24

在 KL3 环境中使用待测 XPU 构建，解压 `U24-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_public_exp2.py
```

配对计时前，将 `FLAG_FILL_BASE_BC` 和 `FLAG_FILL_CANDIDATE_BC` 指向两版设备库，`FLAG_FILL_RESULT` 指向新的 JSON 文件，再执行 `python3 -m pytest -q test_silu_same_process.py`。

## U26b

在 KL3 环境中使用待测 XPU 构建，解压 `U26b-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

## U26c

在 KL3 环境中使用待测 XPU 构建，解压 `U26c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 large.py result-fp16.json float16
python3 large.py result-bf16.json bfloat16
python3 -m pytest -q test_xpu_descriptor_lm_padding.py
```\n\n修订版输出应满足以下条件。FP16 与 BF16 两份 JSON 中均有 `wrong` 字段且为 0，没有 `error` 字段。脚本退出后仍需检查这些字段。

## U26e

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

## U27a

在 KL3 环境中使用待测 XPU 构建，解压 `U27a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```\n\n修订版输出应满足以下条件。6 种配置的 `bad` 均为 0。脚本退出后仍需检查这些字段。

## U33

在 `U33` 子目录中运行

各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_callable_grid_cache.py test_xpu_jit_identity.py test_xpu_jit_launch.py
```

在 `U37` 子目录中运行

各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_signed_constant.py
```

## loops

解压 `loops-repro.zip` 后在两版构建中分别运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py test_xpu_region_tiles.py
python3 -m pytest -q test_masked_pool.py test_pool_without_reshape.py
```
