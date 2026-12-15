"""KL3 descriptor ABI, signed unary minus and BF16 storage regression tests."""
import pytest
import torch
import triton
import triton.language as tl
from triton import knobs
from triton.runtime import driver
from triton.tools.tensor_descriptor import TensorDescriptor


@pytest.fixture(autouse=True)
def _kl3():
    from triton.compiler.compiler import make_backend
    active = driver.active
    target = getattr(active, "get_current_target_inside", active.get_current_target)()
    if target.arch != 3 or make_backend(target).binary_ext != "xpubin":
        pytest.skip("KL3 storage lowering")


@triton.jit
def _copy(a, b):
    row = tl.program_id(0)
    b.store([row, 0], a.load([row, 0]))


@triton.jit
def _minus(x, y, n, B: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    v = tl.load(x + i, i < n, 0.)
    tl.store(y + i, -v, i < n)


@triton.jit
def _full(y, value: tl.constexpr, masked: tl.constexpr, n):
    i = tl.program_id(0) * 256 + tl.arange(0, 256)
    data = tl.full((256,), value, tl.bfloat16)
    if masked:
        tl.store(y + i, data, i < n)
    else:
        tl.store(y + i, data)


@triton.jit
def _arithmetic(x, y):
    i = tl.program_id(0) * 256 + tl.arange(0, 256)
    v = tl.load(x + i).to(tl.float32)
    tl.store(y + i, v + 3.)


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("sdnn", [False, True])
@pytest.mark.parametrize("pad", ["zero", "nan"])
def test_descriptor_independent_bounds(dtype, sdnn, pad):
    # Reuse the specialization with new widths, values, base offsets and pitches.
    for j, (width, pitch, out_width) in enumerate([(109, 151, 128), (128, 162, 103), (1, 135, 128)]):
        src = (torch.arange(18 * pitch, dtype=torch.int32) % 37).to(dtype).reshape(18, pitch) + j
        ref = torch.full_like(src, -17)
        dst = ref.cuda()
        ref[:16, 2:2 + out_width] = float("nan") if pad == "nan" else 0
        valid = min(width, out_width)
        ref[:16, 2:2 + valid] = src[:16, 1:1 + valid]
        a = TensorDescriptor.from_tensor(src.cuda()[:16, 1:1 + width], [1, 128], pad)
        b = TensorDescriptor.from_tensor(dst[:16, 2:2 + out_width], [1, 128])
        with knobs.runtime.scope():
            knobs.runtime.disable_launch_fast_path = j == 1
            k = _copy[(16,)](a, b, is_sdnn=sdnn)
        assert k.metadata.is_sdnn == sdnn and k.metadata.expanded_descriptors
        torch.testing.assert_close(dst.cpu(), ref, atol=0, rtol=0, equal_nan=True)


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("sdnn", [False, True])
@pytest.mark.parametrize("block", [128, 256, 512, 1024, 2048, 4096, 8192])
def test_minus_zero_sign(dtype, sdnn, block):
    base = torch.tensor([0., -0., -4.5, 1.25, float("inf"), float("-inf"), 31., -6.], dtype=dtype)
    for j, tail in enumerate([0, 13, 1]):
        n = block * 16 - tail
        x = base.roll(j).repeat(2 * block)[:n].cuda()
        ref = torch.full((block * 16 + 32,), -11., dtype=dtype)
        y = ref.cuda()
        ref[:n] = (-x).cpu()
        with knobs.runtime.scope():
            knobs.runtime.disable_launch_fast_path = j == 1
            k = _minus[(16,)](x, y, n, block, is_sdnn=sdnn)
        assert k.metadata.is_sdnn == sdnn
        assert torch.equal(y.cpu().view(torch.uint8), ref.view(torch.uint8))


@pytest.mark.parametrize("masked", [False, True])
def test_sdnn_bf16_fill(masked):
    n = 499 if masked else 512
    for v in (0., -0., 2, -7, .25, 1.5, -0.):
        ref = torch.full((544,), 39., dtype=torch.bfloat16)
        dst = ref.cuda()
        ref[:n] = v
        k = _full[(2,)](dst, v, masked, n, is_sdnn=True)
        assert k.metadata.is_sdnn and k.metadata.kl3_storage
        assert torch.equal(dst.cpu().view(torch.uint8), ref.view(torch.uint8))


@triton.jit
def _row_to_vector(a, b, read: tl.constexpr):
    r = tl.program_id(0)
    i = r * 128 + tl.arange(0, 128)
    if read:
        tl.store(b + i, tl.reshape(a.load([r, 0]), [128]))
    else:
        b.store([r, 0], tl.reshape(tl.load(a + i), [1, 128]))


@pytest.mark.parametrize("sdnn", [False, True])
@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("read", [False, True])
def test_descriptor_single_row_copy(sdnn, dtype, read):
    src = (torch.arange(18 * 151, dtype=torch.int32) % 41).to(dtype).reshape(18, 151)
    ref = torch.full_like(src, -99.)
    dst = ref.cuda()
    x = src.cuda()
    if read:
        arg = TensorDescriptor.from_tensor(x[:16, 1:110], [1, 128])
        ref.flatten()[:2048].view(16, 128)[:, :109] = src[:16, 1:110]
        ref.flatten()[:2048].view(16, 128)[:, 109:] = 0
        k = _row_to_vector[(16,)](arg, dst, True, is_sdnn=sdnn)
    else:
        arg = TensorDescriptor.from_tensor(dst[:16, 1:110], [1, 128])
        ref[:16, 1:110] = src.flatten()[:2048].view(16, 128)[:, :109]
        k = _row_to_vector[(16,)](x, arg, False, is_sdnn=sdnn)
    assert k.metadata.is_sdnn == sdnn and k.metadata.expanded_descriptors
    assert torch.equal(dst.cpu(), ref)


def test_sdnn_bf16_keep_computation():
    src = (torch.arange(512, dtype=torch.int32) % 31).to(torch.bfloat16)
    dst = torch.empty_like(src, device="cuda")
    k = _arithmetic[(2,)](src.cuda(), dst, is_sdnn=True)
    assert k.metadata.is_sdnn and not getattr(k.metadata, "kl3_storage", False)
    assert torch.equal(dst.cpu(), src + 3.)


@triton.jit
def _nested(inputs, dst):
    i = tl.program_id(0) * 256 + tl.arange(0, 256)
    x = tl.load(inputs[0] + i)
    y = tl.load(inputs[1][0] + i)
    tl.store(dst + i, x + y)


@pytest.mark.parametrize("sdnn", [False, True])
@pytest.mark.parametrize("left,right", [
    (torch.float32, torch.float32), (torch.float16, torch.float16), (torch.bfloat16, torch.bfloat16),
    (torch.float32, torch.float16), (torch.float16, torch.float32),
    (torch.float32, torch.bfloat16), (torch.bfloat16, torch.float32), (torch.int32, torch.int32),
])
def test_nested_runtime_args(sdnn, left, right):
    for j in range(3):
        x = (torch.arange(512) % 33) + j
        a = x.to(left).cuda()
        b = (x + 2).to(right).cuda()
        y = torch.full_like(a, -80, dtype=torch.promote_types(left, right))
        with knobs.runtime.scope():
            knobs.runtime.disable_launch_fast_path = j == 1
            k = _nested[(2,)]((a, (b, 1)), y, is_sdnn=sdnn)
        assert k.metadata.is_sdnn == sdnn and getattr(k.run, "_bound_operands", None) is None
        assert torch.equal(y.cpu(), (2 * x + 2).to(y.dtype))


@pytest.mark.parametrize("sdnn", [False, True])
def test_bf16_round_once(sdnn):
    for v in (1.e-9, -1.e-9, 1.00390625, 1.01171875):
        ref = torch.full((512,), v, dtype=torch.bfloat16)
        dst = torch.full_like(ref, -6., device="cuda")
        _full[(2,)](dst, v, False, 512, is_sdnn=sdnn)
        assert torch.equal(dst.cpu().view(torch.uint8), ref.view(torch.uint8))
