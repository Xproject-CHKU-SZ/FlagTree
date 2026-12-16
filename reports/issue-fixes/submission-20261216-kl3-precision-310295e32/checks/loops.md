# loops · 循环展开、索引布局与状态切片

[PR 稿](../prs/loops-pr.md) · [结果截图](../screenshots/loops.png) · [逐项回执](../evidence/excerpts/loops.json) · [补丁顺序](../series/loops.series)

官方 `310295e328731443f3d56b6ee30ee1def30ec34b`  ·  交付源码树 `e6caf67b543fdf89eac42b195f95d45976327f6e`。

官方基线 `310295e32`，XPU Release，Python 3.10，目标 P800 KL3。基线主机套件 0/24、实卡 24/53。修复后主机套件 24/24、实卡 53/53。覆盖 FP16、BF16、FP32，分项范围见回执。

## 实测精度与边界

FP16、BF16、FP32。布局与循环状态分项核对。池化为 FP32，掩码另核。[逐项参数](../evidence/parameters.csv)

## 修复范围

按使用点重建索引、常量和布局，同步切分循环初值、条件、状态及退出值，限制跨分支替换。

外部修复依赖为无。

## 源码及执行记录

|范围|构建|Git 树|顺序|
|---|---|---|---|
|交付补丁|loops|`e6caf67b543fdf89eac42b195f95d45976327f6e`|loops.patch|
|官方基线|base|`80f56c0d27a8c8b0eaf0c06a26881200d6722483`|未打补丁|

|范围|构建|作业|环境|结果|回执 SHA-256 前 12 位|
|---|---|---|---|---|---|
|交付补丁|loops|loops|实卡 3/6|53/53|`5c23efa61947`|
|官方基线|base|loops|实卡 3/6|24/53|`2cd76cb837cd`|
|交付补丁|loops|loops|主机套件|24/24|`8b90c49cfe3a`|
|官方基线|base|loops|主机套件|0/24|`9bcc7c653281`|

[实卡检查](../evidence/device-checks.csv) · [分项结果](../evidence/device-cases.csv) · [失败及对应复验](../evidence/failures.csv)
