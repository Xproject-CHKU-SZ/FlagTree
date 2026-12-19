关联 Issue　#1999

XPU 后端直接用完整入口符号生成汇编缓存和 ELF 临时文件名。较长的内核名加上工具后缀后可能超过文件系统的单个文件名长度限制，导致编译或加载失败。

## 修改内容

- `compiler.py` 仅对 UTF-8 长度超过 128 字节的入口名使用规范化前缀和完整 SHA-256 摘要。元数据中的 `original_name` 保留原名。
- `triton_xpu.cc` 直接重命名 LLVM 函数，保持调用和元数据引用有效。入口未定义、新名为空或与其他符号冲突时拒绝改名。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `c825303da`](https://github.com/f-zhaoweiming/FlagTree/commit/c825303da75fb2647d3bcb7aea67ff9faed2c96a)。

- 离线编译由 1/3 提升到 3/3。FP32 实卡作业通过 1/1，在同一脚本中检查 3 种入口名的加载、发射与写回。
- 长入口的 FP16、BF16 补测通过 4/4。

验证覆盖 3 种长度的入口名，未穷举不同文件系统的路径长度限制。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 5/5 通过。主机 3/3 通过。另有 8 项补测通过，包含重复覆盖时单独计数。

## 复现方法

[M09-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M09-repro.zip) · [M09-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M09-precision.zip)

在 `M09-repro.zip` 解压目录运行。脚本会捕获编译异常，需确认输出的 3 条记录都有 `mismatches` 字段且值均为 0。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M09` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![超长内核名与 ELF 转换的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M09.png)

</details>
