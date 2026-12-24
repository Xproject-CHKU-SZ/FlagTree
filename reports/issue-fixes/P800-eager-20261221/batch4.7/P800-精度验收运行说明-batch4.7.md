# P800 精度验收运行说明 · batch4.7

**镜像名称**　`flagtree-p800:eager-20261208-batch4.7`

四台 P800 均已安装同一镜像，共用只读模型和数据集。任选一台有健康空闲卡的服务器，在宿主机 Bash 中执行下列命令。需要 Docker 和设备操作权限。**本轮只验收精度，不设性能门槛。**

## 当前验收进度

2026 年 12 月 24 日，四机已统一到 `86fe13a5f0bf`。本轮从正式镜像复测 8 项，303、681 达标，另 6 项在同批 A100 上前向失败，缺少可比得分。8 项最终分数均与 12 月 8 日汇总一致。合并其余 741 项原始回执，**631/749** 达标，其中原达标组 **627/637** 达标。

[八项正式复测](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/%E5%85%AB%E9%A1%B9%E9%95%9C%E5%83%8F%E5%A4%8D%E6%B5%8B-20261224.md) · [749 项合并清单](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/749%E9%A1%B9%E5%90%88%E5%B9%B6%E6%B8%85%E5%8D%95-20261224-%E5%85%AB%E9%A1%B9%E5%A4%8D%E6%B5%8B.csv) · [上一修订五项](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/%E4%BA%94%E9%A1%B9%E9%95%9C%E5%83%8F%E5%A4%8D%E6%B5%8B-20261224.md) · [候选补丁验证](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/%E8%A1%A5%E9%85%8D%E7%BD%AE%E4%B8%8A%E5%8D%A1%E5%A4%8D%E6%B5%8B-20261224.md) · [原始故障定位](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/90%E9%A1%B9%E9%80%90%E6%A8%A1%E5%9E%8B%E5%AE%9A%E4%BD%8D%E4%B8%8E%E4%BF%AE%E5%A4%8D%E9%AA%8C%E8%AF%81-20261224.md)

### 早期复测和诊断记录

[五项正式复测](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/%E4%BA%94%E9%A1%B9%E9%95%9C%E5%83%8F%E5%A4%8D%E6%B5%8B-20261224.md) · [上轮 749 项清单](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/749%E9%A1%B9%E5%90%88%E5%B9%B6%E6%B8%85%E5%8D%95-20261224.csv) · [90 项逐模型诊断](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/90%E9%A1%B9%E9%80%90%E6%A8%A1%E5%9E%8B%E5%AE%9A%E4%BD%8D%E4%B8%8E%E4%BF%AE%E5%A4%8D%E9%AA%8C%E8%AF%81-20261224.md) · [8 项机器码](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/8%E9%A1%B9%E9%9D%9E%E6%9C%89%E9%99%90%E8%BE%93%E5%87%BA%E4%B8%8E%E5%AE%9E%E5%8D%A1%E6%9C%BA%E5%99%A8%E7%A0%81-20261224.md) · [配置来源及 401、404](%E6%95%B4%E6%A8%A1%E5%A4%8D%E6%B5%8B/retest/90%E9%A1%B9%E9%85%8D%E7%BD%AE%E4%B8%8E%E5%85%AC%E5%BC%80%E6%9D%A5%E6%BA%90%E6%A0%B8%E5%AF%B9-20261224.md)

[上次四项复测](整模复测/四项复测-20261223.md) · [镜像发布记录](release.json)

## 1. 在任意一台服务器上跑首批 16 项

先确认调度分配，再从 `xpu_smi` 核对卡状态。仅使用已分配、健康且空闲的物理卡。跳过异常、占用、预留冲突或状态未知的卡。每次运行生成独立批次名，便于重复验收。

```bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.7
unset P800_DETACH P800_MODEL_DIR P800_HUB P800_OUT
IDS=1,2,6,13,14,17,22,33,41,45,46,50,90,94,117,129
python3 p800.py plan --only "$IDS"
xpu_smi
```

预检应显示 `selected=16`、`available=16`。在同一终端继续执行。自检失败时停止使用该卡。

```bash
read -r -p '输入已分配的健康空闲物理卡号 ' CARD
RUN="accept16-$(date +%Y%m%d-%H%M%S)-$$"
echo "本次批次名 $RUN"
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "$RUN" --only "$IDS"
```

## 2. 核对精度与导出结果

```bash
python3 p800.py report --run "$RUN" --only "$IDS"
python3 p800.py report --run "$RUN" --only "$IDS" --csv > "$HOME/$RUN.csv"
```

首批全部达标时，汇总应同时显示 `selected=16`、`scored=16`、`pass=16`、`pending=0`、`complete=true`。`all_prior_preserved` 针对历史达标的 637 项，不用于判断这 16 项。

评测采用原配置 P800 eager，关闭 FlagGems 和 F06。对照 `20261119` 同批 `A100.json` 中同模型的 `score_flag_gems_off`，按完整任务主指标计算 `abs((P800 得分 − A100 得分) / A100 得分) < 0.05`。基准缺失或为零时单列为不可比，缺分不计通过。

原始回执保存在 `/data_427/zhaoweiming/p800-eager-20261208/runs/<批次名>/cases/`。重新登录后，进入同一启动目录，重新设置 `IDS` 和原批次名 `RUN` 即可查询。

## 3. 可选全量评测

沿用第 1 步的启动目录和卡号。全量清单有 749 项，四机预检均有 747 项资源可用。506、529 号缺少指定快照，均不属于历史达标的 637 项。仅复测历史达标集合时，将 `SCOPE=all` 改为 `SCOPE=pass637`。

```bash
SCOPE=all
FULL_RUN="accept-${SCOPE}-$(date +%Y%m%d-%H%M%S)-$$"
echo "全量批次名 $FULL_RUN"
python3 p800.py plan --scope "$SCOPE"
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "$FULL_RUN" --scope "$SCOPE"
python3 p800.py report --run "$FULL_RUN" --scope "$SCOPE"
```

全量模式遇到缺快照项时批跑命令可能返回 `2`，可继续查询已完成项。若返回 `42`，请暂停使用该卡并核查设备状态。

## 首批模型清单

| 编号 | 模型 | 评测任务 |
|---:|---|---|
| 1 | sentence-transformers/all-MiniLM-L6-v2 | NanoMSMARCORetrieval |
| 2 | BAAI/bge-m3 | NanoMSMARCORetrieval |
| 6 | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | NanoMSMARCORetrieval |
| 13 | moka-ai/m3e-base | NanoMSMARCORetrieval |
| 14 | nomic-ai/nomic-embed-text-v1.5 | NanoMSMARCORetrieval |
| 17 | shibing624/text2vec-base-chinese | NanoMSMARCORetrieval |
| 22 | BAAI/bge-large-zh-v1.5 | NanoMSMARCORetrieval |
| 33 | BAAI/bge-base-en-v1.5 | NanoMSMARCORetrieval |
| 41 | intfloat/multilingual-e5-small | NanoMSMARCORetrieval |
| 45 | maidalun1020/bce-embedding-base_v1 | NanoMSMARCORetrieval |
| 46 | intfloat/multilingual-e5-base | NanoMSMARCORetrieval |
| 50 | sentence-transformers/LaBSE | NanoMSMARCORetrieval |
| 90 | cointegrated/rubert-tiny2 | NanoMSMARCORetrieval |
| 94 | openai/clip-vit-base-patch16 | Flickr30kT2IRetrieval |
| 117 | jinaai/jina-embeddings-v2-small-en | NanoMSMARCORetrieval |
| 129 | OFA-Sys/chinese-clip-vit-base-patch16 | Flickr30kT2IRetrieval |
