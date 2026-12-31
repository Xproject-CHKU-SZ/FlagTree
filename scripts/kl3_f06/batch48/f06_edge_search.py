"""Search closed producer subsets by bytes saved. All indices refer to the sealed IR."""
from dataclasses import dataclass
from heapq import heappush, heappop
from math import isfinite
import os
from f06_edge_program import Program, BINARY, UNARY, MAX_INPUTS, MAX_STEPS, vector_ok


def instructions(draft):
    """Recover typed, ordered operands including duplicate uses and scalar literals."""
    import torch
    from torch._inductor import ir
    from f06_ir_lowering import value
    ids = {n: i for i, n in enumerate(draft.order)}
    aten = torch.ops.aten
    table = {getattr(aten, op).default: op for op in UNARY}
    for op in BINARY:
        for overload in ("Tensor", "Scalar"):
            table[getattr(getattr(aten, op), overload)] = op
    result = {}
    for i, n in enumerate(draft.order):
        if n.op != "call_function" or n.target not in table:
            continue
        op, dst = table[n.target], draft.results[n]
        if (not isinstance(dst, ir.TensorBox) or dst.get_dtype() not in (torch.float16, torch.float32)
                or not 2 <= len(dst.get_size()) <= 8 or not value(n).is_contiguous()
                or n.kwargs and not (op in ("add", "sub") and n.kwargs == {"alpha": 1})
                or len(n.args) != 1 + (op in BINARY)):
            continue
        args = []
        for a in n.args:
            if type(a) in (int, float) and abs(a) <= 2**53 and isfinite(a):
                args.append(float(a))
            elif isinstance(a, torch.fx.Node):
                src = draft.results[a]
                if (not isinstance(src, ir.TensorBox) or src.get_dtype() != dst.get_dtype()
                        or src.get_device() != dst.get_device()
                        or tuple(src.get_size()) != tuple(dst.get_size())
                        or not value(a).is_contiguous()):
                    break
                args.append(ids[a])
            else:
                break
        else:
            if any(type(a) is int for a in args):
                result[i] = (op, *args)
    return result


@dataclass(frozen=True)
class RegionCode:
    program: Program
    leaves: tuple
    writeback: int
    saved: int
    reads: int
    stores: int


def regions(values, users, ops, budget=64):
    """Reverse growth from each sink, visiting the most profitable frontier first.

    A producer can join only after all its consumers have joined. A reduction
    may additionally export its vector input to later uses. No recomputation,
    discontiguous operands, lost public returns or intervening write effects.
    """
    for out in values:
        sink = out.index
        row = out.op == "norm" and out.attrs and out.inputs and out.inputs[0] in ops
        if sink not in ops and not row:
            continue
        start = out.inputs[0] if row else sink
        if row and (any(i < sink for i in users[start])
                    or len(out.inputs) < 2 or values[start].shape != out.shape
                    or values[start].dtype != out.dtype):
            continue
        dual = bool(row and users[start] != {sink})
        first = (start, sink) if row else (sink,)
        frontier, seen = [(0, first)], {first}
        for _ in range(budget):
            if not frontier:
                break
            _, ids = heappop(frontier)
            group = frozenset(ids)
            maps = [i for i in ids if i in ops]
            dots = [i for i in ids if values[i].op == "projection"]
            if len(maps) > MAX_STEPS or len(dots) > 1:
                continue
            inputs = {x for i in maps for x in ops[i][1:] if type(x) is int}
            leaves = sorted(inputs - group)
            for k in leaves:
                if k not in ops and not (values[k].op == "projection" and not row
                                         and not dots and out.dtype == "float16"):
                    continue
                if (not users[k] <= group or values[k].shape != out.shape
                        or values[k].dtype != out.dtype or not values[k].size):
                    continue
                ext = tuple(sorted((*ids, k)))
                if ext not in seen:
                    # Sum removed reads and private stores, not just tensor sizes.
                    gain = sum(values[j].size * (1 + len(users[j] & group)) for j in ext if j != sink)
                    heappush(frontier, (-gain, ext))
                    seen.add(ext)
            if len(ids) < 2 or not 1 <= len(dots)+len(leaves) <= MAX_INPUTS:
                continue
            refs = {j: a for a, j in enumerate(dots + leaves + maps)}
            steps = tuple((ops[j][0], *(refs[a] if type(a) is int else a for a in ops[j][1:])) for j in maps)
            root = "row" if row else "dot" if dots else "map"
            p = Program(root, len(dots) + len(leaves), out.dtype, steps, dual)
            if not dots:
                width = out.shape[-1]
                if not width.isdecimal() or int(width) <= 0:
                    continue
                rows = out.size // (int(width) * (2 if out.dtype == "float16" else 4))
                if not vector_ok(p, int(width), rows):
                    continue
            elif (not out.shape[-1].isdecimal() or int(out.shape[-1]) % 16
                  or not 16 <= int(out.shape[-1]) <= 65535):
                continue
            reads = sum(values[j].size * len(users[j] & group) for j in ids if j != sink)
            stores = sum(values[j].size for j in ids if j != sink and not (dual and j == start))
            # An external result required by another branch is still written.
            # Charge each distinct internal edge once in the unfused graph.
            yield ids, RegionCode(p, tuple(leaves), start if dual else -1, reads+stores, reads, stores)


class Extension:
    def __init__(self, ops, draft):
        self.draft, self.serial, self.schedule, self.proof = draft, {}, {}, {}
        self.ops = ops
        self.code = {}

    def expand(self, values, users, rates, base, offers, offer, alternate):
        launch, bw = rates.launch_us, rates.bytes_per_us
        # The external dynamic FP16 writer has a validation and dispatch cost.
        # Keep it available but price the native direct contraction as well.
        from dataclasses import replace
        for i, r in enumerate(offers):
            if r.kind == "ft_linear":
                offers[i] = replace(r, time=r.time + launch)
            elif r.kind == "sdpa" and (alternate or os.getenv("F06_NATIVE_ATTENTION") == "1"):
                offer("aten_attention", r.nodes, r.time, r.saved)
                offers[i] = replace(r, time=r.time + launch)
        if alternate:
            return
        from f06_joint_cost import feedback
        pending = []
        for ids, code in regions(values, users, self.ops):
            p = code.program
            traffic = sum(values[j].traffic for j in ids)
            if not 0 < code.saved <= traffic:
                continue
            work = sum(values[j].work for j in ids)
            if p.root == "row":
                w, m = values[ids[-1]].attrs
                work += 9*m*((1 << (w-1).bit_length()) - w)
            cost = rates.time(work, traffic-code.saved)
            extra = (p.peak-1)*launch/8
            if p.dual:
                extra += launch
            if not values[ids[-1]].shape[-1].isdecimal():
                continue
            n = int(values[ids[-1]].shape[-1])
            m = values[ids[-1]].size // (n*(2 if p.dtype=="float16" else 4))
            k, eps = n, 0.
            if p.root=="row":
                eps=float(self.draft.arguments[self.draft.order[ids[-1]]][0][4])
            if p.root=="dot":
                proj=next(i for i in ids if values[i].op=="projection")
                weight=self.draft.arguments[self.draft.order[proj]][0][1]
                width=str(weight.get_size()[-1])
                if not width.isdecimal():continue
                k=int(width)
                if min(n,k)<16 or k%16 or n%16 or (m+1024)*max(k,n)>=2**31-1024 or k*n>=2**31-1024:continue
            if m<1:continue
            self.code[ids] = code
            pending.append((ids,code,(m,n,k),eps,cost,extra))
        choices,self.proof=feedback(pending,rates)
        for ids,code,dims,eps,cost,extra in pending:
            for row in choices.get(ids,[]):
                stages=row['variant'][0]
                kind = f"expr_{code.program.root}_{stages}_" + row['profile']
                self.schedule[kind]=(row,choices[ids],dims)
                offer(kind,ids,row["predicted_us"],code.saved,row["extra_us"],stages)

    def report(self, selected):
        from f06_joint_cost import serialize
        for ids,c in self.code.items():
            r=selected[ids[-1]]
            if r.nodes==ids and r.kind in self.schedule:
                self.serial[ids]=serialize(c.program,*self.schedule[r.kind])
        return dict(ops=self.ops, feedback=self.proof, programs=[
            dict(nodes=ids, code=c.program.encode(), leaves=c.leaves, writeback=c.writeback,
                 saved=c.saved, reads=c.reads, stores=c.stores,
                 selected=selected[ids[-1]].nodes == ids and selected[ids[-1]].kind.startswith("expr_"))
            for ids,c in self.code.items()])
