"""P800 Add + LayerNorm precision and launch coverage, including high offsets."""
import pytest
import torch


@pytest.fixture
def p800():
    from triton.runtime import driver
    if not torch.cuda.is_available() or type(driver.active).__module__ != 'triton.backends.xpu.driver':
        pytest.skip("requires the P800 Torch SDK")
    if driver.active.get_current_target().arch != 3:
        pytest.skip("requires P800")
    from triton.experimental.graph_fusion import _p800_layernorm as kernel
    assert kernel.toolchain_available()
    return kernel


def _ordered_pre_grad(graph):
    from triton.experimental.graph_fusion._p800_fp32_region import rewrite_native
    from triton.experimental.graph_fusion._p800_inductor_layernorm import rewrite
    rewrite_native(graph)
    rewrite(graph)


def _wide_reference(a, b, w=None, h=None, eps=.001):
    # Keep the actual device FP32 add. The SDK's default FP32 second moment
    # loses the variance at high offsets, so recompute only LayerNorm in FP64.
    residual = (a.float() + b.float()).cpu().double()
    weight = w.cpu().double() if w is not None else None
    shift = h.cpu().double() if h is not None else None
    return torch.nn.functional.layer_norm(residual, (2048,), weight, shift, eps).float()


@pytest.mark.parametrize("m,n,dtype", [(64, 1024, torch.float32), (512, 1024, torch.float16),
                                       (2048, 2048, torch.float32), (2048, 2048, torch.float16),
                                       (64, 1024, torch.bfloat16), (512, 1024, torch.bfloat16),
                                       (2048, 2048, torch.bfloat16)])
def test_conditioned_layernorm(p800, m, n, dtype):
    from torch._inductor.utils import run_and_get_code
    from triton.experimental.graph_fusion._p800_reduce import _decline_layernorm

    torch.manual_seed(137)
    # A contiguous view can start at a nonzero storage offset.
    a = torch.empty(m*n + 1, dtype=dtype, device='cuda')[1:].view(m, n)
    a.copy_((1000 + .1 * torch.randn(m, n, device='cuda')).to(dtype))
    bias, weight, shift = [torch.randn(n, device='cuda', dtype=dtype) for _ in range(3)]

    def operation(x, b, w, h):
        return torch.nn.functional.layer_norm(x + b, (n,), w, h, .001)

    with torch.no_grad():
        compiled = torch.compile(operation, fullgraph=True, dynamic=False,
                                 options={'pre_grad_custom_pass': _ordered_pre_grad})
        actual, code = run_and_get_code(compiled, a, bias, weight, shift)
        assert any('tle.raw.call(kl3_add_layernorm' in unit for unit in code)
        dt = str(dtype).removeprefix('torch.')
        assert not _decline_layernorm(m, n, dt)
        width = p800.segment_width(m, n, dt)
        rows = p800.rows_per_program(m)
        cluster = torch.empty_like(a)
        p800._row_layernorm[((m + rows - 1) // rows,)](a, bias, weight, shift, cluster, n, width, .001, True, rows, m, num_warps=4)
        tol = .0003 if dtype == torch.float32 else .003
        if n == 2048:
            wide = _wide_reference(a, bias, weight, shift).to(dtype)
        else:
            wide = operation(a.float(), bias.float(), weight.float(), shift.float()).to(dtype)
        torch.testing.assert_close(actual.cpu(), wide.cpu(), atol=tol, rtol=tol, equal_nan=True)
        # Direct FP16/BF16 kernels still follow the SDK's narrow arithmetic.
        expected = wide if dtype == torch.float32 else operation(a, bias, weight, shift)
        torch.testing.assert_close(cluster.cpu(), expected.cpu(), atol=tol, rtol=tol, equal_nan=True)


def test_cached_affine_launch_uses_live_inputs_and_stream(p800):
    from triton.experimental.graph_fusion import _p800_reduce

    m, n = 64, 1024
    spec = dict(kind='add_layernorm_affine', m=m, n=n, dtype='float32', eps=.001,
                keepdim=False, nparam=2)
    torch.manual_seed(191)
    with torch.no_grad():
        a = (1000 + .1 * torch.randn(m, n, device='cuda')).contiguous()
        b, w, h = [torch.randn(n, device='cuda') for _ in range(3)]
        run, proof = _p800_reduce.compile(spec, [a, b, w, h])
        first, = run([a, b, w, h])
        saved = first.cpu()
        expected = torch.nn.functional.layer_norm(a + b, (n,), w, h, .001)
        torch.testing.assert_close(saved, expected.cpu(), atol=.0003, rtol=.0003)
        assert proof['resource_verified']

        # Calibration passed detached weights. The public frame supplies live
        # Parameters, including replacements and valid nonzero-offset views.
        stream = torch.cuda.Stream()
        stream.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(stream):
            for offset in (0, 1, 0):
                a2 = torch.empty(m * n + offset, device='cuda')[offset:].view(m, n)
                a2.copy_(a - 16)
                shape_bias = torch.randn(n + offset, device='cuda')[offset:]
                gamma = torch.nn.Parameter(torch.randn(n + offset, device='cuda')[offset:])
                beta = torch.nn.Parameter(torch.randn(n, device='cuda'))
                answer, = run([a2, shape_bias, gamma, beta])
                oracle = torch.nn.functional.layer_norm(a2 + shape_bias, (n,), gamma, beta, .001)
                torch.testing.assert_close(answer.cpu(), oracle.cpu(), atol=.0003, rtol=.0003)
                assert answer.data_ptr() != first.data_ptr()
        stream.synchronize()
        torch.testing.assert_close(first.cpu(), saved, rtol=0, atol=0)


def test_full_tile_launcher_without_extent(p800):
    m = n = 2048
    with torch.no_grad():
        a = (1000 + .1 * torch.randn(m, n, device='cuda')).float()
        b = torch.randn(n, device='cuda')
        y = torch.full_like(a, float('nan'))
        rows = p800.rows_per_program(m)
        width = p800.segment_width(m, n, 'float32')
        p800._row_layernorm[(m // rows,)](a, b, b, b, y, n, width, .001, False, rows, num_warps=4)
        expected = _wide_reference(a, b)
        torch.testing.assert_close(y.cpu(), expected, rtol=.0003, atol=.0003)


@pytest.mark.parametrize("m,rows", [(1025, 96), (2047, 176)])
def test_wide_affine_layernorm_centered_variance(p800, m, rows):
    from triton.experimental.graph_fusion import _p800_reduce

    n = 2048
    spec = dict(kind='add_layernorm_affine', m=m, n=n, dtype='float32', eps=1e-5,
                keepdim=False, nparam=2)
    gen = torch.Generator().manual_seed(1200 + m)
    x, b, w, h = [torch.randn(shape, generator=gen).cuda() for shape in [(m, n), (n,), (n,), (n,)]]
    x.mul_(.05).add_(50.)
    b.mul_(.05)
    run, proof = _p800_reduce.compile(spec, (x, b, w, h))
    # Zero within-half variance, nonzero between-half variance, constant tail.
    split = torch.full_like(x, 50.)
    split[:-1, :n // 2].fill_(48.)
    split[:-1, n // 2:].fill_(52.)
    for a, bias in [(x, b), (split, torch.zeros_like(b))]:
        actual, = run((a, bias, w, h))
        expected = _wide_reference(a, bias, w, h, spec['eps'])
        torch.testing.assert_close(actual.cpu(), expected, atol=.0003, rtol=.0003)
    assert proof['resource_verified'] and proof['route'] == 'ordered_layernorm'
    assert proof['tiles']['rows'] == rows


@pytest.mark.parametrize("m,dtype,rows,segment", [
    (129, torch.bfloat16, 11, 512), (192, torch.bfloat16, 16, 512), (256, torch.bfloat16, 22, 512),
    (257, torch.bfloat16, 64, 768), (257, torch.float16, 64, 768),
])
def test_promoted_layernorm_rounds_only_at_output(p800, m, dtype, rows, segment):
    from triton.experimental.graph_fusion import _p800_reduce

    n = 2048
    spec = dict(kind='add_layernorm', m=m, n=n, dtype=str(dtype).removeprefix('torch.'),
                eps=1e-5, final_round_only=True,
                keepdim=False, nparam=0)
    gen = torch.Generator().manual_seed(1200 + m)
    a, b = [torch.randn(shape, generator=gen).to(dtype).cuda() for shape in [(m, n), (n,)]]
    run, proof = _p800_reduce.compile(spec, (a, b))
    for x in (a, (16. + .5 * a.float()).to(dtype)):
        actual, = run((x, b))
        assert proof['resource_verified'] and proof['route'] == 'ordered_layernorm'
        assert proof['tiles'] == {'rows': rows, 'segment': segment}
        # Use the same reduction order, with the sole cast outside the kernel.
        expected = torch.empty_like(x, dtype=torch.float32)
        bias = b.float()
        grid = ((m + rows - 1) // rows,)
        p800._row_layernorm[grid](x.float(), bias, bias, bias, expected, n, segment, spec['eps'],
                                   False, rows, m, num_warps=4, num_stages=1)
        torch.testing.assert_close(actual.cpu(), expected.to(dtype).cpu(), rtol=0, atol=0)


@pytest.mark.parametrize("m,n", [(64, 1024), (512, 1024), (2048, 2048)])
def test_bf16_reduction_order_across_inputs(p800, m, n):
    # Near a large common offset, changing the BF16 lane order changes the
    # rounded FP32 second moment and can affect a whole row after normalization.
    rows = p800.rows_per_program(m, allow_tail=True, dtype="bfloat16")
    width = p800.segment_width(m, n, "bfloat16")
    with torch.no_grad():
        for seed in (7, 23, 49, 61, 87, 99, 137):
            generator = torch.Generator().manual_seed(seed)
            matrix = torch.randn((m, n), generator=generator).bfloat16().cuda()
            bias, gamma, beta = [torch.randn(n, generator=generator).bfloat16().cuda() for _ in range(3)]
            for spread in (.1, 8.):
                a = (1000 + matrix.float() * spread).bfloat16()
                for affine in (False, True):
                    ref = torch.nn.functional.layer_norm(a + bias, (n,), gamma if affine else None,
                                                         beta if affine else None, .001).cpu()
                    out = torch.empty_like(a)
                    p800._row_layernorm[((m + rows - 1) // rows,)](a, bias, gamma, beta, out, n, width, .001,
                                                                  affine, rows, m, num_warps=4, num_stages=1)
                    torch.testing.assert_close(out.cpu(), ref, rtol=.003, atol=.03, equal_nan=True)


def test_model_layernorm_meta_matches_projected_input_outputs():
    from triton.experimental.graph_fusion import _p800_model_layernorm as norm

    x = torch.randn(2, 32, 16).transpose(1, 2)
    fake_x = torch.empty_strided(x.shape, x.stride(), device='meta')
    for dual in (False, True):
        eager = norm._op(x, x, None, None, 1e-5, dual, norm._revision)
        fake = norm._op(fake_x, fake_x, None, None, 1e-5, dual, norm._revision)
        for observed, predicted in zip(eager, fake):
            assert observed.is_contiguous()
            assert predicted.shape == observed.shape and predicted.stride() == observed.stride()
        assert fake[0].view(2, 4, 4, 32).view(2, 4, 1, 128).shape == (2, 4, 1, 128)
        torch.testing.assert_close(eager[0], torch.nn.functional.layer_norm(x + x, (32,)))
        if dual:
            torch.testing.assert_close(eager[1], x + x)
