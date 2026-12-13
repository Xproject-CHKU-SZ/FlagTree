"""Optional KL3 prototype test. The XDNN and torch defect repros only need repro.py."""
import argparse
import faulthandler
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

import numpy as np
import torch
import triton
import triton.language as tl
import triton.experimental.tle as tle

from repro import (ROOT, EPS, checksum, loaded_libraries, reference, summarize,
                   tensor_hash)

SOURCE = ROOT / 'welford.xpu'


@tle.raw.dialect('xpu3', source=SOURCE.read_text(encoding='utf-8'))
def kl3_welford_ln(x, weight, bias, y, mean, stat, pid, rows, width, flags): ...


@triton.jit
def _welford_ln(X, W, B, Y, M, S, rows, n, flags):
    tle.raw.call(kl3_welford_ln, (X, W, B, Y, M, S, tl.program_id(0),
                                  tl.cast(rows, tl.int32), tl.cast(n, tl.int32),
                                  tl.cast(flags, tl.int32)))


def copy_to_device(x, w, b):
    m, n = x.shape
    if not (n > 0 and 0 < m <= (2**31-1)//n and 64 <= n <= 1536 and n % 64 == 0
            and w.shape == b.shape == (n,) and EPS == 1e-5):
        raise ValueError('Expected nonempty M x N, N in 64..1536 by 64, FP32 affine')
    if any(a.dtype != np.float32 or not a.flags.c_contiguous for a in (x, w, b)):
        raise ValueError('Expected contiguous FP32 tensors')
    tensors = tuple(torch.from_numpy(a).cuda() for a in (x, w, b))
    if any(a.data_ptr() % 64 for a in tensors):
        raise ValueError('Unaligned device input')
    for host, dev in zip((x, w, b), tensors):
        if tensor_hash(dev.cpu().numpy()) != tensor_hash(host):
            raise RuntimeError('Input changed on device')
    return tensors


def launch(x, w, b, *, rstd=True, batch=True):
    m, n = x.shape
    flags = int(rstd) + 2 * int(batch)
    outputs = (torch.empty_like(x), x.new_empty((m, 1)), x.new_empty((m, 1)))
    k = _welford_ln[(triton.cdiv(m, 12),)](x, w, b, *outputs, m, n, flags,
                                            num_warps=4, num_stages=1)
    return outputs, k


def hashes(outputs):
    return [tensor_hash(v.cpu().numpy()) for v in outputs]


def benchmark(x, w, b):
    # Keep both calls in the same process and verify replay actually writes data.
    calls, rounds = 32, 21
    funcs = {'native': lambda: torch.native_layer_norm(x, (x.shape[1],), w, b, EPS),
             'row_stores': lambda: launch(x, w, b, batch=False)[0],
             'welford': lambda: launch(x, w, b)[0]}
    graphs, buffers, expected = {}, {}, {}
    for name, f in funcs.items():
        print('Capture', tuple(x.shape), name, flush=True)
        stream = torch.cuda.Stream()
        torch.cuda.synchronize()
        with torch.cuda.stream(stream):
            for _ in range(4):
                out = f()
        torch.cuda.synchronize()
        expected[name] = hashes(out)
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph, stream=stream):
            for _ in range(calls):
                out = f()
        for t in out:
            t.fill_(-65521.)
        torch.cuda.synchronize()
        for _ in range(5):
            graph.replay()
        torch.cuda.synchronize()
        if hashes(out) != expected[name]:
            raise RuntimeError(name + ' graph replay mismatch')
        graphs[name], buffers[name] = graph, out
    print('Timing', tuple(x.shape), flush=True)
    times = {name: [] for name in funcs}
    for i in range(rounds):
        order = list(funcs) if i % 2 == 0 else list(reversed(funcs))
        for name in order:
            replay = graphs[name].replay
            torch.cuda.synchronize()
            start = time.perf_counter_ns()
            replay()
            torch.cuda.synchronize()
            times[name].append((time.perf_counter_ns() - start) / (1000 * calls))
    if any(hashes(buffers[k]) != expected[k] for k in funcs):
        raise RuntimeError('Changed output after timed replays')
    return dict(calls=calls, rounds=rounds, output_sha256=expected, samples_us=times,
                median_us={k: statistics.median(v) for k, v in times.items()})


def diagnose(case, x, w, b, bench):
    if tensor_hash(x) != case['input_sha256'] or list(x.shape) != case['shape']:
        raise ValueError(case['name'] + ' input mismatch')
    print('Check', case['name'], case['translated'], flush=True)
    operands = copy_to_device(x, w, b)
    ref = reference(x, w, b)
    images = {}
    actual = {}
    for rstd in (False, True):
        stat = 'rstd' if rstd else 'variance'
        outputs, kernel = launch(*operands, rstd=rstd)
        control, other = launch(*operands, rstd=rstd, batch=False)
        torch.cuda.synchronize()
        images[stat] = hashlib.sha256(kernel.asm['xpubin']).hexdigest()
        images[stat + '_row_stores'] = hashlib.sha256(other.asm['xpubin']).hexdigest()
        if hashes(outputs) != hashes(control):
            raise RuntimeError('Batched and scalar stores differ')
        for k, v in zip(('y', 'mean', stat), outputs):
            value = v.cpu().numpy()
            if k != 'y':
                value = value[:, 0]
            if k in actual and tensor_hash(value) != tensor_hash(actual[k]):
                raise RuntimeError('Statistic selection changed ' + k)
            actual[k] = value
    stats = summarize(case, actual, ref)
    for k, a in actual.items():
        delta = np.abs(a.astype(np.float64) - ref[k])
        bad = ~np.isfinite(a) | (delta > 3e-4 + 3e-4 * np.abs(ref[k]))
        stats[k]['bad_fp64'] = int(bad.sum())
        stats[k]['max_abs_fp64'] = float(delta.max()) if np.isfinite(delta).all() else None
    stats['variance']['false_positive'] = int(((ref['variance'] == 0) & (actual['variance'] != 0)).sum())
    accurate = all(not any(s.get(k) for k in ('bad', 'bad_fp64', 'lost_positive', 'false_positive', 'negative'))
                   for s in stats.values())
    row = dict(name=case['name'], shape=case['shape'], translated=case['translated'],
               input_sha256=case['input_sha256'], weight_sha256=tensor_hash(w), bias_sha256=tensor_hash(b),
               xpubin_sha256=images, row_stores_bit_match=True, outputs=stats, accurate=accurate)
    if bench:
        timing = benchmark(*operands)
        expected = [stats[k]['sha256'] for k in ('y', 'mean', 'rstd')]
        if any(timing['output_sha256'][k] != expected for k in ('welford', 'row_stores')):
            raise RuntimeError('Timed candidate differs from diagnostic run')
        timing['native_matches_original'] = timing['output_sha256']['native'] == [
            case['old_sha256'][k] for k in ('y', 'mean', 'rstd')]
        row['timing'] = timing
    print(row['name'], row['translated'], accurate, stats['y']['bad_fp64'],
          stats['y']['max_abs_fp64'], row.get('timing', {}).get('median_us', {}), flush=True)
    return row


def stress(n):
    # Tail in row count, constants, adjacent FP32 values, outliers and a normal control.
    x = np.full((17, n), 100., dtype=np.float32)
    x[0] = 0.
    x[1] = -99.
    x[2, ::2] = np.nextafter(np.float32(100.), np.float32(101.))
    x[3, 0] += 16.
    x[4, :16] += 1.
    x[5, -32:] -= .5
    rng = np.random.default_rng(1984+n)
    x[6:] = rng.standard_normal((11, n)).astype(np.float32)
    w = np.ones(n, dtype=np.float32)
    b = np.zeros(n, dtype=np.float32)
    case = dict(name=f'stress_{n}', shape=list(x.shape), translated=False, input_sha256=tensor_hash(x),
                old_sha256=dict.fromkeys(('y','mean','variance','rstd')))
    return diagnose(case, x, w, b, False)


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', type=int, default=0)
    parser.add_argument('--bench', action='store_true', help='Also compare captured graphs on the four offset inputs')
    parser.add_argument('--json', type=Path, required=True)
    parser.add_argument('--bench-width', type=int, choices=[768, 832, 1024, 1536], help=argparse.SUPPRESS)
    args = parser.parse_args()
    timings = {}
    if args.bench:
        # Isolate graph capture and release graph state between widths.
        with tempfile.TemporaryDirectory() as scratch:
            for n in (832, 768, 1024, 1536):
                receipt = Path(scratch) / f'{n}.json'
                subprocess.run([sys.executable, '-Bu', str(Path(__file__).resolve()),
                                '--device', str(args.device), '--bench-width', str(n),
                                '--json', str(receipt)], check=True, timeout=70)
                timings[n] = json.loads(receipt.read_bytes())
    faulthandler.dump_traceback_later(45, repeat=True)
    torch.cuda.set_device(args.device)
    target = triton.runtime.driver.active.get_current_target()
    if target.arch != 3 or target.warp_size != 1:
        raise RuntimeError('KL3 target required')
    fixture = ROOT / 'inputs.npz'
    cases = json.loads((ROOT/'evidence.json').read_bytes())
    if checksum(fixture) != cases['inputs_npz_sha256'] or len(cases['cases']) != 16:
        raise ValueError('Incorrect fixture or manifest')
    report = dict(target=str(target), device=torch.cuda.get_device_name(args.device),
                  torch=str(torch.__version__), triton=str(triton.__version__), numpy=np.__version__,
                  libtriton_sha256=checksum(Path(triton._C.libtriton.__file__)),
                  source_sha256=checksum(SOURCE), inputs_sha256=checksum(fixture), rows=[])
    with np.load(fixture, allow_pickle=False) as data:
        for case in cases['cases']:
            n = case['shape'][1]
            x = data[case['name']]
            if case['translated']:
                x = x - x[:, :1]
            measure = case['name'].startswith('offset_') and not case['translated']
            if args.bench_width and not (measure and n == args.bench_width):
                continue
            row = diagnose(case, x, data[f'weight_{n}'], data[f'bias_{n}'], bool(args.bench_width))
            if args.bench_width:
                args.json.write_text(json.dumps(row, allow_nan=False))
                faulthandler.cancel_dump_traceback_later()
                return 0 if row['accurate'] else 1
            if measure and args.bench:
                timed = timings[n]
                timing = timed.pop('timing')
                if any(timed[k] != row[k] for k in ('input_sha256', 'weight_sha256', 'bias_sha256', 'outputs')):
                    raise RuntimeError('Timed case and numerical run differ')
                row['timing'] = timing
            report['rows'].append(row)
    report['stress'] = [stress(n) for n in range(64, 1537, 64)]
    report['loaded_sha256'] = loaded_libraries()
    passed = all(r['accurate'] for r in report['rows'] + report['stress'])
    args.json.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    faulthandler.cancel_dump_traceback_later()
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
