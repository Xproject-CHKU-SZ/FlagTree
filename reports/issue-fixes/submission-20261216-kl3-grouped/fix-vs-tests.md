# 修复与测试范围

仅源码运行必需的修复归入同一 Issue 和 PR。组合对照涵盖额外路径，单补丁结果保留。

|组|自身树|其他测试树|范围|
|---|---|---|---|
|[U26h](checks/U26h.md)|`6d2941081799`|U26hall `03c0fd6412e9`|单列掩码写、边界保护和连续换输入，另核对替代补丁顺序。|
|[M174](checks/M174.md)|`d4e5efe2b28f`|mathpair `5eb2a0d915fe`|常规 tanh 和 raw 目标链接分开核对。raw 还覆盖 M194 的目标选库。|
|[M194](checks/M194.md)|`cc2f9e2ecb98`|mathpair `5eb2a0d915fe`|本项检查设备库选择。raw 的数值结果另与 M174 的数学实现联合核对。|
|[M198](checks/M198.md)|`f4c9d3c8daa8`|M128 `f721c674baa4`、M198pair `ff1b6b8b3400`|变换和二进制在单补丁上检查。实卡按行读写还覆盖跨行搬运及掩码回填，另测 M128 与 M198 的组合。|
|[sdnn](checks/sdnn.md)|`54ae1688ba71`|sdnn `98d857efab7d`、sdnn175 `b4b6fdc30804`|BF16 模式 3 的 1 行和 16 行另配共享加载修复验证。空核走非 SDNN 归约，单列与 M175 的对照。|
|[M188](checks/M188.md)|`43fbf7876150`|M188pair `f3df37bf1a4c`|复制与 ABI 独立检查。实卡整数套件包含 INT64，组合对照使用 M190 的双字搬运。|
|[U38](checks/U38.md)|`e4b2f770a42f`|U38 `e08773075d40`|本组附件范围|
|[words](checks/words.md)|`561f493492f2`|U38words `c6818dea3e73`、words `92e66fa68f3b`|位重解释、取负和指数范围独立检查。正负零切换另做 JIT 缓存键对照。|
|[D03](checks/D03.md)|`6d3a633e41cd`||本组附件范围|
|[D05](checks/D05.md)|`01eb4695c0dd`|D05wide `891a077d65d2`|本组附件范围|
|[F17](checks/F17.md)|`652b20c69fc6`||本组附件范围|
|[F21](checks/F21.md)|`ac9efa9fa133`||本组附件范围|
|[F22](checks/F22.md)|`6a38d61be117`||本组附件范围|
|[F24](checks/F24.md)|`708c84b7f7c4`|F24alone `32c95ff2b6a7`、F24full `e7149a2bfdb3`|行事件同步和 JIT 正负零缓存键另测，组合结果单列。|
|[M09](checks/M09.md)|`4229e5e3e3f7`||本组附件范围|
|[M124](checks/M124.md)|`bdc7bb92afd8`||只覆盖附件中的行窗口和带行距的 softmax，不含未打包的模型输入。|
|[M128](checks/M128.md)|`f721c674baa4`||本组附件范围|
|[M139](checks/M139.md)|`379115f4dbd1`||本组附件范围|
|[M168](checks/M168.md)|`87da3d247e84`||本组附件范围|
|[M175](checks/M175.md)|`315d8b5d006c`|sdnn175 `b4b6fdc30804`|空核和公开输出单列，另核对与 SDNN 行处理的组合。|
|[M189](checks/M189.md)|`ff434e69638f`||本组附件范围|
|[M197](checks/M197.md)|`4f86095244e9`||本组附件范围|
|[M202](checks/M202.md)|`037f4d6025e1`||设备存储仍由解释器计算。FP64 直传和按字节上传分别核对。|
|[M68](checks/M68.md)|`4ceba41729ba`||本组附件范围|
|[N01](checks/N01.md)|`00ac2b3fdf9c`||本组附件范围|
|[U05](checks/U05.md)|`af58150ee77e`||本组附件范围|
|[U07](checks/U07.md)|`0214157af235`||本组附件范围|
|[U08a](checks/U08a.md)|`c77ad49a8f6f`||本组附件范围|
|[U09](checks/U09.md)|`8126a01e6bc7`||本组附件范围|
|[U12](checks/U12.md)|`98b6365b5531`||本组附件范围|
|[U13](checks/U13.md)|`43347ff326d0`|U13solo `fde71f9ecffb`|本组附件范围|
|[U16](checks/U16.md)|`a7bf9165eea3`||本组附件范围|
|[U19](checks/U19.md)|`22fa96e8f204`||本组附件范围|
|[U20](checks/U20.md)|`184143cd9163`||本组附件范围|
|[U24](checks/U24.md)|`4383cad075a7`||本组附件范围|
|[U26b](checks/U26b.md)|`311abf5d542b`||本组附件范围|
|[U26c](checks/U26c.md)|`0761169f6893`||本组附件范围|
|[U26e](checks/U26e.md)|`3cbec4342e3b`||本组附件范围|
|[U27a](checks/U27a.md)|`84ed350b76c8`||本组附件范围|
|[U33](checks/U33.md)|`df4e7dcad90f`|U33solo `51a7a4bcf9d5`|本组附件范围|
|[loops](checks/loops.md)|`0dbbed582a46`||本组附件范围|

U38 和 words 的独立版仅调整了补丁定位上下文，代码增删逐行相同。原适配版保留作回归对照。F24 组合通过多种顺序核出同树，采用新整合补丁的等价顺序见 `alternatives.F24full-joined`。

新版基线缺少 `round_kl3_sdnn_to_bf16` 入口。单用原 F24 时，42 个反转谓词检查均因没有生成预期比较条件而失败。FP32、FP16 和 BF16 的保护用例独立进程均返回 `Invalid selectType_`。整合版通过 45/45。完整套件在基线和原 F24 进程提前退出，拆开的诊断用例仅用于归因。
