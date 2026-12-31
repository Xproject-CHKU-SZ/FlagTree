"""Retain whole schedules and check opposite call orders on the same inputs."""
from collections import defaultdict
from math import ceil
from statistics import median

from bucket_policy import VENDOR, confirm, executed, verified
from model_policy import official_score


def stream(trace):
    return [(r['entry'], r['digest'], tuple(r['shape']), r['count'], r['group']) for r in trace]


def check_block(block, routes, baseline):
    rows = block['rows']
    if (not rows or block['routes'] != routes or block['baseline'] != baseline
            or block['expected'] != len(rows) or block['complete'] is not True
            or block['errors'] or not block['public'] or not official_score(block['score'], baseline)['passed']
            or {t['group'] for t in rows} != routes.keys()):
        raise ValueError('Incomplete scored stream or public contract')
    for t in rows:
        if (t['instrumented'] or t['tuning'] or t['builds'] or not executed(t)
                or t['route'] != routes[t['group']]
                or any(type(t[n]) is not int or t[n] <= 0 for n in ('ns', 'vendor_ns'))):
            raise ValueError('Cold, instrumented or unverified invocation')


def ballot(a, b, baseline):
    """Do not splice real measurements. Combined differences are used for ranking only."""
    routes = a['routes']
    for block in (a, b):
        check_block(block, routes, baseline)
    if (stream(a['rows']) != stream(b['rows'])
            or any(a[k] != b[k] for k in ('metric', 'datasets', 'score'))):
        raise ValueError('Task or input mismatch across paired orders')
    passes = [confirm(t['rows'], routes) for t in (a, b)]
    pairs = defaultdict(list)
    slowest, fastest_eager = {}, {}
    for x, y in zip(a['rows'], b['rows']):
        g = x['group']
        pairs[g].append((x['ns'] + y['ns'], x['vendor_ns'] + y['vendor_ns']))
        slowest[g] = max(slowest.get(g, 0), x['ns'], y['ns'])
        fastest_eager[g] = min(fastest_eager.get(g, x['vendor_ns']), x['vendor_ns'], y['vendor_ns'])
    votes = {}
    for group, values in pairs.items():
        n = len(values)
        wins = sum(x < y for x, y in values)
        halves = (values[:n//2], values[n//2:]) if n >= 4 else (values,)
        ratios = [median(x/y for x, y in half) for half in halves]
        reasons = []
        drift = abs(ratios[0]/ratios[-1]-1)
        separated = slowest[group] < fastest_eager[group]
        if routes[group] != VENDOR:
            if any(p[group] != routes[group] for p in passes):
                reasons.append('loss_in_one_order')
            if wins < ceil(.75 * n):
                reasons.append('paired_wins')
            if max(ratios) >= 1:
                reasons.append('half_loss')
            # A changing ratio is useful evidence about variance, but it
            # cannot reverse the ordering of strictly disjoint ranges.
            if drift > .05 and not separated:
                reasons.append('paired_drift')
        votes[group] = dict(n=n, wins=wins, half_ratios=ratios, reasons=reasons,
                            drift=drift, slowest_ns=slowest[group], fastest_eager_ns=fastest_eager[group],
                            disjoint_win=separated and routes[group] != VENDOR,
                            ns=sum(x for x, y in values), vendor_ns=sum(y for x, y in values))
    return votes


def match(task, label, routes, check):
    prior = getattr(task, 'reverse_pairs', False)
    blocks = []
    try:
        for reverse in (False, True):
            check()
            task.reverse_pairs = reverse
            blocks.append(task.measure(label + ('-reverse' if reverse else ''), routes))
    finally:
        task.reverse_pairs = prior
    if stream(blocks[0]['rows']) != stream(task.trace):
        raise ValueError('Incomplete or substituted task')
    votes = ballot(*blocks, task.m['a100'])
    result = dict(label=label, routes=routes, votes=votes,
                  candidate_ns=[sum(t['ns'] for t in b['rows']) for b in blocks],
                  vendor_ns=[sum(t['vendor_ns'] for t in b['rows']) for b in blocks],
                  score=blocks[0]['score'])
    task.write(label+'-pairs.json', result)
    return result, blocks


def decide(races):
    """Still compare the best intact plan against the new per-shape proposal."""
    base = dict.fromkeys(races[0]['routes'], VENDOR)
    costs = {k: {VENDOR: 1.} for k in base}
    intact = []
    for race in races:
        if race['routes'].keys() != base.keys():
            raise ValueError('Incomparable groups')
        if not any(row['reasons'] for row in race['votes'].values()):
            if all(x < y for x, y in zip(race['candidate_ns'], race['vendor_ns'])):
                intact.append(race)
        for k, row in race['votes'].items():
            route = race['routes'][k]
            if not row['reasons'] and route != VENDOR:
                costs[k][route] = max(costs[k].get(route, 0.), row['ns']/row['vendor_ns'])
    mixed = {k: min(v, key=lambda r: (v[r], r != VENDOR, r)) for k, v in costs.items()}
    if intact:
        best = min(intact, key=lambda r: sum(r['candidate_ns']))
        return best['routes'], mixed
    return base, mixed


def last_challenge(races, selected):
    """Nominate one untried repair of a near miss, never a synthetic result.

    A different passing plan need not end the competition for a whole
    stream that lost only a few groups. Ignore eager/eager variation and
    all disputed groups when prioritising this one extra measurement.
    """
    by_route = [r['routes'] for r in races]
    def benefit(race):
        return sum(v['vendor_ns'] - v['ns'] for k, v in race['votes'].items()
                   if not v['reasons'] and race['routes'][k] != VENDOR)
    floor = max((benefit(r) for r in races if r['routes'] == selected), default=0)
    challenger = None
    for race in races:
        if not any(v['reasons'] for v in race['votes'].values()):
            continue
        plan = {k: VENDOR if race['votes'][k]['reasons'] else v for k, v in race['routes'].items()}
        score = benefit(race)
        if score > floor and plan not in by_route:
            floor, challenger = score, plan
    return challenger


def select(task, offers, check):
    from length_runner import reject_or_raise
    base = dict.fromkeys((row['group'] for row in task.trace), VENDOR)
    records, seen = [], []
    def race(name, plan):
        if plan in seen:
            return
        seen.append(plan)
        try:
            info, both = match(task, name, plan, check)
        except Exception as exc:
            reject_or_raise(exc)
            task.write(name+'-rejected.json', dict(reason=str(exc)[-800:]))
            return
        records.append((info, both))
    for n, route in enumerate(offers.values()):
        if route and route.keys() <= base.keys():
            race('control-'+str(n), {**base, **route})
    if records:
        _, mix = decide([r for r, _ in records])
        if mix != base:
            race('mixed', mix)
    if not records:
        race('vendor-control', base)
    if not records:
        raise ValueError('No validated complete control')
    tested = [r for r, _ in records]
    best, _ = decide(tested)
    if best == base:
        # Only remove actual failed groups. Never recursively evict unrelated groups.
        pruned = []
        for rec in tested:
            plan = {k: (VENDOR if rec['votes'][k]['reasons'] else v) for k, v in rec['routes'].items()}
            if plan != base and plan not in seen and plan not in pruned:
                pruned.append(plan)
        for n, plan in enumerate(pruned):
            race('qualified-'+str(n), plan)
        best, _ = decide([r for r, _ in records])
    # Recheck the measured mix after genuine losses, instead of dropping the
    # entire entry on one unlucky group. Each retry must shrink the active set.
    if best == base:
        for step in range(len(base)):
            _, mix = decide([r for r, _ in records])
            lost = {k for r, _ in records for k, row in r['votes'].items()
                    if row['reasons'] and r['routes'][k] == mix[k]}
            plan = {k: (VENDOR if k in lost else v) for k, v in mix.items()}
            if plan == base or plan in seen:
                break
            race('confirm-'+str(step), plan)
            best, _ = decide([r for r, _ in records])
            if best != base:
                break
    if best != base:
        extra = last_challenge([r for r, _ in records], best)
        if extra is not None:
            race('challenger', extra)
            best, _ = decide([r for r, _ in records])
    if best == base:
        race('vendor-control', base)
    for result, blocks in records:
        if result['routes'] != best:
            continue
        if any(not verified(t, best, task.m['a100']) for t in blocks):
            raise ValueError('Selected policy failed standalone verification')
        task.write('paired-choice.json', dict(selected=result['label'], trials=[r for r, _ in records]))
        # Deterministic primary. Never report a synthetic block or the faster order.
        return best, result['label'], blocks[0], [r for r, _ in records]
    raise ValueError('No valid vendor control')
