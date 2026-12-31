"""Guarded Inductor-only challenger for an immutable build13 cold runner."""
import os

from f06_ir_plan import Rates
from f06_ir_scheduler import backend

PLANNED = 'symbolic/f06_ir'
CONTROL = 'symbolic/f06_ir_native'


def configured():
    value = os.environ.get('F06_INDUCTOR_IR', '0')
    mode = os.getenv("F06_COMPLETE_IR", "0")
    edges = os.getenv("F06_TENSOR_IR", "0")
    for knob in ("F06_ENTRY_RACE", "F06_EDGE_REPLAY", "F06_NATIVE_COPY", "F06_NATIVE_ATTENTION"):
        flag = os.getenv(knob, "0")
        if flag not in ("0", "1") or (flag == "1" and edges != "1"):
            raise ValueError("Invalid tensor search option: " + knob)
    if edges not in ("0", "1") or (edges == "1" and mode != "1"):
        raise ValueError("Tensor search requires complete IR")
    if mode not in ("0", "1") or mode == "1" and (value != "1" or
            any(os.getenv(k) != "1" for k in ("F06_IR_TOTAL", "F06_IR_PIPELINE", "F06_IR_LOWERING"))):
        raise ValueError("Invalid complete IR configuration")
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
    from f06_ir_tiles import enabled
    if enabled():
        from f06_ir_resources import unit
        release = (release, '39ff0bd60bd06e01eadb82a5c504a5ec38bf4149f1509d0f93d61999c6c997a3', unit())
    from dataclasses import asdict
    return dict(route=route, release=release, sync_timer='25489a191bb6f3c746c30ab94dd778cdc1e13b60d76011d3628f34f3d52e37cf', rates=asdict(rates()))


def compile_entry(route, stats, lower, gm, examples):
    from f06_total_plan import ALTERNATE, enabled as total
    if route != configured() and not (total() and route == ALTERNATE):
        raise ValueError('IR schedule does not belong to the current experiment')
    # Both arms use exactly the same F06 native Inductor compiler and compiler
    # policies. No FX row rewriting, custom eager forward or per-mask compiler.
    from f06_ir_tiles import enabled
    if enabled() and route in (PLANNED, ALTERNATE):
        if os.getenv("F06_COMPLETE_IR") == "1":
            from f06_full_ir import lowering
        else:
            from f06_ir_lowering import lowering
        cost = rates()
        from f06_total_route import compile_mode
        with compile_mode(route), lowering(stats.setdefault('lowering', []), cost):
            return backend(stats.setdefault('ir', []), lower, cost)(gm, examples)
    return backend(stats.setdefault('ir', []), lower, rates(), observe=route == CONTROL)(gm, examples)


def offers(task, check, route):
    from f06_total_plan import enabled
    if enabled():
        from f06_total_route import qualify
        return qualify(task, check, route, _collect)
    return _collect(task, check, route)


def _collect(task, check, route, entries=None):
    from f06_total_plan import enabled as total
    from legacy_routes import validate, warm
    from length_runner import reject_or_raise
    from reunion_routes import probe_symbolic
    from schedule_competition import key_for

    bank = task.bank
    groups, approved = {}, {}
    for entry, shape, (_, values) in task.warm_inputs:
        if entries is not None and entry not in entries:
            continue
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
                native, eager = bank.run(entry, values)
                ref = getattr(task.data['native_fp32_adapter'], entry)(values)
                out, event = probe_symbolic(bank.run, entry, values, route, stats)
                comparison = validate(bank, out, ref, native, event, route, shape)
                _, again = bank.run(entry, values, route)
                warm(again, route)
                if total():
                    from f06_total_route import timing, VENDOR
                    from model_policy import local_passed
                    if again['group'] != key or not local_passed(comparison):
                        raise ValueError('Missing qualified warm binding')
                    pair = [timing(eager, VENDOR), timing(again, route)]
                row['samples'].append(dict(shape=shape, comparison=comparison, first=event))
                if total():
                    row['samples'][-1]['warm_pair'] = pair
            from f06_ir_tiles import enabled
            if enabled() and not all(sample['comparison'].get('numerical_passed') is True
                                     and sample['comparison'].get('prestore_verified') is True
                                     for sample in row['samples']):
                row['rejected'] = 'FP32 elementwise probe failed or pre-store precision unverified'
            else:
                approved[key] = route
                row['qualified'] = True
        except Exception as exc:
            reject_or_raise(exc)
            row['rejected'] = str(exc)[-800:]
        record['graphs'][entry] = bank.stats.get(entry + '|' + route, {}).get('ir', [])
        check()
    from f06_ir_tiles import enabled
    if enabled() and route == PLANNED and not total():
        from ft_runtime import _current
        _current.get()._f06_frozen = True
        record['lowering'] = {k:v['lowering'] for k,v in bank.stats.items() if 'lowering' in v}
        record['extent'] = bank.report.get('extent_runtime', {})
    record['qualified_groups'] = len(approved)
    task.write('inductor-ir.json', record)
    if not approved:
        # The caller keeps its vendor safety net. Do not count it as an IR win.
        return {}
    return {route: approved}
