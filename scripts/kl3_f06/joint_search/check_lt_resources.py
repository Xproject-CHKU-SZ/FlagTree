"""Exercise the assembled v26 runner with a counting host implementation of the SDK ABI."""
import ctypes as ct
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import gc
from unittest.mock import patch

import torch
from triton.experimental.graph_fusion import _p800_linear_epilogue as linear
import lt_resources as resources
import lt_plan


class Driver:
    def __init__(self):
        self.next = 0
        self.live = {}
        self.used = Counter()
        self.created = []
        self.released = []
        self.bias = {}
        self.fail = None
        self.attributes = {}
        for name in ('', 'MatmulDesc', 'MatrixLayout'):
            fn = partial(self.create, name)
            fn.__name__ = 'xblasLt' + name + 'Create'
            setattr(self, fn.__name__, fn)
            setattr(self, 'xblasLt' + name + 'Destroy', partial(self.destroy, name))

    def create(self, name, ptr, *args):
        if self.fail == name:
            return 8
        self.next += 1
        self.live[self.next] = (name, args)
        ct.cast(ptr, ct.POINTER(ct.c_void_p))[0] = self.next
        if not name:
            self.created.append(self.next)
        return 0

    def destroy(self, name, ptr):
        assert self.live.pop(ptr.value)[0] == name
        self.attributes.pop(ptr.value, None)
        self.bias.pop(ptr.value, None)
        if not name:
            self.released.append(ptr.value)
        return 0

    def xblasLtMatmulDescSetAttribute(self, op, attr, value, size):
        assert self.live[op.value][0] == 'MatmulDesc'
        if attr == 8:
            assert size == ct.sizeof(ct.c_void_p)
            self.bias[op.value] = ct.cast(value, ct.POINTER(ct.c_void_p))[0]
        else:
            assert size == 4
            self.attributes.setdefault(op.value, {})[attr] = ct.cast(value, ct.POINTER(ct.c_int))[0]
        return 0

    def xblasLtMatmul(self, handle, op, alpha, w, wd, x, xd, beta, out, yd, dest, dd,
                      algo, workspace, size, stream):
        assert self.live[handle.value] == ('', ())
        assert self.bias[op.value] and yd is dd and out == dest
        assert size == 0 and algo is workspace is None
        assert all(self.live[v.value][0]=='MatrixLayout' for v in (wd, xd, yd))
        self.used[handle.value] += 1
        return 0


def check():
    import joint_ft
    import live_extent
    assert joint_ft._descriptor is resources.joint_descriptor
    assert live_extent.descriptor is resources.extent_descriptor
    mock = Driver()
    data = [torch.tensor([float(i)]) for i in range(4)]
    def use(plan, stream=7):
        plan.run(*data, stream)
        return plan.handle.value

    def sweep():
        with resources.plan_scope():
            # Both search caches still hold 64 distinct mutable descriptors.
            # An unused plan and even failed layout construction cost no handle.
            key = (torch.device('cuda:0'), 7, 13, 384, 384, False)
            pending = joint_ft._descriptor(*key)
            assert not mock.created
            assert mock.attributes[pending.op.value] == {3: 1, 7: resources.sdk._BIAS}
            assert [mock.live[v.value][1] for v in (pending.w, pending.a, pending.y)] == [
                (0, 384, 384, 384), (0, 384, 13, 384), (0, 384, 13, 384)]
            mock.fail = ''
            try:
                use(pending)
                raise AssertionError('expected handle rejection')
            except resources.sdk._Unsupported:
                assert pending.owner.pointer is None and not mock.created
            del pending
            mock.fail = 'MatrixLayout'
            before = mock.live.copy()
            try:
                live_extent.descriptor(*key)
                raise AssertionError('expected descriptor rejection')
            except resources.sdk._Unsupported:
                assert mock.live == before
            mock.fail = None
            for i in range(130):
                args = (*key[:2], i+1, 384, 384, bool(i%2))
                p, q = joint_ft._descriptor(*args), live_extent.descriptor(*args)
                assert p is not q and p.op.value != q.op.value
                assert mock.attributes[p.op.value][7] == (resources.sdk._GELU_BIAS if args[-1] else resources.sdk._BIAS)
                assert use(p) == use(q)
            assert len(mock.created)==1 and len(mock.live)==1+128*4
            first = mock.created[0]
            assert mock.used[first]==260
            other = use(joint_ft._descriptor(key[0], 8, *key[2:]), 8)
            remote = use(live_extent.descriptor(torch.device('cuda:1'), *key[1:]))
            assert len({first, other, remote})==3
            def worker():
                with resources.plan_scope():
                    return use(joint_ft._descriptor(*key))
            with ThreadPoolExecutor(1) as executor:
                worker_handle = executor.submit(worker).result()
            assert worker_handle not in (first, other, remote) and worker_handle in mock.released
            assert first not in mock.released
            old = linear._THREAD.plans
            with resources.plan_scope():
                assert linear._THREAD.plans is not old
            assert linear._THREAD.plans is old
            assert use(p)==first

    def release():
        # Keep the GC off. Dropping a trial must not need a later collection.
        with resources.plan_scope() as drop_search:
            key = (torch.device('cuda:0'), 7, 12, 384, 384, False)
            handle = use(joint_ft._descriptor(*key))
            drop_search()
            assert handle in mock.released and not mock.live
            handle = use(live_extent.descriptor(*key))
            assert use(joint_ft._descriptor(*key)) == handle
            drop_search()
            assert handle not in mock.released
            assert use(live_extent.descriptor(*key)) == handle
            def invoke():
                for n in (384,384,384,1536,768):
                    linear._THREAD.plans(0,7,12,384,n,False).run(*data,7)
            for _ in range(5):
                lt_plan._profile(linear._THREAD, invoke, ())
            assert sum(v[0]=='' for v in mock.live.values())==4
        assert not mock.live

    def failed_search():
        try:
            with resources.plan_scope():
                use(joint_ft._descriptor(torch.device('cuda:0'),7,12,384,384,True))
                raise ValueError('rejected cover')
        except ValueError as exc:
            assert str(exc)=='rejected cover'
        assert not mock.live

    def compete(winner):
        with resources.plan_scope():
            holder = linear._THREAD.plans
            plans = {(0,7,12,384,n,False):holder(0,7,12,384,n,False) for n in (384,1536,768)}
            def fn():
                for plan in plans.values():
                    use(plan)
                return data[-1]
            start = len(mock.created)
            fn()
            assert len(mock.created)==start+3
            log = {}
            with patch.object(lt_plan, '_select', return_value=winner):
                lt_plan._compete(holder, plans, fn, (), lambda:None, log)
            assert all(log['exact'].values())
            assert len(mock.created)==start+6
            assert all(mock.used[h] for h in mock.created[start:])
            assert sum(v[0]=='MatrixLayout' for v in mock.live.values())==9
            handles = {p.handle.value for p in plans.values()}
            assert handles == {h for h,(name,_) in mock.live.items() if not name}
            assert len(handles)==(1 if winner=='shared' else 3)
            if winner=='shared':
                assert handles=={mock.created[start+3]}
                lt_plan._compete(holder, plans, fn, (), lambda:None, log)
                assert log['reason']=='already_shared' and len(mock.created)==start+6
            fn()

    with patch.object(resources.sdk, '_library', return_value=mock):
        prior = getattr(linear._THREAD, 'plans', None)
        enabled = gc.isenabled()
        gc.disable()
        try:
            sweep()
            assert not mock.live and getattr(linear._THREAD, 'plans', None) is prior
            release()
            failed_search()
            for winner in ('current','renew','shared'):
                compete(winner)
                assert not mock.live
            assert sorted(mock.created)==sorted(mock.released)==sorted(mock.used)
        finally:
            if enabled:
                gc.enable()
    return dict(handles_created=len(mock.created), handles_destroyed=len(mock.released),
                unused=0, search_submissions=260, search_handles=1)


if __name__ == '__main__':
    print(check())
