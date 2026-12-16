# words 实测记录

官方版本 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`。同一回执在交叉回归中仅引用一次。

取负与位重解释不负责缓存。正负零交替发射时，还需 U33 区分常量缓存键。最短实测组合不含 U38 和 F24。

|作用|源码树|应用顺序|
|---|---|---|
|自身 wordssolo|`561f493492f2aba3a0309890e51d140b76280bfa`|words-standalone.patch|
|组合 wordsJit|`b6c9ecff54c403eddda4007fcf7e2c79cbcd89ea`|words-standalone.patch → U33.patch|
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
|基线|base|实卡 · words.cover|10/54|1ce1fc008bf9|
|自身|wordssolo|实卡 · words|48/60|4221f2140b76|
|组合|wordsJit|主机套件 · words|6/6|00fa24ffcb0a|
|组合|wordsJit|主机套件 · U33|44/44|b5f4d681e718|
|组合|wordsJit|实卡 · extra.words|60/60|350d3b84f266|

[逐项回执](../evidence/excerpts/words.json)
