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
