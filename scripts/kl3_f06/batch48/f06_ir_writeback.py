"""Compare verified implementations writing to Inductor-owned output storage."""
from statistics import median
from time import perf_counter_ns

import torch
from live_extent import Runtime, HalfWriteback, descriptor, native_write, safe_index


def addmm_out(x, w, b, out):
    # A vector bias, unit alpha/beta and a single transposed 2-D weight
    # have already been proven by the Inductor post-grad matcher.
    result = torch.addmm(b, x, w.t(), out=out)
    if result is not out:
        raise RuntimeError("addmm did not use the requested buffer")
    return out


class InductorRuntime(Runtime):
    addmm_out = staticmethod(addmm_out)

    def __init__(self, report):
        super().__init__(report)
        self.prefer = {}
        report["paired_writebacks"] = []

    def resolve(self, x, w, b, gelu, m, k, n, stream):
        # No first-use JIT or device measurements during scored replays.
        if getattr(self.state, "_f06_frozen", False):
            self.counts["unseen_fallback"] += 1
            return None
        key = (x.device, stream, x.dtype, (m - 1).bit_length(), k, n, gelu,
               tuple(t.data_ptr() % 16 for t in (x, w, b)))
        prior = self.prefer.get(key)
        if prior == "original":
            return None
        if prior == "fused":
            return super().resolve(x, w, b, gelu, m, k, n, stream)
        request = HalfWriteback("linear_bias", x, w, b)
        if request.prepare() or not safe_index(m, k, n):
            return None
        cfg = None if prior else super().resolve(x, w, b, gelu, m, k, n, stream)
        direct = x.ndim == 2 and not gelu and x.dtype == torch.float16
        if not direct and not cfg:
            return None
        request.reserve()
        ref = request.reference()
        if gelu:
            ref = torch.nn.functional.gelu(ref, approximate="none")

        def original():
            native_write(x, w, b, gelu, request.out)

        def fused():
            if cfg.get("SDK"):
                descriptor(x.device, stream, m, k, n, gelu).run(x, w, b, request.out, stream)
            else:
                request.apply(cfg)

        def write():
            addmm_out(x, w, b, request.out)

        # A prior family winner cannot skip the exact operand and red-zone check.
        methods = {"original": original}
        choices = {"original": None}
        if direct:
            request.out.fill_(float("nan"))
            write()
            if request.matches(ref) and torch.equal(request.out, ref):
                methods["out"] = write
                choices["out"] = {"ATEN_OUT": True}
        if prior == "out":
            return choices.get("out")
        if cfg:
            methods["fused"] = fused
            choices["fused"] = cfg
        if len(methods) == 1:
            return None
        for run in methods.values():
            run()
            if not request.matches(ref):
                return None
        torch.cuda.synchronize(x.device)
        times = {name: [] for name in methods}
        order = list(methods)
        for r in range(6):
            for name in order:
                run = methods[name]
                start = perf_counter_ns()
                run()
                torch.cuda.synchronize(x.device)
                times[name].append(perf_counter_ns() - start)
            order = order[1:] + order[:1]
        if not request.matches(ref) or min(map(min, times.values())) <= 0:
            return None
        best = min(times, key=lambda name: median(times[name]))
        self.prefer[key] = best
        self.report["paired_writebacks"].append(
            dict(m=m, n=n, k=k, gelu=gelu, sdk=bool(cfg and cfg.get("SDK")),
                 winner=best, samples_ns=times))
        return choices[best]
