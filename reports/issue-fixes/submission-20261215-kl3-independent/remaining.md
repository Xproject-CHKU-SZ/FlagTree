# 13 项补证记录

所有路径均为包内路径。实卡一栏沿用旧回执。本轮没有新设备运行。

| 编号 | 证据及边界 | 处置 |
|---|---|---|
| [M159](evidence/remaining/M159.json) | 四组历史长输入均在 UnrollControl 失败。抽出 8 份原始 TTIR，旧提交重建库与 c4133920e + U12 的 32 个阶段及最终产物逐份一致。原库二进制缺失，当前实卡选块、融合核发射和两次独立求和绕行均未确认。 | Issue 待复核 |
| [M198](evidence/remaining/M198.json) | 基线缓存变换 20/78。独立补丁和最终 row-values 组合各为变换 78/78、二进制生成 12/12。历史单改缓存读写 0/12，旧组合 12/12。缺最终独立版及新组合的实卡读写。 | Issue 保留，PR 待复核 |
| [F18](evidence/remaining/F18.json) | 保留原 9/9 对照。只改常量匹配为 splat 数值比较，4 种写法 × 3 个块宽 × 2 种偏置周期，24/24 与同输入基线的 xpubin 哈希相同。未触发常量匹配差异。 | 待补反例 |
| [F19](evidence/remaining/F19.json) | 在同图把 Div2Mul 移至 sigmoid 优化之后，其余代码不变。24/24 编译产物与原次序一致。未观察到由次序引起的融合丢失。 | 待补反例 |
| [F32](evidence/remaining/F32.json) | GCC 11.4、LLVM 22、XTDK 19、XPU Release 环境下官方基线和 44 个最终候选均完成链接。未找到警告阻断配置。M189 的生成头缺失是独立依赖问题。 | 待补反例 |
| [F33](evidence/remaining/F33.json) | 同一 Release 构建导出 before-vectorize.mlir 和 generic0.ttir。普通字符串均为空，位置快照为 13,850 和 14,146 字节，均可重解析并校验。无同模式快照导出失败证据。 | 待补反例 |
| [U08b](evidence/remaining/U08b.json) | 原图未覆盖目标比较。FP16/i32、BF16/i16、FP32/i16 各 4 种比较 × 块宽 128、1024、8192，36/36 编译。尚缺设备结果。 | 待补反例 |
| [U15](evidence/remaining/U15.json) | 保留 op=6 的 exact GELU 源码与编译参数。n=1024、8 warps，块宽 2048、8192、16384、32768、65536 均生成二进制。未重现宽块失败，缺原失败图完整上下文。 | 待补反例 |
| [U26a](evidence/remaining/U26a.json) | 600×40999 条件选择旧对照正确。8 行、尾 5 列，FP16/BF16 × 宽 128、256、512，选择清零 6/6 编译，掩码写零 0/6 编译，另记 U26h。原归约数值差异仍缺设备对照。 | 待补反例 |
| [U27b](evidence/remaining/U27b.json) | 三精度原 600 行对照正确。固定行循环嵌动态列循环，(行,块宽) 为 (8,128)、(4,64)、(4,256)、(16,128)，三精度 12/12 编译。尚缺同布局设备错误。 | 待补反例 |
| [U28](evidence/remaining/U28.json) | SDNN 单行、双行、4 行、8 行 × 256、512、1024 列的逐行平方和共 12 组生成二进制。旧单行与双行对照正确，尚缺设备逐行乘加反例。 | 待补反例 |
| [N25](evidence/remaining/N25.json) | 保留历史 64×1024 的 fullgraph 脚本。U12 树直接指定 KL3 编译带偏置 Softmax 的 tl.exp、libdevice.exp、tl.math.exp，3/3 成功。未经过 Inductor 外部函数选择，缺修正目标后的原路径实测。 | 待补反例 |
| [M58](evidence/remaining/M58.json) | 同输入编译出 8,728 字节 xpubin，SHA-256 与原记录相同。没有同卡同负载、相同预热与同步方式的计时差异。 | 待补反例 |

## 复查入口

[实验输入](repro/counterexamples.zip) 中的两个 diff 只用于单变量对照，不在提交补丁目录。每个实验在对应树的 XPU Python 环境下运行，精确命令与环境见实验目录 test.json。lm1 仅取前 12 项，旧 nested 动态参数签名有误，U27b 使用修正后的 nested2。F33 两份快照和 M159 中间检查点见 [快照](evidence/remaining/snapshots.zip)。

U26a 派生的 [U26h](issues/U26h-issue.md) 记录独立的掩码写入编译错误。该 PR 的设备测试已附源码，尚未执行。
