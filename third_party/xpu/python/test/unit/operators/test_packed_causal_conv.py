import pytest
import torch
from triton.backends import backends
from triton.runtime import driver


@pytest.mark.parametrize("activation", [None, "silu"])
def test_packed_causal_conv_resets_history_at_boundaries(activation):
    if not torch.cuda.is_available() or "xpu" not in backends:
        pytest.skip("P800 required")
    if not isinstance(driver.active, backends["xpu"].driver) or driver.active.get_current_target().arch != 3:
        pytest.skip("P800 required")
    from triton.ops import packed_causal_conv1d

    channels = 259
    boundaries = [0, 0, 1, 1, 4, 7, 7]
    tokens = boundaries[-1]
    generator = torch.Generator().manual_seed(123)

    def sample(*shape):
        return torch.randint(-2, 3, shape, generator=generator).half()

    storage = sample(1, tokens, 2 * channels)
    taps = sample(4, channels)
    bias = sample(2 * channels)
    residual = sample(1, tokens, 2 * channels)
    with torch.inference_mode():
        actual = packed_causal_conv1d(storage.cuda()[..., ::2], taps.cuda().T, torch.tensor(boundaries, device="cuda"),
                                      bias=bias.cuda()[::2], residual=residual.cuda()[..., 1::2], activation=activation)

    expected = torch.zeros(1, tokens, channels, dtype=torch.float64)
    for first, stop in zip(boundaries, boundaries[1:]):
        for token in range(first, stop):
            for lag in range(min(4, token - first + 1)):
                expected[0, token] += storage[0, token - lag, ::2].double() * taps[-1 - lag].double()
    expected += bias[::2].double()
    if activation == "silu":
        expected = torch.nn.functional.silu(expected)
    expected += residual[..., 1::2].double()
    assert actual.dtype == torch.float16
    torch.testing.assert_close(actual.cpu().double(), expected, rtol=0.001, atol=2.e-5)
