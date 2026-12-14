"""Host-only regression for the XPU memoized key, warm grid proxy and hook ABI."""
import json
from types import SimpleNamespace

import pytest
import triton
import triton.language as tl

from triton import knobs
from triton._C import libtriton
from triton.runtime.jit import compute_cache_key

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu"), reason="XPU runtime required")


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16", "i32"])
@pytest.mark.parametrize("case", ["argument", "nested", "option", "option_tuple", "default", "grid"])
def test_hot_key_equals_cold_key(dtype, case):
    memo = {}
    for v in (1, True, 1., 0., -0., False, 0, -0., True):
        actual = v if case == "argument" else ((v,), "x") if case == "nested" else 0
        spec = [("*" + dtype, "D"), ("constexpr", actual)]
        opts = dict(grid=(1,), num_warps=4)
        if case == "option":
            opts["enable_fp_fusion"] = v
        elif case == "option_tuple":
            opts["cluster_dims"] = (v, 1, 1)
        elif case == "default":
            opts = dict(debug=v, instrumentation_mode="", grid=(1,))
        elif case == "grid":
            opts = dict(debug=False, instrumentation_mode="", grid=(v,))
        assert compute_cache_key(memo, spec, opts) == compute_cache_key({}, spec, opts)


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16", "i32"])
@pytest.mark.parametrize("cooperative", [None, True, False])
def test_hook_signature(dtype, cooperative):
    @triton.jit
    def f(x, k: tl.constexpr):
        pass

    opts = SimpleNamespace(num_warps=4, num_ctas=1, num_stages=1, enable_fp_fusion=True, extern_libs=())
    if cooperative is not None:
        opts.launch_cooperative_grid = cooperative
    calls = []

    def receive(**kwargs):
        calls.append(kwargs)
        return True

    signature = {"x": "*" + dtype, "k": "constexpr"}
    for warm in (True, False):
        assert f._call_hook(receive, "memo", signature, 0, {(1,): 7}, opts, [{}], warm)
        call = calls[-1]
        assert call["is_manual_warmup"] is warm
        assert call["compile"]["launch_cooperative_grid"] is bool(cooperative)
        assert "x: *" + dtype + ", k: constexpr" in call["repr"]
        assert json.loads(call["compile"]["specialization_data"])["signature"] == signature


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16", "i32"])
@pytest.mark.parametrize("keyword", [False, True])
def test_grid_proxy_preserves_key_and_observes_eviction(dtype, keyword, monkeypatch):
    from triton.runtime import driver

    @triton.jit
    def f(x, k: tl.constexpr):
        pass

    mock = SimpleNamespace(get_current_device=lambda: 0, get_current_stream=lambda device: 0)
    monkeypatch.setattr(driver, "_active", mock)
    cache = {}
    seen = []
    built = []

    def bind(x, k, **options):
        return {"x": x, "k": k}, [("*" + dtype, "D"), ("constexpr", k)], options

    def compile_kernel(key, *args, **kwargs):
        built.append(key)
        obj = SimpleNamespace(function=len(built), packed_metadata=None, launch_metadata=lambda *args: None,
                              run=lambda *args: seen.append((key, args[-1])))
        cache[key] = obj
        return obj

    f.device_caches[0] = (cache, {}, None, SimpleNamespace(binary_ext="xpubin"), bind)
    monkeypatch.setattr(f, "_pack_args", lambda *args: (None, {}, {}, [{}]))
    monkeypatch.setattr(f, "_do_compile", compile_kernel)
    hooks = []
    with knobs.runtime.scope():
        knobs.runtime.disable_launch_fast_path = False
        launch = f[(1,)]

        def run(value):
            return launch(x=7, k=value) if keyword else launch(7, value)

        first = run(0.)
        f.add_pre_run_hook(lambda *args, **kwargs: hooks.append(1))
        assert run(-0.) is not first
        assert run(0.) is first
        cache.clear()
        assert run(0.) is not first
        assert len(hooks) == 3 and len(seen) == 4 and len(built) == 3
        assert f[lambda args: (len(args) - 1,)](7, 0.) is run(0.)
        assert f[lambda args: [2]](7, 0.) is not run(0.)
        assert len(built) == 4
