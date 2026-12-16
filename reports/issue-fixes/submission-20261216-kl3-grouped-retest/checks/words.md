# words 实测记录

官方版本 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`。同一回执在交叉回归中仅引用一次。

位重解释、取负和指数范围独立检查。正负零切换另做 JIT 缓存键对照。

|作用|源码树|应用顺序|
|---|---|---|
|自身 wordssolo|`561f493492f2aba3a0309890e51d140b76280bfa`|words-standalone.patch|
|组合 U38words|`c6818dea3e7300745774456add8245d13d81b503`|F24.patch → U38-after-rounding.patch → words-after-U38.patch|
|组合 words|`92e66fa68f3b49847aa2690cfdcf1bba12e48e07`|F24.patch → U38-after-rounding.patch → words-after-U38.patch → jit-after-typed.patch|

|阶段|树标签|测试|结果|回执 SHA-256 前 12 位|
|---|---|---|---|---|
|基线|base|主机套件 · words|0/6|45f977b75196|
|组合|words|主机套件 · words|6/6|f6fec00ab4d1|
|组合|U38words|主机套件 · words|6/6|c627a65230b9|
|自身|wordssolo|主机套件 · words|6/6|d27d2441ec0d|
|组合|U38words|实卡 · words.cover|42/54|2eca32453568|
|组合|words|实卡 · words|60/60|4f9948e08876|
|基线|base|实卡 · words.cover|待测|—|
|自身|wordssolo|实卡 · words|待测|—|

[逐项回执](../evidence/excerpts/words.json)
