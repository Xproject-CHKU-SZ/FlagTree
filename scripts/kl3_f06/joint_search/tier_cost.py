"""Relative whole-graph cost for choosing *which* legal covers to time.

The feature contract uses the persisted, pre-build FX region descriptors only.
No lookup by graph signature, model, route, input digest or previous winner.
"""
from collections import Counter
from math import isfinite, isqrt, log1p

FAMILIES = ('row', 'parallel', 'gelu', 'delegate', 'contract', 'expand', 'square', 'packed', 'borrow')
FEATURES = ('row', 'row_dual', 'parallel', 'gelu', 'delegate', 'contract', 'expand',
            'square', 'packed', 'borrow', 'saved_launches', 'row_traffic', 'shared_reads',
            'split_copies', 'shared_weight_work', 'cuts', 'row_parallel', 'gelu_parallel',
            'delegate_parallel', 'half_row', 'half_parallel', 'half_gelu', 'half_delegate')
SCHEMA = 'fx-region-delta-v1'


class Graph:
    """Measure changed work relative to the same DAG. Unchanged operators cancel."""
    def __init__(self, record, dtype, shapes):
        self.regions = record['regions']
        self.families = Counter(f for f, _, _ in self.regions)
        self.shapes = Counter(tuple(s) for s in shapes)
        self.item = {'float16': 2, 'float32': 4}.get(dtype)
        self.eligible = int(record.get('copy_eligible', '0x0'), 16)
        self.supported = (bool(self.item and self.shapes and self.regions)
                          and set(self.families) <= set(FAMILIES)
                          and all(len(s) in (2, 4) and all(type(k) is int and k > 0 for k in s)
                                  for s in self.shapes))
        if not self.supported:
            return
        # Pixel count is not a sequence length. Do not fabricate patch sizes.
        self.rows = (sum(b * length * f for (b, length), f in self.shapes.items())
                     / sum(self.shapes.values()) if all(len(s) == 2 for s in self.shapes) else None)
        self.total = max(1, sum(self.families[f] for f in ('row', 'parallel', 'gelu')))
        self.w = self.widths()
        self.base = sum(self.w.get(i, 0) for i in range(len(self.regions))) or 1

    def widths(self):
        result = {}
        for i, (family, nodes, detail) in enumerate(self.regions):
            if family == 'row':
                result[i] = detail[0]
            if family == 'parallel' and len(nodes) >= 2:
                # Equal square projections give an equivalent width from the
                # recorded weight bytes. This is a scale proxy, not an ABI.
                count = len(nodes) * self.item
                width = isqrt(detail[0] // count)
                if width * width * count == detail[0]:
                    result[i] = width
        return result

    def features(self, mask):
        if not self.supported or mask <= 0 or mask >> len(self.regions):
            raise ValueError('Unscorable cover')
        chosen = Counter()
        for i, (family, _, _) in enumerate(self.regions):
            if mask >> i & 1:
                chosen[family] += 1
        rows = self.rows or 0
        launches = row_bytes = shared = copies = macs = transitions = dual = 0
        last = {}
        for i, (family, nodes, details) in enumerate(self.regions):
            take = bool(mask & (1 << i))
            if family in ('row', 'gelu', 'parallel'):
                transitions += last.get(family, take) != take
                last[family] = take
            if not take:
                continue
            volume = self.item * rows * self.w.get(i, 0)
            if family == 'row':
                launches += 1
                dual += int(details[1])
                row_bytes += volume * (1 if details[1] else 2)
            if family == 'gelu':
                launches += 1
            if family == 'parallel':
                views = bool(chosen['borrow'] and self.eligible & (1 << i))
                # Dense splits have one clone for each of the packed outputs.
                launches += len(nodes) - 1 - (0 if views else len(nodes))
                shared += (len(nodes) - 1) * volume
                copies += 0 if views else 2 * len(nodes) * volume
                macs += rows * details[0] / self.item
        units = max(1, self.base * self.item * rows)
        def frac(k):
            return chosen[k] / max(1, self.families[k])
        r, p, g, d = map(frac, ('row', 'parallel', 'gelu', 'delegate'))
        half = self.item == 2
        values = (r, dual / max(1, self.families['row']), p, g, d,
                  *map(frac, ('contract','expand','square','packed','borrow')),
                  launches / self.total, row_bytes / units, shared / units, copies / units,
                  log1p(macs / 1e9), transitions / self.total, r*p, g*p, d*p,
                  half*r, half*p, half*g, half*d)
        assert len(values) == len(FEATURES)
        return values, dict(launches_saved=launches, row_bytes_saved=row_bytes,
                            shared_read_proxy=shared, split_copy_proxy=copies,
                            packed_flop_proxy=2*macs, transitions=transitions)

    def score(self, mask, weights):
        values, work = self.features(mask)
        if set(weights) != set(FEATURES):
            raise ValueError('Calibration schema mismatch')
        delta = sum(weights[f] * v for f, v in zip(FEATURES, values))
        if not isfinite(delta):
            raise ValueError('Non-finite ranking')
        return delta, work
