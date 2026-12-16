# 本轮逐项归因

[57 条失败与同项通过回执](dependency-failures.csv) · [依赖判定](../fix-vs-tests.md) · [空核 18 项](empty.csv)

|对照|失败数|原因|同项复验|
|---|---:|---|---|
|数学修复单独编译 raw|3|晚链接引入不匹配的 SDNN 位码|按目标选库后编译 3/3，设备 3/3|
|取负移除 U37|6|计算时负零被构造成正零|恢复标量符号后 24/24|
|上述构建的常量切换|12|标量构造和发射缓存都没有保留符号|完整修复 12/12|
|保留标量构造，未改缓存键|21|复用错误内核，9 个填充及 12 个常量切换失败|加入缓存修复后 21/21，套件 78/78|
|数值整合树空核回归|15|非 SDNN 多结果归约丢失有效元素谓词，错误同基线|另加 M175 后空核 18/18，仿射仍 27/27|

57 条记录包含不同树上的重复输入。前三类对照用来分离构造、缓存和数学实现的作用。最后一类仍在本组补丁树上失败。

## 上一轮全量复验

下表和路径保留原作业及原实测树标签，分组链接指向当前汇总。历史对照不计作本次整合补丁的独立验证。


[逐用例明细](failures.csv) · [原队列 110 组](queue.csv) · [设备自检与租约](device-checks.csv) · [设备分项结果](device-cases.csv) · [输入与测量](details.json)

每条记录按来源树、作业和用例对应修复后的测试及回执。未产出分项的编译或入口失败以进程为单位记录。不同树的同一用例、同一错误后的连带失败，以及拆开的编译诊断都有各自记录，各行不能相加作为独立缺陷数量。

|设备作业阶段|全部通过|含失败|
|---|---:|---:|
|基线|3|37|
|前置对照|2|3|
|自身|44|6|
|组合|17|4|

另有一次 [M174 基线故障](M174.md)。修复后 8 项均通过，原基线后 3 项在同进程报错后没有单独执行内核。设备作业表计入修复版复验，原故障保留在原队列和失败明细中。

## 归因边界

- M202 的 2 项直传失败在基线和修复版都可见。FP64 输入被设备上传路径降至 FP32。修改复现入口后先逐字节检查输入，再核对舍入结果与保护区。直传问题仍存在。
- [sdnn 空核](empty.md)的 15 项失败在加入行修复前后完全相同，M175 修复该归约分支。行仿射独立比较 0/27 → 27/27。U06 的 SDNN 最大绝对误差由 11.80043 降到 0.00000191。U29c 的基线路径缺少 math_rsqrt 链接符号，替代表达式另有 456251 项错误。修正目标位码和行读取后，两种实现都没有错误。
- U26h 基线 6 项写掩码编译失败，4 项 select 对照超差。宽 256 的最大误差为 1207 和 1875，宽 512 为 1237 和 2316，均超过只错末 5 列的 115 上界。修复后 88/88，并已逐份核对 20 条换输入与保护区记录。
- F24 的 BF16 舍入单独通过 57/57。只加入行修复后掩码统计通过 54/54，另 24 项失败。仅加缓存键与负零修复后这 24 项通过，统计仍为 18/54。完整组合 78/78。
- U19 的 25 项基线失败是新选项和元数据缺失。N01 的 2 项是指令检查失败。两者的[耗时中位数](timing.csv)均下降，仍比各自同次 eager 慢。

## 对应路径

|故障和对照来源|分组|原结果|复验构建|记录类型|
|---|---|---|---|---|
|base / U13 · 离线探针|[U13](../checks/U13.md)|0/1|U13|同名用例通过|
|base / U14 · 离线探针|[U13](../checks/U13.md)|1/4|U13|同名用例通过|
|base / U14 · 主机套件|[U13](../checks/U13.md)|10/11|U13|同名用例通过|
|base / U33 · 主机套件|[U33](../checks/F24.md)|0/44|U33|同名用例通过|
|base / F24 · 主机套件|[F24](../checks/F24.md)|0/2|F24|同名用例通过|
|base / rounding · 主机套件|[F24](../checks/F24.md)|未生成分项结果（退出码 1）|F24|同入口重测通过|
|base / sdnn · 主机套件|[sdnn](../checks/F24.md)|10/36|sdnn|同名用例通过|
|base / M198 · 主机套件|[M198](../checks/M128.md)|32/90|M198|同名用例通过|
|base / M194 · 离线探针|[M194](../checks/M174.md)|0/3|M194|同名用例通过|
|base / F22 · 主机套件|[F22](../checks/F22.md)|0/1|F22|同名用例通过|
|base / M168 · 主机套件|[M168](../checks/M168.md)|1/8|M168|同名用例通过|
|base / U26h · 主机套件|[U26h](../checks/U26h.md)|6/12|U26h|同名用例通过|
|base / U38 · 离线探针|[U38](../checks/U38.md)|0/6|U38solo|同名用例通过|
|base / words · 主机套件|[words](../checks/F24.md)|0/6|wordssolo|同名用例通过|
|base / F21 · 主机套件|[F21](../checks/F21.md)|1/129|F21|同名用例通过|
|base / M09 · 离线探针|[M09](../checks/M09.md)|1/3|M09|同名用例通过|
|base / M124 · 主机套件|[M124](../checks/M124.md)|0/6|M124|同名用例通过|
|base / M197 · 主机套件|[M197](../checks/M197.md)|36/42|M197|同名用例通过|
|base / M202 · 主机套件|[M202](../checks/M202.md)|14/21|M202|同名用例通过|
|base / M68 · 主机套件|[M68](../checks/M68.md)|5/25|M68|同名用例通过|
|base / U07 · 离线探针|[U07](../checks/U07.md)|0/1|U07|同名用例通过|
|base / U08a · 离线探针|[U08a](../checks/U08a.md)|0/1|U08a|同名用例通过|
|base / U16 · 主机套件|[U16](../checks/U16.md)|8/23|U16|同名用例通过|
|base / U26b · 离线探针|[U26b](../checks/U26b.md)|0/2|U26b|同名用例通过|
|base / U26e · 主机套件|[U26e](../checks/U26e.md)|3/6|U26e|同名用例通过|
|base / loops · 主机套件|[loops](../checks/loops.md)|0/24|loops|同名用例通过|
|sdnnOnly / sdnn · 主机套件|[sdnn](../checks/F24.md)|34/36|sdnn|同名用例通过|
|M128 / M198 · 主机套件|[M198](../checks/M128.md)|32/90|M198|同名用例通过|
|F24alone / rounding · 主机套件|[F24](../checks/F24.md)|未生成分项结果（退出码 1）|F24|同入口重测通过|
|U13solo / U14 · 离线探针|[U13](../checks/U13.md)|1/4|U13|同名用例通过|
|base / inverse · 主机套件|[F24](../checks/F24.md)|0/42|F24|同名用例通过|
|F24alone / inverse · 主机套件|[F24](../checks/F24.md)|0/42|F24|同名用例通过|
|base / guard · 主机套件|[F24](../checks/F24.md)|未生成分项结果（退出码 1）|F24|三种行保护编译通过|
|F24alone / guard · 主机套件|[F24](../checks/F24.md)|未生成分项结果（退出码 1）|F24|三种行保护编译通过|
|base / guardfp32 · 主机套件|[F24](../checks/F24.md)|编译失败，LLVM 无法反转选择谓词|F24|同名用例通过|
|base / guardfp16 · 主机套件|[F24](../checks/F24.md)|编译失败，LLVM 无法反转选择谓词|F24|同名用例通过|
|base / guardbf16 · 主机套件|[F24](../checks/F24.md)|编译失败，LLVM 无法反转选择谓词|F24|同名用例通过|
|F24alone / guardfp32 · 主机套件|[F24](../checks/F24.md)|编译失败，LLVM 无法反转选择谓词|F24|同名用例通过|
|F24alone / guardfp16 · 主机套件|[F24](../checks/F24.md)|编译失败，LLVM 无法反转选择谓词|F24|同名用例通过|
|F24alone / guardbf16 · 主机套件|[F24](../checks/F24.md)|编译失败，LLVM 无法反转选择谓词|F24|同名用例通过|
|base / empty-cores · 实卡|[M175](../checks/M175.md)|3/18|M175|同名用例通过|
|sdnn / sdnn · 实卡|[sdnn](../checks/F24.md)|30/45（空核 3/18）（仿射 27/27）|sdnn175|同名用例通过|
|F24 / rounding · 实卡|[F24](../checks/F24.md)|18/78|roundJit、roundRows|同名用例通过|
|sdnnOnly / sdnn-legacy · 实卡|[sdnn](../checks/F24.md)|114/129（空核 3/18）（仿射 27/27）|sdnn175|同名用例通过|
|M198 / M198 · 实卡|[M198](../checks/M128.md)|0/12|M198pair|同名用例通过|
|M194 / M194 · 实卡|[M194](../checks/M174.md)|0/3|mathpair|同名用例通过|
|U38words / words.cover · 实卡|[words](../checks/F24.md)|42/54|wordsJit|同名用例通过|
|M202 / M202 · 实卡|[M202](../checks/M202.md)|4/6|M202|输入按字节恢复，原直传仍受限|
|base / M175 · 实卡|[M175](../checks/M175.md)|15/60（空核 3/18）|M175|同名用例通过|
|base / U37 · 实卡|[U33](../checks/F24.md)|0/12|U33|同名用例通过|
|base / U33 · 实卡|[U33](../checks/F24.md)|71/98|U33|同名用例通过|
|base / U14 · 实卡|[U13](../checks/U13.md)|2/8|U13|同名用例通过|
|base / U26h.original · 实卡|[U26h](../checks/U26h.md)|2/12|U26h|同名用例通过|
|base / D03 · 实卡|[D03](../checks/D03.md)|0/7|D03|同名用例通过|
|base / D03.timing · 实卡|[D03](../checks/D03.md)|未生成分项结果（退出码 1）|D03|同入口重测通过|
|base / D05 · 实卡|[D05](../checks/D05.md)|18/89（空核 3/18）|D05|同名用例通过|
|base / F17 · 实卡|[F17](../checks/F17.md)|0/2|F17|同名用例通过|
|base / F17.origin · 实卡|[F17](../checks/F17.md)|未生成分项结果（退出码 1）|F17|同入口重测通过|
|base / F21 · 实卡|[F21](../checks/F21.md)|12/102|F21|同名用例通过|
|base / F24 · 实卡|[F24](../checks/F24.md)|20/57|F24|同名用例通过|
|base / M128 · 实卡|[M128](../checks/M128.md)|52/233|M128|同名用例通过|
|base / M139 · 实卡|[M139](../checks/M139.md)|0/1|M139|同名用例通过|
|base / M197 · 实卡|[M197](../checks/M197.md)|4/31|M197|同名用例通过|
|base / M198 · 实卡|[M198](../checks/M128.md)|0/12|M198pair|同名用例通过|
|base / M202 · 实卡|[M202](../checks/M202.md)|1/6|M202|保留原始位型、同名用例通过、输入按字节恢复，原直传仍受限|
|base / N01 · 实卡|[N01](../checks/N01.md)|0/2|N01|同名用例通过|
|base / U05 · 实卡|[U05](../checks/U05.md)|0/4|U05|同名用例通过|
|base / U07 · 实卡|[U07](../checks/U07.md)|0/35|U07|同名用例通过|
|base / U08a · 实卡|[U08a](../checks/U08a.md)|0/1|U08a|同名用例通过|
|base / U12 · 实卡|[U12](../checks/U12.md)|0/1|U12|同名用例通过|
|base / U16 · 实卡|[U16](../checks/U16.md)|19/42|U16|同名用例通过|
|base / U19 · 实卡|[U19](../checks/U19.md)|18/43|U19|同名用例通过|
|base / U20 · 实卡|[U20](../checks/U20.md)|0/1|U20|同名用例通过|
|base / U24 · 实卡|[U24](../checks/U24.md)|0/1|U24|同名用例通过|
|base / U26b · 实卡|[U26b](../checks/U26b.md)|0/13|U26b|同名用例通过|
|base / U26c · 实卡|[U26c](../checks/U26c.md)|7/29|U26c|同名用例通过|
|base / U26c.large · 实卡|[U26c](../checks/U26c.md)|0/1|U26c|同名用例通过|
|base / U27a · 实卡|[U27a](../checks/U27a.md)|0/1|U27a|同名用例通过|
|base / loops · 实卡|[loops](../checks/loops.md)|24/53|loops|同名用例通过|
|base / U06 · 实卡|[sdnn](../checks/F24.md)|0/1|sdnn|同名用例通过|
|base / U29c · 实卡|[sdnn](../checks/F24.md)|0/1|sdnn|同名用例通过|
|base / sdnn.stats · 实卡|[sdnn](../checks/F24.md)|0/27|sdnn|同名用例通过|
|base / rounding · 实卡|[F24](../checks/F24.md)|0/78|roundJit、roundRows|同名用例通过|
|base / words.cover · 实卡|[words](../checks/F24.md)|10/54|wordsJit、wordssolo|同名用例通过|
|wordssolo / words · 实卡|[words](../checks/F24.md)|48/60|wordsJit|同名用例通过|
|U33solo / U37 · 实卡|[U33](../checks/F24.md)|2/12|U33|同名用例通过|
|M128 / M198 · 实卡|[M198](../checks/M128.md)|3/12|M198pair|同名用例通过|
|F24alone / rounding · 实卡|[F24](../checks/F24.md)|0/78|roundJit、roundRows|同名用例通过|
|roundRows / extra.rounding · 实卡|[F24](../checks/F24.md)|54/78|roundJit|同名用例通过|
|roundJit / extra.rounding · 实卡|[F24](../checks/F24.md)|42/78|roundRows|同名用例通过|
|base / M174 · 实卡|[M174](../checks/M174.md)|运行后自检异常|M174|同名用例通过|
