"""Run historical F06 schedules without a prerequisite FX-cover search."""
import json
import time
from bucket_policy import Recipes, VENDOR, confirm, measured_choice, verified, winner
from joint_ft import JointSession
from length_runner import (Task, workload, digest, controls, session, selection_scope, guards,
                           reject_or_raise, fingerprint)
from legacy_routes import (LegacyBank, fixed_menu, exact, workloads, proposals, key_for, TUNED, LAYOUT,
                           ROW_ROUTES, bindings, published)


class LegacyTask(Task):
    def public(self, recipes, label):
        if self.fixed_request.keys() & recipes.keys():
            raise ValueError('A public-only request collided with a task recipe')
        return super().public({**self.fixed_request, **recipes}, label)


class LegacyCache(Recipes):
    def __init__(self, folder, identity, baseline, trace, dtype):
        self.allowed = {}
        shared = set(ROW_ROUTES)
        if dtype == 'float32':
            shared.add('symbolic/' + TUNED)
        for row in trace:
            key = row['group']
            choices = self.allowed[key] = shared | {VENDOR}
            if '/exact-' in key:
                options = list(fixed_menu(dtype))
                if LAYOUT in options:
                    options.extend([LAYOUT+'__small_auto_large_global', LAYOUT+'__small_global_large_auto'])
                choices.update(exact(n, row['shape']) for n in options)
        super().__init__(folder, identity, sorted(set.union(*self.allowed.values())), baseline)

    def is_sealed(self, folder):
        from model_policy import sealed
        return sealed(folder, require_binary=False)

    def load(self):
        prev = super().load()
        if prev:
            routes = prev['routes']
            if (routes.keys() != self.allowed.keys() or any(v not in self.allowed[k] for k,v in routes.items())
                    or not isinstance(prev.get('joint', {}).get('kernels'), dict)):
                self.state = 'incompatible'
                return None
        return prev


def table(keys, offers):
    # Fixed requests take their actual historical winner. Other groups get the
    # first eligible shared schedule. Benchmark each alternative on the same stream.
    base = dict.fromkeys(keys, VENDOR)
    for options in reversed(tuple(offers.values())):
        base.update(options)
    result = {'original': base}
    for name, options in offers.items():
        if name == 'original' or not options:
            continue
        trial = {**base, **options}
        if trial not in result.values():
            result[name.replace('/', '-')] = trial
    return result


def next_choice(record, routes, costs, tried):
    # A score failure applies to the *combination*. No individual group can be
    # certified from that score. Re-test replacements on the entire stream.
    good = confirm(record['rows'], routes)
    failed_score = record['score_check']['passed'] is not True or not record['public']
    out = {}
    for key, current in routes.items():
        if current != VENDOR and (failed_score or good[key] != current):
            tried[key].add(current)
            out[key] = winner({k:v for k,v in costs[key].items() if k not in tried[key]})
        else:
            out[key] = current
    if out == routes:
        raise ValueError('No independently validated whole-task replacement')
    return out


def choose(task, baseline, plans, write, check):
    tests = []
    for label, plan in plans.items():
        record = task.measure('control-'+label, plan)
        if record['routes'] != plan:
            raise ValueError('Measured schedule differs from the requested one')
        tests.append(record)
        check()
    choice, costs = measured_choice(tests, baseline)
    write('length-choice.json', dict(routes=choice, relative_to_eager=costs))
    tried = {k:set() for k in choice}
    steps = []
    for i in range(1+sum(len(v)-1 for v in costs.values())):
        label = 'trial-'+str(i)
        selected = task.measure(label, choice)
        check()
        steps.append(dict(label=label, routes=choice, score=selected['score_check'], ratio=selected['ratio']))
        write('legacy-decisions.json', steps)
        if verified(selected, choice, baseline):
            return label, selected, tests[0]
        choice = next_choice(selected, choice, costs, tried)
    raise ValueError('No verified production route')


def profile(task):
    baseline = task.profile()
    task.bank.hot = workloads(task.trace)
    inputs = {}
    for entry, shape, sample in task.warm_inputs:
        key = key_for(entry, shape, task.bank.hot)
        inputs.setdefault(key, []).append(fingerprint(*sample))
    for row in task.trace:
        row['group'] = key_for(row['entry'], row['shape'], task.bank.hot)
    task.write('length-profile.json', dict(batches=task.trace, vendor=baseline['main_score'], examples=inputs))
    return baseline


def execute(m, job, env, data, prof, folder, config, rec, write, phase, check, vendor, tol, tp, params):
    start = time.monotonic()
    bank = LegacyBank(data, vendor, tol, prof)
    task = LegacyTask(m, data, bank, config, folder, write, phase)
    task.warm_inputs = []
    tuning, changes = {}, {}
    try:
        with controls(changes), session(tuning,counter=prof.pr32_count,factory=JointSession) as kernel, selection_scope(), guards():
            baseline = profile(task)
            check()
            task.fixed_request = published(task,check)
            identity = workload(m, job, data['state'], env, data['native_public_output'], tol)
            identity.update(stream=digest(task.trace), datasets=baseline['datasets'], parameters=tp,
                            strategy='p800-original-v1')
            cache = LegacyCache(folder, identity, m['a100'], task.trace, m['dtype'])
            prev = cache.load()
            rec.update(lookup=cache.state, key=cache.key, origin=prev and prev['origin'], hit=False)
            write('cache-identity.json', dict(key=cache.key, parts={k:digest(v) for k,v in identity.items()},
                                             lookup=cache.state))
            then = time.monotonic()
            if prev:
                try:
                    kernel.seeds = prev['joint']['kernels']
                    restored = proposals(task, check, saved=prev['routes'])
                    plans = table(cache.allowed, restored)
                    if plans['original'] != prev['routes']:
                        raise ValueError('Restored route differs from the sealed recipe')
                    if digest(bindings(bank,prev['routes'])) != prev['joint'].get('bindings'):
                        raise ValueError('The compiled graphs or subgraph choices changed')
                    rec['hit'] = True
                except Exception as exc:
                    reject_or_raise(exc)
                    rec['lookup'] = 'failed_revalidation'
                    kernel.seeds = {}
                    kernel.cache.clear()
                    kernel.exported.clear()
                    write('legacy-cache-rejection.json', dict(reason=str(exc)[:480]))
            if not rec['hit']:
                plans = table(cache.allowed, proposals(task, check))
            rec.update(prepare_s=time.monotonic()-then, total_prepare_s=time.monotonic()-start)
            write('legacy-plans.json', plans)
            label, selected, original = choose(task, m['a100'], plans, write, check)
            # A previously fast choice that lost this time gets one fresh
            # search, rather than silently pinning a fallback as a cache hit.
            if rec['hit'] and selected['routes'] != prev['routes']:
                rec['reranked'] = True
                write('legacy-replay.json', dict(plan=plans, result=selected, original=original))
                plans = table(cache.allowed, proposals(task, check))
                write('legacy-plans.json', plans)
                label, selected, original = choose(task, m['a100'], plans, write, check)
            write('length-result.json', selected)
            for dest, name in [('eval',label), ('public',label+'-public')]:
                write(dest+'.json', json.loads((folder/(name+'.json')).read_bytes()))
            check()
            if tp != params(data['adapter']) or tp != params(vendor):
                raise AssertionError('Parameter precision changed')
            choices = selected['routes']
            rec.update(selected=choices, policy='legacy', status='Success', task_calls=len(task.trace),
                score=selected['score'], xbench=selected['score_check'], vendor_score=baseline['main_score'],
                covered_batches=selected['compiled'], task_triton_launches=sum(t['inside'] for t in selected['rows']),
                dispatched=selected['compiled']==len(task.trace), graph_batches=selected['graph_batches'],
                public_contract=selected['public'], verified_attempt=label)
            if rec['hit']:
                rec['final_reused'] = sum(prev['routes'][k]==v for k,v in choices.items())
                rec['reused_batches'] = sum(prev['routes'][t['group']]==t['route'] for t in selected['rows'])
                rec['reused_graph_batches'] = sum(t['route']!=VENDOR and prev['routes'][t['group']]==t['route']
                                                  for t in selected['rows'])
            signature = bindings(bank,choices)
            write('legacy-bindings.json', signature)
            rec['length_cache'] = cache.publish(folder, choices, selected, original,
                joint=dict(kernels=kernel.exported, bindings=digest(signature)))
    finally:
        write('legacy-search.json', bank.report)
        write('flagtree-tuning.json', tuning)
        write('shape-profile.json', bank.stats)
        write('task-compat.json', changes)
