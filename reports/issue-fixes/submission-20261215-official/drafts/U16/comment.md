### 问题定位
XPU 的 DSA 命名空间未导出 local_ptr。

### 错误后果
按通用文档调用该属性会失败。

### 如何解决
建议在 #1111 和文档中标明各后端的接口支持范围，单独验证索引和读写语义。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 复测。两版均能导入 XPU DSA，均未导出 local_ptr。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U16-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
