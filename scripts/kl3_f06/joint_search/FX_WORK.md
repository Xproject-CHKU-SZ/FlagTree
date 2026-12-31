# FX 并行投影的中间存储与筛选

在联合搜索的 FX 捕获阶段记录同源 Linear 的真实输入宽度、各输出宽度、元素字节数和只读用途。动态行数保持符号形式，按行判断收支。构包入口为 `fx_work_release.build(files)`，输入与 `tier_release.build` 相同，返回独立源码字典。仅在新包进程设置 `F06_THREE_STAGE=1` 时启用。现有签名包保持原行为。

```mermaid
flowchart LR
    X[同一输入] --> P[合并的 Linear]
    P --> A[切片 A]
    P --> B[切片 B]
    P --> C[切片 C]
    A -->|共享存储| R[内部只读计算]
    B -->|共享存储| R
    C -->|独立连续副本| Y[公开输出]
```

## 存储与代价

原方案以整组为单位决定是否复制。新方案沿 FX 用户链逐个检查。公开输出、潜在写入、未知用途保留副本。混合用途里，可能要求连续布局的 view 和 reshape 等操作也保留副本。依然保留全复制版本，与使用视图的同一方案在计时外核对。只读视图可能延长合并结果的存活时间。

对同一输入的 L 个投影，输入宽度 K、各输出宽度 Nᵢ 和元素字节数 E 都来自 FX 元数据。

- 合并前后每行矩阵乘均为 `2 × K × ΣNᵢ` FLOPs。宽矩阵乘仍可能提高设备利用率。
- 每行少请求 `(L − 1) × K × E` 字节输入。每个需物化的输出另读写 `2 × Nᵢ × E` 字节。这里估算算子请求量，缓存复用、下游隐式连续化、一次性权重拼接另计。
- 估算节省调用数为 `L − 1 − 需复制的输出数`。

只对稠密投影增量应用筛选。计算量、净访存和调用数都没有改善，且至少一项变差时，比较去掉该增量的可用方案。参照必须是原始执行或已通过同组输入实测的方案。已有评分预测加速超过 1.05 倍时仍保留。首选、结构对照、分层不确定性扩搜、恢复路径、借用视图、改变底层实现的候选继续接受原有验证。小搜索空间仍由原搜索处理。合并后的数值、布局及设备执行都要通过各自的原有检查。

在 `joint-search.json` 的捕获项里查看 `fx_work`，在搜索记录的 `tiered.fx_pruned` 查看跳过的方案和参照。为校验借用布局，仍可在计时外构建对应的全复制版本。图签名包含每个输出的借用决策，运行包身份包含这次改动的源码摘要。

## 复核

从包含 work 和 review-local 的项目根目录运行，使用已有的 CPU PyTorch 与本机 Triton 构建。

```bash
K=work/2026-12-19/pr32-f06-749/unified/FlagTree/scripts/kl3_f06
D=work/2026-12-15/issue-pr-summary/independent
P=review-local/f06-all-models-20261119/results/pr32-f06-749-20261225-build13-frontier/cold/m003-16/runs/m231-m003-16-h1-1798186814604048587/payload
W=work/2026-12-25/f06-cold-graphs
python3 scripts/log_archive.py run --log "$W/fx-work-check-$(date +%s).log" -- \
  env PYTHONNOUSERSITE=1 PYTHONPATH=".:${K}/delegated_tuning:${D}/pydeps:${D}/builds/U05/site:${K}/joint_search" \
  CUDA_VISIBLE_DEVICES="" XPU_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 \
  work/2026-11-05/build/conda/bin/python3.10 -B "$K/joint_search/check_fx_work.py" "$P"
```

CPU 用例覆盖两种精度、三种动态形状和五组可合并投影。每组内部使用两个 64 列输出，对外返回一个 32 列输出。逐次统计已预热 FX 模块的 `aten.clone` 输出字节数。每次前向少 10 次复制，复制字节数减少 80%。与全复制的合并方案逐位一致，输出步幅一致。合并本身与独立 CPU Linear 对比的最大绝对差为 FP32 约 4.77 × 10⁻⁷、FP16 为 0。每种精度在合成计时的控制流测试中跳过两项，未构建相应候选。此测试未测量 P800 峰值显存、冷启动时间或正式任务精度。
