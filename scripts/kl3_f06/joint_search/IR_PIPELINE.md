# Deferred P800 boundaries in Inductor

Build on a copy of the deployed R6 Python files. Keep the F06 wheel and
compiler library outside the image. The following build is independent of
the legacy generators.

```python
import f06_pipe_release
import ir_lowering_release
import total_route_release

lowered = ir_lowering_release.overlay(files)
paired = total_route_release.overlay(lowered)
experiment = f06_pipe_release.overlay(paired)
```

Use `F06_INDUCTOR_IR=1 F06_IR_LOWERING=1 F06_IR_TOTAL=1 F06_IR_PIPELINE=1`
for a cold run in a separate directory. The last switch defaults to 0.
Use a new cache identity for every change to the overlay. Source anchors
must match exactly. The builder leaves the input dictionary, original
entry points, row tiles and SDK checks intact.

```mermaid
flowchart TD
  A[Eligible AOT boundaries] --> B[Inductor TensorBox and Pointwise edges]
  B --> C[Retain external normalization and checked linear dispatch]
  B --> D[Check read-only uses, shape and estimated savings]
  D --> E[Combine pointwise producer, FP32 row reductions and affine map]
  E --> F[One packed tile or two pipelined waves]
  F --> G[Check guard rows, residual and results on the target]
  G --> H[Choose the local schedule in both call orders]
  C --> I[Validate original inputs against independent FP32]
  H --> I
  I --> J[Rank complete task plans in both call orders]
  J --> K[Publish one verified policy or run the native control]
```

## Boundaries and scope

* Preserve existing decompositions where no external normalization was
  proposed. A candidate for external normalization or projection retains
  its operation signature across AOT. No device implementation is invoked
  by the marker on the compiled path. The projection lowering reuses the
  checked linear or exact-GELU implementation, including SDK and FlagTree
  calibration. It does not absorb a matrix multiplication into the row kernel.
* Capture the result and operand boxes during the active GraphLowering
  scope. Only an actual pointwise producer on the input edge of a marked
  normalization can enter the alternate graph. Add and subtract require
  unit alpha. Multiplication is supported. Reject implicit broadcasting,
  incompatible dtypes, previous users, mutation and unsupported affine
  parameters. For remaining users, return a separate rounded residual and
  replace the IR environment binding. Inputs and already executed operations
  stay untouched. Inductor owns output lifetimes.
* Estimate savings from a launch and the eliminated intermediate transfers,
  charging width and tail padding. Treat these estimates as proposals.
  The row envelope accepts aligned contiguous FP16/FP32 operands and widths
  64 through 1024 in steps of 64, with a 256 KiB estimated live-vector limit.
  Check the actual backend, signed offsets and the padded qualification size
  again at execution. An estimate cannot certify a hardware limit.
* Each row family compares an eight-row packed kernel with a two-wave
  four-row kernel using `tl.range(..., num_stages=2)`. A requested software
  pipeline may execute serially on a given target. Both alternatives use one
  masked store site per output. Validate three tails for each grid-specialized
  program, the first live input and then the selected binary at each new row
  count. Require intact guards, finite results, the existing relative plus
  absolute tolerances and exact residuals. A changed binary or an unknown
  extent after freeze cannot be tuned during the measured workload.
* Qualify whole graphs with the existing eager FP32 and pre-store checks.
  Reuse the original trace and multiplicities to nominate complete policies.
  Retain the two uniform schedules if qualified, plus at most one distinct
  predicted mix. The inherited skip rule can discard an unpromising subset
  that differs only by falling back to native. The winner minimizes measured
  forward time over both call orders among eligible plans. The search is
  bounded. It does not establish a global optimum or optimize compilation
  latency. Device failures remain subject to the existing stop policy.

## Audit and tests

Read `inductor-ir.json` for proposed and applied edges, generation statistics,
eligibility and per-grid timings. Check actual executed calls in
`length-*-reverse.json` and the matching first order. Only `paired-choice.json`
identifies the selected policy. The number of fusion sites in generated
programs alone gives no information about final route use.

Run `check_pipe_ir.py <directory-with-the-paired-Python-payload>` with the
matching PyTorch environment. Run `TRITON_INTERPRET=1 python check_pipe_rows.py`
in a separate process to exercise both Triton schedules on CPU. These tests
do not replace device or complete-task validation.
