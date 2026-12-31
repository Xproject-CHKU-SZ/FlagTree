"""Exercise more backends than the default Dynamo per-code cache limit."""
import torch
from gated_regions import GatedRegion


def test():
    options = torch._dynamo.config
    limits = options.recompile_limit, options.accumulated_recompile_limit
    assert limits == (8, 256)
    times = []
    regions = []
    calls = [[] for i in range(12)]
    def bind(index):
        def lower(gm, _):
            def measured(*args):
                calls[index].append(1)
                return gm(*args)
            return measured
        return lower
    with torch.no_grad(), options.patch(fail_on_recompile_limit_hit=True):
        for index in range(len(calls)):
            stats = dict(build_s=[])
            regions.append(GatedRegion(bind(index), stats))
            times.append(stats["build_s"])
        for length in (7, 17, 31):
            x = torch.randn(3, length, 64)
            for y in (torch.randn_like(x), torch.randn(3, length, 4, 64)[:, :, 1]):
                expected = torch.nn.functional.gelu(x, approximate="tanh") * y
                for r in regions:
                    torch.testing.assert_close(r(x, y, "tanh"), expected, atol=0, rtol=0)
    assert all(len(hist) == 6 for hist in calls)
    assert all(len(t) == 2 for t in times), [len(t) for t in times]
    assert limits == (options.recompile_limit, options.accumulated_recompile_limit)
    print(torch.__version__, limits, "12 isolated backends, 72 calls, 24 builds")


if __name__ == "__main__":
    test()
