# Tensor-driven lowering

Set `F06_TENSOR_IR=1` on the complete, paired IR route with
`F06_INDUCTOR_IR=1 F06_IR_LOWERING=1 F06_IR_PIPELINE=1 F06_IR_TOTAL=1 F06_COMPLETE_IR=1`.
The switch defaults to zero. Package with `f06_full_release.overlay` after
the pipeline release. The external payload carries the source and cache
identity. It needs the matching F06 activation table provider at compile time.
No image changes are required.

```mermaid
flowchart TD
  IR[Sealed typed DAG] --> U[Consumers including public returns]
  U --> S[Grow regions in saved-byte order]
  S --> C[Cover the graph with disjoint legal programs and existing implementations]
  C --> D[Generate vector code at the selected sink]
  D --> G[Check the actual tile, guards, image and operands]
  G --> T[Measure complete plans and the native route in both orders]
```

The planner recovers ordered operands, including repeated references and
finite scalar literals. It expands backwards from sinks. A tensor is eligible
once all its uses are covered. A row reduction can return a live vector input
as a second output if all other uses occur later. The report separates reads
eliminated from stores eliminated. Both are estimates against the logical
unfused DAG at hinted shapes. They do not measure traffic against an already
fused baseline.

The supported instruction set is in `f06_edge_program.py`. Programs have
up to four vector inputs and twelve operations. Each sink visits at most 64
frontier states. Fully dense, equal-shape FP16 and FP32 vectors are supported.
Vector programs can be standalone, feed an affine row reduction or consume
a biased FP16 contraction tile. A contraction can feed multiple internal
users, including an expression with another full-shape tensor input. Row
reductions may emit the vector along with the normalized value. Other shapes,
casts, aliases, reductions, opaque calls and earlier external consumers cut
the search. Ordinary SDK and Inductor paths remain available. No assumption
of optimality is made for the bounded search or for measured plans.

One- and two-stage options share the same I/O estimate. The selected region
resolves the schedule during preflight, with no speculative overlap credit.
The row schedule can pipeline two independent waves. The dot schedule uses
a tiled K loop. P800 exponential expressions require static unrolling of a
short K loop and a stricter footprint check. Its stage setting is a compiler
request and cannot establish overlap on its own. The generated program
preserves FP16 rounding after contraction, bias and each typed vector result.

Candidate generation is per captured graph. The whole-task selector times
intact schedules and a screened mix over the full original invocation trace.
An alternate cover keeps independent operations available. The minimum
paired sum must still beat the same-order native reference to displace it.
Graph timings exclude compile and tuning. Cold time ends at the recorded
plan choice and includes preflight and paired qualification.

Run `check_edge_search.py` and `check_full_cover.py` for pure-host checks.
The IR receipt stores ordered programs, estimated savings, generated sources,
stage comparisons, actual shape guards and executable hashes. Runtime
counters distinguish execution, rejection and fallback. Read the final
per-batch records to determine the selected path.
