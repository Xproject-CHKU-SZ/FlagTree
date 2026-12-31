# KL3 矩阵分块的编译前筛选

实验构包器对冻结的 build13 源码字典调用 `ft_cost_release.overlay(files)`，用返回的新字典打包。三个替换区间均校验 SHA-256。原运行器和原生成链保持不变。新进程显式设置 `F06_THREE_STAGE=1` 才启用筛选，同一进程内固定编译环境和数学模式。

```text
KL3 生成器 → 形状与整除检查 → 用最终分块和流水级数核算资源
                                    ├─ 超预算 → 淘汰并记录原因
                                    └─ 通过 → 沿用行分块多样性，最多选三项
                                                    ↓
                                     校准时延排序 → 有充分依据时跳过第三项
                                                    ↓
                            原有 SDK、原实现和可用分块按各路径的规则验证和计时
```

## 资源和时延

设实际矩阵为 M×K 和 K×N，批平面数为 P，分块为 BM、BN、BK，流水级数为 S。按 XPU 后端 `check_out_of_mem` 的完整分块上限计算。片上元素宽度为 E，常规累加器按 4 字节计，BF16 高精度模式按 8 字节计。BF16 非快速模式按 4 字节片上元素计，实际读写仍为 2 字节。

| 预算 | 分块需求 | KL3 上限 |
| --- | --- | --- |
| uniSRAM | S × E × (BM × BK + BK × BN) + (累加器字节数 + E) × BM × BN | 1,605,632 字节 |
| DCache | BM × BK | 786,432 个元素 |
| WCache | BK × BN | 1,310,720 个元素 |

严格大于上限才淘汰。生成器已用自己的装载模型筛过一次，但单缓冲搜索得到的分块可能最终请求两级流水。这里检查最终配置，预算超限表示请求的完整分块超出模型约束，编译器实际分配还可能更少。无适用预算的硬件与数据类型沿用原路径。

逻辑矩阵乘计算量为 `2PMNK`。访存估算按真实尾行掩码计算，A 随列分块重复读取，B 和偏置随行分块重复读取，另计输出和独立 GELU 读写。累计访存量不参与片上容量判定。

时延用非负最小二乘拟合相对误差，特征为启动常数、按 12 个网格单元补齐的计算量、分块请求字节数、GELU 启动项和处理元素数。只给校准过的 FP16、FP32 转置投影排序。无偏置转置 Linear 须有三个不同的分块，且实际 M、N、K 落在训练样本支持范围内，才考虑早停。训练时，第三项实测比前两项最快者慢不超过 5% 的情况均按误删风险计，取这些情况中第三项与第二项预测耗时比的最大值，按百分比向上取整。超过阈值的训练形状至少要有五个。此 5% 是计时保护余量，与数值精度验收无关。

## 离线检查

在存放 work 和 review-local 的项目根目录运行。校准只读取已验证的非留出组，按任务和模型身份排除 m002、m003 的所有精度。回放在主机上执行原生成器的算术和实际 Config，目标固定为 KL3。使用 `--cpu` 可进一步用 CPU PyTorch 检查旧种子与 FP16 写回。

```bash
D=work/2026-12-19/pr32-f06-749/unified/FlagTree/scripts/kl3_f06/delegated_tuning
C=review-local/f06-all-models-20261119/results/pr32-f06-749-20261225-build13-frontier/cold
P=$C/m003-16/runs/m231-m003-16-h1-1798186814604048587/payload
W=work/2026-12-25/f06-cold-graphs
python3 scripts/log_archive.py run --log "$W/ft-cost-refit-$(date +%s).log" -- env PYTHONPATH=. python3 -B \
  "$D/calibrate_ft_cost.py" "$C/comparison/ranking/verified-trials.csv" --check
python3 scripts/log_archive.py run --log "$W/ft-cost-check-$(date +%s).log" -- env PYTHONPATH=. python3 -B \
  "$D/check_ft_cost.py" --payload "$P" --verified "$C/comparison/ranking/verified-trials.csv" \
  --holdout "$C/comparison/inductor-matrix/times.csv"
```

在 `tuning` 和 FP16 写回的 `tiles` 事件中，`tile_cost.candidates[].over` 给出超限项目，`rejected` 仅统计资源淘汰，`early_stop` 单列时延早停，`offered` 仅列出最终分块。对无有效历史计时的替补不推算实测收益。

| 离线回放 | 合法分块 | 预算淘汰 | 早停 | 入围分块变化 | 保留历史获胜分块 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 校准组 8 份 | 3,630 | 483 | 14 | 654 → 640 | 103 / 103 |
| 留出组 5 份 | 1,845 | 337 | 0 | 348 → 348 | 42 / 42 |

校准组中有两个曾可执行的入围项超出完整分块预算，均由其他候选补齐。早停支持样本来自同一个任务，留出组未触发早停，无法据此确认早停对其他任务的收益。留出回放含一份 guard_review 和一份 cold_reviewed，仅用于历史算子计时对照。整模精度和冷启动时间需要独立上机验证。
