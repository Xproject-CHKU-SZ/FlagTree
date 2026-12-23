#!/usr/bin/env bash
# Run on an assigned free, healthy physical P800. Use Bash.
set -euo pipefail
cd "$(dirname -- "$0")"
readonly IMAGE='flagtree-p800:eager-20261208-batch4.3'
readonly DIGEST='sha256:e9c21320c21002d9c6f052c3831b47e6904a539d6b6481c47f0c04daa4aee309'
readonly IDS='1,2,6,13,14,17,22,33,41,45,46,50,90,94,117,129'
readonly BASE='/data_427/zhaoweiming/p800-eager-20261208'
readonly APP="$BASE/launch/eager-20261208-batch4.3/p800.py"
unset P800_DETACH P800_PROFILE P800_MODEL_DIR P800_HUB P800_OUT
SUDO=()
if (( EUID )); then SUDO=(sudo); fi
actual=$("${SUDO[@]}" docker image inspect --format '{{.Id}}' "$IMAGE")
[[ "$actual" == "$DIGEST" ]] || { echo '镜像不匹配，请检查 batch4.3' >&2; exit 2; }
[[ "$(sha256sum "$APP" | cut -d' ' -f1)" == "9fa5f2b41e09f9c107fe0ae780a243a152affab9d9a87b31e1b818221d636816" ]] || { echo '启动器校验失败' >&2; exit 2; }
function check_accuracy_selection() {
    python3 -c 'import json,sys
row=json.loads(sys.stdin.read().strip().splitlines()[-1])
print(json.dumps(row,ensure_ascii=False))
expect={"release":sys.argv[1],"selected":16,"prior_pass":16,"available":16}
if sys.argv[2]=="result":expect.update(scored=16,**{"pass":16,"pending":0,"complete":True})
if not all(row.get(k)==v for k,v in expect.items()):raise SystemExit("请核查设备、数据和本批任务结果")' "$IMAGE" "$1"
}
function show_accuracy_result() {
    python3 "$APP" report --run "$1" --only "$IDS" | check_accuracy_selection result
}
case "${1:---plan}" in
    --plan) python3 "$APP" plan --only "$IDS" | check_accuracy_selection plan ;;
    --proof) show_accuracy_result eager1208-rest738-20261221-b43 ;;
    --report) show_accuracy_result "${2:?请提供之前输出的批次名}" ;;
    [0-7])
        CARD="$1"
        python3 "$APP" plan --only "$IDS" | check_accuracy_selection plan
        python3 "$APP" "$CARD" check
        RUN="accept16-$(date +%Y%m%d-%H%M%S)-$(python3 -c 'import uuid;print(uuid.uuid4().hex[:10])')"
        printf '本批次 %s\n结果路径 %s/runs/%s/\n' "$RUN" "$BASE" "$RUN"
        rc=0
        python3 "$APP" "$CARD" batch --run "$RUN" --only "$IDS" || rc=$?
        if (( rc == 42 )); then echo '设备异常或超时，请暂停用卡并核查。' >&2; exit 42; fi
        show_accuracy_result "$RUN"
        exit "$rc" ;;
    *) echo '用法为 bash run16.sh --plan | --proof | --report 批次名 | 已分配的健康空闲物理卡号' >&2; exit 2 ;;
esac
