# P800 原环境恢复与 11 项实卡复测

2026-12-21T12:47:16+08:00 更新。调度暂停，已保留现有记录。

**完整任务得分 0/11**，其中与 12 月 8 日同分 0 项，高于历史 0 项，低于历史 0 项。取得回执但无有效分数 0 项。分数来自本批次的实卡任务。空闲等待、装载测试和历史结果均不计入实卡完成数。

原先达标的 5 项中，当前 0 项达标，0 项超限。其余 6 项缺少 A100 基准，已取得 0 项可与历史对照的得分。

~~~text
原配置与固定快照 → 健康空闲卡 → 公开输出 → 完整任务 → 得分与历史对照
~~~

| 编号 | 模型 | 12 月 8 日 | 本次 | 状态 | 主机 / 卡 |
| ---: | --- | ---: | ---: | --- | --- |
| 193 | NeuML/txtai-wikipedia | 0.67195 | — | 待空闲健康卡 | — |
| 215 | sensenova/piccolo-large-zh-v2 | 0.50498 | — | 待空闲健康卡 | — |
| 236 | DatologyAI/luxical-one | 0.25735 | — | 待空闲健康卡 | — |
| 263 | McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised | 0.61737 | — | 待空闲健康卡 | — |
| 493 | McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp | 0.31726 | — | 待空闲健康卡 | — |
| 528 | NeuML/txtai-arxiv | 0.57849 | — | 待空闲健康卡 | — |
| 579 | google/siglip2-base-patch16-256 | 0.9492 | — | 待空闲健康卡 | — |
| 590 | srpone/zooclaw-fashionsiglip2 | 0.4658 | — | 待空闲健康卡 | — |
| 611 | google/siglip2-base-patch16-384 | 0.9556 | — | 待空闲健康卡 | — |
| 615 | google/siglip2-base-patch32-256 | 0.9294 | — | 待空闲健康卡 | — |
| 624 | visheratin/mexma-siglip2 | 0.9788 | — | 待空闲健康卡 | — |

[逐项对照及回执路径](models.csv) · [版本和运行方法](../README.md)

- 执行批次为 eager1208-repair11-20261221-b4。四台使用 flagtree-p800:eager-20261208-batch4，镜像摘要为 sha256:a12dda24286c8a491184513b10ff9970ee807b61a3ff36a56eade40b2c94667e。
- 结果仓库提交为 6162495c772db070c00f40d007dfbae754c1e898，批次 20261119。逐项核对原修订、配置、任务、主指标和数据集版本。使用原精度运行 P800 eager，关闭 FlagGems 和 F06。判定按同批 A100.json 的 score_flag_gems_off，绝对相对偏差严格小于 5% 为达标。缺少有效基准时只对照历史得分。
- 实卡得分要求完整前向、全部公开输出有效、任务正常完成且回执和评测文件哈希吻合。公开输出原哈希单列。原分持平与达到 A100 门槛分开统计。
- 实卡原始证据保留在四机共享目录 /data_427/zhaoweiming/p800-eager-20261208/runs/eager1208-repair11-20261221-b4/cases/。单卡自检或占用拦截只记调度状态。
