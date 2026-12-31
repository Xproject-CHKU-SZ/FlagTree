"""Additional scheduler costs in us. Estimates, never hardware safety proofs."""
from math import ceil
import os


def unit():
    # Model one coalesced transfer and its issue slot. The numbers are
    # configurable priors, not a claim about measured DMA counters.
    packet = int(os.getenv("F06_IR_DMA_BYTES", "2048"))
    line = int(os.getenv("F06_IR_DMA_LINE", "64"))
    if not 0 < line <= packet or packet % line:
        raise ValueError("Bad DMA issue profile")
    return packet, line


def norm_decision(width, size, rates):
    packet, line = unit()
    row = width * size
    # Break-even on streaming a row. Tiny rows stay fusible. Charge a
    # partial packet for a non-aligned vendor path. Both read and write.
    native = rates.time(5*width, 2*ceil(row/line)*line)
    reduction = rates.time(8*width, 2*row)
    # Generated reductions accumulate in FP32, including low precision inputs.
    accumulator = width * max(4, size)
    if accumulator >= packet:
        reduction += rates.launch_us * (1 + int(accumulator > packet))
    return dict(width=width, itemsize=size, native_us=native, generated_us=reduction,
                native=native < reduction)


def movement(dep, nbytes, packet, line):
    if dep.is_contiguous() or dep.is_scalar():
        return ceil(nbytes / packet)
    if dep.stride1_for_last_dim(False):
        # Padded rows restart a transfer, even if columns are contiguous.
        length = dep.size[-1] if dep.size else 0
        if getattr(length, "is_Integer", False) or type(length) is int:
            from torch._inductor.virtualized import V
            from torch._utils import _element_size
            width = max(line, int(length) * _element_size(V.graph.get_dtype(dep.name)))
            rows, tail = divmod(nbytes, width)
            return rows * ceil(width / packet) + ceil(tail / packet)
        return ceil(nbytes / packet)
    return ceil(nbytes / line)


def adjustment(a, b, x, y, private, rates):
    """Price eliminated accesses, producer expansion and dependent reductions."""
    packet, line = unit()
    common = {k for k in x.reads.keys() & y.reads.keys()
              if len(x.read_deps[k]) == 1 and x.read_deps[k] == y.read_deps[k]}
    moved = sum(movement(next(iter(x.read_deps[k])), min(x.reads[k], y.reads[k]), packet, line)
                for k in common)
    stores = {dep.name: dep for dep in a.read_writes.writes if dep.name in private}
    extra = 0
    for key in private:
        deps = y.read_deps[key]
        moved += movement(stores[key], x.writes[key], packet, line)
        moved += sum(movement(dep, ceil(y.reads[key]/len(deps)), packet, line) for dep in deps)
        # Reuse at multiple distinct indices can duplicate the producer body.
        extra = max(extra, len(deps) - 1, ceil(y.reads[key] / x.writes[key]) - 1)
    dependent = bool(x.writes.keys() & y.reads.keys())
    # Two sequential reductions require a hand-off. Independent horizontal
    # reductions do not acquire this penalty. Only charge the incremental cost.
    barriers = int(dependent and a.is_reduction() and b.is_reduction())
    redundant = x.kernel.work * extra
    duplicate_bytes = sum(x.reads.values()) * extra
    credit = moved * line / rates.bytes_per_us
    cost = barriers * rates.launch_us + max(redundant / rates.ops_per_us,
                                           duplicate_bytes / rates.bytes_per_us)
    return dict(estimated_dma_saved=moved, estimated_sync=barriers, duplicate_ops=redundant,
                duplicate_bytes=duplicate_bytes, adjustment_us=credit-cost)
