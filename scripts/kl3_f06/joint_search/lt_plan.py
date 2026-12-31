"""Requalify xblasLt plans at graph selection time, outside timed forwards.

The descriptor LRU belongs to one thread. Keep keys, descriptors, scalar
storage and stream affinity intact. Only the owners of handles participate
in the comparison. No trial needs a duplicate set of matrix layouts.
"""
from statistics import median
from time import perf_counter_ns, thread_time_ns
import sys


class _Submit:
    # A class defined inside _profile retains the closure (including its
    # plans) via the class's MRO until cyclic garbage collection runs.
    __slots__ = ('plan', 'index', 'events')

    def __init__(self, plan, index, events):
        self.plan, self.index, self.events = plan, index, events

    def run(self, *args):
        cpu = thread_time_ns()
        start = perf_counter_ns()
        value = self.plan.run(*args)
        self.events.append((self.index, perf_counter_ns() - start, thread_time_ns() - cpu))
        return value


def _profile(local, fn, inputs):
    """Trace successful submits on this thread only. Never patch the SDK."""
    holder = local.plans
    used = {}
    events = []
    stable = True

    def submit(*key):
        nonlocal stable
        plan = holder(*key)
        index, previous = used.setdefault(key, (len(used), plan))
        stable &= previous is plan
        return _Submit(plan, index, events)

    try:
        local.plans = submit
        fn(*inputs)
        cut = len(events)
        fn(*inputs)
    finally:
        local.plans = holder
    if not stable or not cut or [e[0] for e in events[:cut]] != [e[0] for e in events[cut:]]:
        return {}, {}
    # Include the transition from the previous invocation. Backpressure can
    # inflate wall latency alone, so retain thread time independently.
    return {k: p for k, (_, p) in used.items()}, _transitions(list(used), events[cut:])


def _transitions(keys, events):
    """A slow minority descriptor can be invisible in the pooled median."""
    switches, repeats = [], []
    incoming = [[] for _ in keys]
    for i, (index, wall, cpu) in enumerate(events):
        if index != events[i-1][0]:
            switches.append((wall, cpu))
            incoming[index].append((wall, cpu))
        else:
            repeats.append((wall, cpu))

    def summary(samples):
        return dict(n=len(samples), wall_ns=median(t for t, _ in samples),
                    cpu_ns=median(t for _, t in samples)) if samples else dict(n=0)

    return dict(keys=keys, sequence=[i for i, _, _ in events],
                switched=summary(switches), repeated=summary(repeats),
                incoming=[summary(seq) for seq in incoming])


def _penalty(entry, reference):
    return (entry['wall_ns'] > 2 * reference['wall_ns'] or
            entry['cpu_ns'] > 2 * reference['cpu_ns'])


def _outliers(trace):
    # At least three transitions to the same key. This is only a screen.
    ref = trace['repeated']
    if not ref['n']:
        return []
    return [i for i, sample in enumerate(trace.get('incoming', ()))
            if sample['n'] >= 3 and _penalty(sample, ref)]


def _suspect(trace):
    a, b = trace['switched'], trace['repeated']
    if not a['n']:
        return False
    # Without a contiguous run there is no local control. Only the paired,
    # uninstrumented graph measurements may install a changed plan.
    return not b['n'] or _penalty(a, b) or bool(_outliers(trace))


def _snapshot(value):
    import torch
    from torch.utils._pytree import tree_flatten
    values, tree = tree_flatten(value)
    result = []
    for t in values:
        if isinstance(t, torch.Tensor):
            if t.layout != torch.strided or t.is_quantized or t.is_complex():
                return None
            data = t.detach().cpu().contiguous().reshape(-1)
            if t.is_floating_point() and not torch.isfinite(data).all():
                return None
            result.append((t.device, t.dtype, tuple(t.size()), t.stride(),
                           data.view(torch.uint8).numpy().tobytes()))
        elif t is None or type(t) in (bool, int, float, str):
            result.append((type(t), t))
        else:
            return None
    return (tree, result) if result else None


def _select(rounds):
    """Require a reproducible gain in both orders against the current plan."""
    accepted = []
    for name in rounds[0]:
        if name == 'current':
            continue
        if all(median(r[name]) < .95 * median(r['current']) and
               sum(x < y for x, y in zip(r[name], r['current'])) * 4 >= len(r[name]) * 3
               for r in rounds):
            accepted.append(name)
    return min(accepted, key=lambda n: sum(median(r[n]) for r in rounds), default='current')


def _compete(holder, plans, fn, inputs, sync, rec):
    old = [p.owner for p in plans.values()]
    if all(owner is old[0] for owner in old):
        rec['reason'] = 'already_shared'
        return
    modes = {'current': old}
    def install(mode):
        sync()
        for p, owner in zip(plans.values(), modes[mode]):
            p.bind(owner)

    expected = holder.cache_info()
    def intact():
        info = holder.cache_info()
        return (info.misses == expected.misses and info.currsize == expected.currsize
                and all(holder(*k) is p for k, p in plans.items()))

    def snapshot():
        output = fn(*inputs)
        sync()
        return _snapshot(output)

    if not intact():
        rec['reason'] = 'evicted'
        return
    reference = snapshot()
    if reference is None:
        rec['reason'] = 'unsupported_output'
        return
    # These owners allocate on first submission. Shared reuses the first
    # renewed handle, including when the other renewals lose validation.
    modes['renew'] = [type(owner)() for owner in old]
    slow = set(_outliers(rec['before'])) if 'before' in rec else set()
    if 0 < len(slow) < len(old):
        # Keep proven descriptors in the race. A replacement group can itself
        # contain one expensive context. Never install by shape timing alone.
        modes['partial'] = [new if i in slow else current
                            for i, (current, new) in enumerate(zip(old, modes['renew']))]
    modes['shared'] = [modes['renew'][0]] * len(plans)
    rounds = rec['blocks_ns'] = []
    rec['exact'] = {}
    installed = False
    try:
        for name in list(modes):
            install(name)
            rec['exact'][name] = snapshot() == reference
            if not rec['exact'][name]:
                if name == 'current':
                    rec['reason'] = 'unstable_reference'
                    return
                del modes[name]
        if len(modes) < 2 or not intact():
            rec['reason'] = 'no_valid_replacement'
            return
        for order in (list(modes), list(reversed(modes))):
            block = {}
            rounds.append(block)
            for name in order:
                install(name)
                fn(*inputs)
                sync()
                values = block[name] = []
                for _ in range(5):
                    start = perf_counter_ns()
                    fn(*inputs)
                    sync()
                    values.append(perf_counter_ns() - start)
        selected = _select(rounds)
        if selected == 'current':
            rec['reason'] = 'no_repeatable_gain'
            return
        install(selected)
        if snapshot() != reference or not intact():
            rec['reason'] = 'failed_revalidation'
            return
        rec.update(selected=selected, reason='paired_gain')
        installed = True
    finally:
        if not installed:
            install('current')


def requalify(functions, inputs, evidence):
    linear = sys.modules.get('triton.experimental.graph_fusion._p800_linear_epilogue')
    local = getattr(linear, '_THREAD', None)
    holder = getattr(local, 'plans', None)
    if not hasattr(holder, '__wrapped__') or not hasattr(holder, 'cache_info'):
        return
    import torch
    if not torch.cuda.is_available() or torch.cuda.is_current_stream_capturing():
        return
    device = torch.cuda.current_device()
    stream = torch._C._cuda_getCurrentRawStream(device)
    sync = torch.cuda.synchronize
    for name, fn in functions.items():
        sync()
        plans, trace = _profile(local, fn, inputs)
        sync()
        if not plans:
            continue
        rec = dict(candidate=name, before=trace, selected='current')
        evidence.append(rec)
        if any(k[:2] != (device, stream) for k in plans):
            rec['reason'] = 'different_device_or_stream'
        elif not all(hasattr(p, 'bind') and hasattr(p, 'owner') for p in plans.values()):
            rec['reason'] = 'external_plan'
        elif not _suspect(trace):
            rec['reason'] = 'no_switch_penalty'
        else:
            with torch.cuda.device(device):
                _compete(holder, plans, fn, inputs, sync, rec)
            if rec['selected'] != 'current':
                _, rec['after'] = _profile(local, fn, inputs)
                sync()
