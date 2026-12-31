"""CPU-only fault injection for launch preparation. No accelerator operations."""
import sys
from types import SimpleNamespace as Obj
from unittest.mock import patch
import torch
from f06_edge_replay import prepare


def check(dtype, dual):
    xs = [torch.ones(2, 64, dtype=dtype)]
    expected = [torch.zeros_like(xs[0]) for _ in range(1 + int(dual))]
    program = Obj(root="row", dual=dual)
    fn = Obj(debug=False, pre_run_hooks=[], used_global_vals={})
    knobs = Obj(runtime=Obj(disable_launch_fast_path=False, debug=False),
                compilation=Obj(instrumentation_mode=""))
    active = Obj(get_current_target=lambda: Obj(backend="cuda", arch=3, warp_size=1),
                 get_current_device=lambda: None, get_current_stream=lambda _: 83)
    fault = None

    class Image:
        hash = "digest"

        def __getitem__(self, grid):
            assert grid == (32, 1, 1)

            def call(x, out, *args, stream):
                assert x is xs[0] and stream == 83
                assert args[int(dual):] == (2, 64, 64, 1.e-5, 32)
                out.zero_()
                if dual:
                    args[0].zero_()
                if fault == "changed":
                    (args[0] if dual else out)[0, 1] = -0.
                if fault == "overrun":
                    view = args[0] if dual else out
                    tail = view.storage_offset() + view.numel()
                    view.as_strided((1,), (1,), tail).zero_()
            return call

    def dispatch(program, variant, values, out, side, dims, eps):
        assert values is xs
        out.zero_()
        if side is not None:
            side.zero_()
        if fault == "underflow":
            out.as_strided((1,), (1,), 0).zero_()
        return Image()

    modules = {"triton": Obj(knobs=knobs), "triton.runtime": Obj(driver=Obj(active=active)),
               "f06_edge_program": Obj(build=lambda *args: (fn,))}
    with patch.dict(sys.modules, modules), patch.object(torch.cuda, "current_device", lambda: None), \
            patch.object(torch._C, "_cuda_getCurrentRawStream", lambda _: 83, create=True):
        def trial():
            return prepare(program, (1, ()), xs, (2, 64, 64), 1.e-5,
                           expected, "digest", log, dispatch)

        log = {}
        assert trial() and log["replay"]["bitwise"] and log["replay"]["guards"]
        for fault, reason in [("changed", "bitwise"), ("underflow", "guard"), ("overrun", "guard")]:
            try:
                trial()
            except RuntimeError as exc:
                assert reason in str(exc), exc
            else:
                raise AssertionError(f"Uncaught error {fault}")
        fault = None
        with patch.object(active, "get_current_stream", lambda _: 88):
            assert trial() is None and log["replay"] == "stream_mismatch"
        with patch.object(fn, "pre_run_hooks", [1]):
            assert trial() is None and log["replay"] == "jit_only"


if __name__ == "__main__":
    for kind in (torch.float16, torch.float32):
        for side in (False, True):
            check(kind, side)
    print("PASS synthetic CPU launch, both dtypes, one and two outputs, signed zero, both guards, stream and hook")
