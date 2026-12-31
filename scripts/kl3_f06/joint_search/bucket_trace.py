"""Correlate real task dispatches with the local compiler cache and scored calls."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import os


def save_proof(out, stream, provider):
    names = defaultdict(Counter)
    cache = {}
    root = Path(os.environ['TRITON_CACHE_DIR'])
    for f in root.rglob('*.xpubin'):
        cache[hashlib.sha256(f.read_bytes()).hexdigest()] = f.name
    with (out/'bench.log').open(errors='replace') as trace:
        for line in trace:
            if not line.startswith('MACHINE\tscorebatch_'):
                continue
            fields = line.rstrip('\n').split('\t')
            batch = int(fields[1].split('_')[-1])
            sym, sha = fields[9], fields[-1]
            if sha in cache or sym.startswith('triton_'):
                names[batch][sym, sha] += 1
            else:
                names[batch]  # dispatch observed, even when all ops are vendor calls
    n = len(stream.cold)
    if len(provider.observations) != 2*n or len(stream.pairs) != n:
        raise AssertionError('Expected one tensor entry per public call in both passes')
    observed = provider.observations[:n]
    if observed != provider.observations[n:]:
        raise AssertionError('Changed shape or bucket on replay')
    rows = []
    for meta, item in zip(observed, stream.cold):
        assert item['entry'] == meta['entry']
        index = item['index']
        kernels = [dict(symbol=s, sha256=h, file=cache.get(h), calls=c)
                   for (s, h), c in names.get(index, {}).items()]
        rows.append(dict(meta, index=index, dispatched=index in names,
                         triton=bool(kernels), binary_match=any(k['file'] for k in kernels),
                         prefix=any(k['symbol'].startswith('triton_') for k in kernels),
                         kernels=kernels))
    summary = dict(batches_called=n, batches_issued=len(names),
                   batches_with_triton=sum(r['triton'] for r in rows),
                   prefix=sum(r['prefix'] for r in rows),
                   binary_match=sum(r['binary_match'] for r in rows),
                   bypass=sum(r['mode']=='bypass' for r in rows))
    summary['per_entry'] = {k:dict(batches=sum(r['entry']==k for r in rows),
                                  triton=sum(r['triton'] and r['entry']==k for r in rows))
                            for k in {r['entry'] for r in rows}}
    (out/'bucket-launches.json').write_text(json.dumps(dict(summary=summary, rows=rows)))
    graph_info = {k:[{key:r.get(key) for key in ('state','route','backend','compiled_candidates')}
                     for r in items] for k,items in provider.audit.items()}
    (out/'bucket-graphs.json').write_text(json.dumps(dict(
        graphs=graph_info, bindings=provider.entries, counts=provider.counts()), default=str))
    if set(names) != set(range(1,n+1)):
        raise AssertionError('Incomplete launch trace')
    return summary
