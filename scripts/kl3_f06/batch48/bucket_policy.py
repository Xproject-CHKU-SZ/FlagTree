"""Choice data contains geometry and timings only. Inputs and tensor results are never cached."""
import json
import math
import os
from pathlib import Path
from statistics import median
from tempfile import NamedTemporaryFile
from model_policy import digest, official_score, sealed

VENDOR = "eager"
VERSION = 2


from contextvars import ContextVar
actual = ContextVar("actual", default=False)


def group(entry, shape):
    """Keep tail batches and image sizes separate. Bucket the longest text length."""
    if len(shape) < 2 or min(shape) <= 0:
        raise ValueError("invalid model input shape")
    if len(shape) == 2:
        b, n = shape
        if not actual.get():
            n = 32 * ((n + 31) // 32)
        return f"{entry}/{b}/tokens-{n}"
    return entry + '/image-' + 'x'.join(map(str, shape))


def winner(times):
    if any(not math.isfinite(v) or v <= 0 for v in times.values()):
        raise ValueError("invalid latency")
    return min(times, key=lambda name: (times[name], name != VENDOR, name))


def summarize(samples):
    """Require paired measurements, so short or unusually easy samples cannot win by omission."""
    valid = set.intersection(*(set(s) for s in samples))
    return {k: sum(median(s[k]) for s in samples) / len(samples) for k in sorted(valid)}


def executed(row):
    """Separate tensor graph execution from backend-specific launch counters."""
    route = row['route']
    if route == VENDOR:
        return not row['inside'] and not row.get('calls',0)
    if route in ('bucket14', 'bucket14-sums', 'bucket14-accumulate'):
        if (route != 'bucket14') != bool(row.get('sum_frames')):
            return False
        return (row.get('applied') == route and row.get('calls', 0) > 0
                and row['graph_count'] > 0 and row.get('bucket') and row['inside'] >= 0)
    if 'legacy' in row:
        from legacy_routes import observed
        return observed(row)
    if 'schedule' in row:
        return (route.startswith(('fixed/', 'symbolic/')) and row['schedule']==route==row.get('applied')
                and row.get('graph_count')==row.get('calls')==1 and row['inside']>=0
                and (not route.startswith('fixed/') or '/exact-' in row['group']))
    if route.startswith('joint/'):
        parts=route.split('/')
        return (len(parts)==3 and bool(parts[1]) and row.get('cover')==parts[1]
                and row.get('graph_count')==row.get('calls')==1
                and row.get('applied')==route and row['inside']>=0)
    return row['inside'] > 0


def confirm(rows, initial):
    """Second gate on whole adapter calls. Discard losses even if calibration was faster."""
    out = {}
    for key, route in initial.items():
        group_rows = [x for x in rows if x['group'] == key]
        if not group_rows or any(x['route'] != route for x in group_rows):
            raise ValueError("incomplete group")
        base = sum(x['vendor_ns'] for x in group_rows)
        trial = sum(x['ns'] for x in group_rows)
        good = (trial < base and median(x['ns'] - x['vendor_ns'] for x in group_rows) < 0
                and all(executed(x) and not x['builds'] and not x['tuning'] for x in group_rows))
        out[key] = route if route != VENDOR and good else VENDOR
    return out


def measured_choice(controls, baseline):
    """Prefer whole-stream paired measurements to a short calibration sample."""
    first = controls[0]
    keys = first['routes'].keys()
    relative = {k:{VENDOR:1.0} for k in keys}
    identity = [(r['group'],r['digest']) for r in first['rows']]
    for record in controls:
        rows, routes = record['rows'],record['routes']
        if (routes.keys()!=keys or [(r['group'],r['digest'])for r in rows]!=identity):
            raise ValueError("unpaired trial inputs")
        if (record.get('complete') is not True or not record.get('public') or record.get('errors')
                or record['baseline'] != baseline or len(rows)!=record['expected']
                or official_score(record['score'],baseline)['passed'] is not True):
            continue
        eligible = confirm(rows,routes)
        for key, route in eligible.items():
            if route == VENDOR:
                continue
            group_rows=[r for r in rows if r['group']==key]
            cost=sum(r['ns'] for r in group_rows)/sum(r['vendor_ns'] for r in group_rows)
            relative[key][route]=max(relative[key].get(route,0.),cost)
    return {k:winner(v) for k,v in relative.items()},relative


def verified(evidence, routes, baseline):
    if (not routes or evidence.get('complete') is not True or not evidence.get('public')
            or evidence.get('errors') or evidence.get('baseline') != baseline
            or official_score(evidence.get('score'), baseline)['passed'] is not True):
        return False
    rows = evidence['rows']
    return (len(rows) == evidence['expected'] and {x['group'] for x in rows} == routes.keys()
            and all(x['ns'] > 0 and x['vendor_ns'] > 0 and x['route'] == routes[x['group']]
                    and executed(x) for x in rows)
            and confirm(rows, routes) == routes
            and (all(x == VENDOR for x in routes.values())
                 or sum(t['ns'] for t in rows) < sum(t['vendor_ns'] for t in rows)))


class Recipes:
    """Only a released job with an exact workload, toolchain and device may seed another process."""
    def __init__(self, folder, identity, catalog, baseline):
        self.home = Path(folder).parent
        self.baseline = baseline
        self.catalog = set(catalog) | {VENDOR}
        self.key = digest(dict(version=VERSION, identity=identity, catalog=catalog))
        self.file = self.home / "length-policies" / (self.key + ".json")
        self.state = 'miss'

    def is_sealed(self, folder):
        return sealed(folder)

    def load(self):
        if not self.file.is_file():
            return None
        self.state = 'invalid'
        try:
            x = json.loads(self.file.read_bytes())
            if (x['key'] != self.key or not x['origin'] or x['origin'] in ('.', '..')
                    or Path(x['origin']).name != x['origin'] or not set(x['routes'].values()) <= self.catalog):
                return None
            f = self.home / x['origin']
            if not self.is_sealed(f):
                self.state = 'unsealed'
                return None
            receipt = json.loads((f/'execution.json').read_bytes())
            record = json.loads((f/'length-result.json').read_bytes())
            result = json.loads((f/'eval.json').read_bytes())
            if (receipt.get('phase') != 'done' or receipt.get('length_cache') != x
                    or result['status'] != 'Success' or record['score'] != result['main_score']
                    or digest(record) != x['evidence'] or not verified(record, x['routes'], self.baseline)):
                return None
            self.state = 'revalidate'
            return x
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            return None

    def publish(self, folder, routes, evidence, forced, *, joint=None):
        if (not set(routes.values()) <= self.catalog or not getattr(self, 'verify_pair', verified)(evidence, routes, self.baseline)):
            raise ValueError('insufficient device evidence')
        record = dict(key=self.key, routes=routes, origin=Path(folder).name, evidence=digest(evidence),
                      diagnostic=digest(forced))
        if joint is not None:
            record['joint'] = joint
        self.file.parent.mkdir(exist_ok=True)
        with NamedTemporaryFile(mode='w', dir=self.file.parent, delete=False) as f:
            json.dump(record, f, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, self.file)
        return record
