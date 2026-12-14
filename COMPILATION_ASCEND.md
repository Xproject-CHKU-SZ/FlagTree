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
* `llvm.intr.assume` has no custom assembly form in the LLVM 19 bishengir
  dialect, so a kernel that lowers to it fails to compile. `normalize_mlir_syntax()`
  in `third_party/ascend/backend/compiler.py` is the place to rewrite such
  constructs away.
