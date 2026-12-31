"""Guarded Inductor-only challenger for an immutable build13 cold runner."""
import os

from f06_ir_plan import Rates
from f06_ir_scheduler import backend

PLANNED = 'symbolic/f06_ir'
CONTROL = 'symbolic/f06_ir_native'


def configured():
    value = os.environ.get('F06_INDUCTOR_IR', '0')
    if value == '0':
        return None
    if value not in ('1', 'native') or os.environ.get('F06_THREE_STAGE', '0') != '0':
        raise ValueError('Choose one F06 IR mode and disable the separate FX tiered experiment')
    return PLANNED if value == '1' else CONTROL


def rates():
    from triton.experimental.graph_fusion._row_cost import cost_profile
    profile = cost_profile()
    return Rates(profile['launch_us'], profile['copy_bytes_per_us'],
                 profile['matrix_flops_per_us'], float(os.getenv('F06_IR_MIN_GAIN_US', '0')))


def identity(route, release):
    from dataclasses import asdict
    return dict(route=route, release=release, rates=asdict(rates()))


def compile_entry(route, stats, lower, gm, examples):
    if route != configured():
        raise ValueError('IR schedule does not belong to the current experiment')
    # Both arms use exactly the same F06 native Inductor compiler and compiler
    # policies. No FX row rewriting, custom eager forward or per-mask compiler.
    return backend(stats.setdefault('ir', []), lower, rates(), observe=route == CONTROL)(gm, examples)


def offers(task, check, route):
    from legacy_routes import validate, warm
    from length_runner import reject_or_raise
    from reunion_routes import probe_symbolic
    from schedule_competition import key_for

    bank = task.bank
    groups, approved = {}, {}
    for entry, shape, (_, values) in task.warm_inputs:
        key = key_for(entry, shape, bank.hot)
        groups.setdefault((entry, key), []).append((shape, values))
    record = bank.report['inductor_ir'] = dict(route=route, probes={}, groups={}, graphs={})
    for (entry, key), items in groups.items():
        task.phase('Inductor IR preflight ' + key)
        check()
        stats = record['probes'].setdefault(entry, dict(qualified_calls=0, guard_misses=0, probe_s=0.))
        row = record['groups'][key] = dict(qualified=False, samples=[])
        try:
            for shape, values in items:
                native, _ = bank.run(entry, values)
                ref = getattr(task.data['native_fp32_adapter'], entry)(values)
                out, event = probe_symbolic(bank.run, entry, values, route, stats)
                comparison = validate(bank, out, ref, native, event, route, shape)
                _, again = bank.run(entry, values, route)
                warm(again, route)
                row['samples'].append(dict(shape=shape, comparison=comparison, first=event))
            approved[key] = route
            row['qualified'] = True
        except Exception as exc:
            reject_or_raise(exc)
            row['rejected'] = str(exc)[-800:]
        record['graphs'][entry] = bank.stats.get(entry + '|' + route, {}).get('ir', [])
        check()
    record['qualified_groups'] = len(approved)
    task.write('inductor-ir.json', record)
    if not approved:
        # The caller keeps its vendor safety net. Do not count it as an IR win.
        return {}
    return {route: approved}
