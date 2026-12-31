"""CPU-only real Inductor IR and overlay regressions. Run with a sealed total payload."""
import os
import sys
from pathlib import Path
import tempfile
from unittest.mock import patch


def stages(root, out):
    import f06_pipe_release
    before = {f.name: f.read_text() for f in Path(root).glob("*.py")}
    frozen = dict(before)
    src = f06_pipe_release.overlay(before)
    assert frozen == before
    for name, value in src.items():
        (Path(out) / name).write_text(value)
    assert not any(src[n] != frozen[n] for n in ('ft_tiles.py', 'ft_runtime.py', 'live_extent.py'))
    try:
        f06_pipe_release.overlay(src)
    except ValueError:
        pass
    else:
        raise AssertionError("Second overlay permitted")
    sys.path.insert(0, str(out))


def run():
    import torch
    import f06_pipe_ir as pipe
    from f06_ir_plan import Rates
    from torch._inductor import config
    from torch._inductor.graph import GraphLowering
    from torch._inductor.compile_fx import compile_fx
    from f06_total_plan import propose, winner
    from f06_pipe_rows import reference
    os.environ.update(F06_IR_PIPELINE="1", F06_IR_TOTAL="1", F06_IR_LOWERING="1", F06_INDUCTOR_IR="1")
    assert pipe.enabled()
    with patch.dict(os.environ, F06_IR_PIPELINE="0"):
        assert not pipe.enabled()
    with patch.dict(os.environ, F06_IR_TOTAL="0"):
        try:
            pipe.enabled()
        except ValueError:
            pass
        else:
            raise AssertionError("Pipeline without the paired routing contract")
    assert all(pipe.resources(i) for i in [64, 192, 512, 768, 1024])
    assert not any(pipe.resources(i) for i in [-1, 0, 16, 65, 1025, 2048])
    old = GraphLowering.call_function
    hits = []
    def emulator(a, b, w, s, eps, op, dual):
        val, res = reference(a, b, w, s, eps, op)
        hits.append((dual, op))
        return (val, res) if dual else val

    def module(a, b, w, bias):
        x = a + b
        y = torch.ops.f06_deferred.normalize.default(x, [128], w, bias, 1.e-5)
        return y, x * 3.

    def single(a, b, w, bias):
        return torch.ops.f06_deferred.normalize.default(a*b, [128], w, bias, 1.e-5)

    def fallback(a, b, w, bias):
        return torch.ops.f06_deferred.normalize.default(torch.add(a, b, alpha=2), [128], w, bias, 1.e-5)

    def previous(a, b, w, bias):
        x = a - b
        earlier = x.sin()
        y = torch.ops.f06_deferred.normalize.default(x, [128], w, bias, 1.e-5)
        return earlier, y

    def broadcast(a, b, w, bias):
        x = a + b[:1, :]
        return torch.ops.f06_deferred.normalize.default(x, [128], w, bias, 1.e-5)

    def no_affine(a, b, w, bias):
        return torch.ops.f06_deferred.normalize.default(a+b, [128], None, None, 1.e-5)

    with torch.no_grad(), config.patch(force_disable_caches=True), patch('f06_pipe_rows.execute', emulator):
        for func, alt, expect in [(module, False, 0), (module, True, 1), (single, True, 1), (fallback, True, 0),
                                  (previous, True, 0), (broadcast, True, 0), (no_affine, True, 0)]:
            torch._dynamo.reset()
            report = {}
            def backend(gm, args):
                with pipe.planning(report, Rates(), alt, cpu_test=True):
                    return compile_fx(gm, args)
            fn = torch.compile(func, fullgraph=True, dynamic=True, backend=backend)
            for rows in (3, 23, 49):
                args = [torch.randn(rows, 128), torch.randn(rows, 128), torch.randn(128), torch.randn(128)]
                for x in args:
                    torch._dynamo.mark_static(x, x.ndim - 1)
                torch.testing.assert_close(fn(*args), func(*args))
            print(func.__name__, alt, report, flush=True)
            assert report["pipeline"]["applied"] == expect
            assert GraphLowering.call_function is old and pipe.active.get() is None
    try:
        with pipe.planning({}, Rates(), True, cpu_test=True):
            raise ArithmeticError
    except ArithmeticError:
        assert GraphLowering.call_function is old and pipe.active.get() is None
    assert hits == [(True, 0)]*3 + [(False, 2)]*3, hits
    for orders in ([99, 90], [95, 95]):
        z = dict(routes={'a': 'ir'}, candidate_ns=orders, vendor_ns=[95, 95], label='alt')
        assert winner([z], 'eager') == ('alt' if sum(orders)<190 else None)
    trace = [dict(entry='a', group='k', shape=[1, 128])]
    offers, _ = propose(trace, {'k': {'ir': [[10, 11]], 'ir2': [[10, 12]]}}, 'eager')
    assert len(offers) == 2
    print('PASS dynamic typed IR, multi-output, single, unsupported, paired ranking')


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        stages(sys.argv[1], tmp)
        run()
