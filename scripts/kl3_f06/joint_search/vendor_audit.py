"""Check every traced submission, both framework controls and scheduled calls."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

BUNDLE = '/data2/zhaoweiming/f06-749-sept-20261214/bundle/torch_xmlir/'
LIBRARIES = {
    'libxpu_blas.so': '22e8d77db6819e78b81f1d31d04210d30224e3207ce7ad5642cd274ebf96bfae',
    'libxdnn_pytorch.so': '34b3d4d921fbcea111f8e7abbb226aa9ecd1ad16fdd0bab98604a6ffc4626977',
    'libxpu_flash_attention.so': '18f0cf97e8c9209c654e8d8fd2ac1da7191a25b6039d7fada3ac183d2d3716ef',
    'libxpu_dnn.so': 'cf1be724403d7d029b038a91bc93c31bb4df3f0b66e7d69915c9484802fdcb8e',
}
XBLAS = '_ZN10xblas_xpu3'


def libraries():
    loaded = {line.split()[-1] for line in Path('/proc/self/maps').read_text().splitlines()
              if '/' in line}
    verified = {}
    for name, expected in LIBRARIES.items():
        path = BUNDLE + name
        matches = {p for p in loaded if p.endswith('/' + name)}
        if not matches:
            continue
        if matches != {path}:
            raise RuntimeError('Unexpected vendor library ' + str(matches))
        digest = hashlib.sha256()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(8 << 20), b''):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            raise RuntimeError('Changed vendor library ' + name)
        verified[path] = expected
    return verified


def inspect_trace(lines, verified):
    seen, other, generated = set(), set(), set()
    origins, rejected, xblas = Counter(), Counter(), Counter()
    for line in lines:
        if not line.startswith('MACHINE\t'):
            continue
        fields = line.rstrip('\n').split('\t')
        if len(fields) < 12:
            raise ValueError('Incomplete device trace')
        phase, symbol, path = fields[1], fields[9], fields[10]
        batch = re.fullmatch(r'scorebatch_([1-9][0-9]*)', phase)
        if batch:
            index = int(batch[1])
            seen.add(index)
        if path in verified and symbol.startswith('_ZN'):
            origins[path] += 1
        elif path == '?' and symbol.startswith(XBLAS) and BUNDLE + 'libxpu_blas.so' in verified:
            # The BLAS driver also loads device images from memory. Do not
            # report a resolved file path for these launches.
            xblas[symbol] += 1
        else:
            rejected[symbol] += 1
            if batch:
                other.add(index)
                if symbol.startswith('triton_'):
                    generated.add(index)
    return dict(batches=sorted(seen), libraries=verified, by_path=dict(origins),
                xblas_by_symbol=dict(xblas), unverified=dict(rejected),
                unverified_batches=sorted(other), triton_prefix_batches=sorted(generated))


def verify_execution(out, receipt, stock, env):
    route = receipt['vendor_policy']['route']
    binding = receipt['task_policy_binding']
    if (route not in stock['allowed_routes'] or route != receipt['selection']['route']
            or route != binding['task_policy'] or route != binding['timed_policy']
            or any(routes != [route] for routes in receipt['score_tower_routes'].values())):
        raise RuntimeError('Task used a different policy')
    with (out/'bench.log').open(errors='replace') as f:
        proof = inspect_trace(f, libraries())
    (out/'vendor-operators.json').write_text(json.dumps(proof, sort_keys=True, indent=2)+'\n')
    expected = list(range(1, receipt['task']['calls']['batches'] + 1))
    if (not expected or proof['batches'] != expected or proof['unverified']
            or receipt['score_launches']['batches_with_triton'] != 0):
        raise RuntimeError('Missing or non-vendor submissions. See vendor-operators.json')
    if any(Path(env['TRITON_CACHE_DIR']).rglob('*.xpubin')) or any(
            Path(env['TORCHINDUCTOR_CACHE_DIR']).rglob('*.py')):
        raise RuntimeError('Unexpected generated operator cache')
    return dict(route=route, traced_batches=len(expected), traced_by_path=sum(proof['by_path'].values()),
                traced_xblas_by_symbol=sum(proof['xblas_by_symbol'].values()), unverified=0)
