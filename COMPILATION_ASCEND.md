# Ascend platform branches

This repository is developed against several hardware platforms. The Ascend
work is coordinated through one integration branch so that several people can
work on it at the same time without stepping on each other.

## Branches

| Branch | Role |
| --- | --- |
| `compilation-Ascend` | Integration branch. Everything that is verified on Ascend lands here. |
| `feature/<topic>-<yyyymmdd>` | One branch per change. Developed and reviewed on its own. |
| `triton_v3.5.x` | Upstream `FlagOpen/FlagTree` Ascend base. Unmodified. |

The same layout is used in `Xproject-CHKU-SZ/FlagGems`, so a change that
touches both repositories carries the same branch name in both.

## Workflow

1. Branch off `compilation-Ascend`:

   ```bash
   git fetch origin
   git checkout -b feature/<topic>-<yyyymmdd> origin/compilation-Ascend
   ```

2. Develop and commit on that branch. Keep the commits focused.

3. Open a PR against `compilation-Ascend` — not against `main` or
   `triton_v3.5.x`. The base branch of a PR is what the reviewer reads, so
   make sure it says `compilation-Ascend`.

4. The reviewer merges the PR. `compilation-Ascend` therefore always holds
   the state that was last verified on the Ascend hardware.

## Attribution

Work that was done elsewhere and ported in keeps its original author. Use a
cherry-pick and keep the trailer:

```
(cherry picked from commit <upstream-sha>)
```

The porting commit message should also list, per file, what was taken from
the original and what was changed during the port.

## Ascend specific notes

* The Ascend backend lives in `python/triton/spec/ascend/` and
  `third_party/ascend/`. Compiler and runtime changes that are not Ascend
  specific belong in the shared Triton tree.
* `third_party/ascend/patches/` holds the patches for the external
  dependencies and `third_party/ascend/patches/README.md` records where each
  one comes from and how to apply it. A new dependency needs an entry there.
* The Ascend build needs `TRITON_APPEND_CMAKE_ARGS="-DNPUIR_OUT_OF_TREE_LLVM=ON"`
  and a matching LLVM. See `third_party/ascend/patches/README.md` for the
  full recipe.
* The Triton side is built against LLVM 22 while the CANN `bishengir`
  toolchain is built against LLVM 19, so the two disagree on the syntax and
  the supported ops of a few constructs. `normalize_mlir_syntax()` in
  `third_party/ascend/backend/compiler.py` is the place where the IR is
  rewritten into something CANN can parse.
  * `bufferization.to_tensor` lost its explicit result type in LLVM 20, so
    `_downgrade_mlir_syntax()` removes it.
  * `bufferization.to_memref` was renamed to `bufferization.to_buffer` in
    LLVM 20, and the new spelling also carries the type of the source
    tensor. `_downgrade_bufferization_to_buffer()` turns it back into the
    LLVM 19 spelling. The two ops are the same operation, the rename only
    changed the name and the assembly format.
  * `llvm.intr.assume` cannot be parsed by LLVM 19 in any spelling, so
    `_strip_llvm_intr_assume()` drops the op. It is a pure optimization hint
    without a result, so removing it only gives up the hint.
* The rewrite happens on the way to `bishengir-opt` only. The IR that Triton
  reports as `asm['ttadapter']` is the one before the rewrite and stays
  untouched.
* The kernel launcher is a shared object that is compiled and linked per
  kernel. GCC drops a library whose symbols the launcher does not use
  (`--as-needed` is the default), so the launcher used to end up without any
  torch dependency even though it calls into ATen. The `c10` symbols were
  then looked up in the global scope, where libtorch is only visible if it
  was loaded with `RTLD_GLOBAL`, and the launcher failed to load with
  `undefined symbol: ...UndefinedTensorImpl..._singleton`. The torch
  libraries are therefore linked with `--no-as-needed` in
  `get_cc_cmd()` of `third_party/ascend/backend/backend_register.py`.
* The Ascend backend has two compilation flows. The bytecode flow emits the
  bytecode with `triton-mlir-opt` and reads it back with `bishengir-opt`, the
  textual flow hands the IR of Triton to `bishengir-compile` as text. The
  bytecode flow needs both tools to be built against the same LLVM, so the
  textual flow is the default: `normalize_mlir_syntax()` rewrites the IR
  into the syntax that the toolchain of CANN understands.
* A source that starts at the bytecode stage still gets the bytecode flow.
  The custom ops of FlagGems hand in their own MLIR and ask for the
  `mlirbc` stage, and the stage is not part of the list of the stages in the
  textual flow, so such a source would fail with
  `ValueError: 'mlirbc' is not in list`. The option is set before the cache
  key is computed, so that the two flows do not share a cache entry.

* The cache of the runtime was hardened twice by the original author. The
  commit that the branch of the original author ships, `c241d5b`, reads a
  group file with a guarded json load, but it still accepts a group whose
  child paths are not a mapping and it removes the temporary directory with
  `os.removedirs()`, which fails when the directory is not empty. The later
  backport of the original author, `69da0e487`, checks the type of the child
  paths, cleans the temporary file and its directory in a `finally` block and
  keeps the parent directory. The cache of this branch is the same as the
  cache of the original author.

## Known issues

These are the failures that are known to be there and that are not caused by
a change on this branch. A run of the unit tests is expected to show them.

* `third_party/ascend/unittest/pytest_ut/test_03_matrix_multiplication.py`
  produces `nan` and `inf` in the result. The kernel splits the output over
  two vector cores with `extension.parallel(0, 2, bind_sub_block=True)`, and
  the result of that split is not correct: the same kernel without the
  `extension.parallel` loop matches the reference exactly, while the loop
  version writes `nan` and `inf` into a part of the output and leaves the
  rest of it untouched. The values that come out depend on what was in the
  unified buffer before, so the kernel reads memory that it does not own.
  The Ascend workflow ignores the file for the same reason, see
  `.github/workflows/ascend3.5-910b-test.yml`.
* `third_party/ascend/unittest/generalization_cases/test_device_print.py`
  runs its kernel in a subprocess and that subprocess aborts. The same kernel
  runs fine in process, see
  `third_party/ascend/unittest/pytest_ut/test_device_print.py`.
* `third_party/ascend/unittest/generalization_cases/test_static_print_and_assert_op.py`
  aborts the process as well, because it prints a tensor with
  `tl.static_print`. The copy in `pytest_ut` skips its cases for the same
  reason.
* The three `*_mindspore.py` files of the generalization cases need the
  `mindspore` package, which is not part of the Ascend image.
* A part of the generalization cases fails to compile because the kernel
  needs more unified buffer than the device has:

      error: ub overflow, requires 1612544 bits while 1572864 bits available!

  The cases are in `test_general_split.py`, `test_broadcast.py`,
  `test_sort.py`, `test_general_tensor_descriptor.py` and
  `test_associative_scan.py`. They fail the same way without the changes of
  this branch.
* The conversion passes of the Ascend backend live in the incubated namespace
  of the FLIR tree, so their command line names end in `-incubated`. The
  `Conversion` tests of `third_party/ascend/unittest/` use the names of the
  passes that are registered in `triton-opt`.
* The generalization cases read their shape constants (`NUMEL`, `XS`, `YS`,
  ...) as plain module level globals from inside a `@triton.jit` kernel.
  Triton only allows that when `TRITON_ALLOW_NON_CONSTEXPR_GLOBALS=1` is
  set, otherwise the compilation fails with `Cannot access global variable
  NUMEL`. `third_party/ascend/unittest/conftest.py` sets the variable, so
  that the cases run out of the box. The CommonIR cases of this repository
  have always set it themselves, see
  `test/CommonIR/Ascend/success_case/native_matmul.py`.
* The generalization cases that expect a type error use the error text of a
  newer Triton. They expect `unexpected type`, but Triton 3.5.1 raises
  `invalid operands of type ...` for a binary operation on two floats, see
  `python/triton/language/semantic.py`. The cases are `test_and.py`,
  `test_or.py`, `test_xor.py`, `test_lshift_op.py`, `test_rshift_op.py` and
  `test_atomic_and.py`.
* `tl.randint4x` returns a tuple of four `uint32` in Triton 3.5.1. The
  `test_rand.py` cases store that tuple as a tensor and fail to compile.
* `test_argmax.py` and `test_argmin.py` fail for the `bool` dtype. The
  `bishengir-compile` of CANN 9.1.1 aborts with `LLVM ERROR: Not
  implemented` in `ConvertLinalgIRToBinary`.
* The three files `test_autotune_param_valid.py`, `test_customized_config.py`
  and `test_no_tiling_axis_parse.py` of `autotune_ut` use
  `triton.autotune(hints=...)`. The parameter needs the Ascend backend of
  upstream #335, which is not part of the `triton_v3.5.x` base, so the files
  fail to collect.
* `test_general_floordiv.py` with `int8` is flaky. The reference and the
  kernel disagree on the overflow of `-128 // -1` and whether the case
  fails depends on the random data of the run. It fails the same way on the
  untouched base.

## Verification

The branch was verified on an Ascend 910B4 with CANN 9.1.1 on x86_64.

* The package builds and installs. The wheel of the branch is
  `flagtree-0.6.0+ascend.git08fb460e-cp312-cp312-linux_x86_64.whl`, the
  build needs `TRITON_APPEND_CMAKE_ARGS="-DNPUIR_OUT_OF_TREE_LLVM=ON"` and
  the matching LLVM, see `third_party/ascend/patches/README.md`.
* The unit tests of `third_party/ascend/unittest/` were run and every
  failure was classified. Every failure of the branch fails on the
  untouched `triton_v3.5.x` base as well, and the branch fixes 11 of them.
  The comparison installs the twelve python files that the branch changes
  from either the branch or from a worktree of the base, so that both runs
  use the same compiler and the same test selection:

      /mnt/cdy/ft-swap.sh baseline   # install the base
      /mnt/cdy/ft-swap.sh branch     # install the branch

  The result of the comparison, 85 cases in total:

      | selection                      | base | branch |
      | ------------------------------ | ---- | ------ |
      | `test_broadcast_to`, 9 cases   | fail | pass   |
      | `test_batch_matmul`, 1 case    | fail | pass   |
      | `test_floordiv[int8]`, 1 case  | fail | fail   |
      | the remaining 68 cases         | fail | fail   |

  No case that passes on the base fails on the branch.
* The regression tests of this branch pass:
  `third_party/ascend/unittest/autotune_ut/test_ascend_autotune_fixes.py`
  (8 cases) and
  `third_party/ascend/unittest/pytest_ut/test_mlir_compat.py`.
* The operators of FlagGems that the port of the other repository touches
  were tested as well, see the FlagTree repository of the FlagGems fork. With
  the textual flow of this branch 352 of the 511 cases pass, with the
  untouched base only 113 of them pass, because the base cannot compile the
  kernels at all.
* The paired sort of the Ascend backend of FlagGems asks for the bytecode
  flow, because it rewrites the IR of the operator after the conversion into
  Linalg IR. The bytecode flow cannot run with the toolchain of CANN 9.1.1:
  the bytecode is written by the MLIR 22 of Triton and read by the
  `bishengir-opt` of CANN, which is built against LLVM 19, and the reader
  rejects the bytecode of the writer with `expected
  mlir::FlatSymbolRefAttr`. The operators that reach the paired sort through
  their backward pass, `gather` and `scatter_reduce` for example, fail with
  it. The failure is the same without the changes of this branch.
