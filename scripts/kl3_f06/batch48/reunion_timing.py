"""Bounded full-block retries. A previous calibration is never spliced into a new one."""
from collections import defaultdict
from contextlib import contextmanager
from math import ceil, isfinite
from statistics import mean, median
from unittest.mock import patch


def check_samples(samples):
    if not samples or any(not isfinite(x) or x <= 0 for x in samples):
        raise RuntimeError('Invalid complete-model timing')


def recheck(timer, functions, inputs, evidence, **options):
    # Compare independent blocks even when every sample in the first is
    # consistently slow. This cannot be detected by within-block variance.
    names = list(functions)
    history = []
    evidence.append(history)
    for attempt in range(3):
        order = names if attempt % 2 == 0 else names[::-1]
        kw = dict(options, seed=options.get('seed', 6103) + attempt)
        samples = timer({n: functions[n] for n in order}, inputs, **kw)
        if samples.keys() != functions.keys() or any(len(t) != options['count'] for t in samples.values()):
            raise RuntimeError('Incomplete timing block')
        for values in samples.values():
            check_samples(values)
        med = {n:median(samples[n]) for n in names}
        avg = {n:mean(samples[n]) for n in names}
        winner = min(med, key=med.get)
        drift = {} if not history else {
            k:abs(history[-1]['median'][k]/v-1) for k,v in med.items()}
        prior = history[-1]['winner'] if history else None
        reasons = []
        if winner != min(avg, key=avg.get):
            reasons.append('mean_median_disagreement')
        if prior is not None and prior != winner:
            reasons.append('changed_winner')
        preferred = next((k for k in ('original', 'inductor_native') if k in med), None)
        if preferred and winner != preferred:
            times, ref = samples[winner], samples[preferred]
            if sum(a < b for a,b in zip(times, ref)) < ceil(.75 * len(ref)):
                reasons.append('insufficient_paired_wins')
            if any(mean(times[k::2]) >= mean(ref[k::2]) for k in (0, 1)):
                reasons.append('order_disagreement')
        if max(drift.values(), default=0) > .05:
            reasons.append('block_drift')
        history.append(dict(samples=samples, order=order, median=med, average=avg,
                            winner=winner, drift=drift, reasons=reasons))
        if attempt and not reasons:
            break
    return samples


@contextmanager
def graph_timing(evidence, matrix=None):
    from triton.experimental.graph_fusion import _resource_benchmark as bench
    timer = bench.paired_end_to_end
    def timed(functions, inputs, **kw):
        # Only the graph selector's paired screen. Leave kernel tuning,
        # mutating-input reset hooks and the final timed forward alone.
        if len(functions) < 2 or kw.get('count') != 32 or kw.get('warmup') != 5:
            return timer(functions, inputs, **kw)
        if matrix is not None and kw.get('before_call') is None:
            from lt_plan import requalify
            requalify(functions, inputs, matrix)
        return recheck(timer, functions, inputs, evidence, **kw)
    with patch.object(bench, 'paired_end_to_end', timed):
        yield


def suspect(trial):
    by_group = defaultdict(list)
    for i, row in enumerate(trial['rows']):
        if row['instrumented']:
            raise AssertionError('Launch tracing enabled during timing')
        check_samples([row['ns'], row['vendor_ns']])
        if row['route'] != 'eager':
            by_group[row['group']].append((i, row['ns'], row['vendor_ns']))
    reasons = {}
    for key, pairs in by_group.items():
        if len(pairs) < 4:
            continue
        differences = [x-y for _, x, y in pairs]
        ratios = [x/y for _, x, y in pairs]
        flags = []
        if sum(differences) < 0 and sum(x < 0 for x in differences) < ceil(.75*len(pairs)):
            flags.append('insufficient_paired_wins')
        if (sum(differences) < 0) != (median(differences) < 0):
            flags.append('mean_median_disagreement')
        by_order = [[x-y for i,x,y in pairs if i % 2 == k] for k in (0,1)]
        if min(map(len, by_order)) >= 2 and (median(by_order[0]) < 0) != (median(by_order[1]) < 0):
            flags.append('order_disagreement')
        half = len(pairs)//2
        if abs(median(ratios[:half])/median(ratios[-half:])-1) > .05:
            flags.append('paired_drift')
        if flags:
            reasons[key] = flags
    return reasons


def complete_block(task, name, policy, check):
    """If timing is suspect, retry the full input stream in opposite pair order."""
    first = task.measure(name, policy)
    reasons = suspect(first)
    if (not reasons or not first.get('score_check', {}).get('passed', True)
            or not first.get('public', True) or first.get('errors') or not first.get('complete', True)):
        return first, name, {}
    check()
    previous = getattr(task, 'reverse_pairs', False)
    task.reverse_pairs = not previous
    try:
        final = task.measure(name+'-reverse', policy)
    finally:
        task.reverse_pairs = previous
    if any(first.get(k) != final.get(k) for k in ('baseline', 'datasets', 'metric', 'score', 'routes')):
        raise ValueError('Timing retry changed the task, policy or score')
    if ([(t['group'], t['digest'], t['route']) for t in final['rows']] !=
            [(t['group'], t['digest'], t['route']) for t in first['rows']]):
        raise ValueError('Timing retry changed the workload')
    retry = dict(first=name, reasons=reasons, remaining=suspect(final))
    task.write(name+'-recheck.json', retry)
    return final, name+'-reverse', retry
