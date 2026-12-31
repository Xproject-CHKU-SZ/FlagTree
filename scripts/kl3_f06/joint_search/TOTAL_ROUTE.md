# Whole-task selection on P800

Apply `total_route_release.overlay(ir_lowering_release.overlay(files))` to a copy of the
deployed R6 Python payload. Set `F06_INDUCTOR_IR=1`, `F06_IR_LOWERING=1` and
`F06_IR_TOTAL=1` for an isolated cold run. Keep the F06 wheel outside the P800
image. This experiment never imports a saved schedule. The default selector,
shared recipe reader and SDK choices retain their previous behavior.

```mermaid
flowchart TD
  IR[Legal Inductor candidates] --> Price[Price disjoint covers]
  Price --> Compile[Compile the primary and any close competing cover]
  Compile --> Qualify[Check each geometry and its eager FP32 reference]
  Qualify --> Estimate[Weight synchronized samples by observed batch counts]
  Estimate --> Pairs[Run up to two full policies with opposite call orders]
  Pairs --> Select[Select the fastest complete validated pair]
  Pairs -->|No aggregate gain| Native[Validate the native control]
  Native --> Replay[Separate coverage and operator replay]
  Select --> Replay
```

## Objective

For a complete policy, add all uninstrumented adapter latencies in both orders
on the same original stream. Minimize this sum. A compiled policy must beat
its own paired native sum. A single length losing a race, a split-half drift
or a minority of wins remains visible in the votes. The primary block and
its reverse must stay intact. No fastest-order selection or batch splicing
is allowed. A native-only result represents fallback.

## Bounded search

* Generate a second disjoint cover by repricing saved launches at zero. Keep
  unaffected pairs. Compile the alternative only for entries with a new
  competing edge within one launch of the primary. Both use the same native
  legality checks, static resources, guards, tile limits and SDK fallback.
* Reuse one warm call per qualified input shape. Repeat both orders for at most
  eight high-impact representatives, with coverage across entries. Use the
  median paired latency difference plus median absolute deviation divided by
  the square root of sample count. Multiply by observed batch count and add
  across groups. A group lacking a qualified schedule stays native.
* Compare intact, per-entry, per-geometry and native schedules. Keep the strongest
  intact candidate and, if distinct, the fastest estimated hybrid. A hybrid
  that only reverts groups can be skipped if the complete paired observations
  show no net gain from those reversions. This bounded search does not guarantee
  optimality over all possible graphs.

## Checks and evidence

Run `python3 -B scripts/kl3_f06/joint_search/check_total_route.py <sealed-R6-folder>`
from the unified checkout. The tests stage a fresh overlay in a temporary folder.
Inspect `inductor-ir.json`, `screening.json`, `paired-choice.json`, `length-choice.json`,
the two scored blocks, public output checks and separate `coverage.json`.
The paired validator is scoped to one in-memory cold cache instance and rechecks
both complete blocks at publication. All compiled preflight samples and compiled
public outputs need FP32 and pre-store evidence. Each complete order must pass
the same task and dataset checks and the strict A100 score gate. Keep independent
native output diagnostics separate from the task score. Propagate hardware faults
through the existing failure handler.
