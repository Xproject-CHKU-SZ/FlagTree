# Patches for the external Ascend dependencies

The Ascend backend builds against three repositories that are *not* part of
this repository and are not pinned by `.gitmodules`:

| Path                                | Repository                                        |
| ----------------------------------- | ------------------------------------------------- |
| `third_party/ascend/AscendNPU-IR`   | `flagos-ai/FlagTree-AscendNPU-IR`                 |
| `third_party/FlagPrism`             | `flagos-ai/FlagPrism`                             |
| `third_party/flir`                  | `flagos-ai/FlagTree-FLIR`                         |

They have to be cloned into the working tree before the backend can be built.
The patches in this directory make such a checkout work on **x86_64**, where
the Triton side is built against LLVM 22 while the CANN toolchain
(`bishengir`) is built against LLVM 19.

## Why the patches are needed

### `ascendnpuir-outoftree-llvm.patch`

`AscendNPU-IR` normally expects to be built as part of an in-tree LLVM
checkout. The official FlagTree Ascend LLVM bundle is an *installed*
distribution instead, so the build has to be pointed at it with
`-DNPUIR_OUT_OF_TREE_LLVM=ON`.

An installed MLIR distribution does not export the tablegen `IncGen` targets
nor the aggregate `mlir-headers` target, so the patch also adds placeholders
for the ones the BiShengIR libraries depend on.

### `ascendnpuir-llvm22-copyopinterface.patch`

LLVM 22 removed `mlir::CopyOpInterface` (upstream MLIR PR #157711), so
`AscendNPU-IR` vendors its own copy of the interface. The include guard of
the tablegen source is not carried over into the generated header, so
defining the vendored copy on top of an MLIR that still ships the interface
redefines `mlir::CopyOpInterface`. The patch prefers the MLIR copy whenever
it is still available.

### `flagprism-metric-cstdint.patch`

`Profiler/csrc/include/Data/Metric.h` uses `uint64_t` without including
`<cstdint>`. It used to come in transitively; with the current toolchain it
does not, and the build fails with "use of undeclared identifier 'uint64_t'".

## How to prepare the dependencies

```bash
git clone https://github.com/flagos-ai/FlagTree-AscendNPU-IR.git \
    third_party/ascend/AscendNPU-IR
cd third_party/ascend/AscendNPU-IR
git checkout 676ebb22
# build against an installed LLVM/MLIR distribution
patch -p1 < ../../patches/ascendnpuir-outoftree-llvm.patch
patch -p1 < ../../patches/ascendnpuir-llvm22-copyopinterface.patch
cd ../../..

git clone https://github.com/flagos-ai/FlagPrism.git third_party/FlagPrism
cd third_party/FlagPrism
git checkout 8541d67
patch -p1 < ../../patches/flagprism-metric-cstdint.patch
cd ../..
```

## How to build

The out-of-tree switch has to reach the CMake invocation of the top level
project, which `setup.py` forwards through `TRITON_APPEND_CMAKE_ARGS`:

```bash
export FLAGTREE_BACKEND=ascend
export LLVM_SYSPATH=/path/to/llvm-<rev>-ubuntu-x64
export TRITON_APPEND_CMAKE_ARGS="-DNPUIR_OUT_OF_TREE_LLVM=ON"
pip wheel . --no-deps --no-build-isolation -w dist/
```

Without `NPUIR_OUT_OF_TREE_LLVM=ON`, `AscendNPU-IR` falls back to the in-tree
LLVM layout and the configure step fails.
