#!/usr/bin/env bash
# 从 FlagTree 项目根目录调用。第一个参数为 N01 单项或五项叠加的源码，第二个参数为完整 XTDK 路径。
set -euo pipefail
tree=$(realpath "$1")
xtdk=$(realpath "$2")
build=$(mktemp -d -t flagtree-n01-check.XXXXXXXX)
printf 'Build directory  %s\n' "$build"
test -x "$xtdk/bin/opt" && test -x "$xtdk/bin/FileCheck"
test -f "$xtdk/lib/cmake/llvm/LLVMConfig.cmake"
export LD_LIBRARY_PATH="$xtdk/lib"
"$xtdk/bin/opt" --version
cmake -S "$tree/third_party/xpu/lib/Target/LLVMXPU/GroupedExp" -B "$build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DLLVM_DIR="$xtdk/lib/cmake/llvm"
cmake --build "$build" --target check-kl3-grouped-exp --parallel 2 --verbose
sha256sum "$build/kl3-exp.ll" "$build/kl2-exp.ll" "$build/KL3GroupedExp.so"
