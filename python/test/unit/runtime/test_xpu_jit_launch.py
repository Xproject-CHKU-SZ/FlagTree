"""Regression coverage for XPU JIT launch dispatch. Run with the XPU backend and an idle device."""
import gc
import weakref
import json
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor
import pytest
import torch
import triton
import triton.language as tl
from triton import knobs
from triton.runtime import driver


@pytest.fixture(autouse=True)
def require_xpu():
    from triton.compiler.compiler import make_backend
    active = driver.active
    target = getattr(active, "get_current_target_inside", active.get_current_target)()
    if make_backend(target).binary_ext != "xpubin":
        pytest.skip("XPU launch ABI")
    torch.set_num_threads(1)


def _metadata(grid, metadata, args):
    return {"grid": grid, "scale": args["scale"], "out_ptr": args["dst"].data_ptr()}


@triton.jit(launch_metadata=_metadata)
def _affine(src, BLOCK: tl.constexpr, dst, n, scale=2., SHIFT: tl.constexpr = 1):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    x = tl.load(src + i, i < n, 0.)
    tl.store(dst + i, x * scale + SHIFT, i < n)


@triton.jit
def _copy(x, y, BLOCK: tl.constexpr = 256):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    tl.store(y + i, tl.load(x + i))


def _tensors(dtype=torch.float32, offset=0):
    ref = torch.arange(-256, 256, dtype=torch.float32).to(dtype)
    storage = torch.full((544,), -777., device="cuda", dtype=dtype)
    x = torch.cat((torch.zeros(offset, dtype=dtype), ref)).cuda()[offset:]
    return ref, x, storage[offset:offset + 512], storage


def _check(x, expected):
    torch.cuda.synchronize()
    torch.testing.assert_close(x.cpu(), expected, atol=0, rtol=0)


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16, torch.int32])
@pytest.mark.parametrize("offset", [0, 1, 3, 16])
def test_live_tensor_and_alignment(dtype, offset):
    ref, x, dst, storage = _tensors(dtype, offset)
    fn = _copy[(2,)]
    first = fn(x, dst, num_warps=8, num_stages=1, is_sdnn=False)
    _check(dst, ref)
    before = torch.full_like(storage.cpu(), -777.)
    before[offset:offset + 512] = ref
    _check(storage, before)
    x2 = torch.cat((torch.zeros(offset, dtype=dtype), ref.flip(0))).cuda()[offset:]
    assert x.data_ptr() != x2.data_ptr()
    second = fn(x=x2, y=dst, BLOCK=256, num_warps=8, num_stages=1, is_sdnn=False)
    assert first is second
    _check(dst, ref.flip(0))
    weak = weakref.ref(x2)
    del x2
    gc.collect()
    assert weak() is None


@pytest.mark.parametrize("route", ["tuple", "list", "lambda", "run", "named", "mixed", "retained", "off"])
@pytest.mark.parametrize("scale", [2., -3.])
def test_launch_argument_binding(route, scale):
    ref, x, dst, storage = _tensors()
    n = 509
    meta = dict(num_warps=8, is_sdnn=False, num_stages=1)
    launcher = _affine[(2,)]
    k = launcher(x, 256, dst, n, **meta)
    dst.fill_(-777.)
    if route == "run":
        result = _affine.run(x, 256, dst, n, scale, grid=(2,), warmup=False, **meta)
    elif route == "named":
        result = launcher(dst=dst, scale=scale, n=n, BLOCK=256, src=x, SHIFT=1, **meta)
    elif route == "mixed":
        result = launcher(x, 256, dst, n=n, scale=scale, is_sdnn=False, num_stages=1, num_warps=8)
    elif route == "off":
        with knobs.runtime.scope():
            knobs.runtime.disable_launch_fast_path = True
            result = launcher(x, 256, dst, n, scale, **meta)
    elif route == "retained":
        result = launcher(x, 256, dst, n, scale, **meta)
    else:
        grid = {"tuple": (2,), "list": [2], "lambda": lambda a: (triton.cdiv(a["n"], a["BLOCK"]),)}[route]
        result = _affine[grid](x, 256, dst, n, scale, **meta)
    assert result is not None
    if route not in ("list", "lambda", "mixed"):
        assert result is k
    expected = torch.full_like(storage.cpu(), -777.)
    expected[:n] = ref[:n] * scale + 1
    _check(storage, expected)


@pytest.mark.parametrize("hooks", ["enter", "exit", "both", "custom", "exception"])
def test_hooks_after_warmup(hooks, monkeypatch):
    ref, x, dst, _ = _tensors()
    launch = _affine[(2,)]
    k = launch(x, 256, dst, 512)
    calls = []

    def enter(data):
        calls.append(("enter", data.get()))
        if hooks == "exception":
            raise ValueError("stop before launch")

    def leave(data):
        calls.append(("exit", data.get()))

    rt = knobs.runtime
    with monkeypatch.context() as patch:
        patch.setattr(rt, "launch_enter_hook", knobs.HookChain())
        patch.setattr(rt, "launch_exit_hook", knobs.HookChain(reversed=True))
        if hooks == "custom":
            patch.setattr(rt, "launch_enter_hook", enter)
        elif hooks in ("enter", "both", "exception"):
            rt.launch_enter_hook.add(enter)
        if hooks in ("exit", "both"):
            rt.launch_exit_hook.add(leave)
        dst.fill_(-777.)
        if hooks == "exception":
            with pytest.raises(ValueError, match="stop before launch"):
                launch(x, 256, dst, 512, -2.)
            _check(dst, torch.full_like(ref, -777.))
        else:
            assert launch(x, 256, dst, 512, -2.) is k
            _check(dst, ref * -2. + 1)
        assert [tag for tag, _ in calls] == (["enter", "exit"] if hooks == "both" else
                                              ["exit"] if hooks == "exit" else ["enter"])
        for _, payload in calls:
            assert tuple(payload["grid"]) == (2,) and payload["scale"] == -2.
            assert payload["out_ptr"] == dst.data_ptr()
    assert launch(x, 256, dst, 512) is k
    _check(dst, ref * 2. + 1)


def test_late_pre_hook(monkeypatch):
    ref, x, y, _ = _tensors()
    proxy = _copy[(2,)]
    old = proxy(x, y)
    hits = []

    def pre(*args, **kwargs):
        hits.append((args, kwargs))
        raise RuntimeError("pre-hook fired")

    monkeypatch.setattr(_copy, "pre_run_hooks", [pre])
    with pytest.raises(RuntimeError, match="pre-hook fired"):
        proxy(x, y)
    assert len(hits) == 1
    monkeypatch.setattr(_copy, "pre_run_hooks", [])
    assert old is proxy(x, y)
    _check(y, ref)


@triton.constexpr_function
def _constant_tag(value):
    if type(value) is bool:
        return 11
    if type(value) is int:
        return 22
    if type(value) is tuple:
        return 33 if type(value[0]) is int else 44
    return 55 if str(value).startswith("-") else 66


@triton.jit
def _tagged_fill(dst, value: tl.constexpr):
    tag: tl.constexpr = _constant_tag(value)
    i = tl.arange(0, 256)
    tl.store(dst + i, tl.full((256,), tag, tl.float32))


@pytest.mark.parametrize("a,b", [(1., 1), (True, 1), (1, True), (1, 1.), (0., -0.), (-0., 0.),
                                 ((1,), (1.,))])
def test_constexpr_types_and_signed_zero(a, b):
    _tagged_fill.device_caches.clear()
    y = torch.empty((256,), device="cuda", dtype=torch.float32)
    proxy = _tagged_fill[(1,)]
    first = proxy(y, a, is_sdnn=False)
    _check(y, torch.full((256,), float(_constant_tag(a))))
    second = proxy(y, b, is_sdnn=False)
    _check(y, torch.full((256,), float(_constant_tag(b))))
    assert first.hash != second.hash
    assert proxy(y, a, is_sdnn=False) is first
    _check(y, torch.full((256,), float(_constant_tag(a))))


@pytest.mark.parametrize("clear", ["all", "kernel"])
def test_eviction_of_warm_entry(clear):
    ref, x, y, _ = _tensors()
    proxy = _copy[(2,)]
    old = proxy(x, y)
    if clear == "all":
        _copy.device_caches.clear()
    else:
        _copy.device_caches[driver.active.get_current_device()][0].clear()
    new = proxy(x, y)
    assert new is not old
    assert new is proxy(x, y)
    _check(y, ref)


@pytest.mark.parametrize("bad", ["option", "duplicate", "missing", "stream", "warmup", "grid"])
def test_invalid_hot_calls_still_raise(bad):
    ref, x, y, _ = _tensors()
    proxy = _copy[(2,)]
    proxy(x, y)
    _check(y, ref)
    options = {"option": {"nonexistent_flag": 1}, "duplicate": {"x": x}, "missing": {}, "stream": {"stream": 0},
               "warmup": {"warmup": True}, "grid": {"grid": (1,)}}[bad]
    with pytest.raises({"option": KeyError, "stream": AssertionError}.get(bad, TypeError)):
        proxy(*((x,) if bad == "missing" else (x, y)), **options)


def test_options_and_constexpr_do_not_alias():
    ref, x, y, _ = _tensors()
    launch = _affine[(2,)]
    first = launch(x, 256, y, 512, SHIFT=1, num_stages=1)
    _check(y, ref * 2. + 1)
    second = launch(x, 256, y, 512, SHIFT=-7, num_stages=1)
    _check(y, ref * 2. - 7)
    other = launch(x, 256, y, 512, SHIFT=1, num_stages=2)
    assert first is not second and other is not first
    assert first is launch(x, 256, y, 512, SHIFT=1, num_stages=1)
    _check(y, ref * 2. + 1)


def test_aliased_views_and_fresh_buffer():
    ref, x, _, _ = _tensors()
    k = _affine[(2,)](x, 256, x, 512)
    _check(x, ref * 2. + 1)
    y = torch.empty_like(x)
    assert _affine[(2,)](x, 256, y, 512, -1.) is k
    _check(y, -ref * 2.)


def test_switch_stream_without_rebinding():
    ref, x, y, _ = _tensors()
    proxy = _copy[(2,)]
    k = proxy(x, y)
    torch.cuda.synchronize()
    streams = [torch.cuda.Stream(), torch.cuda.Stream()]
    seen = []
    for stream in streams + streams[:1]:
        with torch.cuda.stream(stream):
            y.fill_(-777.)
            assert proxy(x, y) is k
            seen.append(driver.active.get_current_stream(driver.active.get_current_device()))
            assert seen[-1] == stream.cuda_stream
            stream.synchronize()
            _check(y, ref)
    assert seen[0] == seen[2] and seen[0] != seen[1]


def test_class_run_override_after_binding(monkeypatch):
    ref, x, y, _ = _tensors()
    proxy = _copy[(2,)]
    proxy(x, y)
    original = type(_copy).run
    seen = []

    def run(self, *args, **kwargs):
        seen.append(kwargs["grid"])
        return original(self, *args, **kwargs)

    monkeypatch.setattr(type(_copy), "run", run)
    proxy(x, y, BLOCK=256)
    assert seen == [(2,)]
    _check(y, ref)


@pytest.mark.parametrize("flag", ["debug", "instrumentation_mode"])
def test_option_refresh_on_hot_proxy(flag, monkeypatch):
    _, x, y, _ = _tensors()
    launch = _copy[(2,)]
    original = launch(x, y)
    observed = []

    def stop(**kwargs):
        observed.append(kwargs["key"])
        return True

    with monkeypatch.context() as patch:
        patch.setattr(knobs.runtime, "jit_cache_hook", stop)
        if flag == "debug":
            patch.setattr(knobs.runtime, "debug", True)
        else:
            patch.setattr(knobs.compilation, "instrumentation_mode", "u33-trace")
        assert launch(x, y) is None
        assert launch(x, y) is None
        assert len(observed) == 2
    assert launch(x, y) is original


def test_warmup_does_not_launch_and_post_warm_hooks(monkeypatch):
    ref, x, y, _ = _tensors()
    called = []
    h = knobs.HookChain()
    h.add(lambda meta: called.append(meta.get()["name"]))
    monkeypatch.setattr(knobs.runtime, "launch_enter_hook", h)
    k = _copy.warmup(x, y, BLOCK=256, grid=(2,))
    _check(y, torch.full_like(ref, -777.))
    assert not called
    assert _copy[(2,)](x, y) is k
    assert len(called) == 1
    _check(y, ref)


def test_compiled_handle_hooks_and_explicit_stream(monkeypatch):
    ref, x, y, _ = _tensors()
    k = _copy[(2,)](x, y, 256)
    fn = k[(2, 1, 1)]
    seen = []
    chain = knobs.HookChain(reversed=True)
    chain.add(lambda m: seen.append(m.get()["stream"]))
    with monkeypatch.context() as patch:
        patch.setattr(knobs.runtime, "launch_exit_hook", chain)
        stream = driver.active.get_current_stream(driver.active.get_current_device())
        y.fill_(-777.)
        fn(x, y, stream=stream)
        assert seen == [stream]
        _check(y, ref)
    fn(x, y)
    assert seen == [stream]


def test_reentrant_launch_hook(monkeypatch):
    ref, x, y, _ = _tensors()
    other = torch.empty_like(y)
    launch = _affine[(2,)]
    launch(x, 256, y, 512, 3.)
    calls = []

    def enter(data):
        calls.append(data.get()["scale"])
        if len(calls) == 1:
            launch(x, 256, other, 512, -4.)

    chain = knobs.HookChain()
    chain.add(enter)
    monkeypatch.setattr(knobs.runtime, "launch_enter_hook", chain)
    launch(x, 256, y, 512, 3.)
    assert calls == [3., -4.]
    _check(other, ref * -4. + 1)
    _check(y, ref * 3. + 1)


def test_shared_warm_grid_threads():
    ref, x, y, _ = _tensors()
    proxy = _affine[(2,)]
    k = proxy(x, 256, y, 512, 2.)
    batch = [torch.empty_like(y) for _ in range(12)]
    torch.cuda.synchronize()

    def task(i):
        for _ in range(4):
            assert proxy(x, 256, batch[i], 512, float(i + 1)) is k

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(task, range(len(batch))))
    for i, dst in enumerate(batch):
        _check(dst, ref * (i + 1) + 1)


def _stub_source(sig):
    fn = SimpleNamespace(arg_names=list(sig), constexprs=[i for i, t in enumerate(sig.values()) if t == "constexpr"])
    return SimpleNamespace(fn=fn, signature=sig)


@pytest.mark.parametrize("args", [(), ("constexpr",), ("*fp32",), ("constexpr", "*fp32", "constexpr"),
                                  ("*fp32", "i32", "constexpr", "*fp16"), ("i64", "i32", "fp32", "u1")])
def test_bound_abi_selects_runtime_slots(monkeypatch, args):
    from triton.backends.xpu import driver as backend
    calls = []
    monkeypatch.setattr(backend, "make_launcher", lambda *a: None)
    mod = SimpleNamespace(launch=lambda *a: calls.append(a))
    monkeypatch.setattr(backend, "compile_module_from_src", lambda *a: mod)
    sig = {f"v{i}": t for i, t in enumerate(args)}
    values = {key: object() for key in reversed(sig)}
    op = backend.XPULauncher(_stub_source(sig), SimpleNamespace(xpu_arch=3, is_sdnn=False))
    prefix = (4, 1, 1, 213, 456, (1, 1, 1, 1, 1, 1))
    op.launch_bound(*prefix, values)
    assert calls == [prefix + (None, None, None) + tuple(values[k] for k in sig if sig[k] != "constexpr")]


def test_print_option_preserves_diagnostics(monkeypatch):
    from triton.backends.xpu import driver as backend
    ref, x, y, _ = _tensors()
    _copy[(2,)](x, y)
    seen = []
    monkeypatch.setattr(backend, "_PRINT_TRITON_FUNC", True)
    monkeypatch.setattr(backend, "_print_triton_launcher_info", lambda *args: seen.append(args[-1]))
    _copy[(2,)](x, y)
    assert len(seen) == 1 and seen[0][-1] == 256
    _check(y, ref)


@pytest.mark.parametrize("desc", ["tensordesc<fp32[16]>", "*tensordesc<fp32[8,8]>"])
def test_descriptor_fallback(monkeypatch, desc):
    from triton.backends.xpu import driver as backend
    monkeypatch.setattr(backend, "make_launcher", lambda *a: None)
    mod = SimpleNamespace(launch=lambda *a: None)
    monkeypatch.setattr(backend, "compile_module_from_src", lambda *a: mod)
    op = backend.XPULauncher(_stub_source({"x": desc}), SimpleNamespace(xpu_arch=3, is_sdnn=True))
    called = []
    monkeypatch.setattr(type(op), "__call__", lambda *args: called.append(args[-1]))
    token = object()
    op.launch_bound(1, 1, 1, 0, 1, (), {"x": token})
    assert called == [token]


def test_compile_hooks_on_miss_only(monkeypatch):
    src, x, y, _ = _tensors()

    @triton.jit
    def kernel(x, y, BLOCK: tl.constexpr):
        i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
        tl.store(y + i, tl.load(x + i))

    records = []
    for event, name in [("before", "jit_cache_hook"), ("after", "jit_post_compile_hook")]:
        monkeypatch.setattr(knobs.runtime, name, lambda event=event, **kw: records.append((event, kw)))
    k = kernel.warmup(x, y, BLOCK=256, grid=(2,))
    assert kernel[(2,)](x, y, 256) is k
    assert kernel[(2,)](y=y, x=x, BLOCK=256) is k
    _check(y, src)
    assert [event for event, _ in records] == ["before", "after"]
    for _, record in records:
        opts = record["compile"]
        assert opts["launch_cooperative_grid"] is False and opts["is_warmup"]
        assert "x: *fp32" in record["repr"] and "y: *fp32" in record["repr"]
        assert json.loads(opts["specialization_data"])["key"] == record["key"]


def test_async_warmup_result_and_reuse():
    from triton.runtime._async_compile import AsyncCompileMode

    @triton.jit
    def async_copy(x, y, B: tl.constexpr):
        i = tl.program_id(0) * B + tl.arange(0, B)
        tl.store(y + i, tl.load(x + i))

    src, x, y, _ = _tensors()
    with ThreadPoolExecutor(max_workers=1) as executor:
        with AsyncCompileMode(executor):
            pending = async_copy.warmup(x, y, B=256, grid=(2,))
    k = async_copy[(2,)](x, y, 256)
    assert pending.result() is k
    _check(y, src)


def test_global_validation_after_warmup(monkeypatch):
    ref, x, y, _ = _tensors()
    proxy = _copy[(2,)]
    proxy(x, y)
    values = {"mode": 0}
    monkeypatch.setattr(_copy, "used_global_vals", {("mode", 13): (0, values)})
    proxy(x, y)
    values["mode"] = 1
    with pytest.raises(RuntimeError, match="Global variable mode"):
        proxy(x, y)
    _check(y, ref)


def test_bound_adapter_switches_dispatch_device(monkeypatch):
    # Test device and stream selection independently of the number of visible cards.
    # Use sinks for both devices, never issue a launch with a synthetic ID.
    _, x, y, _ = _tensors()
    compiled = _copy[(2,)](x, y)
    active = driver.active
    cache, keys, *rest = _copy.device_caches[active.get_current_device()]
    issued = []
    selected = [0]

    # No adapter bound to a real launcher may survive into this simulation.
    monkeypatch.setattr(_copy, "_bound_launchers", {})
    monkeypatch.setattr(type(compiled.run), "__call__", lambda *args: pytest.fail("unexpected live launcher"))
    monkeypatch.setattr(compiled.run, "launch", lambda *args: pytest.fail("unexpected device call"))

    class Sink:
        def __call__(self, gx, gy, gz, stream, function, metadata, info, enter, leave, src, dst, *rest):
            issued.append((function, stream, dst is y))

        def launch_bound(self, gx, gy, gz, stream, function, metadata, operands):
            issued.append((function, stream, operands["y"] is y))

    def state(i):
        k = SimpleNamespace(run=Sink(), function=i, packed_metadata=compiled.packed_metadata,
                            launch_metadata=lambda *args: None)
        return ({key: k for key in cache}, keys.copy(), *rest)

    states = {i: state(i) for i in (0, 1)}
    monkeypatch.setattr(_copy, "device_caches", states)
    monkeypatch.setattr(active, "get_current_device", lambda: selected[0])
    monkeypatch.setattr(active, "get_current_stream", lambda i: 100 + i)
    proxy = _copy[(2,)]
    for i in [0, 1, 1, 0]:
        selected[0] = i
        proxy(x, y)
    assert issued == [(0, 100, True), (1, 101, True), (1, 101, True), (0, 100, True)]


def test_kernel_load_can_install_hooks(monkeypatch):
    @triton.jit
    def init_copy(x, y):
        i = tl.program_id(0) * 256 + tl.arange(0, 256)
        tl.store(y + i, tl.load(x + i))

    ref, x, y, _ = _tensors()
    events = []
    load = knobs.HookChain()
    launch = knobs.HookChain()
    load.add(lambda *args: launch.add(lambda meta: events.append(meta.get()["name"])))
    monkeypatch.setattr(knobs.runtime, "kernel_load_end_hook", load)
    monkeypatch.setattr(knobs.runtime, "launch_enter_hook", launch)
    init_copy[(2,)](x, y)
    assert len(events) == 1
    _check(y, ref)


@pytest.mark.parametrize("grid", [(2,), (2, 1), (2, 1, 1)])
def test_grid_ranks_and_defaults(grid):
    ref, x, y, _ = _tensors()
    k = _copy[grid](x, y)
    y.fill_(-777.)
    assert _copy[grid](x, y, BLOCK=256) is k
    _check(y, ref)


@pytest.mark.parametrize("n", [1, 16, 31, 32, 127, 256, 511, 512, 2**32 + 5])
def test_integer_specialization_and_mask(n):
    ref, x, y, _ = _tensors()
    launch = _affine[(2,)]
    launch(x, 256, y, n)
    launch(x, 256, y, n, -2.)
    expected = torch.full_like(ref, -777.)
    expected[:n] = ref[:n] * -2. + 1.
    _check(y, expected)


def test_scalar_do_not_specialize():
    @triton.jit(do_not_specialize=["k"])
    def plus(x, y, k):
        i = tl.program_id(0) * 256 + tl.arange(0, 256)
        tl.store(y + i, tl.load(x + i) + k)

    ref, x, y, _ = _tensors()
    proxy = plus[(2,)]
    first = proxy(x, y, 1)
    for n in (0, 1, -4, 16, 127):
        assert proxy(x, y, n) is first
        _check(y, ref + n)


def test_scalar_and_one_pointer():
    @triton.jit
    def fill(v: tl.constexpr, y):
        i = tl.program_id(0) * 256 + tl.arange(0, 256)
        tl.store(y + i, tl.full((256,), v, tl.float32))

    ref, _, y, _ = _tensors()
    for n in (1, -11, 0):
        fill[(2,)](y=y, v=n)
        _check(y, torch.full_like(ref, n))


def test_user_pointer_wrapper():
    class View:
        def __init__(self, x):
            self.x = x
            self.dtype = x.dtype

        def data_ptr(self):
            return self.x.data_ptr()

        def numel(self):
            return self.x.numel()

    ref, x, y, _ = _tensors()
    _copy[(2,)](View(x), View(y))
    _check(y, ref)
