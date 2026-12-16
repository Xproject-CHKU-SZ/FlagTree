# sdnn 实测记录

官方版本 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`。同一回执在交叉回归中仅引用一次。

BF16 模式 3 的 1 行和 16 行另配共享加载修复验证。空核走非 SDNN 归约，单列与 M175 的对照。

|作用|源码树|应用顺序|
|---|---|---|
|自身 sdnnOnly|`54ae1688ba71c4408d0a7a42a95df73a7d154c72`|U06-U29c.patch|
|组合 sdnn|`98d857efab7d1ebf5d5ee22edc2bd5f83bfa4c3c`|F24.patch → rows-after-1643.patch|
|组合 sdnn175|`b4b6fdc30804fd686036c5324689606475584bbd`|F24.patch → rows-after-1643.patch → M175.patch → M175-test.patch|

|阶段|树标签|测试|结果|回执 SHA-256 前 12 位|
|---|---|---|---|---|
|基线|base|主机套件 · sdnn|10/36|3c886dcbab10|
|组合|sdnn|主机套件 · sdnn|36/36|e7a33800a3e7|
|组合|sdnn175|主机套件 · sdnn|36/36|a5d445694c5a|
|自身|sdnnOnly|主机套件 · sdnn|34/36|0009d4035f64|
|组合|sdnn|实卡 · sdnn|30/45（空核 3/18）（仿射 27/27）|3a8a8017e64f|
|组合|sdnn175|实卡 · sdnn|45/45（空核 18/18）（仿射 27/27）|d1a6977fbe75|
|组合|sdnn|实卡 · sdnn.int|86/86|b29ee4afcd80|
|组合|sdnn|实卡 · U06|1/1|54f96a6e8849|
|组合|sdnn|实卡 · U29c|1/1|ca9a651d8467|
|自身|sdnnOnly|实卡 · sdnn-legacy|114/129（空核 3/18）（仿射 27/27）|d1004ab90e1c|
|基线|base|实卡 · U06|待测|—|
|基线|base|实卡 · U29c|待测|—|
|基线|base|实卡 · sdnn.stats|待测|—|
|基线|base|实卡 · empty-cores|3/18|55204901e05b|

[逐项回执](../evidence/excerpts/sdnn.json)
