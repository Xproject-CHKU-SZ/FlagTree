"""Fit F06 KL3 operator coefficients from verified trials, without a device."""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict

from scripts.log_archive import LogPath as Path
from f06_kl3_tile_cost import COEFFICIENTS, STOP, features, tile_cost

HOLDOUT = {'m002', 'm003'}


def cases(manifest, holdout=False):
    rows = list(csv.DictReader(manifest.read_text(encoding='utf-8-sig').splitlines()))
    assert {r['run'].split('-')[0] for r in rows} >= HOLDOUT
    excluded = {r['model'] for r in rows if r['run'].split('-')[0] in HOLDOUT}
    seen = set()
    for r in rows:
        if (r['model'] in excluded) != holdout:
            continue
        d = Path(r['source'])
        execution = json.loads((d / 'execution.json').read_bytes())
        assert execution['model'] == r['model'] and execution['dtype'] == r.get('dtype', r.get('precision'))
        if not holdout:
            assert r['phase'] == 'verified' and execution['status'] == 'Success'
            assert execution['xbench']['passed'] and not execution['hit']
            assert json.loads((d / 'completion.json').read_bytes())['rc'] == 0
        raw = (d / 'flagtree-tuning.json').read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        assert sha not in seen
        seen.add(sha)
        print(r['run'], r['phase'], sha)
        yield r['run'], json.loads(raw)['tuning']


def valid_tiles(event):
    for trial in event['measurements']:
        cfg = trial['config']
        ms = trial.get('ms', ())
        if ('BLOCK_M' in cfg and trial['valid'] and len(ms) == 3 and
                all(math.isfinite(t) and t > 0 for t in ms)):
            # Autotuner asks for p50, p20, p80, in that order.
            yield cfg, ms[0] * 1000


def tile(cfg):
    return tuple(cfg['BLOCK_' + x] for x in 'MNK')


def samples(manifest):
    groups = defaultdict(list)
    triples = defaultdict(list)
    for _, events in cases(manifest):
        for event in events:
            kind, _, dtype, transposed, planes, _, n, k = event['key'][:8]
            if (kind not in ('linear', 'linear_bias', 'linear_gelu') or not transposed or
                    planes != 1 or dtype not in ('torch.float16', 'torch.float32')):
                continue
            gelu = kind == 'linear_gelu'
            model = tile_cost(3, dtype, event['m'], n, k, planes, 'linear_bias' if gelu else kind,
                              transposed, gelu, False, None)
            data = []
            for cfg, us in valid_tiles(event):
                dims = tile(cfg)
                if cfg['num_stages'] == 2 and not model.exceeds(*dims, 2):
                    data.append((features(model.rows[dims], model.gelu), us))
            groups[dtype].extend(data)
            if len(model.rows) == len(data) == 3:
                triples[dtype].append((kind, (event['m'], n, k), data))
    return groups, triples


def stop_rule(triples, weights):
    # Include close calls as unsafe. Round the largest unsafe third/second
    # ratio up to a whole percentage point before checking shape support.
    records = []
    for kind, shape, data in triples:
        ranked = sorted(((sum(w*x for w, x in zip(weights, row)), us) for row, us in data),
                        key=lambda pair: pair[0])
        ratio = ranked[2][0] / ranked[1][0]
        unsafe = ranked[2][1] <= 1.05 * min(ranked[0][1], ranked[1][1])
        records.append((ratio, unsafe, kind, shape))
    unsafe_ratios = [r for r, unsafe, _, _ in records if unsafe]
    if not unsafe_ratios:
        return None
    threshold = math.ceil(100 * max(unsafe_ratios)) / 100
    shapes = {shape for r, _, kind, shape in records if r > threshold and kind == 'linear'}
    if len(shapes) >= 5:
        return (threshold, len(shapes), tuple(map(min, zip(*shapes))), tuple(map(max, zip(*shapes))))


def fit(data):
    """Nonnegative least squares on relative errors. Solve the small normal
    equations by cyclic coordinate minimization so calibration needs no SciPy.
    """
    columns = list(zip(*[[x / us for x in row] for row, us in data]))
    gram = [[sum(x*y for x, y in zip(a, b)) for b in columns] for a in columns]
    rhs = [sum(col) for col in columns]
    weights = [0.] * len(columns)
    for _ in range(2000):
        old = weights.copy()
        for i, row in enumerate(gram):
            if row[i] > 0:
                residual = rhs[i] - sum(w*x for j, (w, x) in enumerate(zip(weights, row)) if i != j)
                weights[i] = max(0., residual / row[i])
        if max(abs(x-y) for x, y in zip(old, weights)) < 1e-10:
            return tuple(round(w, 6) for w in weights)
    raise ValueError('KL3 calibration did not converge')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('verified', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    groups, triples = samples(args.verified)
    result = {dtype: fit(group) for dtype, group in groups.items()}
    stop = {dtype: rule for dtype, rows in triples.items() if (rule := stop_rule(rows, result[dtype]))}
    print('valid measured tiles', {dtype: len(group) for dtype, group in groups.items()})
    print('COEFFICIENTS =', result)
    print('STOP =', stop)
    if args.check:
        assert result == COEFFICIENTS
        assert stop == STOP
