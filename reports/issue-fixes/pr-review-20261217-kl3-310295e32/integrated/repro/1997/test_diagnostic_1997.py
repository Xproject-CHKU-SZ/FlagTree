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



@pytest.mark.parametrize("dtype", [torch.int32])
@pytest.mark.parametrize("sdnn", [False, True])
@pytest.mark.parametrize("pad", ["zero"])
def test_descriptor_independent_bounds(dtype, sdnn, pad):
    checks=[]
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
        import json,os
        obs=dst.cpu()
        mask=obs!=ref
        offset=valid+2
        tail=mask[:16,offset:out_width+2]
        useful=mask[:16,2:offset]
        stats=dict(sdnn=sdnn,width=width,out_width=out_width,pitch=pitch,valid=valid,
            wrong_valid=int(useful.sum()),wrong_fill=int(tail.sum()),wrong_total=int(mask.sum()),
            wrong_guard=int(mask.sum()-useful.sum()-tail.sum()),fill_elements=tail.numel(),
            max_abs=int((obs.long()-ref.long()).abs().max()),shape=list(obs.shape))
        checks.append(stats)
    prior=json.load(open('extra.json')) if os.path.isfile('extra.json') else []
    with open('extra.json','w') as stream:
        json.dump(prior+checks,stream)
    assert all(s['wrong_total']==0 for s in checks), checks



