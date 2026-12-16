# loops 实测记录

官方版本 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`。同一回执在交叉回归中仅引用一次。

|作用|源码树|应用顺序|
|---|---|---|
|自身 loops|`0dbbed582a46a92f8e401678e45dc37e9080757c`|loops.patch|

|阶段|树标签|测试|结果|回执 SHA-256 前 12 位|
|---|---|---|---|---|
|基线|base|主机套件 · loops|0/24|d9ba2ac68d8e|
|自身|loops|主机套件 · loops|24/24|24f63f69e965|
|自身|loops|实卡 · loops|53/53|551560451ae8|
|基线|base|实卡 · loops|24/53|70d88346c182|

[逐项回执](../evidence/excerpts/loops.json)
