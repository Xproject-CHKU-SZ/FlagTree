"""Choose stream modes for individual forks using complete-graph latency."""
from itertools import product
from statistics import median

MODES = ('single', 'matrix-first', 'cluster-first')


def label(cover, modes):
    if not modes and cover.startswith('rows-'):
        return cover.replace('-', '/', 1)
    if not modes or all(mode == modes[0] for mode in modes):
        mode = modes[0] if modes else 'single'
        return cover + ('/single' if mode == 'single' else '/dual-' + mode)
    return cover + '/' + ','.join(modes)


def race(keys, measure, rounds):
    keys = list(dict.fromkeys(keys))
    samples = {key: [] for key in keys}
    for i in range(rounds):
        offset = (i * max(1, len(keys)//rounds) + i//2) % len(keys)
        order = keys[offset:] + keys[:offset]
        for key in (order[::-1] if i%2 else order):
            samples[key].append(measure(key))
    best = min(keys, key=lambda k: median(samples[k]))
    return best, samples


def search(covers, admit, measure, receipt, identity=None):
    """Exhaust up to four forks. On larger graphs refine each site on a shared plan."""
    groups = []
    screened = {}
    representatives = {}
    logical = set()
    admission = {}
    def eligible(key):
        if key not in admission:
            admission[key] = admit(key)
        return admission[key]

    def screen(keys):
        allowed = [k for k in dict.fromkeys(keys) if eligible(k)]
        fresh = [k for k in allowed if k not in screened]
        if fresh:
            screened.update(race(fresh, measure, 5)[1])
        return min(allowed, key=lambda k: median(screened[k]))

    def canonical(key):
        logical.add(key)
        signature = identity(key) if identity else key
        return representatives.setdefault(signature, key)

    for cover, count in covers.items():
        def plan(modes):
            return canonical((cover, tuple(modes)))

        base = plan(('single',)*count)
        if not eligible(base):
            continue
        if count <= 4:
            best = screen(plan(v) for v in product(MODES, repeat=count))
        else:
            local_modes = ('single',)*count
            best = base
            for i in range(count):
                variants = [local_modes[:i]+(mode,)+local_modes[i+1:] for mode in MODES]
                options = [plan(v) for v in variants]
                best = screen(options)
                local_modes = variants[options.index(best)]
        # Keep the incumbent and uniform orders for independent final samples.
        uniform = [plan((mode,)*count) for mode in MODES]
        groups.extend([base,best,*[k for k in uniform if eligible(k)]])
    receipt['deduplication'] = {'proposed':len(logical),'distinct':len(representatives),
                                'admitted':sum(admission.values())}
    receipt['screen_ms'] = {label(*k): v for k,v in screened.items()}
    best, times = race(groups, measure, 9)
    first = groups[0]
    if best != first:
        gain = [a-b for a,b in zip(times[first], times[best])]
        center = median(gain)
        if center <= median(abs(g-center) for g in gain):
            best = first
    receipt['calibration_ms'] = {label(*k): v for k,v in times.items()}
    return best
