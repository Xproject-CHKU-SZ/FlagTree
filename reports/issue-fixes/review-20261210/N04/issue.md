**审核意见：撤回这份新 issue 草稿。** #1436 已暂存 llvm-link。仅调用文件清单函数时确实看不到它，但使用官方 MANIFEST.in、实际的后端包目录枚举和含数据文件的 setuptools 构建时，原版也将其收入组件 wheel。

```mermaid
flowchart TD
    A["LLVM 19 linker is staged by upstream"]
    B["The narrow collector omits its name"]
    C["Upstream MANIFEST.in grafts third_party"]
    D["Baseline and candidate wheels both contain the linker"]
    A --> B --> C --> D
```

在相同布局、相同输入字节下，分别在枚举包之前和之后放入 llvm19/bin/llvm-link。两次官方基线和两次补丁版的 wheel 均含链接器，driver.c 对照也入包。旧设备故障和最小清单实验可在附件审阅。现有证据不足以向上游报告当前发行 wheel 缺文件。完整发布 wheel 的端到端安装另作检验。[官方暂存代码](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/python/setup_tools/utils/xpu.py#L1301) · [官方打包清单](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/MANIFEST.in)

## 2026-12-10 官方版本复测

加入官方 MANIFEST.in 后四个组件 wheel 均含链接器。官方源码暂存运行时的 8 个 raw 用例全部通过。撤回本对草稿。 [FlagTree 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)
