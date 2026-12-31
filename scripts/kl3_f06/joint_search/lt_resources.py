"""xblasLt resources local to one v26 runner task and its calling thread."""
import ctypes as ct
from contextlib import ExitStack, contextmanager
from functools import cached_property, lru_cache
from threading import local
from weakref import WeakValueDictionary, finalize

from triton.experimental.graph_fusion import _p800_linear_sdk as sdk


class Handle:
    """A candidate can be prepared without allocating a native handle."""
    def __init__(self):
        self.pointer = None

    def get(self):
        if self.pointer is None:
            lib = sdk._library()
            value = ct.c_void_p()
            sdk._check(lib.xblasLtCreate(ct.byref(value)), 'xblasLtCreate')
            finalize(self, lib.xblasLtDestroy, value)
            self.pointer = value
        return self.pointer


class Plan(sdk._Plan):
    """Keep v26's submission ABI. Give the descriptors and handle separate lifetimes."""
    def __init__(self, m, k, n, gelu, owner):
        # The packaged _Plan constructor registers *all* five destroy callbacks
        # together. Changing its handle leaves the original alive until eviction.
        lib = sdk._library()
        with ExitStack() as cleanup:
            def create(name, *args):
                value = ct.c_void_p()
                fn = getattr(lib, 'xblasLt' + name + 'Create')
                sdk._check(fn(ct.byref(value), *args), fn.__name__)
                cleanup.callback(getattr(lib, 'xblasLt' + name + 'Destroy'), value)
                return value

            self.op = create('MatmulDesc', sdk._COMPUTE_32F, 0)
            for attribute, value in ((3, 1), (7, sdk._GELU_BIAS if gelu else sdk._BIAS)):
                sdk._check(lib.xblasLtMatmulDescSetAttribute(self.op, attribute, ct.byref(ct.c_int(value)), 4),
                           'xblasLtMatmulDescSetAttribute')
            self.w = create('MatrixLayout', 0, k, n, k)
            self.a = create('MatrixLayout', 0, k, m, k)
            self.y = create('MatrixLayout', 0, n, m, n)
            self.one, self.zero = ct.c_float(1), ct.c_float(0)
            self.bias_address = None
            finalize(self, cleanup.pop_all().close)
        self.bind(owner)

    def bind(self, owner):
        self.owner = owner
        self.__dict__.pop('handle', None)

    @cached_property
    def handle(self):
        # The inherited SDK run() reads this just before the actual submit.
        # Cache hits incur no extra Python wrapper in the hot path.
        return self.owner.get()


def _cache(size, streams=None):
    @lru_cache(size)
    def get(device, stream, m, k, n, gelu):
        # The search and dynamic-row caches use separate mutable descriptors
        # but submit through the same handle on this thread/device/stream.
        if streams is None:
            owner = Handle()
        else:
            key = (device, stream)
            owner = streams.get(key)
            if owner is None:
                owner = streams[key] = Handle()
        return Plan(m, k, n, gelu, owner)
    return get


_thread = local()


def joint_descriptor(*key):
    return _thread.joint(*key)


def extent_descriptor(*key):
    return _thread.extent(*key)


@contextmanager
def plan_scope():
    from triton.experimental.graph_fusion import _p800_linear_epilogue as linear

    # Only override the current task's thread-local slots. Leave the wheel,
    # other threads and any enclosing task's caches intact.
    streams = WeakValueDictionary()
    with ExitStack() as restore:
        for target, attr, cache in ((linear._THREAD, 'plans', _cache(32)),
                                    (_thread, 'joint', _cache(64, streams)),
                                    (_thread, 'extent', _cache(64, streams))):
            if hasattr(target, attr):
                restore.callback(setattr, target, attr, getattr(target, attr))
            else:
                restore.callback(delattr, target, attr)
            restore.callback(cache.cache_clear)
            setattr(target, attr, cache)
        # The broad search has finished before the actual-shape warmup.
        # Preserve kernel choices, but no descriptor from a discarded cover.
        yield _thread.joint.cache_clear
