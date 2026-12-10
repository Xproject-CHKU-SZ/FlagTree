import hashlib
import json
import sys
from pathlib import Path

import torch
from triton._C import libtriton
from witness import ordinary_2d


def compare(actual, reference):
    a = actual.cpu().to(torch.float64)
    b = reference.cpu().to(torch.float64)
    assert a.shape == b.shape
    finite = torch.isfinite(a) & torch.isfinite(b)
    delta = (a[finite] - b[finite]).abs()
    return {
        'shape': list(a.shape), 'elements': a.numel(),
        'both_finite': int(finite.sum()),
        'nonfinite_mismatches': int(((torch.isnan(a) != torch.isnan(b)) |
                                      (torch.isposinf(a) != torch.isposinf(b)) |
                                      (torch.isneginf(a) != torch.isneginf(b))).sum()),
        'max_abs': delta.max().item(),
        'nonzero_abs': int((delta > 0).sum()),
        'exceeds_fp32_atol_rtol_0.0003': int((delta > 0.0003 + 0.0003 * b[finite].abs()).sum()),
    }


def main(work):
    torch.set_num_threads(1)
    rows, cols = 8, 1024
    programs = 1048576 // (rows * cols)
    ix = torch.arange(programs * rows * cols, dtype=torch.int64)
    host = ((ix * 31 + ix // cols * 17 + ix // 13) % 211 - 100).float().reshape(programs, rows, cols)
    x = host.cuda()
    before = x.cpu()
    eager = x.sum(dim=1, dtype=torch.float32)
    fp64 = before.double().sum(dim=1)
    y = torch.full((programs * cols + 64,), -12345., device='cuda')
    kernel = ordinary_2d[(programs,)](x, y[32:], 2, rows, cols, is_sdnn=False, num_warps=4, num_stages=1)
    got = y.cpu()
    candidate = got[32:-32].reshape(programs, cols)
    guards = {
        'sentinel': -12345., 'elements_per_end': 32,
        'changed_prefix': int((got[:32] != -12345).sum()),
        'changed_suffix': int((got[-32:] != -12345).sum()),
    }
    res = {
        'source': 'ordinary_2d MODE=2 with exact witness inputs from timing.py',
        'input_shape': list(host.shape), 'host_input_dtype': str(host.dtype), 'actual_input_dtype': str(x.dtype),
        'device_eager_output_dtype': str(eager.dtype), 'compiled_output_dtype': str(candidate.dtype),
        'cpu_reference_dtype': str(fp64.dtype), 'input_byte_sha256': hashlib.sha256(host.numpy().tobytes()).hexdigest(),
        'actual_device_input_byte_sha256': hashlib.sha256(before.numpy().tobytes()).hexdigest(),
        'compiled_xpubin_sha256': hashlib.sha256(kernel.asm['xpubin']).hexdigest(),
        'native_sha256': hashlib.sha256(Path(libtriton.__file__).read_bytes()).hexdigest(),
        'predicate': 'abs(actual_i-ref_i) > 0.0003 + 0.0003 * abs(ref_i)',
        'upstream_device_input_readback_vs_host_fp32': compare(before, host),
        'after_kernel_device_input_vs_before': compare(x.cpu(), before),
        'cpu_fp64_uses': 'values read back from x immediately before the kernel',
        'compiled_vs_p800_eager_fp32': compare(candidate, eager), 'compiled_vs_cpu_fp64': compare(candidate, fp64),
        'p800_eager_fp32_vs_cpu_fp64': compare(eager, fp64), 'output_guards': guards}
    (work/'oracle.json').write_text(json.dumps(res, indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
