"""Original P800 per-subgraph schedules followed by an end-to-end forward race."""
from collections import Counter
from contextlib import nullcontext
import time

from bucket_policy import VENDOR, executed
from length_runner import valid, check_public, reject_or_raise
from schedule_competition import ScheduleBank, ROW_ROUTES, key_for
from shape_routes import Bank, lower, projection_scope

NATIVE = 'inductor_native'
TUNED = 'inductor_p800_tuned'
LAYOUT = 'inductor_p800_subgraph_layout'


def fixed_menu(dtype):
    from triton.experimental.graph_fusion import _model_inductor as ind
    if dtype == 'float32':
        return (NATIVE, TUNED, LAYOUT)
    if dtype == 'float16':
        return (NATIVE, ind.FP16_ENGINE_ROUTE)
    raise ValueError('Unreviewed precision')


def exact(name, shape):
    return 'fixed/' + name + '@' + 'x'.join(map(str, shape))


def observed(event):
    """Count all actual GPU graph calls, including layouts with multiple subgraphs."""
    route = event['route']
    parts = event['subgraphs']
    shape = 'x'.join(map(str, event['shape']))
    return (route.startswith('fixed/') and route.endswith('@' + shape)
            and event['group'].endswith('/exact-' + shape)
            and event['legacy'] == event['applied'] == route and event['inside'] >= 0
            and len(parts) == event['graph_count'] > 0
            and len({i for i, _ in parts}) == len(parts)
            and all(i >= 0 and n > 0 for i, n in parts)
            and sum(n for _, n in parts) == event['calls'])


def workloads(trace, limit=2):
    # Keep separate private Dynamo frames for the most-used static requests.
    # The same symbolic binding serves every other length, with no padding.
    counts = {}
    for row in trace:
        counts.setdefault(row['entry'], Counter())[tuple(row['shape'])] += 1
    return {entry: {s for s, n in c.most_common(limit) if n >= 2} for entry, c in counts.items()}


def bindings(bank, routes):
    """Revalidate the selected schedule, not merely its outer policy name."""
    result = {}
    for group, name in routes.items():
        if name == VENDOR:
            continue
        entry = group.split('/')[0]
        item = bank.stats[entry+'|'+name]
        base = bank.stats[entry+'|'+item['parent']] if 'parent' in item else item
        result[group] = dict(graphs=[v['fx'] for v in base['graphs'] if v['cuda']],
                             selected=[v.get('selected_subgraph_plan', v.get('route')) for v in base['audit']],
                             overrides=[r['schedule'] for r in item.get('guards',[])])
    return result


class LegacyBank(ScheduleBank):
    def prepare(self, entry, route):
        if not route.startswith('fixed/'):
            return super().prepare(entry, route)
        if (entry, route) in self.routines:
            return self.routines[entry, route]
        name = route.split('@')[0][len('fixed/'):]
        if name not in fixed_menu(self.state['dtype']):
            raise ValueError('Unprepared layout combination')
        def compile_graph(gm, examples):
            stat = self.stats[entry+'|'+route]
            return lower('fixed/'+name, self.state, self.tol, stat['audit'], stat['notes'])(gm, examples)
        funcs, proof, metrics = Bank.prepare(self, entry, route, compiler=compile_graph, fullgraph=False)
        if name in (TUNED, LAYOUT):
            def scoped(fn):
                def call(*args, **kwargs):
                    with projection_scope():
                        return fn(*args, **kwargs)
                return call
            funcs = {key: scoped(fn) for key, fn in funcs.items()}
        self.routines[entry, route] = funcs, proof, metrics
        return funcs, proof, metrics

    def variants(self, entry, route, guards, report):
        funcs, proof, metrics = self.routines[entry, route]
        (method, fn), = funcs.items()
        name, suffix = route.split('@')
        # Reuse the validated compiled objects. Only their guarded choices change.
        options = guards.variants(fn, name, report)
        for key, call in options.items():
            variant = key + '@' + suffix
            self.routines[entry, variant] = {method: call}, proof, metrics
            self.stats[entry+'|'+variant] = dict(parent=route, guards=report[key]['guards'])
            yield variant

    def record_schedule(self, event):
        route = event['route']
        if not route.startswith('fixed/'):
            return super().record_schedule(event)
        entry = event['entry']
        _, proof, _ = self.routines[entry, route]
        ids = {v['id'] for v in proof.graphs if v['cuda']}
        parts = event['subgraphs']
        event.update(graph_count=len(parts), legacy=route, applied=route)
        if not observed(event) or ids != {i for i, _ in parts}:
            raise ValueError('Incomplete or substituted static subgraphs')


def validate(bank, out, ref, native, event, route, shape):
    diag = check_public(out, ref, native, bank.tol)
    if (event['shape'] != shape or event['route'] != route or not executed(event)
            or not valid(out, native) or not diag['contract_passed']):
        raise ValueError('Invalid adapter output or missing execution')
    # Keep local FP32 differences separate. The final accuracy gate is the
    # complete task against its A100 score, for both candidate precisions.
    return diag


def warm(event, route):
    if event['route'] != route or event['builds'] or event['tuning'] or not executed(event):
        raise ValueError('A warm candidate changed its binding')


def race(calls, validate_output, data):
    """Use the pinned F06 selector, including its forward/reverse rounds."""
    from triton.experimental.graph_fusion._whole_model_selection import ModelRoute, select_whole_model
    def measure(call):
        return [call()[1]['ns'] * 1e-9 for _ in range(3)]
    select_whole_model({name: ModelRoute(fn) for name, fn in calls.items()},
                       validation_inputs=[((), {})], validate=validate_output,
                       measure=measure, record=data, minimum_gain=0.0)
    return data['route']


def static_forward(task, entry, shape, values, report, restored=None):
    from triton.experimental.graph_fusion._p800_guard_combinations import collect_guards
    bank = task.bank
    ref = getattr(task.data['native_fp32_adapter'], entry)(values)
    native, _ = bank.run(entry, values)
    calls = {}
    preparation = report['preparation'] = {}
    variants = report['variants'] = {}
    def probe(route):
        item = preparation[route] = {}
        try:
            out, event = bank.run(entry, values, route)
            item.update(first=event, comparison=validate(bank, out, ref, native, event, route, shape))
            def run():
                y, ev = bank.run(entry, values, route)
                warm(ev, route)
                return y, ev
            run()
            calls[route] = run
        except Exception as exc:
            reject_or_raise(exc)
            item['rejected'] = str(exc)[-600:]
    for name in fixed_menu(task.m['dtype']):
        route = exact(name, shape)
        if restored and restored.split('__')[0].split('@')[0] != 'fixed/' + name:
            continue
        task.phase('original forward ' + entry + ' ' + route)
        with (collect_guards() if name == LAYOUT else nullcontext()) as guards:
            probe(route)
        if guards is not None and route in calls:
            for variant in bank.variants(entry, route, guards, variants):
                if not restored or restored == variant:
                    probe(variant)
    if restored:
        if restored not in calls:
            raise ValueError('Previously selected static schedule unavailable')
        report.update(route=restored, restored=True)
        return restored
    report['qualified'] = list(calls)
    if not calls:
        return None
    def validate_output(name, result, args, kwargs):
        out, event = result
        validate(bank, out, ref, native, event, name, shape)
    return race(calls, validate_output, report)


def published(task, check):
    """Measure the historical request separately. Never count it in task timing."""
    import statistics
    report = task.bank.report['published'] = {}
    bank = task.bank
    routes = {}
    for entry in task.counts:
        template, ref, values = task.context[entry]
        native, ev = bank.run(entry, values, VENDOR, observe=True, public=True)
        row = report[entry] = dict(chunks=ev.get('chunks', []))
        if len(row['chunks']) != 1:
            row['scope'] = 'multiple tensor invocations, use normal task dispatch'
            continue
        shape = ev['shape']
        if any(r['entry']==entry and r['shape']==shape for r in task.trace):
            row['scope'] = 'present in task, use task dispatch'
            continue
        bank.hot.setdefault(entry,set()).add(shape)
        key = key_for(entry,shape,bank.hot)
        row.update(group=key, scope='original fixed request', chosen=VENDOR)
        name = static_forward(task,entry,shape,values,row)
        if not name:
            check()
            continue
        out, first = bank.run(entry,values,name)
        row['published_comparison'] = validate(bank,out,ref,template,first,name,shape)
        pairs = row['pairs'] = []
        for i in range(32):
            if not i % 2:
                _, v = bank.run(entry,values)
            _, c = bank.run(entry,values,name)
            if i % 2:
                _, v = bank.run(entry,values)
            warm(c,name)
            pairs.append(dict(vendor_ns=v['ns'],ns=c['ns'],calls=c['calls'],inside=c['inside']))
        row['ratio'] = sum(r['vendor_ns'] for r in pairs)/sum(r['ns'] for r in pairs)
        if row['ratio'] > 1 and statistics.median(r['ns']-r['vendor_ns'] for r in pairs) < 0:
            routes[key] = row['chosen'] = name
        check()
    task.write('published-request.json',report)
    return routes


def proposals(task, check, saved=None):
    bank = task.bank
    # No FX cover search or mandatory full-graph capture before old schedules.
    fixed = bank.report['fixed'] = {}
    offers = {'original': {}}
    for entry, shape, (_, values) in task.warm_inputs:
        if shape not in bank.hot.get(entry, ()):
            continue
        key = key_for(entry, shape, bank.hot)
        old = saved and saved[key]
        if saved and not old.startswith('fixed/'):
            continue
        record = fixed[key] = {}
        then = time.monotonic()
        name = static_forward(task, entry, shape, values, record, old)
        record['prepare_s'] = time.monotonic()-then
        if name:
            offers['original'][key] = name
        check()
        task.write('legacy-search.json', bank.report)
    dynamic = bank.report['dynamic'] = {}
    # The original tuned compiler sees symbolic rows first. Where it cannot
    # lower the graph, try the live writeback and residual-normalization forms.
    routes = (('symbolic/'+TUNED,) if task.m['dtype']=='float32' else ()) + ROW_ROUTES
    for entry in task.counts:
        samples = [(s, v) for e, s, (_, v) in task.warm_inputs if e == entry]
        if len(samples) < 2:
            continue
        for route in routes:
            groups = {}
            for shape, values in samples:
                key = key_for(entry, shape, bank.hot)
                if not saved or saved[key] == route:
                    groups.setdefault(key, []).append((shape, values))
            if not groups:
                continue
            task.phase('shared forward ' + entry + ' ' + route)
            control = offers.setdefault(route, {})
            records = dynamic[entry+'|'+route] = {}
            for key, items in groups.items():
                row = records[key] = dict(samples=[])
                try:
                    for shape, values in items:
                        native, _ = bank.run(entry, values)
                        ref = getattr(task.data['native_fp32_adapter'], entry)(values)
                        out, event = bank.run(entry, values, route)
                        diag = validate(bank, out, ref, native, event, route, shape)
                        _, again = bank.run(entry, values, route)
                        warm(again, route)
                        row['samples'].append(dict(shape=shape, comparison=diag, first=event))
                    control[key] = route
                except Exception as exc:
                    reject_or_raise(exc)
                    row['rejected'] = str(exc)[-600:]
                    if saved:
                        raise ValueError('Cached shape family rejected') from exc
                check()
            task.write('legacy-search.json', bank.report)
    return offers
