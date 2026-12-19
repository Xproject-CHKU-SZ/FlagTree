关联 Issue　#1991

新 SDNN 对象可能带有比现有库更早的归档时间戳，导致 Ninja 跳过重新链接。旧对象还可能使用按引用传参的 `createDeviceCall` 接口，链接成功后仍在 Python 导入阶段失败。

## 修改内容

- `xpu.py` 按字节比较对象文件。内容相同时保留原文件，有变化时用同目录临时文件原子替换，让 Ninja 识别更新。
- `CMakeLists.txt` 在预编译对象和 `CMAKE_NM` 都可用时检查未定义符号。对象不可读或仍引用旧的 `ValueRange&` 接口时，配置阶段直接报错。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `ecdcab45f`](https://github.com/f-zhaoweiming/FlagTree/commit/ecdcab45f4769879473cd71e26433fa8967ee15e)。

- 独立补丁通过 3/3 个复制场景和 4/4 个 ABI 检查，涵盖旧时间戳、旧接口和损坏对象。
- 独立补丁的 FP16、BF16、FP32 实卡 SDNN 读写通过 3/3。
- 包含 INT64 双字搬运修复的组合版本另通过整数实卡回归 84/84。

84 项整数结果依赖额外的 INT64 搬运改动，不能单独归于此构建补丁。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 3/3 通过。主机 1/1 通过。本次重跑构建专项通过。

## 复现方法

[sdnn-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/sdnn-repro.zip) · [M188-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M188-precision.zip)

在 `sdnn-repro.zip` 解压目录运行主机检查。将 `FLAGTREE_SRC` 指向已安装匹配 SDNN 对象的候选源码树，准备 CMake 3.20 以上版本、Ninja、nm 和 C++ 编译器。

```bash
python3 check_m188.py --src "$FLAGTREE_SRC"
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M188` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![SDNN 预编译对象与 ABI 检查的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M188.png)

</details>
