"""Select a subset of Inductor's own pairs immediately before fuse_nodes_once.

This is a per-compilation adapter, not a replacement for Scheduler.can_fuse,
the backend fuser, benchmark vetoes, stream checks or wrapper memory planning.
"""
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from math import prod
from threading import RLock, get_ident
from time import perf_counter

from f06_ir_plan import Edge, Kernel, Rates, saving, select

_compile_scope = RLock()


@dataclass
class Facts:
    kernel: Kernel
    reads: dict
    writes: dict
    read_deps: dict


def describe(node, sizevars):
    from torch._inductor.dependencies import MemoryDep

    if node.is_template() or node.is_extern() or node.has_aliasing_or_mutation():
        return None
    work = 0
    for part in node.get_nodes():
        body = getattr(part, '_body', None)
        if body is None or part.is_template() or part.is_extern() or part.has_aliasing_or_mutation():
            return None
        extent = prod(v for dims in part.get_ranges() for v in dims)
        hint = getattr(sizevars, 'optimization_hint', None) or sizevars.size_hint
        n = hint(extent, fallback=0)
        if n <= 0:
            return None
        # Count scalar operations over the iteration domain. This is an
        # estimate of work, not a claim about machine instructions or FLOPs.
        ops = sum(c for op, c in body.op_counts.items() if op not in
                  ('load', 'store', 'index_expr', 'constant', 'get_index', 'output'))
        work += n * max(1, ops)
    deps = {}
    for dep in node.read_writes.reads:
        if not isinstance(dep, MemoryDep) or dep.is_indirect():
            return None
        deps.setdefault(dep.name, set()).add(dep)
    reads = node.get_read_write_buffer_accesses(True, False)
    writes = node.get_read_write_buffer_accesses(False, True)
    if not writes or reads.keys() & writes.keys() or any(v <= 0 for v in (*reads.values(), *writes.values())):
        return None
    if not reads.keys() <= deps.keys():
        return None
    return Facts(Kernel(int(work), int(sum(reads.values()) + sum(writes.values()))),
                 reads, writes, deps)


def traffic(a, b, private, delayed):
    # Credit horizontal reuse only on identical, unambiguous memory indices.
    common = sum(min(a.reads[k], b.reads[k]) for k in a.reads.keys() & b.reads.keys()
                 if len(a.read_deps[k]) == 1 and a.read_deps[k] == b.read_deps[k])
    # A public or shared result retains its store. Give it no private-edge credit.
    hidden = sum(a.writes[k] + b.reads[k] for k in private & a.writes.keys() & b.reads.keys())
    extra = sum(a.reads[k] for k in delayed & a.reads.keys() if k not in b.reads)
    return int(common + hidden), int(extra)


def plan(nodes, pairs, graph, rates, detail):
    """Use a snapshot of the current round. No speculative mutation of IR."""
    order = {n: i for i, n in enumerate(nodes)}
    members = {n: set(n.get_operation_names()) for n in nodes}
    active = {n for pair in pairs for n in pair}
    facts = {n: describe(n, graph.sizevars) for n in active}
    # Keep the original order for every connected component containing an
    # unpriced template, indirect access or alias. Never penalize unknown work.
    blocked = {n for n in active if facts[n] is None}
    adj = {}
    for a, b in pairs:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    todo = list(blocked)
    while todo:
        for n in adj[todo.pop()]:
            if n not in blocked:
                blocked.add(n)
                todo.append(n)
    untouched = [p for p in pairs if p[0] in blocked]
    outputs = set(graph.get_output_names())
    last = {}
    internal = {}
    for n in nodes:
        for dep in n.read_writes.reads:
            last[dep.name] = order[n]
        for buf in n.get_outputs():
            name = buf.get_name()
            if (name not in outputs and buf.users and not buf.get_aliases() and
                    not buf.get_mutations() and not any(u.is_weak for u in buf.users)):
                internal[name] = {u.node.get_name() for u in buf.users}
    from f06_ir_tiles import enabled
    from f06_ir_resources import adjustment
    resource = enabled()
    candidates, edges, measurements, costs = [], [], [], []
    for a, b in pairs:
        if a in blocked:
            continue
        x, y = facts[a], facts[b]
        private = {k for k in x.writes.keys() & y.reads.keys()
                   if k in internal and internal[k] <= members[a] | members[b]}
        # Conservative cost of keeping an earlier producer's last-use inputs
        # alive until the later kernel. Inputs and public outputs are exempt.
        delayed = {k for k in x.reads if k in internal and last.get(k) == order[a]
                   and order[a] + 1 < order[b]}
        saved, extra = traffic(x, y, private, delayed)
        delta = saving(x.kernel, y.kernel, saved, extra, rates)
        if resource:
            estimate = adjustment(a, b, x, y, private, rates)
            costs.append(estimate)
            delta += estimate['adjustment_us']
        candidates.append((a, b))
        edges.append(Edge(order[a], order[b], delta))
        measurements.append((saved, extra))
    from f06_total_plan import fusion_choices
    ids, components = fusion_choices(edges, rates, detail)
    if resource:
        detail['proposed_resources'] = {key:sum(costs[i][key] for i in ids)
                                        for key in (costs[0] if costs else {})}
        detail['evaluated_resources'] = costs[:8]
        detail['resource_pairs'] = len(costs)
    chosen = [candidates[i] for i in ids]
    detail.update(priced=len(edges), passthrough=len(untouched), components=components,
                  below_threshold=sum(e.gain <= rates.min_gain_us for e in edges),
                  proposed=len(chosen), predicted_saved_bytes=sum(measurements[i][0] for i in ids),
                  predicted_gain_us=round(sum(edges[i].gain for i in ids), 5),
                  examples=[dict(nodes=[a.get_name(), b.get_name()], gain_us=round(edges[i].gain, 5),
                                 saved_bytes=measurements[i][0], extra_live_bytes=measurements[i][1])
                            for i in ids[:8] for a, b in [candidates[i]]])
    # Leave unpriced components in their native slots. Move priced candidates
    # only within the slots released by the optimizer.
    proposed = iter(chosen)
    result = []
    for pair in pairs:
        if pair[0] in blocked:
            result.append(pair)
        else:
            candidate = next(proposed, None)
            if candidate is not None:
                result.append(candidate)
    return result


@contextmanager
def scheduling(audit, rates=None, *, strict=False, observe=False):
    """Install on the active scheduler instance only, and restore on all exits."""
    with _compile_scope, _install(audit, rates, strict, observe):
        yield


@contextmanager
def _install(audit, rates, strict, observe):
    from torch._functorch import config as aot_config
    from torch._inductor import config
    from torch._inductor.virtualized import V

    rates = rates or Rates()
    owner = get_ident()
    previous_pre = config._pre_fusion_custom_pass
    previous_post = config._post_fusion_custom_pass
    installed = {}
    absent = object()

    def restore(scheduler):
        previous, report = installed.pop(scheduler)
        if previous is absent:
            del scheduler.get_possible_fusions
        else:
            scheduler.get_possible_fusions = previous
        return report

    def pre(nodes):
        if previous_pre is not None:
            nodes = previous_pre(nodes)
        if get_ident() != owner:
            return nodes
        graph = V.graph
        scheduler = graph.scheduler
        native = scheduler.get_possible_fusions
        report = dict(before=len(nodes), rates=asdict(rates), rounds=[], after=None,
                      mode='native' if observe else 'plan')
        audit.append(report)

        def choose(current, *args, **kwargs):
            pairs = native(current, *args, **kwargs)
            if not pairs:
                return pairs
            start = perf_counter()
            row = dict(native=len(pairs))
            report['rounds'].append(row)
            if observe:
                return pairs
            try:
                return plan(current, pairs, graph, rates, row)
            except (AttributeError, TypeError, KeyError, ValueError, NotImplementedError, OverflowError) as err:
                if strict:
                    raise
                row.update(fallback=type(err).__name__, reason=str(err)[:250])
                return pairs
            finally:
                row['planning_us'] = round(1e6 * (perf_counter() - start), 2)

        installed[scheduler] = (vars(scheduler).get('get_possible_fusions', absent), report)
        scheduler.get_possible_fusions = choose
        return nodes

    def post(nodes):
        if get_ident() != owner:
            return previous_post(nodes) if previous_post is not None else nodes
        report = restore(V.graph.scheduler)
        report['after'] = len(nodes)
        report['group_sizes'] = dict(Counter(len(n.get_nodes()) for n in nodes))
        if previous_post is not None:
            nodes = previous_post(nodes)
        return nodes

    # Never satisfy this experiment from an uninstrumented FX or AOT artifact.
    with aot_config.patch(enable_autograd_cache=False, enable_remote_autograd_cache=False), \
            config.patch(_pre_fusion_custom_pass=pre, _post_fusion_custom_pass=post,
                      fx_graph_cache=False, fx_graph_remote_cache=False):
        try:
            yield
        finally:
            for scheduler in list(installed):
                restore(scheduler)


def backend(audit, lower=None, rates=None, *, strict=False, observe=False):
    """Wrap a normal F06 Inductor compiler or use the stock compiler for tests."""
    if lower is None:
        from torch._inductor.compile_fx import compile_fx
        lower = compile_fx

    def compile_graph(gm, examples):
        before = len(audit)
        with scheduling(audit, rates, strict=strict, observe=observe):
            fn = lower(gm, examples)
        if not any(r['after'] is not None for r in audit[before:]):
            raise RuntimeError('No Inductor scheduling evidence for this compilation')
        return fn

    return compile_graph
