# 全量复核 · 36 组

带 # 的编号为已有官方记录，其余为本地编号。每组链接包含对应的 Issue、PR、补丁顺序和逐项验证。表内按交付树分别统计。跨树合计按测试文件哈希、用例名和存储配置去重，无单独测试文件时使用执行载荷哈希。原始与附加回执分列，未计入基线、前置、组合或模型回放。构建、编译器及接口类修复的实卡读写只核对运行，具体机制由主机及离线检查验证。

|组|Issue|PR|精度或机制|实卡通过项|判定|
|---|---|---|---|---|---|
|U26h|[U26h](issues/U26h-issue.md)|[U26h](prs/U26h-pr.md)|FP16、BF16、FP32|[94/94](checks/U26h.md)|已核验所述范围|
|M174|[M174](issues/M174-issue.md)|[M174](prs/M174-pr.md)|FP16、BF16、FP32|[11/11](checks/M174.md)|已核验所述范围|
|M188|[M188](issues/M188-issue.md)|[M188](prs/M188-pr.md)|构建与 ABI|[3/3](checks/M188.md)|已核验所述范围|
|U38|[U38](issues/U38-issue.md)|[U38](prs/U38-pr.md)|FP16、BF16、FP32|[40/40](checks/U38.md)|已核验所述范围|
|D03|[D03](issues/D03-issue.md)|[D03](prs/D03-pr.md)|缓存键|[8/11](checks/D03.md)|暂缓，短块改写尾部保护区|
|D05|[#1962](updates/D05-issue.md)|[D05](prs/D05-pr.md)|FP16、BF16、FP32|[89/89](checks/D05.md)|已核验所述范围|
|F17|[#1248](updates/F17-issue.md)|[F17](prs/F17-pr.md)|FP32|[7/7](checks/F17.md)|已核验所述范围|
|F21|[#1458](updates/F21-issue.md)|[#1465](updates/F21-pr.md)|FP16、BF16、FP32|[102/102](checks/F21.md)|已核验所述范围|
|F22|[#1640](updates/F22-issue.md)|[#1641](updates/F22-pr.md)|编译器类型检查|[6/6](checks/F22.md)|已核验所述范围|
|F24|[#1642](updates/F24-issue.md)|[#1643](updates/F24-pr.md)|FP16、BF16、FP32、INT8/16/32/64、UINT8|[399/414](checks/F24.md)|本次修复范围通过，非 SDNN 空核另列|
|M09|[M09](issues/M09-issue.md)|[M09](prs/M09-pr.md)|入口名和文件名|[5/5](checks/M09.md)|已核验所述范围|
|M124|[M124](issues/M124-issue.md)|[M124](prs/M124-pr.md)|FP16、BF16、FP32|[20/24](checks/M124.md)|暂缓，FP16 向量编译失败，基线另遇 NoC 超时|
|M128|[M128](issues/M128-issue.md)|[M128](prs/M128-pr.md)|FP16、BF16、FP32、INT8、INT32、布尔|[245/245](checks/M128.md)|已核验所述范围|
|M139|[M139](issues/M139-issue.md)|[M139](prs/M139-pr.md)|FP32|[3/3](checks/M139.md)|已核验所述范围|
|M168|[M168](issues/M168-issue.md)|[M168](prs/M168-pr.md)|编译重试|[3/3](checks/M168.md)|已核验所述范围|
|M175|[M175](issues/M175-issue.md)|[M175](prs/M175-pr.md)|FP16、BF16、FP32|[60/60](checks/M175.md)|已核验所述范围|
|M189|[M189](issues/M189-issue.md)|[M189](prs/M189-pr.md)|生成依赖和构建|[3/3](checks/M189.md)|已核验所述范围|
|M197|[M197](issues/M197-issue.md)|[M197](prs/M197-pr.md)|FP16、BF16、FP32|[31/31](checks/M197.md)|已核验所述范围|
|M202|[M202](issues/M202-issue.md)、[M203](issues/M203-issue.md)|[M202](prs/M202-pr.md)|5 种 FP8、FP16、BF16、FP32、FP64|[191/193](checks/M202.md)|限解释器，保留 FP64 后通过|
|M68|[M68](issues/M68-issue.md)|[M68](prs/M68-pr.md)|FP16、BF16、FP32|[25/25](checks/M68.md)|已核验所述范围|
|N01|[#1645](updates/N01-issue.md)|[#1646](updates/N01-pr.md)|FP32|[3/3](checks/N01.md)|已核验所述范围|
|U05|[U05](issues/U05-issue.md)|[U05](prs/U05-pr.md)|FP32|[5/5](checks/U05.md)|已核验所述范围|
|U07|[#1651](updates/U07-issue.md)|[#1652](updates/U07-pr.md)|FP32|[36/36](checks/U07.md)|已核验所述范围|
|U08a|[U08a](issues/U08a-issue.md)|[U08a](prs/U08a-pr.md)|FP16、BF16、FP32|[3/3](checks/U08a.md)|已核验所述范围|
|U09|[U09](supplement/U09-issue.md)|[U09](prs/U09-pr.md)|FP32|[6/6](checks/U09.md)|仅回归测试，不作缺陷修复|
|U12|[U12](issues/U12-issue.md)|[U12](prs/U12-pr.md)|目标解析|[5/5](checks/U12.md)|已核验所述范围|
|U13|[U13](issues/U13-issue.md)|[U13](prs/U13-pr.md)|FP16、BF16、FP32|[11/11](checks/U13.md)|已核验所述范围|
|U16|[U16](supplement/U16-issue.md)|[U16](prs/U16-pr.md)|FP16、BF16、FP32、INT32|[42/42](checks/U16.md)|接口支持需求|
|U19|[U19](issues/U19-issue.md)|[U19](prs/U19-pr.md)|FP32|[44/44](checks/U19.md)|已核验所述范围|
|U20|[U20](issues/U20-issue.md)|[U20](prs/U20-pr.md)|FP32|[1/1](checks/U20.md)|已核验所述范围|
|U24|[U24](issues/U24-issue.md)|[U24](prs/U24-pr.md)|FP32|[3/3](checks/U24.md)|已核验所述范围|
|U26b|[U26b](issues/U26b-issue.md)|[U26b](prs/U26b-pr.md)|FP16、BF16、FP32|[13/19](checks/U26b.md)|暂缓，FP32 写回编译失败|
|U26c|[U26c](issues/U26c-issue.md)|[U26c](prs/U26c-pr.md)|FP16、BF16、FP32、INT32|[30/30](checks/U26c.md)|已核验所述范围|
|U26e|[U26e](issues/U26e-issue.md)|[U26e](prs/U26e-pr.md)|FP16、BF16、FP32|[138/138](checks/U26e.md)|已核验所述范围|
|U27a|[U27a](issues/U27a-issue.md)|[U27a](prs/U27a-pr.md)|FP16、BF16、FP32|[13/13](checks/U27a.md)|已核验所述范围|
|loops|[M103](issues/M103-issue.md)、[M119](issues/M119-issue.md)、[M135](issues/M135-issue.md)、[M140](issues/M140-issue.md)、[M141](issues/M141-issue.md)、[M169](issues/M169-issue.md)、[M31](issues/M31-issue.md)、[M32](issues/M32-issue.md)|[loops](prs/loops-pr.md)|FP16、BF16、FP32|[53/53](checks/loops.md)|已核验所述范围|

另有 [M158 问题稿](issues/M158-issue.md) 未形成 PR，见[模型回放](evidence/M158.md)。
