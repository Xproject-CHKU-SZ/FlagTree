"""Validate the independent overlay with a sealed R6 payload and PyTorch 2.9."""

import os
import sys
import types
import tempfile
from pathlib import Path
import ir_lowering_release as release
import triton.experimental
import torch
from torch._subclasses.fake_tensor import FakeTensorMode


def staged(folder, stage):
    files = {f.name: f.read_text() for f in Path(folder).glob("*.py")}
    clone = files.copy()
    new = release.overlay(files)
    assert files == clone
    for k, v in new.items():
        compile(v, k, "exec")
        (Path(stage) / k).write_text(v)
    sys.path.insert(0, stage)


if __name__ == "__main__":
    td = tempfile.TemporaryDirectory()
    staged(sys.argv[1], td.name)
    if os.environ.get("SF"):
        triton.experimental.__path__.insert(0, str(Path(os.environ["SF"]).parent))
    os.environ.update(F06_INDUCTOR_IR="1", F06_IR_LOWERING="1")
    import f06_ir_lowering as lower
    import ft_generated as generated
    import f06_ir_tiles as tiles
    from f06_ir_plan import Rates
    from torch._inductor import lowering as ir
    from torch._inductor.runtime import triton_heuristics as h

    audit = []
    from torch._inductor.fx_passes import joint_graph
    saved = [p.apply for p in joint_graph.pass_patterns]
    before = ir.maybe_layout_constraints(lower.SDPA)
    with generated.selection_scope(), lower.lowering(audit, Rates()):
        assert ir.maybe_layout_constraints(lower.SDPA) != before
        assert h.TRITON_MAX_BLOCK["X"] == 32768
        print("scope valid", audit)
    assert saved == [p.apply for p in joint_graph.pass_patterns]
    print("restored", h.TRITON_MAX_BLOCK)
    assert ir.maybe_layout_constraints(lower.SDPA) == before
    # Exercise Inductor's real (lazily registered) fusion pattern, not just
    # an artificial match. The caller already installed the KL3 environment.
    from torch._inductor.pattern_matcher import fwd_only

    def explicit(q, k, v, bias):
        weights = torch.matmul(q, k.transpose(-1, -2)).div(8.0) + bias
        return weights.softmax(dim=-1).matmul(v)

    joint_graph.lazy_init()
    with torch.no_grad(), FakeTensorMode():
        inputs = [torch.empty(4, 8, 37, 64, device="cuda:0") for _ in range(3)]
        inputs.append(torch.empty(4, 1, 1, 37, device="cuda:0"))
        module = fwd_only(explicit, inputs)
        evidence = {}
        with lower.preserve_fp32_attention(evidence):
            joint_graph.joint_graph_passes(module)
        assert evidence["preserved_fp32"] > 0
        assert len(module.graph.find_nodes(op="call_function", target=torch.ops.aten.bmm.default)) == 2
        assert saved == [p.apply for p in joint_graph.pass_patterns]
    print("explicit FP32 attention through Inductor passed")

    from torch._inductor.runtime.hints import ReductionHint
    from triton import Config

    base = [Config({"XBLOCK": 1}, num_warps=4, num_stages=1)]
    sig = {"in_ptr0": "*fp32", "out_ptr0": "*fp32", "xnumel": "i32"}
    rows = tiles.extend(
        {"x": 2048, "r0_": 512}, base, sig, {"reduction_hint": ReductionHint.INNER}, "PERSISTENT_REDUCTION"
    )
    assert [x.kwargs["XBLOCK"] for x in rows] == [1, 4, 16, 64]
    cols = tiles.extend({"x": 65536}, base, sig, {}, "POINTWISE")
    assert [x.kwargs["XBLOCK"] for x in cols] == [1, 8192, 16384]
    assert tiles.extend({"x": 65536}, base, dict(sig, ks0="i32"), {}, "POINTWISE") == base
    assert tiles.extend({"x": 65536}, base, dict(sig, in_ptr0="*i64"), {}, "POINTWISE") == base
    print("tile checks passed")
    with FakeTensorMode(), torch.no_grad():
        g = torch.fx.Graph()

        def inp(name, *sizes):
            n = g.placeholder(name)
            n.meta["val"] = torch.empty(sizes, device="cuda:0")
            return n

        x, w, b = inp("a", 48, 512), inp("weight", 1024, 512), inp("bias", 1024)
        wt = g.call_function(torch.ops.aten.permute.default, (w, [1, 0]))
        product = g.call_function(torch.ops.aten.addmm.default, (b, x, wt))
        product.meta["val"] = torch.empty(48, 1024, device="cuda:0")
        out = g.call_function(torch.nn.functional.gelu, (product,))
        out.meta["val"] = product.meta["val"]
        norm = g.call_function(torch.nn.functional.layer_norm, (out, [1024]))
        g.output(norm)
        gm = torch.fx.GraphModule({}, g)
        from triton.experimental.graph_fusion import _model_inductor as ind

        with lower.lowering(audit, Rates()):
            ind.expose_linear(gm)
            print("boundary", audit[-1])
            lower.post_grad(g, audit[-1])
            print("selected", audit[-1])
            assert product.target == torch.ops.kl3_f06.extent_linear.default and product.args[-1]
            assert norm.target == torch.ops.flagtree_p800.vendor_layernorm.default
            assert list(product.users) == [norm]
            assert not lower.linear(product)

    with FakeTensorMode(), torch.no_grad():
        g = torch.fx.Graph()
        q, k, v = [inp(name, 3, 8, 33, 64) for name in ("q", "k", "v")]
        match = types.SimpleNamespace(kwargs=dict(query=q, key=k, value=v),
                                      nodes=[types.SimpleNamespace(target=torch.ops.aten.bmm.default)])
        log = {"preserved_fp32": 0}
        allow = lower.attention_check(lambda match: True, log)
        assert not allow(match) and log["preserved_fp32"] == 1
        match.kwargs = dict(query=q.meta["val"].half(), key=k, value=v)
        assert allow(match)
        match.kwargs = dict(query=q, key=k, value=v)
        match.nodes = [types.SimpleNamespace(target=lower.SDPA)]
        assert allow(match)
        mask = inp("mask", 3, 1, 1, 33)
        sdpa = torch.nn.functional.scaled_dot_product_attention
        calls = [
            g.call_function(sdpa, (q, k, v, mask), args)
            for args in ({}, {"scale": 0.5}, {"dropout_p": 0.1}, {"is_causal": True}, {"enable_gqa": True})
        ]
        g.output(tuple(calls))
        gm = torch.fx.GraphModule({}, g)
        with lower.lowering(audit, Rates()):
            ind.expose_linear(gm)
            assert audit[-1]["compact"] == 2 and lower.readonly(g)
            assert all(n.target == torch.ops.kl3_f06.vendor_sdpa.default for n in calls[:2])
            assert all(n.target == sdpa for n in calls[2:])
            assert calls[1].args[-2] == 0.5
        g = torch.fx.Graph()
        q, k, v = [inp(name, 4, 2, 13, 32) for name in ("q", "k", "v")]
        padding = inp("pad", 4, 1, 1, 13)
        causal = inp("causal", 1, 1, 13, 13)
        def read_attention(offset):
            source = g.call_function(torch.ops.aten.add.Tensor, (padding, causal), dict(alpha=offset))
            source.meta["val"] = torch.empty(4, 1, 13, 13, device="cuda:0")
            return g.call_function(torch.ops.kl3_f06.vendor_sdpa.default,
                                   (q, k, v, source, 0., False, None, False))
        a, b, c = read_attention(1), read_attention(1), read_attention(-1)
        g.output((a, b, c))
        lower.share_custom_masks(g, audit[-1])
        assert a.args[3] is b.args[3] and a.args[3] is not c.args[3]
        assert a.args[3].meta["inductor_realize_to_strides"]
        assert len(audit[-1]["shared_inputs"]) == 1
        g = torch.fx.Graph()
        a, b = inp("a", 4, 1, 1, 17), inp("b", 4, 1, 1, 17)

        def pad(t, fill=0.0):
            x = g.call_function(torch.ops.aten.constant_pad_nd.default, (t, [0, 7], fill))
            x.meta["val"] = torch.empty(4, 1, 1, 24, device="cuda:0")
            return x

        first, same, other, sign = pad(a), pad(a), pad(b), pad(a, -0.0)
        memo = {}
        key = lambda x: lower.mask_key(x, memo)
        assert key(first) == key(same) and key(first) != key(other) and key(first) != key(sign)
        g.call_function(torch.ops.aten.copy_.default, (a, b))
        assert not lower.readonly(g)
    from torch.fx.experimental.symbolic_shapes import ShapeEnv
    import operator

    from torch._dispatch.python import enable_python_dispatcher
    with enable_python_dispatcher(), FakeTensorMode(shape_env=ShapeEnv()), torch.no_grad():
        from torch._guards import detect_fake_mode
        # Backed symbolic size, as in a real dynamic-length Dynamo trace.
        from torch._dynamo.source import LocalSource
        from torch.fx.experimental.symbolic_shapes import DimDynamic
        env = detect_fake_mode().shape_env
        source = LocalSource("length")
        sym = env.create_symbol(37, source, dynamic_dim=DimDynamic.DYNAMIC)
        length = env.create_symintnode(sym, hint=37, source=source)
        g = torch.fx.Graph()
        q = inp("q", 2, 3, length, 64)
        k = inp("k", 2, 3, 64, length)
        bias = inp("bias", 2, 1, 1, length)

        def op(fn, *args, **kw):
            node = g.call_function(fn, args, kw)
            node.meta["example_value"] = fn(*map(lower.value, args), **kw)
            return node

        def chain(scale, **options):
            score = op(torch.matmul, q, k)
            add = op(operator.add, op(operator.truediv, score, scale), bias)
            return op(torch.nn.functional.softmax, add, **options)

        good = chain(8., dim=-1)
        wide = chain(8., dim=-2)
        cast = chain(8., dim=-1, dtype=torch.float16)
        parent = op(torch.matmul, q, k)
        scale = op(operator.truediv, parent, 2.)
        term = op(operator.add, scale, bias)
        other = op(torch.neg, bias)
        separated = op(torch.nn.functional.softmax, term, dim=-1)
        clone = op(torch.ops.aten.clone.default, op(torch.ops.aten.permute.default, q, [0, 2, 1, 3]),
                   memory_format=torch.contiguous_format)
        g.output((good, wide, cast, other, separated, clone))
        gm = torch.fx.GraphModule({}, g)
        audit0 = {}
        with lower.lowering([], Rates()):
            assert lower.explicit_scores(gm, audit0)
            assert good.target == torch.ops.flagtree_p800.model_attention_probs.default
            assert all(n.target == torch.nn.functional.softmax for n in (wide, cast, separated))
            assert good.args[2] is bias and good.args[1] == 8.0
            assert isinstance(lower.value(good).size(-1), torch.SymInt)
            assert not env.guards
            lower.block_copies(g, audit0)
            assert clone.target == torch.ops.flagtree_p800.model_contiguous.default
            g.lint()
        assert audit0 == dict(score_boundaries=1, block_copies=1)
    print("symbolic FP32 boundary, native copy, cast and dimension checks passed")

    # Per-extent choices must be observable on reuse and after a rejected calibration.
    a, b = object(), object()
    state = types.SimpleNamespace(report={"generated": []})
    src = types.SimpleNamespace(
        fn=types.SimpleNamespace(arg_names=["xnumel"]), launchers=[a, b], save_cache_hook=object()
    )
    hook = src.save_cache_hook

    def choose(src, args, kwargs, report):
        src.launchers = [a if args[0] < 500 else b]
        report["generated"].append({})

    for n in (15, 1000):
        tiles.restore(src, (n,), False)
        assert src.launchers == [a, b]
        tiles.select_by_size(src, (n,), {}, state, choose)
        assert hook is src.save_cache_hook
    for n, best in ((15, a), (1000, b), (4095, a)):
        tiles.restore(src, (n,), True)
        assert src.launchers == [best]
    tiles.restore(src, (4095,), False)
    try:
        tiles.select_by_size(src, (4095,), {}, state, lambda *args: 1 / 0)
    except ZeroDivisionError:
        assert src.save_cache_hook is hook and src.launchers == [a, b]
    else:
        raise AssertionError
    from f06_ir_resources import adjustment
    from f06_ir_plan import Kernel

    def make_dep(name):
        return types.SimpleNamespace(name=name, is_contiguous=lambda: True)

    ra, rb = make_dep("u"), make_dep("u")
    producer = types.SimpleNamespace(
        read_writes=types.SimpleNamespace(writes=[ra]), is_reduction=lambda: True
    )
    consumer = types.SimpleNamespace(is_reduction=lambda: True)
    left = types.SimpleNamespace(reads={"src": 4096}, writes={"u": 2048}, kernel=Kernel(1234, 6144))
    right = types.SimpleNamespace(reads={"u": 4096}, read_deps={"u": [rb]})
    estimated = adjustment(producer, consumer, left, right, {"u"}, Rates())
    assert estimated["estimated_sync"] == 1 and estimated["duplicate_ops"] == 1234
    assert estimated["estimated_dma_saved"] == 3 and estimated["adjustment_us"] < 0
    print("mask, branch, timing, resource checks passed")

    from torch._inductor.compile_fx import compile_fx
    from torch._inductor import config
    import f06_ir_route as ir_route
    from unittest.mock import patch

    def example(x):
        return torch.sin(x), torch.cos(x), torch.relu(x), torch.tanh(x)

    identities = []
    for opt in ("0", "1"):
        torch._dynamo.reset()
        stats = {}
        with patch.dict(os.environ, F06_IR_LOWERING=opt), config.patch(max_fusion_size=2):

            def generate(gm, inputs):
                return ir_route.compile_entry(ir_route.PLANNED, stats, compile_fx, gm, inputs)

            identities.append(ir_route.identity(ir_route.PLANNED, "sealed"))
            compiled = torch.compile(example, backend=generate, fullgraph=True, dynamic=True)
            for batch in (11, 17, 33):
                t = torch.randn(batch, 96)
                torch.testing.assert_close(compiled(t), example(t))
        (record,) = stats["ir"]
        assert record["after"] == 2
        assert ("lowering" in stats) == (opt == "1")
        assert all("fallback" not in r for r in record["rounds"])
        assert any(r.get("resource_pairs", 0) > 0 for r in record["rounds"]) == (opt == "1")
    assert identities[0] != identities[1]
    print("overlay through CPU Inductor passed with one compilation per arm")
    # Exercise registered Inductor lowerings on real tensors, including the
    # dynamic fallback from the static row template and native divisions.
    def emit_attention(x, y):
        p = torch.ops.flagtree_p800.model_attention_probs.default(x, 3., y, None, "", False)
        return torch.ops.flagtree_p800.model_contiguous.default(p.transpose(1, 2))

    with torch.no_grad(), config.patch(fx_graph_cache=False):
        torch._dynamo.reset()
        compiled = torch.compile(emit_attention, backend=compile_fx, dynamic=True, fullgraph=True)
        for length in (13, 39, 130):
            x, bias = torch.randn(2, 6, length, length), torch.randn(2, 1, 1, length)
            observed = compiled(x, bias)
            expected = torch.softmax(x / 3. + bias, dim=-1).transpose(1, 2).contiguous()
            assert observed.is_contiguous() and torch.equal(observed, expected)
    print("symbolic score and transpose lowerings through CPU Inductor passed")

    # Exercise Dynamo -> AOT -> Inductor on real dynamic inputs as well.
    # Only the test substitutes CPU for the device predicate. The transformed
    # graph still uses PyTorch's registered operators from the R6 release.
    def example_scores(q, k, v, mask):
        keys = k.permute(0, 2, 1, 3).transpose(-1, -2)
        qk = torch.matmul(q.permute(0, 2, 1, 3), keys)
        prob = torch.nn.functional.softmax(qk / 3. + mask, dim=-1)
        return torch.matmul(prob, v.permute(0, 2, 1, 3)).permute(0, 2, 1, 3).contiguous()

    records = []

    def run_cpu(gm, operands):
        from triton.experimental.graph_fusion import _model_inductor as model

        with lower.lowering(records, Rates()):
            model.expose_linear(gm)
            return compile_fx(gm, operands)

    torch._dynamo.reset()
    with torch.no_grad(), config.patch(fx_graph_cache=False), patch.object(
            lower, "eligible", lambda t: isinstance(t, torch.Tensor) and t.device.type == "cpu"):
        trace = torch.compile(example_scores, backend=run_cpu, dynamic=True, fullgraph=True)
        for length in (29, 39, 130):
            args = [torch.randn(3, length, 4, 16) for _ in range(3)]
            args.append(torch.randn(3, 1, 1, length))
            torch.testing.assert_close(trace(*args), example_scores(*args), rtol=3e-4, atol=3e-4)
        print("CPU dynamic lowering", records)
        assert len(records) == 1 and records[0]["score_boundaries"] == 1
        assert records[0]["block_copies"] >= 1

    from f06_ir_writeback import addmm_out
    with torch.no_grad():
        for dtype in (torch.float16, torch.float32):
            x = torch.randn(29, 64, dtype=dtype)
            w = torch.randn(96, 64, dtype=dtype)
            b = torch.randn(96, dtype=dtype)
            store = torch.full((29*96+32,), -53, dtype=dtype)
            out = store[16:-16].view(29, 96)
            assert addmm_out(x, w, b, out) is out
            assert torch.equal(out, torch.nn.functional.linear(x,w,b))
            assert (store[:16] == -53).all() and (store[-16:] == -53).all()
    from types import SimpleNamespace
    from contextlib import ExitStack
    import ft_runtime
    session = SimpleNamespace()
    cases = {key: dict(numerical_passed=a, prestore_verified=b)
             for key, a, b in (("allow", True, True), ("bad", False, True), ("uncertain", True, False))}
    task = SimpleNamespace(bank=SimpleNamespace(run=lambda *args: (None, {}), report={}, stats={}, hot={}),
                           data={"native_fp32_adapter": SimpleNamespace(forward=lambda x: None)},
                           phase=lambda *args: None, write=lambda *args: None,
                           warm_inputs=[("forward", key, (None, None)) for key in cases])
    with ExitStack() as stack:
        # Stand in for the data loader and unrelated model dependencies.
        stack.enter_context(patch.dict(sys.modules, {
            "schedule_competition": SimpleNamespace(key_for=lambda entry, shape, hot: shape),
            "reunion_routes": SimpleNamespace(probe_symbolic=lambda *args: (None, {})),
            "legacy_routes": SimpleNamespace(validate=lambda *args: cases[args[-1]], warm=lambda *args: None),
            "length_runner": SimpleNamespace(reject_or_raise=lambda exc: sys.exit(str(exc))),
        }))
        stack.enter_context(patch.object(ft_runtime, "_current", SimpleNamespace(get=lambda: session)))
        for opt in ("0", "1"):
            with patch.dict(os.environ, F06_IR_LOWERING=opt, F06_INDUCTOR_IR="1"):
                accepted = ir_route.offers(task, lambda: None, ir_route.PLANNED)
                assert set(accepted[ir_route.PLANNED]) == (set(cases) if opt == "0" else {"allow"})
    assert session._f06_frozen
    print("numerical and pre-store route checks passed")
    print("all passed")
