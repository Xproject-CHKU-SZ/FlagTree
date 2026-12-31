"""The outer FX graph must actually execute an inner compiled operator."""
import torch
from torch.nn import functional as F
from gated_regions import lower_regions


def test():
    calls = []
    events = []
    def lower(gm, args):
        def run(*a):
            calls.append(1)
            return gm(*a)
        return run
    def backend(gm, args):
        return lower_regions(gm, args, lower, events)
    def sample(x, y, w):
        a = F.gelu(F.linear(x, w), approximate="tanh") * F.linear(y, w)
        b = F.gelu(x, approximate="tanh") * y
        return a + b
    g = torch.compile(sample, backend=backend, dynamic=True)
    for width in (17, 33, 67):
        x = torch.rand(4, width, 8)
        y = torch.rand_like(x)
        w = torch.rand(8, 8)
        torch.testing.assert_close(g(x, y, w), sample(x, y, w), atol=0, rtol=0)
    assert len(calls) == 6, (events, calls)
    assert events and all(r["gates"] == 2 and r["build_s"] for r in events)
    print("Executed compiled gates", len(calls), events)


def test_layout():
    layouts, audit = [], []

    def lower(gm, args):
        def run(*a):
            layouts.append([i.is_contiguous() for i in a if isinstance(i, torch.Tensor)])
            return gm(*a)
        return run

    def backend(gm, args):
        return lower_regions(gm, args, lower, audit, strided_only=True)

    def sample(x, y, z):
        a = F.gelu(x) * y
        b = F.gelu(a) * z
        return F.gelu(b) * z

    fn = torch.compile(sample, backend=backend, dynamic=True, fullgraph=True)
    for size in (2, 7, 28):
        x = torch.randn(4, size, 64)
        y = torch.randn_like(x)
        z = torch.randn(4, size, 3, 64)[:, :, 1, :]
        torch.testing.assert_close(fn(x, y, z), sample(x, y, z), atol=0, rtol=0)
    assert len(layouts) == 6 and all(sum(not b for b in flags) == 1 for flags in layouts)
    assert all(r["gates"] == 2 for r in audit)
    print("Strided gates", len(layouts), "contiguous gates kept outside F06")


if __name__ == "__main__":
    test()
    test_layout()
