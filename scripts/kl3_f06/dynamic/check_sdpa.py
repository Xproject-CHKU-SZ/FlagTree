"""Validate the generated dynamic SDPA wrapper on CPU. Pass the runner directory."""
import sys
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F


class Attention(nn.Module):
    def forward(self, x):
        z = x[:, None, :, None].float()
        return F.scaled_dot_product_attention(z, z, z)[:, 0, :, 0]


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.attention = Attention()

    def forward(self, x):
        return self.attention(x + 1) * 0.5

    def encode(self, x):
        return self(x)


class EmbeddingModel:
    def __init__(self):
        self.model = Encoder().eval()

    def forward(self, x):
        return self.model.encode(x)


@torch.no_grad()
def check(runner):
    sys.path.insert(0, str(runner))
    import tensor_entry
    from vendor_sdpa import _inference

    assert Path(tensor_entry.__file__).resolve().parent == runner
    original = F.scaled_dot_product_attention
    rank3=torch.randn(2,7,16)
    assert torch.equal(_inference(rank3,rank3,rank3),original(rank3,rank3,rank3))
    for dtype in (torch.float16, torch.float32):
        q = torch.randn(2, 9, 4, 16, dtype=dtype).transpose(1, 2)
        k = torch.randn(2, 4, 11, 16, dtype=dtype)
        v = torch.randn(2, 4, 11, 8, dtype=dtype)
        for mask in (None, torch.rand(2, 1, 1, 11) > 0.4, torch.randn(2, 1, 1, 11, dtype=dtype)):
            out = _inference(q, k, v, mask, scale=0.25)
            from vendor_sdpa import _fake
            meta = _fake(q, k, v, mask, 0., False, .25, False)
            assert out.transpose(1, 2).is_contiguous() and out.shape == (2, 4, 9, 8)
            assert out.stride() == meta.stride()
            assert torch.equal(out, original(q, k, v, mask, scale=0.25))
    print("SDPA mask shapes and storage 6/6")
    adapter, stats = EmbeddingModel(), {}
    run = tensor_entry.bind(adapter, "forward", lambda graph, inputs: graph.forward, stats)
    for length in (4, 9, 15):
        x = torch.linspace(-1, 1, 2 * length).view(2, length)
        expected = adapter.forward(x)
        assert torch.equal(run(x), expected)
        assert F.scaled_dot_product_attention is original
        assert "forward" not in vars(adapter.model)
    assert stats["forward"]["sdpa_calls"] == 3
    try:
        run(None)
    except (TypeError, AttributeError, ValueError):
        pass
    else:
        raise AssertionError("Invalid input should raise")
    assert F.scaled_dot_product_attention is original
    assert "forward" not in vars(adapter.model)
    print(torch.__version__, "SDPA 3/3 and exception cleanup passed")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
