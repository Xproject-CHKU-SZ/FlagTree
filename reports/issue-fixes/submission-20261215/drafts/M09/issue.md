**编译错误。** 把同一个 FP32 加一内核分别命名为 12、228、287 个 ASCII 字符。短名可以执行，228 字符的名字在 ELF 转换时报 `File name too long`，287 字符的名字更早在写汇编缓存时触发 `errno 36`。

后端把内核符号直接用于缓存和转换工具的文件名，较长的合法 Python 名字超过文件系统单个文件名的限制。应在这些步骤之前缩短实际 LLVM 入口符号，并用摘要区分同前缀名称。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/backend/compiler.py#L843)

```mermaid
flowchart TD
    A["同一个内核，入口名为 12 / 228 / 287 字符"] --> B["直接用完整名字生成文件名"]
    B --> C["两个长名在不同编译阶段报错"]
    A --> D["入口改为可读前缀加 SHA-256 摘要"]
    D --> E["三种名字均可发射，输出全部正确"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `M09-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

重建 Python 与原生后端后，三个名字都能编译和发射，每次 128 个输出全部正确。两个长符号缩到 128 字节，且仍可区分。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 12 字符入口名 | 128 个输出全部正确 | 128 个输出全部正确 |
| 228 字符入口名 | ELF 转换报文件名过长 | 128 个输出全部正确 |
| 287 字符入口名 | 写汇编缓存报 errno 36 | 128 个输出全部正确 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，入口名长度 12、228、287 中仅 12 成功。应用候选改动后，3/3 编译并发射，每个内核 128 项全对。
