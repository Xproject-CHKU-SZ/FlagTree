"""Exercise graph matching on real dynamic FX inputs without using a device."""
import torch
from torch.nn import functional as F
import weighted_rms
from gated_regions import lower_regions


def ref(x, eps, w):
    return (x * (x.pow(2).mean(-1, keepdim=True) + eps).pow(-0.5)) * w.float()


def sample(x, w):
    a = ref(x, 1e-6, w)
    b = F.gelu(a) * x
    c = F.gelu(b) * a
    return ref(c, 1e-6, w)


def check():
    records = []
    calls = []

    def lower(gm, _):
        return gm.forward

    def backend(gm, args):
        return lower_regions(gm, args, lower, records, with_rms=True)

    def observed(x, eps, weight):
        calls.append(x.shape)
        return ref(x, eps, weight)

    # Insert a CPU test double only into this local graph-matching test.
    live = weighted_rms.weighted
    weighted_rms.weighted = observed
    try:
        fn = torch.compile(sample, backend=backend, fullgraph=True, dynamic=None)
        for size in (3, 9, 14):
            x = torch.randn(2, size, 64)
            w = torch.randn(64)
            torch._dynamo.mark_dynamic(x, 1)
            torch.testing.assert_close(fn(x, w), sample(x, w), atol=0, rtol=0)
    finally:
        weighted_rms.weighted = live
    assert len(calls) == 6 and all(s["weighted"] == 2 and s["gates"] == 2 for s in records)
    # A shape or epsilon change must not broaden the rewrite.
    from torch.fx import symbolic_trace
    for eps, width, shared in [(0., 64, False), (1e-6, 63, False), (1e-6, 64, True)]:
        def test(x, w):
            y = x * (x.pow(2).mean(-1, keepdim=True) + eps).pow(-.5)
            result = y * w
            return (y, result) if shared else result
        graph = symbolic_trace(test).graph
        for n in graph.nodes:
            if n.op == "placeholder":
                n.meta["example_value"] = torch.rand(2, width) if n.name == "x" else torch.rand(width)
        assert weighted_rms.fuse_weighted(graph) == 0
    print("weighted inference FX sites", len(calls), "rejected 3 unsafe patterns")


if __name__ == "__main__":
    with torch.no_grad():
        check()
