#!/bin/bash
# Rebuild against the pinned batch4.8 LLVM ABI. Run from the project root.
P0="$(realpath "$(dirname "$0")")"
K13="$(realpath work/2026-11-05/build/conda)"
XTK="$(realpath work/2026-12-27/batch4.8/candidate/xtdk-llvm19-ubuntu2004_x86_64)"
set -euo pipefail
export PATH="$K13/bin:$PATH" LD_LIBRARY_PATH="$XTK/lib:$K13/lib"
"$K13/bin/x86_64-conda-linux-gnu-c++" -O2 $("$XTK/bin/llvm-config" --cxxflags) -DNDEBUG -U_DEBUG -U_GLIBCXX_ASSERTIONS "$P0/LMOptimize.cpp" -L"$XTK/lib" -lLLVM-19 -Wl,--allow-shlib-undefined,--disable-new-dtags,-z,relro,-z,now -o "$P0/lm-opt"
ldd -r "$P0/lm-opt" | grep -E 'LLVM|undefined|not found'
readelf -d "$P0/lm-opt"|grep NEEDED
sha256sum "$P0/LMOptimize.cpp" "$P0/lm-opt" "$XTK/lib/libLLVM.so.19.1"
