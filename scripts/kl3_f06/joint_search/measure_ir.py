"""Offline MiniLM comparison. Run each arm in a fresh process with its own cache."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import statistics
import time

import torch
from torch._inductor import metrics
from torch._inductor.compile_fx import compile_fx

import f06_ir_scheduler
import minilm_common


def digest(tensor):
    return hashlib.sha256(tensor.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def run(args):
    device = args.device
    dtype = getattr(torch, args.dtype)
    if device == 'cuda' and 'NVIDIA' not in torch.cuda.get_device_name():
        raise ValueError('This offline harness is for CPU and local NVIDIA regression only')
    sync = torch.cuda.synchronize if device == 'cuda' else lambda: None
    torch.set_float32_matmul_precision('highest')
    ref_model, ref_inputs, original = minilm_common.setup(device, torch.float32)
    ref = ref_model(*ref_inputs).detach().float().cpu()
    del ref_model
    model, inputs, metadata = minilm_common.setup(device, dtype)
    assert original['tokenized'] == metadata['tokenized']
    assert all(torch.equal(a, b) for a, b in zip(ref_inputs, inputs))
    assert torch.isfinite(ref).all()
    eager = model(*inputs).detach().cpu()
    audit = []
    compile_graph = f06_ir_scheduler.backend(audit, compile_fx, strict=True,
                                             observe=args.mode == 'native')
    metrics.reset()
    sync()
    start = time.perf_counter()
    compiled = torch.compile(model, backend=compile_graph, fullgraph=True, dynamic=False)
    out = compiled(*inputs)
    sync()
    cold = time.perf_counter() - start
    assert out.shape == ref.shape and out.dtype == dtype and torch.isfinite(out).all()
    first = out.detach().cpu()
    diff = (first.float() - ref).abs()
    tol = 0.003 if dtype == torch.float16 else 0.0003
    excess = int((diff > tol + tol * ref.abs()).sum())
    assert len(audit) == 1
    for _ in range(15):
        compiled(*inputs)
    sync()
    times = []
    for _ in range(31):
        start = time.perf_counter_ns()
        for _ in range(25):
            last = compiled(*inputs)
        sync()
        times.append((time.perf_counter_ns() - start) / 25e6)
    assert len(audit) == 1 and torch.equal(first, last.detach().cpu())
    rows = audit[0]['rounds']
    counts = {k: sum(r.get(k, 0) for r in rows) for k in
              ('native', 'priced', 'passthrough', 'below_threshold', 'proposed', 'planning_us')}
    assert counts['native'] > 0
    if args.mode == 'planned':
        assert counts['priced'] > 0 and all('fallback' not in r for r in rows)
    receipt = dict(device=torch.cuda.get_device_name() if device == 'cuda' else 'CPU',
                   versions=metadata['versions'], checkpoint=metadata['checkpoint']['revision'],
                   inputs=metadata['tokenized'], attention=metadata['attention_implementation'],
                   mode=args.mode, dtype=str(dtype), shape=list(first.shape),
                   cold_s=cold, ms=times, median_ms=statistics.median(times),
                   kernels=metrics.generated_kernel_count, counts=counts, scheduler=audit,
                   eager_fp32_sha256=digest(ref), eager_sha256=digest(eager),
                   output_sha256=digest(first), max_abs=float(diff.max()), excess=excess,
                   compiler_cache=os.environ['TORCHINDUCTOR_CACHE_DIR'])
    with args.receipt.open('x') as handle:
        json.dump(receipt, handle, indent=2, allow_nan=False)
    print('result', {k: receipt[k] for k in ('device','mode','dtype','cold_s','median_ms',
                                             'kernels','counts','max_abs','excess','output_sha256')})
    if dtype == torch.float32:
        assert not excess
    else:
        torch.testing.assert_close(first, eager, atol=tol, rtol=tol)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('native', 'planned'))
    parser.add_argument('receipt', type=Path)
    parser.add_argument('--device', choices=('cpu', 'cuda'), default='cpu')
    parser.add_argument('--dtype', choices=('float32','float16'), default='float32')
    run(parser.parse_args())
