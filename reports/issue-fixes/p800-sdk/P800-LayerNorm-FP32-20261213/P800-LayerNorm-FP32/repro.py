"""P800 LayerNorm forward regression. See README.md for the three independent modes."""
import argparse
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parent
EPS = 1e-5
TOL = np.float32(3e-4)


def checksum(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(4 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def tensor_hash(a):
    return hashlib.sha256(a.astype('<f4', copy=False).tobytes(order='C')).hexdigest()


def reference(x, weight, bias):
    x = x.astype(np.float64)
    mu = x.mean(axis=1)
    z = x - mu[:, None]
    variance = (z*z).mean(axis=1)
    inv = 1.0 / np.sqrt(variance + EPS)
    y = (z * inv[:, None]) * weight + bias
    return {'y': y, 'mean': mu, 'variance': variance, 'rstd': inv}


def compare(value, reference64):
    reference32 = reference64.astype(np.float32)
    if value.shape != reference32.shape or value.dtype != np.float32:
        raise ValueError(f'Expected {reference32.shape} float32, got {value.shape} {value.dtype}')
    finite = np.isfinite(value)
    error = np.abs(value - reference32)
    bad = ~finite | (error > TOL + TOL * np.abs(reference32))
    first = int(np.argmax(bad)) if bad.any() else None
    return {'bad': int(bad.sum()), 'count': value.size, 'nonfinite': int((~finite).sum()),
            'max_abs': float(error[finite].max()) if finite.any() else None,
            'first_bad_flat_index': first}


def torch_backend(device, report):
    import torch
    import torch.nn.functional as F
    if not torch.cuda.is_available():
        raise RuntimeError('P800 XPyTorch device unavailable. For CPU-only checks use --backend replay.')
    torch.cuda.set_device(device)
    report.update(torch=str(torch.__version__), device_name=torch.cuda.get_device_name(device))

    @torch.no_grad()
    def run(x, w, b):
        inputs = [torch.from_numpy(a).to(device=f'cuda:{device}') for a in (x, w, b)]
        data, gamma, beta = inputs
        shape = (x.shape[1],)
        y, mu, inv = torch.native_layer_norm(data, shape, gamma, beta, EPS)
        functional = F.layer_norm(data, shape, gamma, beta, EPS)
        torch.cuda.synchronize(device)
        if mu.shape != (x.shape[0], 1) or inv.shape != mu.shape:
            raise ValueError('Unexpected native mean or rstd shape')
        for actual, expected in zip(inputs, (x,w,b)):
            if tensor_hash(actual.cpu().numpy()) != tensor_hash(expected):
                raise ValueError('LayerNorm changed an input')
        return {'y': y.cpu().numpy(), 'mean': mu.cpu().numpy()[:, 0],
                'rstd': inv.cpu().numpy()[:, 0], 'functional_y': functional.cpu().numpy()}
    return run


def sdk_backend(args, folder):
    # torch_xmlir is a directory convention only. This path never imports torch.
    root = args.sdk_root.resolve()
    xpurt = args.xpurt.resolve()
    api = root / 'libxpuapi.so'
    for file in (api, xpurt, root/'xhpc/xdnn/include/xpu/xdnn.h', root/'xre/include/xpu/runtime.h'):
        if not file.is_file():
            raise FileNotFoundError(f'{file} missing. Check --sdk-root and --xpurt.')
    so = Path(folder) / 'sdk_probe.so'
    includes = [root/'xhpc/xdnn/include', root/'include', root/'xre/include', Path('/usr/local/xpu/include')]
    subprocess.run([os.environ.get('CXX','c++'), '-std=c++17', '-O2', '-fPIC', '-shared',
                    str(ROOT/'sdk_probe.cc'), *['-I'+str(p) for p in includes], str(api), str(xpurt),
                    '-Wl,-z,defs', '-Wl,-rpath,'+str(root), '-Wl,-rpath,'+str(xpurt.parent),
                    '-o', str(so)], check=True)
    # The XMLIR distribution uses the paired Kunlun CUDA compatibility runtime
    # to register device functions. Load it before resolving XDNN symbols.
    compat = xpurt.parent / 'libcudart.so.12.9.1.kunlun'
    if compat.is_file():
        ct.CDLL(str(compat), mode=ct.RTLD_GLOBAL)
    lib = ct.CDLL(str(so))
    fn = lib.run_layer_norm
    array = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    fn.argtypes = [ct.c_int, ct.c_int, ct.c_int, ct.c_float, *([array]*6), ct.c_bool]
    fn.restype = ct.c_int

    def run(x, w, b):
        m,n = x.shape
        if w.shape != (n,) or b.shape != (n,):
            raise ValueError('Wrong affine parameter size')
        outputs = {}
        for rstd in (False, True):
            y = np.empty_like(x)
            mu = np.empty(m, np.float32)
            stat = np.empty_like(mu)
            rc = fn(args.device, m, n, EPS, x, w, b, y, mu, stat, rstd)
            if rc:
                raise RuntimeError(f'XDNN probe rc={rc} is_rstd={rstd}')
            if rstd:
                outputs.update(rstd=stat, rstd_y=y, rstd_mean=mu)
            else:
                outputs.update(y=y, mean=mu, variance=stat)
        return outputs
    return run


def loaded_libraries():
    result = {}
    maps = Path('/proc/self/maps')
    if maps.is_file():
        for line in maps.read_text().splitlines():
            filename = line.split(maxsplit=5)[-1]
            p = Path(filename)
            if p.name.startswith(('libxdnn_pytorch.so', 'libxpuapi.so', 'libxpu_dnn.so', 'libxpurt.so', 'libcudart.so')):
                if p.name not in result and p.is_file():
                    result[p.name] = checksum(p)
    return result


def summarize(case, actual, ref):
    keys = {'functional_y':'y', 'rstd_y':'y', 'rstd_mean':'mean'}
    results = {}
    for name, value in actual.items():
        target = keys.get(name, name)
        metrics = compare(value, ref[target])
        metrics['sha256'] = tensor_hash(value)
        metrics['matches_old'] = metrics['sha256'] == case['old_sha256'][target]
        metrics['first_actual'] = float(value.flat[0]) if np.isfinite(value.flat[0]) else None
        metrics['first_fp64'] = float(ref[target].flat[0])
        if name == 'variance':
            metrics['negative'] = int((value < 0).sum())
            metrics['zero'] = int((value == 0).sum())
            metrics['lost_positive'] = int(((value <= 0) & (ref[target] > 0)).sum())
        results[name] = metrics
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend', choices=['torch','sdk','replay'], default='torch')
    parser.add_argument('--suite', choices=['sample','all'], default='sample')
    parser.add_argument('--device', default=0, type=int, help='Logical device in the allocated environment')
    parser.add_argument('--json', type=Path, help='Write the full comparison to this file')
    parser.add_argument('--sdk-root', type=Path, default=Path(sysconfig.get_paths()['purelib'])/'torch_xmlir')
    parser.add_argument('--xpurt', type=Path, default=Path(sys.prefix)/'xcudart/lib/libxpurt.so.12.9.1.kunlun')
    parser.add_argument('--build-only', action='store_true', help='Compile and load the SDK probe without a device call')
    args = parser.parse_args()
    if args.device < 0:
        parser.error('--device must be non-negative')
    if args.build_only and args.backend != 'sdk':
        parser.error('--build-only requires --backend sdk')
    evidence = json.loads((ROOT/'evidence.json').read_text(encoding='utf-8'))
    fixture = ROOT/'inputs.npz'
    if checksum(fixture) != evidence['inputs_npz_sha256']:
        raise ValueError('Input fixture digest mismatch')
    cases = evidence['cases'] if args.suite == 'all' else evidence['cases'][:2]
    if len(cases) != (16 if args.suite == 'all' else 2):
        raise ValueError('Incomplete test list')
    report = {'backend':args.backend, 'suite':args.suite, 'numpy':np.__version__, 'rows':[]}
    with tempfile.TemporaryDirectory() as folder, np.load(fixture, allow_pickle=False) as dataset:
        if args.backend == 'torch':
            run = torch_backend(args.device, report)
        elif args.backend == 'sdk':
            run = sdk_backend(args, folder)
            if args.build_only:
                print('SDK probe compiled and loaded. Device calls skipped.')
                return 0
        else:
            from replay import replay
        for case in cases:
            name = case['name']
            n = case['shape'][1]
            x = dataset[name]
            w, b = dataset[f'weight_{n}'], dataset[f'bias_{n}']
            if case['translated']:
                x = x - x[:, :1]
            if list(x.shape) != case['shape'] or tensor_hash(x) != case['input_sha256']:
                raise ValueError('Input mismatch for '+name)
            ref = reference(x, w, b)
            if args.backend == 'replay':
                actual = replay(x, w, b, EPS, case['parts'])
            else:
                actual = run(x, w, b)
            stats = summarize(case, actual, ref)
            matches = all(v['matches_old'] for v in stats.values())
            accurate = all(v['bad'] == 0 and not v.get('lost_positive') for v in stats.values())
            row = {'name':name, 'translated':case['translated'], 'input_sha256':case['input_sha256'],
                   'outputs':stats, 'matches_old':matches, 'accurate':accurate}
            report['rows'].append(row)
            y = stats['y']
            label = 'shifted' if case['translated'] else 'raw'
            line = f"{name} {label} y_bad={y['bad']}/{y['count']} max_abs={y['max_abs']} rstd_bad={stats['rstd']['bad']}"
            if 'variance' in stats:
                v = stats['variance']
                line += f" var[0]={v['first_actual']} ref={v['first_fp64']:.12g} negative={v['negative']} zero={v['zero']}"
            print(line, 'old_bits='+str(matches), 'accuracy='+('PASS' if accurate else 'FAIL'))
        if args.backend != 'replay':
            report['loaded_sha256'] = loaded_libraries()
    exact = sum(t['matches_old'] for t in report['rows'])
    passed = sum(t['accurate'] for t in report['rows'])
    report.update(old_bit_matches=exact, accuracy_passed=passed, cases=len(cases))
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(f"{args.backend}: old_bit_matches={exact}/{len(cases)}, accuracy_passed={passed}/{len(cases)}")
    if args.backend == 'replay':
        return 0 if exact == len(cases) else 1
    return 0 if passed == len(cases) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as exc:
        print(f'Runtime error: {exc}', file=sys.stderr)
        sys.exit(2)
