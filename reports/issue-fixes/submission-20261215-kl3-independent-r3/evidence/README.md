# R3 证据入口

从 [逐 PR 矩阵](pr-verification.csv) 的回执列进入。R3 的 9 份结论在 dependencies/claims，内含验收、原树、对照及 SHA-256。其余按 R2 入口复核。旧目录 pr-verification 保存原声明树，不用它判断 R3 的提交状态。

[本轮作业](dependencies/jobs.json) 以作业名对应目录。各目录含请求、加载库、用例、原生检查与输入。复用作业保留原有凭据格式。[日志](dependencies/logs.zip) 按原始字节校验。U26h 不完整探针另存 incident。参见 [分组解释](../dependencies.md)。

## 保留的 R2 说明


[逐 PR 清单](pr-verification.csv) 的自身测试和前置测试分列。沿回执进入 `pr-verification/组名/receipt.json`。success.json 给出基线、树、补丁、构建参数、对象复用与本地加载路径。stage.json 和 sdk.json 给出构建目录下的库及依赖摘要。device 中带 match_path 的记录和 closeout 字段指向本轮核验，原同树作业继续使用 device 子目录。U33 原 launch 的旧请求正文未能还原，放在 excluded_history 下，验收使用[本次实际命令](closeout/u33/Jit33-launch/command.json)。

## 原始数据

- [实卡时间线及健康记录](closeout/device-runs.csv) · [实卡作业](closeout/matches.json) 共 55 次请求，含 54 份完整报告和 M188 的一次中断。每份 match.json 保留实际路径、来源、命令、测试与哈希。request.json、payload.txt、launcher.txt 分别保留请求、执行正文与启动器。运行时读取导入模块 libtriton.__file__ 的原始字节验证库指纹。U33 早期驱动记录库摘要和运行包相对路径，租约按 [eligible、reserved 和开跑时间](closeout/u33/Jit33-launch/lease.txt) 串接，未单列租约 ID。
- [测试输入](test-inputs.csv) 的代码以原始 SHA-256 为键保存在 [独立输入](independent-inputs.zip)。MiniLM 张量列的是原评测输入摘要，未另存模型和数据集。早期记录沿用原 sources.zip 和 receipts.zip。[逐例结果](test-results.csv) 与 [新增分项](new-results.csv) 的行数含不同粒度，不能相加。results.csv 前 262 行是历史记录。
- [原始输出](independent-logs.zip) 的 closeout/ 对应各 match.json 中的 raw_log，coordinator/ 保留租约日志，build/dep128.log 为两片构建。各本机实验 test.json 含命令、环境和原始哈希。未通过或收集失败的输出也保留。[本轮代码](revision-sources.zip) 和 [上版构建脚本](build-and-check-sources.zip) 是取证快照，依赖项目原工作目录。
- 主机 3 设备包使用项目原有后端标记，文件尾为字面反斜杠和 n，本机构建辅助目录用换行。两者的原始摘要不同，[标记回读](closeout/backend.json) 单列。各实卡运行使用相同的设备环境，显式指定 xpu，校验 KL3、加载库和位码。未把本地目录作为设备运行目录。新增驱动固定 155 个设备包文件，U33 依原驱动校验 16 个固定文件。环境标记不计为源码或库。
- [M198 的前置对照](remaining/M198.json) 使用原 78 项变换及 12 项生成记录，设备按相同 test_row_loads.py 的 predicated_values 逐项判定。[M159](remaining/M159.json) 的两轮原件在 [routes.zip](remaining/routes.zip)。[上一版清单](closeout/baseline/manifest.txt) 与原版本元数据保留为历史。
