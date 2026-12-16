# loops · 循环展开、索引布局与状态切片

[PR 稿](../prs/loops-pr.md) · [结果截图](../screenshots/loops.png) · [逐项回执](../evidence/excerpts/loops.json) · [补丁顺序](../series/loops.series)

官方 `310295e328731443f3d56b6ee30ee1def30ec34b`  ·  交付源码树 `e6caf67b543fdf89eac42b195f95d45976327f6e`。

官方基线 `310295e32`，XPU Release，Python 3.10，目标 P800 KL3。基线主机套件 0/24、实卡 24/53。修复后主机套件 24/24、实卡 53/53。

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
|交付补丁|loops|loops|实卡 0/4|53/53|`7de23434b2c8`|
|官方基线|base|loops|实卡 0/4|24/53|`3a38273dff9a`|
|交付补丁|loops|loops|主机套件|24/24|`70e6f24443c2`|
|官方基线|base|loops|主机套件|0/24|`8d603704a608`|

[实卡检查](../evidence/device-checks.csv) · [分项结果](../evidence/device-cases.csv) · [失败及对应复验](../evidence/failures.csv)
