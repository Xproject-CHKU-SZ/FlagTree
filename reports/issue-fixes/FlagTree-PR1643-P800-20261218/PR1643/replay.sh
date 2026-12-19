#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "$0")" && pwd)"
artifacts="$(realpath -- "$here/..")"
result="$(realpath -m "${RESULTS:-$PWD/pr1643-output}")"
img=flagtree-kl3:pr1643-725fa477f-cpu64-v1
action="${1:-help}"
if [[ "$action" == help ]]; then
  printf '%s\n' 'bash replay.sh prepare|cpu|unit|device|report' 'unit/device require XPU_NODE and BENCH_PCI matching a healthy, exclusively allocated P800.'
  exit 0
fi
if [[ "$action" == prepare ]]; then
  (cd "$here" && sha256sum -c SHA256SUMS --quiet)
  (cd "$artifacts" && sha256sum -c PR1643/images.sha256)
  test ! -d "$result/data"
  mkdir -p "$result/out"
  docker load -i "$artifacts/flagtree-pr1643-725fa477f.tar"
  zstd -dc "$artifacts/pr1643-data.tar.zst" | tar -xf - -C "$result"
fi
if [[ "$action" == report ]];then
  python3 "$here/summarize.py" "$result/out" "$result/metrics"
  exit 0
fi
id="$(docker image inspect --format '{{.Id}}' "$img")"
case "$id" in
  sha256:6702392f676f97f154a41801ebc28453e955332aad51d0b12d205bbdf3731d1f|sha256:1621aa8188be8b5dbfb881c91eaaefdd14b07d9a916b6ba81ee347018fb42bba) ;;
  *) echo "Unexpected image $id" >&2; exit 2 ;;
esac
test -d "$result/out"
flags=(--rm --pull=never --network=none --shm-size=8g -v "$result/out:/out")
if [[ "$action" != unit ]];then
  test -d "$result/data"
  flags+=(-v "$result/data:/data:ro")
fi
launch(){
  local name="$1"
  test ! -e "$result/$name.txt"
  docker run "${flags[@]}" "$img" "$name" 2>&1 | tee "$result/$name.txt"
}
case "$action" in
  prepare) launch check;launch inputs ;;
  cpu) flags+=(--cpus=12);launch cpu ;;
  unit|device)
    : "${XPU_NODE:?set the assigned /dev/xpuN}" "${BENCH_PCI:?set the assigned PCI bus id}"
    [[ "$XPU_NODE" =~ ^/dev/xpu[0-9]+$ ]] && test -c "$XPU_NODE" || exit 2
    [[ "$BENCH_PCI" =~ ^[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]$ ]] || exit 2
    major="$((16#$(stat -c '%t' "$XPU_NODE")))"
    minor="$((16#$(stat -c '%T' "$XPU_NODE")))"
    path="$(readlink -f "/sys/dev/char/$major:$minor")"
    [[ "$path" == *"/${BENCH_PCI,,}/"* ]] || { echo "Device and PCI mismatch" >&2;exit 2; }
    flags+=(--device=/dev/xpuctrl --device="$XPU_NODE" -e XPU_VISIBLE_DEVICES=0 -e CUDA_VISIBLE_DEVICES=0 -e BENCH_PCI="$BENCH_PCI")
    if [[ "$action" == device ]];then
      for name in bge mpnet instructor;do test -s "$result/out/$name-cpu64/values.npy";done
    fi
    launch "$action"
    ;;
  *) echo 'Unknown action' >&2;exit 2 ;;
esac
