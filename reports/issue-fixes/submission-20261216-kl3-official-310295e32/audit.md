# 36 份 PR 逐项验收

[逐 PR 回执](evidence/pr-verification.csv) · [失败定位](evidence/diagnosis.md) · [分项结果](evidence/device-cases.csv)

|本地组|PR 稿|状态|源码树|交付树实卡结果|
|---|---|---|---|---|
|[U26h](checks/U26h.md)|[[TLE][BACKEND] Preserve masked private LM writes and synchronous copy ordering on XPU](prs/U26h-pr.md)|自身范围通过|`43149edb9778`|U26h 88/88|
|[M174](checks/M174.md)|[[XPU] 按计算目标链接设备库，修正低精度数学重载和标量、向量 tanh](prs/M174-pr.md)|整合范围通过|`e415a1fe8643`|M194 3/3、M174 8/8|
|[M188](checks/M188.md)|[[BACKEND] XPU 安装匹配的 SDNN 目标对象并在配置阶段检查 ABI](prs/M188-pr.md)|主机通过，整数另测|`4b2006a4078e`|构建检查，整数回归另测|
|[U38](checks/U38.md)|[[BACKEND] XPU 展开主机描述符并同步发射签名](prs/U38-pr.md)|自身范围通过|`14c0048fe1de`|U38 40/40|
|[D03](checks/D03.md)|[[BACKEND] Cache XPU callable grids by their resolved dimensions](prs/D03-pr.md)|自身范围通过|`57c110dc539c`|D03 7/7、D03.timing 1/1|
|[D05](checks/D05.md)|[[BACKEND] XPU 限制窄块搬运并在前缀扫描中保留周期性掩码](prs/D05-pr.md)|自身范围通过|`fb54d1165ccd`|D05 89/89（空核 18/18）|
|[F17](checks/F17.md)|[[BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path](prs/F17-pr.md)|自身范围通过|`bcc5351efdac`|F17 2/2、F17.origin 1/1|
|[F21](checks/F21.md)|[#1465](updates/F21-pr.md)|自身范围通过|`a971d05cedf6`|F21 102/102|
|[F22](checks/F22.md)|[#1641](updates/F22-pr.md)|仅主机通过|`23641724f1d3`|主机验证|
|[F24](checks/F24.md)|[#1643](updates/F24-pr.md)|整合范围通过，空核另列|`6998a9aca608`|words 60/60、rounding 78/78、sdnn 30/45（空核 3/18）（仿射 27/27）、sdnn.int 86/86、U06 1/1、U29c 1/1、F24 57/57、U33 98/98|
|[M09](checks/M09.md)|[[BACKEND] Bound XPU kernel entry names before ELF conversion](prs/M09-pr.md)|自身范围通过|`1c17641ecd1b`|M09 1/1|
|[M124](checks/M124.md)|[[BACKEND] XPU 按物理行距读取 Softmax 输入并限制标量写回窗口](prs/M124-pr.md)|自身范围通过|`3b17ba0fce9e`|M124 8/8|
|[M128](checks/M128.md)|[[XPU] 修正带掩码加载的复用条件、行地址计算和逐列回填](prs/M128-pr.md)|整合范围通过|`0692925861f5`|M198 12/12、M128 233/233|
|[M139](checks/M139.md)|[[BACKEND] Keep KL3 scalar erf in FP32 and preserve signed zero](prs/M139-pr.md)|自身范围通过|`61d59e19a587`|M139 1/1、M139.paired 1/1|
|[M168](checks/M168.md)|[[BACKEND] XPU 从原始 IR 重试缓冲预算并守住下限](prs/M168-pr.md)|仅主机通过|`e5705bf3a22f`|主机验证|
|[M175](checks/M175.md)|[[BACKEND] XPU 保留多结果归约的逐元素尾掩码和零计数](prs/M175-pr.md)|自身范围通过|`cdcea7c7c5b0`|M175 60/60（空核 18/18）|
|[M189](checks/M189.md)|[[BACKEND] XPU 补齐 XPU 分析目标的 TableGen 构建依赖](prs/M189-pr.md)|仅主机通过|`923be0986afc`|主机验证|
|[M197](checks/M197.md)|[[BACKEND] XPU 按末维检查向量宽度并保留多行 DMA 的逐行保护](prs/M197-pr.md)|自身范围通过|`15856c403892`|M197 31/31，6 组写入轨迹通过|
|[M202](checks/M202.md)|[[BACKEND] XPU 在解释器写回时保留舍入模式与 FP64 精度](prs/M202-pr.md)|保真上传通过，直传受限|`dce908b9d5b7`|M202 4/6、extra.M202.exact 4/4|
|[M68](checks/M68.md)|[[BACKEND] XPU 按行分派二维短行逐点计算](prs/M68-pr.md)|自身范围通过|`503645694e7a`|M68 25/25|
|[N01](checks/N01.md)|[#1646](updates/N01-pr.md)|自身范围通过|`1f154db32a6e`|N01 2/2、N01.timing 1/1|
|[U05](checks/U05.md)|[[BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs](prs/U05-pr.md)|自身范围通过|`b9bdabb10680`|U05 4/4|
|[U07](checks/U07.md)|[#1652](updates/U07-pr.md)|自身范围通过|`f63809a8eeb1`|U07 35/35、U07.timing 1/1|
|[U08a](checks/U08a.md)|[[BACKEND] XPU 用输出指针追踪在线 Softmax 循环后的行索引](prs/U08a-pr.md)|自身范围通过|`5526d1324cab`|U08a 1/1|
|[U09](checks/U09.md)|[[TEST] Cover both branch orders in sliced XPU Add + LayerNorm](prs/U09-pr.md)|回归用例通过|`7f73b30cd5eb`|U09 6/6|
|[U12](checks/U12.md)|[[BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU](prs/U12-pr.md)|自身范围通过|`3414dd7b37bd`|U12 1/1|
|[U13](checks/U13.md)|[[XPU] Lower in-kernel tensor descriptors for BF16 tile staging](prs/U13-pr.md)|自身范围通过|`f4759a035809`|U13 1/1、U14 8/8|
|[U16](checks/U16.md)|[[BACKEND] Support indexed local pointers in XPU TLE DSA](prs/U16-pr.md)|自身范围通过|`b86f24a6e989`|U16 42/42|
|[U19](checks/U19.md)|[[BACKEND] XPU 为连续 FP32 激活增加带边界检查的双缓冲路径](prs/U19-pr.md)|自身范围通过|`7544c1f94a91`|U19 43/43、U19.timing 1/1|
|[U20](checks/U20.md)|[[LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial](prs/U20-pr.md)|自身范围通过|`197274933401`|U20 1/1|
|[U24](checks/U24.md)|[[BACKEND] Accelerate KL3 public FP32 exp2 and fix positive overflow](prs/U24-pr.md)|自身范围通过|`ba0c42ba21b2`|U24 1/1、U24.paired 1/1|
|[U26b](checks/U26b.md)|[[BACKEND] Preserve masks and fallback values on private-LM loads](prs/U26b-pr.md)|自身范围通过|`23c79d9daa71`|U26b 13/13|
|[U26c](checks/U26c.md)|[[BACKEND] Honor descriptor padding for short cluster GM-to-LM copies](prs/U26c-pr.md)|自身范围通过|`a683353c13eb`|U26c 29/29、U26c.large 1/1|
|[U26e](checks/U26e.md)|[[BACKEND] Preserve output columns in ordinary and TLE KL3 reductions](prs/U26e-pr.md)|自身范围通过|`e4702c36b4cd`|U26e 138/138|
|[U27a](checks/U27a.md)|[[BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering](prs/U27a-pr.md)|自身范围通过|`2a3911620ef8`|U27a 1/1|
|[loops](checks/loops.md)|[[BACKEND] XPU 在布局分配和循环切片时同步索引、初值与循环状态](prs/loops-pr.md)|自身范围通过|`e6caf67b543f`|loops 53/53|
