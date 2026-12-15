# 验证材料

[设备命令与哈希](device-commands.json) 记录原租约内的命令。payload.txt 为按历史逻辑还原并通过请求 SHA 校验的正文，仅作本地审阅。U33 保留原 program 摘要和差异记录，不采信为本轮通过。早期作业没有单独保存 launcher 摘要。

从 [pr-verification.csv](pr-verification.csv) 按组进入 pr-verification/组名。success.json 给出基线、树、补丁、命令、变更、编译选项、对象复用与实际加载库。receipt.json 分列本机与实卡。stage.json、sdk.json 在使用 Python 测试环境时记录运行文件。M189 是主机构建，见 host.json。M189 的 prior.patch 只用于说明原失败。

每个本地实验的 test.json 记录 argv、环境、实际加载、输入与原始输出 SHA-256。cases.xml、offline.json、results.json 或 extra.json 保存逐项结果。按 [inputs](independent-inputs.zip) 中的哈希还原文件名，harness 对应 check.py。[原始输出](independent-logs.zip) 中 build/ 对应 receipt 的 native，tests/组名/实验.log 对应 test.json，device/组名/作业.log 对应原设备回执。superseded 标识较早的工具路径或探针配置尝试，只保留溯源。新旧执行的独立对象、加载库及测试定义可在项目 work/2026-12-15/issue-pr-summary/independent 下核对。

device/作业 内的 request、receipt 和 match 分别记录原请求、逐项结果和租约摘录。原始 program 与 launcher 在提供时保留 SHA，早期请求只记录 program。启动方法见对应稿件，主机、卡号和前后 health 的 sum=2080 来自原回执。表中列出的编译、主机与设备套件不合并统计。

remaining/编号.json 给出 13 项逐条取证路径。对照树放在 remaining 下，U12 相关实验在 pr-verification/U12 下。复核 M198 时分别查 M198 与 remaining/row-values 的 cse1 及 suite2。仅有带掩码用例二进制，设备需另跑 predicated_values。F18trial、F19trial 只作反例实验。

原 sources.zip、receipts.zip、test-inputs.csv、test-results.csv、verification.json、references.json 和旧运行映射保留 final 的历史快照。本轮判定以 pr-verification.csv、新独立目录和 remaining 为准。
