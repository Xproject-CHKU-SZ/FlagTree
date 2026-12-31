"""CPU replay of the matrix-plan lifecycle. Durations in this test are synthetic."""
from contextlib import nullcontext
from functools import lru_cache
from types import SimpleNamespace
from unittest.mock import patch
import sys
import weakref
import gc
import torch

import lt_plan as lt


def case(*, fast=False, corrupt=False, fault=False, mixed=False, evict=False, changed=False):
    tick = 0
    handles = []
    prev = None
    first = (0, 7, 12, 31, 13, False)
    second = (0, 8 if mixed else 7, 12, 13, 31, True)
    class Owner:
        def __init__(self):
            self.handle = len(handles)
            handles.append(weakref.ref(self))

    class Plan:
        def __init__(self):
            self.bind(Owner())

        def bind(self, owner):
            self.owner = owner
            self.handle = owner.handle

        def run(self):
            nonlocal tick, prev
            if fault and self.handle >= 2:
                raise RuntimeError('test driver error')
            owner = handles[self.handle]()
            assert owner is not None
            tick += (110 if not fast and self.handle < 2 and prev != self.handle else 10)
            prev = self.handle

    @lru_cache(2)
    def holder(*key):
        return Plan()
    local = SimpleNamespace(plans=holder)
    a, b = holder(*first), holder(*second)
    key = 'triton.experimental.graph_fusion._p800_linear_epilogue'
    def fn(t):
        for spec in (first, first, first, second):
            local.plans(*spec).run()
        if evict and a.handle >= 2:
            holder.cache_clear()
        return [t + int(corrupt and a.handle >= 2), (None, False)]

    log = []
    with (patch.dict(sys.modules, {key: SimpleNamespace(_THREAD=local)}),
          patch.multiple(torch.cuda, is_available=lambda: True, current_device=lambda: 0,
                         device=lambda i: nullcontext(), synchronize=lambda: None,
                         is_current_stream_capturing=lambda: False),
          patch.object(torch._C, '_cuda_getCurrentRawStream', lambda i: 7, create=True),
          patch.multiple(lt, perf_counter_ns=lambda: tick, thread_time_ns=lambda: tick)):
        try:
            lt.requalify({'any-graph': fn}, [torch.tensor([1., -0.])], log)
            assert not fault
        except RuntimeError as ex:
            assert str(ex) == 'test driver error' and fault
    assert local.plans is holder
    gc.collect()
    if fast or fault or corrupt or mixed or evict:
        assert (a.handle, b.handle) == (0, 1)
        assert all(w() is None for w in handles[2:])
    else:
        assert a.handle >= 2 and b.handle >= 2 and a.handle != b.handle
        assert a.owner is handles[a.handle]()
        assert len(handles) == 4 and all(w() is None for w in handles[:2])
        assert holder(*first) is a and holder(*second) is b
        assert len(log[0]['blocks_ns']) == 2
        assert log[0]['after']['switched']['wall_ns'] < log[0]['before']['switched']['wall_ns']
        assert not lt._suspect(log[0]['after'])
    return log[0].get('reason', 'exception')


def check_partial():
    # All fresh plans would lose here. Keep the good incumbents and
    # independently measure replacing just the expensive context.
    clock = 0
    seen = None
    specs = [(0, 7, 4, 5, n, False) for n in (3, 6, 9)]
    creation = []

    class Owner:
        def __init__(self):
            self.handle = len(creation)
            creation.append(weakref.ref(self))

    class Plan:
        def __init__(self):
            self.bind(Owner())

        def bind(self, owner):
            self.owner = owner
            self.handle = owner.handle

        def run(self):
            nonlocal clock, seen
            bad = self.handle in (2, 3, 4)
            clock += 150 if bad and (seen != self.handle or self.handle == 3) else 10
            seen = self.handle

    @lru_cache(3)
    def holder(*key):
        return Plan()

    initial = [holder(*k) for k in specs]
    local = SimpleNamespace(plans=holder)
    key = 'triton.experimental.graph_fusion._p800_linear_epilogue'

    def fn(t):
        for i in [0, 0, 0, 1, 2] * 4:
            local.plans(*specs[i]).run()
        return (t,)

    logs = []
    with (patch.dict(sys.modules, {key: SimpleNamespace(_THREAD=local)}),
          patch.multiple(torch.cuda, is_available=lambda: True, current_device=lambda: 0,
                         device=lambda i: nullcontext(), synchronize=lambda: None,
                         is_current_stream_capturing=lambda: False),
          patch.object(torch._C, '_cuda_getCurrentRawStream', lambda i: 7, create=True),
          patch.multiple(lt, perf_counter_ns=lambda: clock, thread_time_ns=lambda: clock)):
        for _ in range(2):
            lt.requalify({'candidate': fn}, [torch.tensor([0.25])], logs)
    assert [r['selected'] for r in logs] == ['partial', 'current']
    assert logs[1]['reason'] == 'no_switch_penalty' and len(creation) == 6
    assert [p.handle for p in initial] == [0, 1, 5]
    gc.collect()
    assert creation[5]() is initial[2].owner
    assert all(creation[i]() is None for i in (2, 3, 4))


def check_transitions():
    keys = ['a', 'b', 'c']
    step = [0, 0, 0, 1, 2]
    events = [(i, 100 if i == 2 else 10, 10) for i in step * 3]
    trace = lt._transitions(keys, events)
    assert trace['switched']['wall_ns'] == trace['repeated']['wall_ns']
    assert lt._outliers(trace) == [2] and lt._suspect(trace)
    assert not lt._suspect(lt._transitions(keys, events[:len(step)*2]))
    assert not lt._suspect(lt._transitions(keys, [(i, 10, 10) for i in step * 6]))
    assert lt._suspect(lt._transitions(keys, [(i, c, w) for i, w, c in events]))
    assert not lt._suspect(lt._transitions(keys, [(0, 100, 100)] * 6))


def check():
    check_transitions()
    check_partial()
    assert lt._snapshot(torch.tensor(-0.)) != lt._snapshot(torch.tensor(0.))
    assert lt._snapshot(torch.tensor(float('nan'))) is None
    assert lt._snapshot(torch.tensor([0], dtype=torch.int64)) != lt._snapshot(torch.tensor([0.]))
    def block(t):
        return dict(current=[100]*5, renew=t)
    assert lt._select([block([80]*5), block([98]*5)]) == 'current'
    assert lt._select([block([70]*3+[110]*2)]*2) == 'current'
    assert lt._select([block([92]*5)]*2) == 'renew'
    assert not lt._suspect(dict(switched=dict(n=0), repeated=dict(n=6)))
    assert lt._suspect(dict(switched=dict(n=2), repeated=dict(n=0)))
    outcomes = [case(), case(fast=True), case(corrupt=True), case(fault=True),
                case(mixed=True), case(evict=True)]
    assert outcomes == ['paired_gain', 'no_switch_penalty', 'no_valid_replacement',
                        'exception', 'different_device_or_stream', 'no_valid_replacement']
    return outcomes


if __name__ == '__main__':
    print(check())
