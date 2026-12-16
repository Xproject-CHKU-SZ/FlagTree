# 逐 PR 复验结论

[本轮五份原稿的复核](fix-vs-tests.md) · [逐组回执](evidence/pr-verification.csv) · [补丁和树](pr-patches.csv)

|组|PR|来源|结论|源码树|复核|
|---|---|---|---|---|---|
|M174|[[XPU] 按计算目标链接设备库，修正低精度数学重载和标量、向量 tanh](prs/M174-pr.md)|本次整合实测|整合范围通过|`5eb2a0d915fe`|[回执](checks/M174.md)|
|F24|[#1643](updates/F24-pr.md)|本次整合实测|整合范围通过，空核另列|`ddc0f650f292`|[回执](checks/F24.md)|
|M128|[[XPU] 修正带掩码加载的复用条件、行地址计算和逐列回填](prs/M128-pr.md)|本次整合实测|整合范围通过|`ff1b6b8b3400`|[回执](checks/M128.md)|
|U26h|[[TLE][BACKEND] Preserve masked private LM writes and synchronous copy ordering on XPU](prs/U26h-pr.md)|前次同基线|自身范围通过|`6d2941081799`|[回执](checks/U26h.md)|
|M188|[[BACKEND] XPU 安装匹配的 SDNN 目标对象并在配置阶段检查 ABI](prs/M188-pr.md)|前次同基线|主机通过，整数另测|`43fbf7876150`|[回执](checks/M188.md)|
|U38|[[BACKEND] XPU 展开主机描述符并同步发射签名](prs/U38-pr.md)|前次同基线|自身范围通过|`e4b2f770a42f`|[回执](checks/U38.md)|
|D03|[[BACKEND] Cache XPU callable grids by their resolved dimensions](prs/D03-pr.md)|前次同基线|自身范围通过|`6d3a633e41cd`|[回执](checks/D03.md)|
|D05|[[BACKEND] XPU 限制窄块搬运并在前缀扫描中保留周期性掩码](prs/D05-pr.md)|前次同基线|自身范围通过|`01eb4695c0dd`|[回执](checks/D05.md)|
|F17|[[BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path](prs/F17-pr.md)|前次同基线|自身范围通过|`652b20c69fc6`|[回执](checks/F17.md)|
|F21|[#1465](updates/F21-pr.md)|前次同基线|自身范围通过|`ac9efa9fa133`|[回执](checks/F21.md)|
|F22|[#1641](updates/F22-pr.md)|前次同基线|仅主机通过|`6a38d61be117`|[回执](checks/F22.md)|
|M09|[[BACKEND] Bound XPU kernel entry names before ELF conversion](prs/M09-pr.md)|前次同基线|自身范围通过|`4229e5e3e3f7`|[回执](checks/M09.md)|
|M124|[[BACKEND] XPU 按物理行距读取 Softmax 输入并限制标量写回窗口](prs/M124-pr.md)|前次同基线|自身范围通过|`bdc7bb92afd8`|[回执](checks/M124.md)|
|M139|[[BACKEND] Keep KL3 scalar erf in FP32 and preserve signed zero](prs/M139-pr.md)|前次同基线|自身范围通过|`379115f4dbd1`|[回执](checks/M139.md)|
|M168|[[BACKEND] XPU 从原始 IR 重试缓冲预算并守住下限](prs/M168-pr.md)|前次同基线|仅主机通过|`87da3d247e84`|[回执](checks/M168.md)|
|M175|[[BACKEND] XPU 保留多结果归约的逐元素尾掩码和零计数](prs/M175-pr.md)|前次同基线|自身范围通过|`315d8b5d006c`|[回执](checks/M175.md)|
|M189|[[BACKEND] XPU 补齐 XPU 分析目标的 TableGen 构建依赖](prs/M189-pr.md)|前次同基线|仅主机通过|`ff434e69638f`|[回执](checks/M189.md)|
|M197|[[BACKEND] XPU 按末维检查向量宽度并保留多行 DMA 的逐行保护](prs/M197-pr.md)|前次同基线|自身范围通过|`4f86095244e9`|[回执](checks/M197.md)|
|M202|[[BACKEND] XPU 在解释器写回时保留舍入模式与 FP64 精度](prs/M202-pr.md)|前次同基线|保真上传通过，直传受限|`037f4d6025e1`|[回执](checks/M202.md)|
|M68|[[BACKEND] XPU 按行分派二维短行逐点计算](prs/M68-pr.md)|前次同基线|自身范围通过|`4ceba41729ba`|[回执](checks/M68.md)|
|N01|[#1646](updates/N01-pr.md)|前次同基线|自身范围通过|`00ac2b3fdf9c`|[回执](checks/N01.md)|
|U05|[[BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs](prs/U05-pr.md)|前次同基线|自身范围通过|`af58150ee77e`|[回执](checks/U05.md)|
|U07|[#1652](updates/U07-pr.md)|前次同基线|自身范围通过|`0214157af235`|[回执](checks/U07.md)|
|U08a|[[BACKEND] XPU 用输出指针追踪在线 Softmax 循环后的行索引](prs/U08a-pr.md)|前次同基线|自身范围通过|`c77ad49a8f6f`|[回执](checks/U08a.md)|
|U09|[[TEST] Cover both branch orders in sliced XPU Add + LayerNorm](prs/U09-pr.md)|前次同基线|回归用例通过|`8126a01e6bc7`|[回执](checks/U09.md)|
|U12|[[BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU](prs/U12-pr.md)|前次同基线|自身范围通过|`98b6365b5531`|[回执](checks/U12.md)|
|U13|[[XPU] Lower in-kernel tensor descriptors for BF16 tile staging](prs/U13-pr.md)|前次同基线|自身范围通过|`43347ff326d0`|[回执](checks/U13.md)|
|U16|[[BACKEND] Support indexed local pointers in XPU TLE DSA](prs/U16-pr.md)|前次同基线|自身范围通过|`a7bf9165eea3`|[回执](checks/U16.md)|
|U19|[[BACKEND] XPU 为连续 FP32 激活增加带边界检查的双缓冲路径](prs/U19-pr.md)|前次同基线|自身范围通过|`22fa96e8f204`|[回执](checks/U19.md)|
|U20|[[LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial](prs/U20-pr.md)|前次同基线|自身范围通过|`184143cd9163`|[回执](checks/U20.md)|
|U24|[[BACKEND] Accelerate KL3 public FP32 exp2 and fix positive overflow](prs/U24-pr.md)|前次同基线|自身范围通过|`4383cad075a7`|[回执](checks/U24.md)|
|U26b|[[BACKEND] Preserve masks and fallback values on private-LM loads](prs/U26b-pr.md)|前次同基线|自身范围通过|`311abf5d542b`|[回执](checks/U26b.md)|
|U26c|[[BACKEND] Honor descriptor padding for short cluster GM-to-LM copies](prs/U26c-pr.md)|前次同基线|自身范围通过|`0761169f6893`|[回执](checks/U26c.md)|
|U26e|[[BACKEND] Preserve output columns in ordinary and TLE KL3 reductions](prs/U26e-pr.md)|前次同基线|自身范围通过|`3cbec4342e3b`|[回执](checks/U26e.md)|
|U27a|[[BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering](prs/U27a-pr.md)|前次同基线|自身范围通过|`84ed350b76c8`|[回执](checks/U27a.md)|
|loops|[[BACKEND] XPU 在布局分配和循环切片时同步索引、初值与循环状态](prs/loops-pr.md)|前次同基线|自身范围通过|`0dbbed582a46`|[回执](checks/loops.md)|
