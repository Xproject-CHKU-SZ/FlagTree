# KL3 三级评分实验

入口为 `tier_release.build(files)`。传入已校验的 build13 完整运行器文本映射，将返回值写入独立任务包，加入全部文件的 SHA-256。运行进程显式设置 `F06_THREE_STAGE=1`。默认不开启。旧任务继续使用原签名和原进程。

```mermaid
flowchart LR
    A[合法 FX 融合区域] --> B[F06 估算并保留不同切法]
    B --> C[FlagTree 校验资源和筛选分块]
    C --> D[代表输入实测]
    D --> E[整模双向实测与厂商对照]
    E --> F[输出、任务分数、回放核对]
    F --> G[隔离缓存]
    D -->|同类切法波动大| B
```

## 第一层

在构建每个候选子图前，以相同 FX 图的不同切法为比较单位。输入包括节点重叠、行宽、并行投影的权重体积、残差是否另写、切片能否借用、输入形状频率、预计减少的调用和额外复制。长度可还原时按实际行数加权。图像输入缺少内部序列长度，跳过依赖行数的字节估算。平方等效宽度只用于估算，禁止作为发射参数。拟合目标是同图内实测耗时的对数差，各图等权，使用带正则的最小二乘。输出只定试跑顺序，不预测绝对秒数。

保留整族、局部、无复制和单类矩阵等对照。相同类型在不同深度的试测相差超过 5% 或控制项失效，扩大这一族的逐层探索。小空间、未知类型或缺少几何信息回退原搜索。这个 5% 衡量性能波动，与任务得分门槛分开。训练只拟合通用系数，无模型标识、图签名、输入摘要或获胜掩码进入权重。

## 第二层

见 [FlagTree 估算与校准](../delegated_tuning/FT_COST.md)。候选按最终流水级数核对资源。在有校准支持的算子上按估算排序，具备明确余量时减少一个分块。SDK 和厂商原实现继续参与。算子仅负责合法分块、排序和试跑，整图边界由 F06 决定。

## 第三层

联合搜索仍按每个输入三次热调用的中位数计时，按分组实际频率加权。保留实测共享赢家、分长度赢家、原始赢家与所有独立调度家族。只压缩覆盖同一组输入的冗余拓扑对照，每组保留两个实测相对耗时最好的对照。若入口有未完成的估计，保持原整流筛选。分桶、固定图、动态行和厂商 eager 可继续取胜。原协议完整跑被选方案，执行正反顺序确认、输出核对、A100 任务评分、独立发射回放和前后自检。计时期间出现重新构建或调优不能入选。

## 复核

从包含 work 和 review-local 的项目根目录运行下列命令。训练不读留出模型运行回执，回放才打开它们。不要覆盖已签名文件。

```bash
Q=work/2026-12-19/pr32-f06-749/unified/FlagTree/scripts/kl3_f06/joint_search
D=review-local/f06-all-models-20261119/results/pr32-f06-749-20261225-build13-frontier/cold
P=$D/m003-16/runs/m231-m003-16-h1-1798186814604048587/payload
A=$D/comparison/ranking/verified-trials.csv
T=$D/tiered
N=$(date +%s%N)
export PYTHONPATH=".:$Q:$Q/../delegated_tuning"
python3 scripts/log_archive.py run --log "$T/refit-$N.log" -- python3 -B "$Q/calibrate_tiers.py" "$A" --exclude m002 m003 --report "$T/fit-$N.json" --output "$T/weights-$N.py"
cmp "$Q/tier_weights.py" "$T/weights-$N.py"
python3 scripts/log_archive.py run --log "$T/replay-$N.log" -- python3 -B "$Q/check_tiers.py" "$P" "$A" "$T/fit-$N.json" "$T/replay-$N.json"
```

每个留出图比较有原始计时的入选项与旧搜索实测最快项。新提议且缺少实测的项保持未知。回放无法证明冷启动、整模加速比和新分块数值。设备对照应固定物理卡、加载库、输入轨迹、模型版本、评测配置和 A100 版本，使用独立空缓存，并分别报告首选命中、近优命中、评分与完整评测耗时。
