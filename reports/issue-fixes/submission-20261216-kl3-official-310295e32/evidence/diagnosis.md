# 失败原因和对应复验

本轮保留所有基线、单项对照和交叉回归的真实退出码。编译提前中止且没有逐项报告时，按一次进程失败列示。相同测试可能出现在多棵源码树上。

[失败与复验逐项对照](failures.csv) · [设备用例](device-cases.csv) · [计时样本](timing.csv) · [测试输出](details.json)

## 交付补丁仍可见的失败

- [F24 数值修复](../checks/F24.md)的混合套件为 30/45。单独统计仿射 27/27、[非 SDNN 空核](empty.md) 3/18。原先 15 项错误逐项相同。仅在另加 M175 的对照树上，空核为 18/18。
- [M202](../checks/M202.md)的解释器主机检查 21/21。设备直传会在解释器前将 FP64 缩窄为 FP32，原套件保留 4/6。按字节上传并恢复 FP64 视图后为 4/4。设备直传问题仍在。

## 分项复测

|发生失败的构建及作业|环境|失败记录|对应复验树|实测结论|
|---|---|---:|---|---|
|[fiveNumeric / sdnn](../checks/F24.md)|实卡|15|fiveEmpty|同名用例通过|
|[M202 / M202](../checks/M202.md)|实卡|2|M202|输入按字节恢复，原直传仍受限|
|[base / empty-cores](../checks/M175.md)|实卡|15|M175|同名用例通过|
|[base / M175](../checks/M175.md)|实卡|45|M175|同名用例通过|
|[base / U37](../checks/F24.md)|实卡|12|fiveNumeric|同名用例通过|
|[base / U33](../checks/F24.md)|实卡|27|fiveNumeric|同名用例通过|
|[base / U14](../checks/U13.md)|实卡|6|U13|同名用例通过|
|[base / U26h.original](../checks/U26h.md)|实卡|10|U26h|同名用例通过|
|[base / D03](../checks/D03.md)|实卡|7|D03|同名用例通过|
|[base / D03.timing](../checks/D03.md)|实卡|1|D03|同入口重测通过|
|[base / D05](../checks/D05.md)|实卡|71|D05|同名用例通过|
|[base / F17](../checks/F17.md)|实卡|2|F17|同名用例通过|
|[base / F17.origin](../checks/F17.md)|实卡|1|F17|同入口重测通过|
|[base / F21](../checks/F21.md)|实卡|90|F21|同名用例通过|
|[base / F24](../checks/F24.md)|实卡|37|fiveNumeric|同名用例通过|
|[base / M128](../checks/M128.md)|实卡|181|fiveLoads|同名用例通过|
|[base / M139](../checks/M139.md)|实卡|1|M139|同名用例通过|
|[base / M197](../checks/M197.md)|实卡|27|M197|同名用例通过|
|[base / M198](../checks/M128.md)|实卡|12|fiveLoads|同名用例通过|
|[base / M202](../checks/M202.md)|实卡|5|M202|输入按字节恢复，原直传仍受限、同名用例通过、保留原始位型|
|[base / N01](../checks/N01.md)|实卡|2|N01|同名用例通过|
|[base / U05](../checks/U05.md)|实卡|4|U05|同名用例通过|
|[base / U07](../checks/U07.md)|实卡|35|U07|同名用例通过|
|[base / U08a](../checks/U08a.md)|实卡|1|U08a|同名用例通过|
|[base / U12](../checks/U12.md)|实卡|1|U12|同名用例通过|
|[base / U16](../checks/U16.md)|实卡|23|U16|同名用例通过|
|[base / U19](../checks/U19.md)|实卡|25|U19|同名用例通过|
|[base / U20](../checks/U20.md)|实卡|1|U20|同名用例通过|
|[base / U24](../checks/U24.md)|实卡|1|U24|同名用例通过|
|[base / U26b](../checks/U26b.md)|实卡|13|U26b|同名用例通过|
|[base / U26c](../checks/U26c.md)|实卡|22|U26c|同名用例通过|
|[base / U26c.large](../checks/U26c.md)|实卡|1|U26c|同名用例通过|
|[base / U27a](../checks/U27a.md)|实卡|1|U27a|同名用例通过|
|[base / loops](../checks/loops.md)|实卡|29|loops|同名用例通过|
|[base / U06](../checks/F24.md)|实卡|1|fiveNumeric|同名用例通过|
|[base / U29c](../checks/F24.md)|实卡|1|fiveNumeric|同名用例通过|
|[base / sdnn.stats](../checks/F24.md)|实卡|27|fiveNumeric|同名用例通过|
|[base / rounding](../checks/F24.md)|实卡|78|fiveNumeric|同名用例通过|
|[base / words.cover](../checks/F24.md)|实卡|44|fiveNumeric|同名用例通过|
|[fiveWordsCore / words](../checks/F24.md)|实卡|18|fiveNumeric|同名用例通过|
|[fiveCold / rounding](../checks/F24.md)|实卡|21|fiveRows|同名用例通过|
|[F24 / rounding](../checks/F24.md)|实卡|60|fiveNumeric|同名用例通过|
|[sdnnOnly / sdnn-legacy](../checks/F24.md)|实卡|15|fiveEmpty|同名用例通过|
|[M198 / M198](../checks/M128.md)|实卡|12|fiveLoads|同名用例通过|
|[M194 / M194](../checks/M174.md)|实卡|3|fiveRaw|同名用例通过|
|[wordssolo / words](../checks/F24.md)|实卡|12|fiveNumeric|同名用例通过|
|[M128 / M198](../checks/M128.md)|实卡|9|fiveLoads|同名用例通过|
|[F24alone / rounding](../checks/F24.md)|实卡|78|fiveNumeric|同名用例通过|
|[roundRows / extra.rounding](../checks/F24.md)|实卡|24|fiveNumeric|同名用例通过|
|[roundJit / extra.rounding](../checks/F24.md)|实卡|36|fiveNumeric|同名用例通过|
|[base / U13](../checks/U13.md)|离线探针|1|U13|同名用例通过|
|[base / U14](../checks/U13.md)|离线探针|3|U13|同名用例通过|
|[base / U14](../checks/U13.md)|主机套件|1|U13|同名用例通过|
|[base / U33](../checks/F24.md)|主机套件|44|fiveNumeric|同名用例通过|
|[base / F24](../checks/F24.md)|主机套件|2|fiveNumeric|同名用例通过|
|[base / rounding](../checks/F24.md)|主机套件|1|fiveNumeric|同入口重测通过|
|[base / sdnn](../checks/F24.md)|主机套件|26|fiveNumeric|同名用例通过|
|[base / M198](../checks/M128.md)|主机套件|58|fiveLoads|同名用例通过|
|[base / M194](../checks/M174.md)|离线探针|3|fiveRaw|同名用例通过|
|[base / F22](../checks/F22.md)|主机套件|1|F22|同名用例通过|
|[base / M168](../checks/M168.md)|主机套件|7|M168|同名用例通过|
|[base / U26h](../checks/U26h.md)|主机套件|6|U26h|同名用例通过|
|[base / U38](../checks/U38.md)|离线探针|6|U38solo|同名用例通过|
|[base / words](../checks/F24.md)|主机套件|6|fiveNumeric|同名用例通过|
|[base / F21](../checks/F21.md)|主机套件|128|F21|同名用例通过|
|[base / M09](../checks/M09.md)|离线探针|2|M09|同名用例通过|
|[base / M124](../checks/M124.md)|主机套件|6|M124|同名用例通过|
|[base / M197](../checks/M197.md)|主机套件|6|M197|同名用例通过|
|[base / M202](../checks/M202.md)|主机套件|7|M202|同名用例通过|
|[base / M68](../checks/M68.md)|主机套件|20|M68|同名用例通过|
|[base / U07](../checks/U07.md)|离线探针|1|U07|同名用例通过|
|[base / U08a](../checks/U08a.md)|离线探针|1|U08a|同名用例通过|
|[base / U16](../checks/U16.md)|主机套件|15|U16|同名用例通过|
|[base / U26b](../checks/U26b.md)|离线探针|2|U26b|同名用例通过|
|[base / U26e](../checks/U26e.md)|主机套件|3|U26e|同名用例通过|
|[base / loops](../checks/loops.md)|主机套件|24|loops|同名用例通过|
|[base / inverse](../checks/F24.md)|主机套件|42|fiveNumeric|同名用例通过|
|[base / guardfp32](../checks/F24.md)|主机套件|1|fiveNumeric|同名用例通过|
|[base / guardfp16](../checks/F24.md)|主机套件|1|fiveNumeric|同名用例通过|
|[base / guardbf16](../checks/F24.md)|主机套件|1|fiveNumeric|同名用例通过|
|[M174 / M194](../checks/M174.md)|离线探针|3|fiveRaw|同名用例通过|
|[sdnnOnly / sdnn](../checks/F24.md)|主机套件|2|fiveNumeric|同名用例通过|
|[M128 / M198](../checks/M128.md)|主机套件|58|fiveLoads|同名用例通过|
|[F24alone / rounding](../checks/F24.md)|主机套件|1|fiveNumeric|同入口重测通过|
|[U13solo / U14](../checks/U13.md)|离线探针|3|U13|同名用例通过|
|[F24alone / inverse](../checks/F24.md)|主机套件|42|fiveNumeric|同名用例通过|
|[F24alone / guardfp32](../checks/F24.md)|主机套件|1|fiveNumeric|同名用例通过|
|[F24alone / guardfp16](../checks/F24.md)|主机套件|1|fiveNumeric|同名用例通过|
|[F24alone / guardbf16](../checks/F24.md)|主机套件|1|fiveNumeric|同名用例通过|
