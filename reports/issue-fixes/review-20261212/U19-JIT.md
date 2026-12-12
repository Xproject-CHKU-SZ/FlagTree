# U19 × U33 · 为什么含 JIT 的 sigmoid 慢于 eager

2026-12-12 · P800 KL3 · c85deb785 加 U19 通用补丁

[U38 至 U42 复测](U38-U42.html) · [U33 通用发射优化与测试](U33-default.html) · [审核表](审核.html#U19) · [U19 默认优化](U19-default.html) · [机器码与原始对照](U19.html)

4194304 个 FP32 值，官方 c85deb785 加 U19 补丁。按原例两两交替计时，JIT 63.53 µs，eager 58.41 µs。复用编译句柄后差距由 5.11 降至 0.53 µs。命中缓存后仍会处理参数、查询设备和流、构造发射元数据。原例的关键字参数还会触发通用入口。实测 #1330 对关键字回退，#1488 的显式发射缓存未自动接入。额外接入本地守卫和绑定后，与同样新建输出的 eager 接近持平。这是默认优化前的诊断，最新结果见 U33 通用发射优化。

![JIT 调用路径与成对计时](U19-JIT.svg)

## 01　还原原例差距

原始用例传入 num_warps=8、num_stages=1、is_sdnn=False。上次原样复跑为 65.486 对 60.146 µs。这次保留相同的 512 个程序、8192 元素分块、输入内容和预热后的交替顺序，把不同入口逐一与 torch.sigmoid(x) 比较。每组 5 轮，每轮 16 对，展示每轮中位数的中位数。

| 6 号卡设备事件 | 测试入口 µs | 同组 eager µs | 耗时差 µs |
| --- | --- | --- | --- |
| 原例三关键字 | 63.528 | 58.414 | +5.114 |
| 仅 num_stages=1 | 62.964 | 58.315 | +4.649 |
| 只传位置参数 | 61.406 | 57.976 | +3.430 |
| 已编译句柄 | 58.384 | 57.851 | +0.534 |
| C 发射器诊断 | 54.624 | 57.624 | -2.999 |
| eager 预分配输出 | 55.105 | 57.193 | -2.088 |

同一行的 eager 每轮重新测量。耗时差为两列统计值相减，先算差再取中位数会得到不同的数。原例和已编译句柄持有同一核对象。只传位置参数会令 num_warps 从 8 回到默认值，当前输入的二进制仍完全相同。只传 num_stages=1 与只传位置参数在同一进程的编译哈希也相同。此结论不能外推到其他核或其他编译选项。

| 主机计时，测试 / eager，µs | 原例 | 位置参数 | 编译句柄 | 直接发射 |
| --- | --- | --- | --- | --- |
| [官方补丁，4 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairs1/data.json) | 66.129 / 60.549 | 64.543 / 60.584 | 61.369 / 60.459 | 57.674 / 60.235 |
| [官方补丁，6 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairs2/data.json) | 66.698 / 60.489 | 64.124 / 60.349 | 61.424 / 60.379 | 57.874 / 60.153 |
| [工作区，4 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairsL/data.json) | 66.083 / 60.814 | 64.124 / 61.209 | 61.799 / 60.469 | 57.904 / 60.294 |

主机计时每次调用后同步，包含返回和等待。用官方原始输入复算的 SHA-256、各入口输出和两侧保护区均通过，所有完成轮次的 xpubin 哈希均为 0229bcf97a48e9a1aee9d64601534ee5c42da12beb329ac7a707d4c4b67e95ad。

[原用例](../../../work/2026-12-12/official-issue-pr/inputs/U19/case.py) · [原样复跑](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitAuto/data.json) · [新对照脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit_pairs.py) · [新对照数据](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairs2/data.json) · [优化版本](U19-default.html)

## 02　查到缓存仍然做了什么

JITFunction._bind_grid 中的 launch 在 kwargs 非空或引用全局量时进入 fallback。原例没有被捕获的全局值、预运行钩子或动态网格，入口开关也处于开启状态。单独增加取默认值的一个关键字就能触发同一分支。普通全位置参数路径仍执行 binder 和张量特化，只跳过了通用缓存键等步骤。

| 预热后 12 次调用 | 完整 run | 张量特化 | 通用键 / 核查询 | 编译 | 元数据 | 空钩子调用 |
| --- | --- | --- | --- | --- | --- | --- |
| 原例三关键字 | 12 | 24 | 12 / 12 | 0 | 12 | 24 |
| 仅 num_stages=1 | 12 | 24 | 12 / 12 | 0 | 12 | 24 |
| 只传位置参数 | 0 | 24 | 0 / 0 | 0 | 12 | 24 |
| 已编译句柄 | 0 | 0 | 0 / 0 | 0 | 12 | 24 |
| C 发射器诊断 | 0 | 0 | 0 / 0 | 0 | 0 | 24 |

每种入口的调用计数在计时环节之外采集。三个预热缓存项数量全程不变。原例 12 次查询都取到了已有核，没有调用 _pack_args 或 _do_compile。这里的缓存键针对参数特化和选项，不涉及重新生成 TTIR 或机器码。

容易漏掉的成本来自默认 HookChain。两个链的回调列表都是空的，但链对象存在。jit.py 按是否为 None 判断，因而构造 LazyDict。C 发射器又会回调进入和退出两个空链。XPULauncher 还需从签名里去掉 constexpr BLOCK，将两个指针送进 C 层。

定位位置按工作区行号记录。third_party/xpu/python/triton/runtime/jit.py 第 845 行判定回退，第 723–793 行执行绑定、选核与发射。knobs.py 第 473–474 行定义空链，compiler/compiler.py 第 617–641 行处理元数据和编译句柄。third_party/xpu/backend/driver.py 第 1087 行处理参数，第 926 行附近调钩子。

[官方 4 号卡调用计数](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path1c/data.json) · [官方 6 号卡调用计数](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path2b/data.json) · [工作区计数](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pathL1/data.json) · [调用计数与延迟探针](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit_path.py)

## 03　历史修复覆盖了哪些调用

原例能复用已编译的核，但关键字参数使它离开网格快捷入口。即使提前绑定同一个核，普通 JIT 也不会主动查询调用方的发射缓存。原生 c85deb785、加 U19 补丁的两个独立环境和本地工作区都得到相同计数。

![发射与缓存覆盖](U19-coverage.svg)

### 沿同一调用点检查三层复用

原例从 sigmoid[(512,)] 取得入口，再传入 x、y、8192 和三个编译选项 num_warps=8、num_stages=1、is_sdnn=False。输入共有 4,194,304 个 FP32 元素。所有入口先预热。在计时之外替换同内容的计数字典，跟踪真实 Python 分支和 C 调用，随后恢复字典、关闭跟踪并重新验算。

| 12 次热调 | 网格特化命中 | 进入 run | 通用键 / 核命中 | 张量特化 | 重编译 | 显式发射缓存查询 |
| --- | --- | --- | --- | --- | --- | --- |
| 原例 | 0 | 12 | 12 / 12 | 24 | 0 | 0 |
| 预取网格入口，仍传选项 | 0 | 12 | 12 / 12 | 24 | 0 | 0 |
| 只传 num_stages=1 | 0 | 12 | 12 / 12 | 24 | 0 | 0 |
| 全位置参数 | 12 | 0 | 0 / 0 | 24 | 0 | 0 |
| 全位置参数，关闭快捷入口 | 0 | 12 | 12 / 12 | 24 | 0 | 0 |
| 编译句柄 | 0 | 0 | 0 / 0 | 0 | 0 | 0 |
| 手动查询已绑定的入口 | 0 | 0 | 0 / 0 | 0 | 0 | 12 |

① #1330（2f5048a46）引入按网格复用的代理，并优化了通用缓存键。固定网格每次都能取到相同代理，代理内部从第一版起便在 kwargs 非空时回到 run。仅传 num_stages=1 和全位置参数的编译哈希一致，前者仍触发回退。关闭快捷入口后，全位置参数也会回到 run。

② #1488（e6a8799cc）加入 driver.active.flat_launchers。调用方需要显式 bind、acquire 并传入实时张量。预热后第一次 acquire 为空，绑定后同键命中，改键未命中。换输入地址、输出地址和输入值后，换址结果与新参考逐位一致。预先绑定后继续使用原例，仍未调用 acquire。

③ 驱动内部还可直接传递全部参数。原核签名有两个指针和一个 constexpr，实际只传两个指针。#1488 需要过滤 BLOCK，#1436（6ed68be5d）按运行时参数路径展开。当前官方版走 expanded，本地走 filtered。去掉 constexpr 形参、把 8192 写进核体的对照生成相同机器码，12/12 次走参数直传，但带关键字时仍有 12 次 run。

提交历史来自相邻官方 Git 版本。旧版本只在 CPU 上回放对应 Python 方法，用受控对象代替设备编译和发射。表内次数来自 P800，历史回放不计入耗时。源码行号、文件哈希、FlagGems 显式使用示例和历次本地修复的范围均在版本核对文件里。

[提交与代码定位](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage-history.json) · [历史回放脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage_history.py) · [命中计数脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage_probe.py) · [原生实测](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverNat/data.json) · [补丁实测](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverAlt/data.json) · [本地实测](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverLoc2/data.json)

### 按原例交替计时，核对版本差别

| 主机同步 µs，左列测项 / 同组 eager | 原例 | 全位置参数 | 显式绑定，键已备好 | 显式绑定，每次构造键 |
| --- | --- | --- | --- | --- |
| [原生官方，6 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverNat/data.json) | 92.733 / 60.843 | 89.948 / 60.584 | 85.508 / 60.248 | 86.978 / 60.409 |
| [官方加 U19，6 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverAlt/data.json) | 66.359 / 60.838 | 64.329 / 60.534 | 59.869 / 60.459 | 61.353 / 60.384 |
| [官方加 U19，4 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverSig/data.json) | 68.404 / 63.069 | 66.104 / 62.779 | 61.659 / 62.249 | 63.239 / 62.509 |
| [工作区，4 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverLoc2/data.json) | 69.208 / 62.909 | 66.358 / 62.814 | 61.624 / 62.204 | 63.218 / 62.359 |

每组重新测 eager，交替 5 轮，每轮 16 对，分别取每轮中位数的中位数。原例和显式绑定预分配输出，eager 新建输出。原生官方机器码前缀为 23b12b047f17，显式绑定后仍比 eager 慢 25.26 µs。U19 优化后前缀为 0229bcf97a48，调用开销成为主要余差。上表和设备事件表使用不同计时方式。

### 同分配方式下，发射缓存能省多少

| 官方加 U19，左项减右项，µs | 4 号卡，中位数及四分位区间 | 6 号卡，中位数及四分位区间 |
| --- | --- | --- |
| 原例关闭快捷入口 − 开启 | -0.419　[-0.711, -0.050] | -0.330　[-0.611, -0.050] |
| 全位置关闭快捷入口 − 开启 | +0.660　[+0.299, +1.019] | +0.680　[+0.419, +0.960] |
| 只传 num_stages=1 − 全位置 | +1.119　[+0.781, +1.421] | +1.110　[+0.841, +1.439] |
| 两指针核走展开 − 直接传参 | +0.531　[+0.171, +0.859] | +0.431　[+0.159, +0.809] |
| 原例 − 显式绑定，使用预先构造的键 | +5.549　[+5.160, +6.048] | +5.379　[+5.049, +5.950] |
| 每次构造专用键 − 使用预先构造的键 | +1.370　[+1.099, +1.690] | +1.350　[+1.059, +1.620] |
| 显式绑定，键已备好 − eager(out=) | +1.230　[+0.810, +1.639] | +1.050　[+0.590, +1.529] |
| 显式绑定，每次构造键 − eager(out=) | +2.710　[+2.118, +3.170] | +2.380　[+1.850, +2.880] |
| 显式绑定，empty_like 新建输出 − eager | +2.909　[+2.039, +3.530] | +2.780　[+1.941, +3.400] |

每项每台卡 3 × 131 对。随机排列比较组，组内交替先后，单次调用后同步。每对先相减，再取中位数。开关变更放在计时外。关闭快捷入口对原例略快，对全位置参数略慢，符合原例先经代理再回退的路径。参数直传对照只改变无 constexpr 核的驱动分支。

专用键包括已知核哈希、网格、选项、形状、类型、步长及 16 字节对齐。每次构造它多花约 1.35–1.37 µs。这只量化该测试调用方采用的键，不代表所有缓存实现。复用现成键仍然每次获取当前设备和流。双方预分配时，显式绑定仍慢于 eager(out=)，不能据上表的不同分配方式宣称已超过 eager。

[逐项对照脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage_pairs.py) · [4 号卡配对数据](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cpSig/data.json) · [6 号卡配对数据](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cpAlt/data.json)

### F38 的调用方能否复用

本地 F38 面向图融合后的 KL3 发射布局，过去的短归约结果只量化过参数打包。本次把工作区的 _p800_bound_launch.bind 和 _resource_entry 显式接到同一 sigmoid 编译结果上，实际提交设备计算。工作区能读取 _dense_launch_abi，绑定配置有 13 项，12/12 次进入带预打包布局的 C 函数。官方加 U19 环境没有这个胶囊，接入同一辅助函数后使用 12 项常规配置。普通 JIT 均未自动调用该辅助函数。

| 每次新建输出，左项减右项，µs | 官方加 U19，卡 4 | 官方加 U19，卡 6 | 工作区，卡 4 |
| --- | --- | --- | --- |
| 新建输出的 JIT − 带守卫绑定 | +7.009 | +6.750 | +7.359 |
| 带守卫绑定 − eager | -0.390 | -0.180 | -0.820 |
| 带守卫绑定 − 同一 C 函数直接调用 | +1.390 | +1.580 | +1.380 |
| 带守卫绑定 − 显式 flat 绑定 | -1.160 | -0.850 | -1.430 |
| flat 使用 empty_like − 使用固定布局分配 | +1.899 | +1.881 | +2.060 |
| flat 新构造键并按固定布局分配 − eager | +2.220 | +2.240 | +2.040 |

同样每格 393 对。第一行两边都用 _empty_strided_cuda 新建同样的输出，最后两行用于区分分配方式和键构造。第二行和 eager 的配对差中间 50% 在官方补丁卡 4 为 [−0.90, +0.08]、卡 6 为 [−0.71, +0.43] µs。两组均接近持平。工作区还有其他改动，不能把跨版本差异单独归功于 F38。

实际注册进入钩子后，原例、全位置参数和已编译句柄均触发一次，显式 flat 发射触发零次。既有带守卫入口在有钩子、开启梯度、禁用快捷入口、形状变化或地址不对齐时返回 None，调用方须走通用入口。等布局的新地址和新输入得到正确输出。未验证多设备、多流、并发、任意签名和编译选项，因此本轮保留为诊断，不切换 JIT 默认入口。

[守卫对照脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage_guard.py) · [本地辅助函数](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cgLoc/_p800_bound_launch.py) · [本地 C 实现](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cgLoc/_resource_entry.c) · [官方补丁卡 4](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cgSig/data.json) · [官方补丁卡 6](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cgAlt/data.json) · [工作区卡 4](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19cgLoc/data.json)

### D03 只在另一种网格下出现

计时结束后，另建三个同时存活且都返回 (512,) 的 lambda。原生和仅加 U19 的官方版各进入三次 _do_compile，核缓存从 3 增至 6，代理从 1 增至 4。含 D03 的工作区三次复用静态核，核和代理数量不变。三组对照都核对了输出与二进制。这里计数的是进入编译入口，与是否完成所有后端编译阶段分开。U19 原例始终用固定元组，不触发 D03。

其他旧修复中，F15 处理输入地址改变后的重复准备，N09 缩短单输出图的调用链，N10 绑定 Inductor 静态 SDNN 核，N11 修正重复 bias 槽位，N26 限制离线计时的复用。它们均未接管这一原生 JIT 调用点。

本轮 10 份实卡回执中 9 份完成，共 19,153 对有效计时。首次本地探针读取全部闭包时触及空单元，改成只读 packed_launch 后完成同版本复跑。计数、钩子与换址检查在计时外。未变更共享运行时或整模成绩。

[全部回执摘要与分位数](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage-verified.json) · [哈希和统计复核脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/coverage_audit.py) · [首次探针异常](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19coverLoc/run.log.zst) · [D03 原生复测](../../../work/2026-12-12/official-issue-pr/runs/smoke/base/D03/data.json) · [D03 原单项补丁复测](../../../work/2026-12-12/official-issue-pr/runs/smoke/fixed/D03/data.json)

## 04　每一步能解释多少时间

在测试进程中复制实际加载的 run 方法，核对未修改副本的 Python 字节码。保持同一个已编译对象、相同指针、流和网格，每次只替换一项。每个版本各做 3 × 131 组随机交错，每次发射后同步。表中为同轮完整副本减去对应简化副本的中位数，单位 µs。

| 对照干预 | 官方 4 号卡 | 官方 6 号卡 | 工作区 4 号卡 |
| --- | --- | --- | --- |
| 复用参数绑定和特化结果 | 1.320 | 1.379 | 1.020 |
| 复用缓存键及核对象 | 0.550 | 0.691 | 0.550 |
| 同时复用上述两项 | 2.010 | 2.060 | 1.700 |
| 固定当前设备和流 | 0.951 | 0.979 | 0.959 |
| 复用发射元数据，保留空钩子 | 0.790 | 0.841 | 0.770 |
| 同时省去元数据和空钩子 | 1.100 | 1.120 | 1.000 |
| 直接传两个运行时指针 | 0.719 | 0.869 | 0.880 |
| 固定各项并省去空钩子与参数过滤 | 4.858 | 4.990 | 4.768 |

组合行包含上方单项，部分步骤还可以与设备执行重叠，所以各行不能相加。固定各项的计时仍包含调用入口等开销。微测中单独按完整键查已编译对象仅约 0.09 µs，不能把绑定、特化和选项处理的成本全归给字典查找。

另用进程内临时接收函数代替 C 发射，只测开始调用到抵达 C 接口前的主机路径，每种方式 501 次。4 号卡官方补丁的原始调用为 6.16 µs，编译句柄为 2.83 µs，直接调用接收函数的测量底噪为 0.19 µs。随后恢复原发射器并重新核对输出。这个对照不包含设备执行。

[分项实验脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit_parts.py) · [官方 4 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19parts1/data.json) · [官方 6 号卡](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19parts2/data.json) · [工作区](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19partsL/data.json) · [原始统计与分位数](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit-verified.json)

## 05　设备事件为什么读到了主机时间

原探针先记录开始事件，再执行 Python 调用，最后记录结束事件并同步。若设备已处理开始事件，而主机尚未提交计算，两个事件之间就会包含设备空等的间隔。保持同一份二进制和直接发射器，只移动 8 µs 的主机等待，用 71 轮随机交错验证。

| 插入主机等待的位置 | 事件中位数 µs | 配对变化 µs | 配对变化中间 50% |
| --- | --- | --- | --- |
| 没有等待 | 54.518 | 基线 | — |
| 发射前 | 62.683 | 8.231 | 7.880 至 8.492 |
| 发射后、结束事件前 | 54.598 | 0.147 | -0.304 至 0.460 |

发射后的 8 µs 可以和约 50 µs 的设备工作重叠。发射前的等待几乎全部出现在事件读数里。这里采用多入口交错，各项绝对值与前面的两两交替对照分开看。

### 连续发射 16 次后再同步

| 51 组主机均摊 µs | 原例 | 编译句柄 | C 发射器 | eager | eager_out |
| --- | --- | --- | --- | --- | --- |
| 官方补丁，4 号卡 | 50.432 | 50.021 | 49.743 | 49.506 | 49.218 |
| 官方补丁，6 号卡 | 50.584 | 50.180 | 49.910 | 49.410 | 49.102 |
| 官方补丁，6 号卡重测 | 50.590 | 50.145 | 49.899 | 49.397 | 49.118 |
| 工作区，4 号卡 | 50.424 | 50.031 | 49.737 | 49.557 | 49.205 |

单发的 5–6 µs 差距在连发后缩小到约 1 µs。连续发射允许主机和设备并行，仍有少量差距。此处测的是批次总时间除以次数，不能据此认定两种设备实现等速。

## 06　适用范围和保留问题

前期仅定位。固定的网格、参数和流只适用于这组对照。通用实现仍需遵守设备和流变化、编译选项、张量对齐与别名、钩子注册和元数据约定。不能直接删掉选项或在跨流调用间复用固定指针。

eager 调用返回新张量，原例写入预分配输出。表中还给出了预分配 eager_out 的独立结果。C 发射对照预先取得流、固定 ABI 和元数据，保留两个空链。它只用于判断同一机器码的调用开销，不能当作通用入口成绩。

两次最初的检测错误地假定默认钩子为 None，断言失败后改查空链。4 号卡首次事件混跑在 synchronize 处超时，未计入结果。该卡后续只使用主机计时。6 号卡完成两组独立事件实验。F41 底层问题仍未关闭。

官方测试包为 c85deb785 加 U19 通用补丁。工作区沿用 feaf3f969 及已有改动构建的 loc5，旧 SDNN 接口只在测试包中适配。脚本核对运行时的 jit.py、knobs.py、driver.py 和 compiler.py 源码哈希。JIT 诊断没有修改这两份运行时，也没有改动整模成绩。

## 07　初次调用诊断的回执与复核

[调用链核验脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit_audit.py) · [核验结果](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit-verified.json) · [原始二进制](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairs2/original.xpubin) · [两版本编译清单](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/default-sources.json) · [原始异常栈](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path1b/run.log.zst) · [纯事件对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19ev0/run.log.zst)

| 运行记录 | 构建 | 卡号 | 结果 | 回执文件数 |
| --- | --- | --- | --- | --- |
| [u19path1](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path1/receipt.json) | sig3 | 4 | 钩子检查断言 | 4 |
| [u19path2](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path2/receipt.json) | sig3 | 6 | 钩子检查断言 | 4 |
| [u19path1b](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path1b/receipt.json) | sig3 | 4 | 等待超时 | 5 |
| [u19path1c](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path1c/receipt.json) | sig3 | 4 | 通过 | 5 |
| [u19path2b](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path2b/receipt.json) | sig3 | 6 | 通过 | 5 |
| [u19path2c](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19path2c/receipt.json) | sig3 | 6 | 通过 | 5 |
| [u19pathL1](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pathL1/receipt.json) | loc5 | 4 | 通过 | 5 |
| [u19parts1](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19parts1/receipt.json) | sig3 | 4 | 通过 | 5 |
| [u19parts2](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19parts2/receipt.json) | sig3 | 6 | 通过 | 5 |
| [u19partsL](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19partsL/receipt.json) | loc5 | 4 | 通过 | 5 |
| [u19pairs1](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairs1/receipt.json) | sig3 | 4 | 通过 | 5 |
| [u19pairs2](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairs2/receipt.json) | sig3 | 6 | 通过 | 5 |
| [u19pairsL](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pairsL/receipt.json) | loc5 | 4 | 通过 | 5 |
