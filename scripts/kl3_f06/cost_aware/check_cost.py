"""Smoke tests for the fusion boundary using the same Dynamo capture path."""
import torch
from torch.nn import functional as F
import reduction_boundary as rb


def forward(x, k, v, mask):
    def norm(a):
        a = a.float()
        y = a.pow(2).mean(-1, keepdim=True) + 1e-6
        return a * torch.pow(y, -0.5)
    q = norm(x)
    out = F.scaled_dot_product_attention(q, norm(k), v, attn_mask=mask, scale=0.25)
    return out, q, x.pow(2).mean(-1, keepdim=False), x.pow(2).mean(1, keepdim=True)


def check():
    torch.manual_seed(102)
    seen = []
    def compile_graph(gm, args):
        stats = {}
        before = gm.code
        part = rb.partition(gm, stats)
        assert gm.code == before
        assert stats["norms"] == 2 and stats["attention"] == 1, (stats, gm.code)
        seen.append(stats)
        return part.forward
    f = torch.compile(forward, backend=compile_graph, dynamic=True, fullgraph=True)
    for width in (9, 19, 37):
        x, k, v = [torch.randn(2, width, 3, 8).transpose(1, 2) for _ in range(3)]
        mask = torch.randn(2, 1, width, width)
        target = forward(x, k, v, mask)
        actual = f(x, k, v, mask)
        for a, b in zip(target, actual):
            torch.testing.assert_close(a, b, rtol=0, atol=0)
    assert len(seen) == 1

    def standalone(x):
        return (torch.softmax(x, dim=-1, dtype=torch.float32), x.softmax(-1), x.softmax(1),
                F.softmax(x, dim=-1), F.softmax(x, dim=2))

    soft = []
    def lower(graph, examples):
        stats = {}
        changed = rb.partition(graph, stats)
        assert stats["softmax"] == 3
        soft.append(stats)
        return changed.forward
    selected = torch.compile(standalone, backend=lower, dynamic=True, fullgraph=True)
    for size in (17, 39):
        x = torch.randn(2, 3, size, size, dtype=torch.float16)
        torch.testing.assert_close(standalone(x), selected(x), rtol=0, atol=0)
    assert len(soft) == 1
    def reject(x):
        a = x.square().mean(-1, keepdim=True)
        b = x * torch.pow(a + 1e-6, -0.25)
        return b, F.scaled_dot_product_attention(x, x, x, dropout_p=0.1)
    graph = torch.fx.symbolic_trace(reject)
    stats = {}
    assert rb.partition(graph, stats) is graph
    assert not (stats["sdpa"] or stats["matches"])
    print(torch.__version__, seen, soft, "24 outputs exact, negative controls passed")


if __name__ == "__main__":
    check()
