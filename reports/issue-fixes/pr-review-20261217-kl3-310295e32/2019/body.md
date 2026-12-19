关联 Issue　#2005

全新目录并行构建时，Ninja 可能在 `CTAEncodingAttr.h.inc` 等头文件生成前就开始编译 XPU 分析代码。`TritonXPUAnalysis` 声明了 XPU 自身的生成依赖，遗漏了公共 IR 和 GPU IR 的生成目标。

## 修改内容

- 在 `NewAnalysis/CMakeLists.txt` 中将 `TritonTableGen` 和 `TritonGPUTableGen` 加入分析库的 `DEPENDS`。
- 同时加入 GPU 属性、CTA 属性、类型接口及操作接口四个生成目标，确保分析对象在头文件就绪后编译。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `8c592b1bf`](https://github.com/f-zhaoweiming/FlagTree/commit/8c592b1bff7324169e2a2e8444398b9af8c9a0b8)。

- Ninja 依赖图中可查到的目标从 0/6 增至 6/6。冷构建完成 10 个分析对象的编译，随后成功链接并加载运行库。
- 新构建库与实卡加载库的哈希一致。FP16、BF16 和 FP32 读写回归 3/3 通过。

基线竞态只在部分并行调度下触发，复核时以构建依赖图和冷构建结果共同判定。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 3/3 通过。本次重跑构建专项通过。

## 复现方法

[M189-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M189-repro.zip) · [M189-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M189-precision.zip)

为基线和修复版各配置一个全新的 XPU Release 构建目录，将 `BUILD_DIR` 分别指向对应目录。以下检查无需设备。

```bash
ninja -C "$BUILD_DIR" -t query cmake_object_order_depends_target_obj.TritonXPUAnalysis
ninja -C "$BUILD_DIR" TritonXPUAnalysis
ninja -C "$BUILD_DIR" triton
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M189` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![并行冷构建的 TableGen 依赖的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M189.png)

</details>
