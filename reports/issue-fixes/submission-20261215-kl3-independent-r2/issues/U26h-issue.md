# [XPU] 私有 LM 的掩码写入在分块后无法通过布局校验

> 关联 PR 待复核。编译 12/12，实卡 4/12。仅宽 128 通过，256 和 512 在 FP16、BF16 的 select 与 store 各失败，仍需修正逐行输出并核对保护区。 [逐 PR 回执](../evidence/pr-verification/U26h/receipt.json) 下文旧版和组合数据仅供对照。

**位置**　TLECoreTiling.cpp · tt.store

**原因**　私有本地指针和写入值采用新布局，存储谓词仍保留旧布局。指针与谓词类型不匹配。

**影响**　先把描述符复制入 LM、再将最后五列清零时，编译器在 tt.store 报 mask type matches ptr type 校验失败，未生成设备内核。

**候选修改**　在写入点转换本地存储的谓词布局，避免将带谓词写入打包为无条件存储。逐标量保护写入，保留 BF16 回写转换。

**复现**　在本地 FlagTree-official 的 c4133920ea8851ec60f756f3c8b2a75425b7c778 上配置 XPU Release，解压 [测试附件](../repro/U26h-repro.zip)，在解压目录使用对应构建运行。

~~~bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_local_store.py -k test_binary
~~~

输入为 8 行，列数为 128、256 或 512，FP16、BF16 各一组。先写入哨兵再整块复制，对最后五列比较 tl.where 清零和直接带掩码写入。前者在[原版](../evidence/remaining/base/guardstore/cases.xml)编译 6/6，后者 0/6。[候选](../evidence/pr-verification/U26h/guardstore/cases.xml)编译 12/12。实卡仅宽 128 通过。该结果不外推至 U26a。

**补丁**　从官方基线直接应用 [U26h.patch](../patches/U26h.patch)，SHA-256 90220526a514ba937a8bedecd9371594f28f24f0c36d30509d8f922979d58f90，无 U26b 前置。[顺序](../series/U26h.series)

**复现设备失败**　取得健康 P800 租约并完成原生自检后，在候选构建运行 python3 -m pytest -q test_local_store.py -k test_device，逐行核对有效列、尾部零值和前后保护区，退出前再做自检。
