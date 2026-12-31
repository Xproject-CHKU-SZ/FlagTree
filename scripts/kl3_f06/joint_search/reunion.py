"""Compare whole F06 and vendor calls. Only a confirmed complete policy can seed a job."""
from collections import Counter, defaultdict
import json
import time

from bucket_policy import actual, Recipes, VENDOR, confirm, measured_choice, verified, executed
from joint_ft import JointSession
from joint_searcher import inventory, search, recipe, decode, check_layout
from lt_resources import plan_scope
from legacy_routes import workloads
from length_runner import (Task, controls, session, selection_scope, guards, digest,
                           workload, reject_or_raise, valid, fingerprint)
from model_policy import sealed
from reunion_routes import Bank, scheduling, anchors, REDUCTIONS
from reunion_timing import complete_block, graph_timing
from schedule_competition import key_for


def expand(task):
    """Search symbolic programs once. Make the final price comparison on actual extents."""
    bank = task.bank
    bank.hot = workloads(task.trace)
    parent = {}
    for t in task.trace:
        key = key_for(t['entry'], t['shape'], bank.hot)
        if parent.setdefault(key, t['group']) != t['group']:
            raise ValueError('Ambiguous physical input')
        t['group'] = key
    task.write('actual-inputs.json', dict(trace=task.trace, search_groups=parent))
    return parent


def covers(task, groups):
    """Preserve full, partial, packed and strided covers even outside the top beam."""
    bank = task.bank
    plans = defaultdict(dict)
    if not groups:
        return plans
    try:
        common, local, _ = search(task, groups)
        plans['common'].update(common)
        plans['per-length'].update(local)
    except Exception as exc:
        reject_or_raise(exc)
        bank.report['search_rejection'] = str(exc)[-600:]
    for ledger in bank.report['search'].values():
        keys = ledger['groups']
        p = groups[keys[0]]
        space = p.space
        old = getattr(space, 'original', space)
        masks = list(anchors(old))
        pack = old.families.get('parallel', 0)
        masks.append(pack | getattr(space, 'borrow', 0))
        for i, mask in enumerate(masks):
            name = recipe(p.signature, mask)
            if ledger['trials'].get(name, {}).get('weighted_ns'):
                plans['anchor-'+str(i)].update(dict.fromkeys(keys, name))
        if ledger.get('original_winner'):
            plans['original-cover'].update(dict.fromkeys(keys, ledger['original_winner']))
    return plans


def expensive_neighbors(search):
    """Exclude close contenders from pruning, using the existing 5% timing drift band."""
    costs = {}
    for ledger in search.values():
        trials = ledger.get('trials', {})
        best = trials.get(ledger.get('shared'), {}).get('weighted_ns')
        for name, result in trials.items():
            ns = result.get('weighted_ns')
            # Require a consistent deficit if an FX signature serves multiple entries.
            slow = bool(best and best > 0 and ns and ns > best * 1.05)
            costs[name] = costs.get(name, True) and slow
    return {name for name, slow in costs.items() if slow}


def shortlist_neighbors(plans, samples, expensive):
    """Bound full-stream work for the leave-one-region-out family only.

    All masks have already run on every applicable extent. Only compact
    neighbors outside the timing drift band. Keep the two fastest of those
    at each real extent in addition to the competitive schedules, shared,
    per-length and topology controls. No estimate enters a score.
    """
    promoted = [{}, {}]
    log = {}
    for key, times in samples.items():
        existing = {p[key] for label,p in plans.items() if key in p and not label.startswith('anchor-')}
        names = {p[key] for label,p in plans.items() if label.startswith('anchor-')
                 and key in p and p[key] in times and p[key] in expensive}
        if len(names) <= len(promoted):
            continue
        best = sorted(names - existing, key=lambda n:(times[n], n))[:len(promoted)]
        for label,p in plans.items():
            if label.startswith('anchor-') and p.get(key) in names:
                del p[key]
        for offer, name in zip(promoted, best):
            offer[key] = name
        log[key] = dict(warm_ns=times, retained=sorted(names & existing), promoted=best)
    for index, plan in enumerate(promoted):
        if plan:
            plans['neighbor-'+str(index)] = plan
    return log


def preflight(task, plans, groups, parent, *, strict=False):
    """Reject only the affected shape. Do not discard an unrelated vendor or masked entry."""
    failures = []
    neighbors = defaultdict(dict)
    for entry, shape, (_, values) in task.warm_inputs:
        key = key_for(entry, shape, task.bank.hot)
        names = {p.get(key, VENDOR) for p in plans.values()}
        names = sorted(n for n in names if n.startswith('joint/'))
        if not names:
            continue
        native, _ = task.bank.run(entry, values)
        for name in names:
            try:
                sig, mask = decode(name)
                prog = groups[parent[key]]
                if prog.signature != sig or not prog.space.legal(mask):
                    raise ValueError('Source FX topology changed')
                y, ev = task.bank.run(entry, values, name)
                if not valid(y, native) or ev['group'] != key or not executed(ev):
                    raise ValueError('Invalid graph or output contract')
                check_layout(task.bank, entry, values, name, y)
                _, hot = task.bank.run(entry, values, name)
                if hot['builds'] or hot['tuning'] or not executed(hot):
                    raise ValueError('Unstable FX cover')
                if not strict:
                    base = getattr(prog.space, 'original', prog.space)
                    packed = base.families.get('parallel', 0)
                    if (packed and mask & packed == mask and (packed ^ mask).bit_count() == 1
                            and hot.get('instrumented') is False and hot['ns'] > 0):
                        neighbors[key][name] = hot['ns']
            except Exception as exc:
                reject_or_raise(exc)
                if strict:
                    raise
                failures.append(dict(route=name, group=key, reason=str(exc)[-500:]))
                for p in plans.values():
                    if p.get(key) == name:
                        p.pop(key)
    task.write('extent-rejections.json', failures)
    if not strict:
        expensive = expensive_neighbors(task.bank.report.get('search', {}))
        task.write('neighbor-screen.json', dict(expensive=sorted(expensive), warm_ns=neighbors,
                   groups=shortlist_neighbors(plans, neighbors, expensive)))


def plans_for(task, check, groups, parent, ranked, saved=None):
    start = time.monotonic()
    stage = {'restoring':bool(saved)}
    task.bank.report.setdefault('preparation', []).append(stage)
    offers = scheduling(task, check, saved)
    stage['schedule_s'] = time.monotonic() - start
    start = time.monotonic()
    if saved:
        for key, route in saved.items():
            if route != VENDOR and not route.startswith('joint/') and not any(
                    p.get(key) == route for p in offers.values()):
                raise ValueError('Cached schedule no longer offered')
        replay = {'saved': dict(saved)}
        preflight(task, replay, groups, parent, strict=True)
        stage['joint_preflight_s'] = time.monotonic() - start
        return replay
    expanded = {name:{k:p[g] for k,g in parent.items() if g in p} for name,p in ranked.items()}
    preflight(task, expanded, groups, parent)
    stage['joint_preflight_s'] = time.monotonic() - start
    return {**expanded, **{'schedule-'+n.replace('/','-'):p for n,p in offers.items()}}


def whole_trials(task, plans, keys, check):
    controls, seen, report = [], {}, {}
    base = dict.fromkeys(keys, VENDOR)
    for label, partial in plans.items():
        if not partial or not partial.keys() <= base.keys():
            if partial:
                raise ValueError('Unknown measured group')
            continue
        policy = {**base, **partial}
        token = digest(policy)
        if token in seen:
            report[label] = dict(same_as=seen[token])
            continue
        check()
        seen[token] = label
        began = time.monotonic()
        try:
            trial, used, retry = complete_block(task, label, policy, check)
            controls.append(trial)
            report[label] = dict(score=trial['score_check'], ratio=trial['ratio'], used=used, retry=retry,
                                 accepted=trial['score_check']['passed'], assigned=Counter(policy.values()))
        except Exception as exc:
            reject_or_raise(exc)
            report[label] = dict(rejected=str(exc)[-800:])
        report[label]['elapsed_s'] = time.monotonic() - began
        task.write('whole-trials.json', report)
    if not controls:
        controls.append(complete_block(task, 'vendor-only', base, check)[0])
    return controls, report


def confirmed_hit(previous, choice, trials, report, baseline):
    """Use the just-completed whole-stream pair, never an old score or latency."""
    row = report.get('saved', {})
    if (len(trials) == 1 and choice == previous == trials[0]['routes']
            and row.get('accepted') and row.get('used') in ('saved','saved-reverse')
            and not row['retry'].get('remaining') and verified(trials[0], choice, baseline)):
        return row['used'], trials[0]
    return None


def validate_policy(task, choice, check):
    for attempt in range(len(choice)+1):
        check()
        label = 'trial-'+str(attempt)
        trial, label, retry = complete_block(task, label, choice, check)
        if verified(trial, choice, task.m['a100']) and not retry.get('remaining'):
            return choice, label, trial
        next_plan = confirm(trial['rows'], choice)
        for key in retry.get('remaining', {}):
            next_plan[key] = VENDOR
        if next_plan == choice or not trial['score_check']['passed']:
            next_plan = dict.fromkeys(choice, VENDOR)
        if choice == next_plan:
            break
        choice = next_plan
    raise ValueError('No complete policy passed the A100 task threshold')


def replay(task, trial):
    """Replay the same stream only for coverage. No replay time enters the latency ledger."""
    seen = []
    def observe(entry, inputs):
        row = trial['rows'][len(seen)]
        if (entry != row['entry'] or fingerprint(entry, inputs) != row['digest']
                or len(inputs) != row['count'] or row['instrumented']):
            raise ValueError('Replay inputs or timing scope differ')
        out, ev = task.bank.run(entry, inputs, trial['routes'])
        if (not ev['instrumented'] or not executed(ev) or ev['builds'] or ev['tuning']
                or any(ev.get(k) != row.get(k) for k in
                       ('group','shape','bucket','route','calls','graph_count','applied','subgraphs','sum_frames'))):
            raise ValueError('Replay did not use the measured policy')
        ev.pop('ns')
        ev['digest'] = row['digest']
        seen.append(ev)
        return out
    with task.bank.evidence():
        result = task.evaluate('coverage-eval', observe)
    task.check(seen)
    if (len(seen) != len(trial['rows']) or result['main_score'] != trial['score']
            or result['datasets'] != trial['datasets']):
        raise ValueError('Replay score or task changed')
    proof = dict(batches=seen, covered=sum(x['inside'] > 0 for x in seen),
                 launches=sum(x['inside'] for x in seen), score=result['main_score'])
    task.write('coverage.json', proof)
    return proof


class Cache(Recipes):
    def is_sealed(self, folder):
        return sealed(folder, require_binary=False)

    def load(self):
        if not self.file.is_file():
            return None
        try:
            x = json.loads(self.file.read_bytes())
            if not isinstance(x['joint']['kernels'], dict):
                raise ValueError('Missing FlagTree choices')
            hints = x['joint'].get('bucket_winners', {})
            if not isinstance(hints, dict) or not all(isinstance(k, str) and len(k)==64
                    and isinstance(v, str) and v for k,v in hints.items()):
                raise ValueError('Invalid masked graph recipes')
            self.catalog.update(x['routes'].values())
            old = super().load()
            if old and digest(json.loads((self.home/old['origin']/'coverage.json').read_bytes())) == old['joint']['coverage']:
                return old
        except (OSError, TypeError, KeyError, ValueError, AttributeError):
            pass
        self.state = 'incompatible'
        return None


def execute(m, job, env, data, prof, folder, config, rec, write, phase, check, vendor, tol, tp, params):
    start = time.monotonic()
    bank = Bank(data, vendor, tol, prof)
    task = Task(m, data, bank, config, folder, write, phase)
    task.warm_inputs = []
    tuning, changes, screens, matrix = {}, {}, [], []
    token = actual.set(False)
    try:
        with controls(changes), session(tuning, counter=prof.pr32_count, factory=JointSession) as kernel, \
                selection_scope(), guards(), plan_scope() as drop_search, graph_timing(screens, matrix):
            baseline = task.profile()
            check()
            phase('capture shared FX programs')
            groups = {}
            samples = task.samples
            try:
                for key, examples in samples.items():
                    task.samples = {key:examples}
                    try:
                        groups.update(inventory(task))
                    except Exception as exc:
                        reject_or_raise(exc)
                        bank.report.setdefault('capture_rejection', {})[key] = str(exc)[-800:]
            finally:
                task.samples = samples
            identity = workload(m,job,data['state'],env,data['native_public_output'],tol)
            identity.update(stream=digest(task.trace), datasets=baseline['datasets'], parameters=tp,
                            graphs={k:p.signature for k,p in groups.items()}, timing='untraced-bucket14-joint-v5')
            identity['recipe_protocol'] = 'qualified-bucket-graph-v1'
            cache = Cache(folder,identity,['joint', 'bucket14', *REDUCTIONS, 'static', 'symbolic'],m['a100'])
            prev = cache.load()
            rec.update(key=cache.key,lookup=cache.state,origin=prev and prev['origin'],hit=False)
            write('cache-identity.json', dict(key=cache.key,parts={k:digest(v) for k,v in identity.items()},
                                            lookup=cache.state,graphs=identity['graphs']))
            coarse = [dict(t) for t in task.trace]
            original_hot = bank.hot
            if prev:
                try:
                    kernel.seeds = prev['joint']['kernels']
                    bank.bucket_hints = prev['joint'].get('bucket_winners', {})
                    actual.set(True)
                    parent = expand(task)
                    if prev['routes'].keys() != parent.keys():
                        raise ValueError('Input families changed')
                    plans = plans_for(task,check,groups,parent,{},prev['routes'])
                    rec['hit'] = True
                except Exception as exc:
                    reject_or_raise(exc)
                    rec['lookup'] = 'failed_revalidation'
                    write('cache-rejection.json',dict(reason=str(exc)[-700:]))
                    kernel.seeds = {}
                    kernel.cache.clear()
                    kernel.exported.clear()
                    actual.set(False)
                    task.trace = [dict(t) for t in coarse]
                    bank.hot = original_hot
            for cold in ([False, True] if rec['hit'] else [True]):
                if cold:
                    actual.set(False)
                    task.trace, bank.hot = [dict(t) for t in coarse], original_hot
                    started_search = time.monotonic()
                    ranked = covers(task, groups)
                    bank.report['joint_search_s'] = time.monotonic() - started_search
                    drop_search()
                    actual.set(True)
                    parent = expand(task)
                    plans = plans_for(task,check,groups,parent,ranked)
                rec['prepare_s'] = time.monotonic()-start
                tests, report = whole_trials(task, plans, parent, check)
                choice, costs = measured_choice(tests, m['a100'])
                write('length-choice.json', dict(routes=choice,relative_to_eager=costs))
                if not cold:
                    checked = confirmed_hit(prev['routes'], choice, tests, report, m['a100'])
                    if checked:
                        label, selected = checked
                        rec['confirmed_by_saved_pair'] = True
                        break
                choice, label, selected = validate_policy(task,choice,check)
                if cold or choice == prev['routes']:
                    break
                rec['reranked'] = True
                write('cached-recheck.json',dict(previous=prev['routes'],measured=selected))
                kernel.seeds = {}
                kernel.cache.clear()
                kernel.exported.clear()
            check()
            proof = replay(task,selected)
            if tp != params(data['adapter']) or tp != params(vendor):
                raise AssertionError('Parameter precision changed')
            selected.update(compiled=proof['covered'], coverage_source='separate-replay')
            write('length-result.json', selected)
            for dest, name in [('eval',label),('public',label+'-public')]:
                write(dest+'.json',json.loads((folder/(name+'.json')).read_bytes()))
            check()
            rec.update(selected=choice, policy='reunion', status='Success', task_calls=len(task.trace),
                       score=selected['score'], xbench=selected['score_check'], vendor_score=baseline['main_score'],
                       covered_batches=proof['covered'], task_triton_launches=proof['launches'],
                       dispatched=proof['covered']==len(task.trace), public_contract=selected['public'],
                       graph_batches=selected['graph_batches'], verified_attempt=label, measured_controls=report,
                       tracing='separate-replay', vendor_ns=sum(t['vendor_ns'] for t in selected['rows']),
                       candidate_ns=sum(t['ns'] for t in selected['rows']))
            if prev and rec['hit']:
                rec['reused_batches'] = sum(prev['routes'][t['group']]==t['route'] for t in selected['rows'])
            cache.catalog.update(choice.values())
            rec['length_cache'] = cache.publish(folder, choice, selected, tests[0],
                                   joint=dict(kernels=kernel.exported,coverage=digest(proof),
                                              bucket_winners=bank.masked.winners()))
    finally:
        actual.reset(token)
        write('graph-timing-blocks.json', screens)
        write('matrix-plans.json', matrix)
        write('joint-search.json',bank.report)
        write('flagtree-tuning.json',tuning)
        write('shape-profile.json',bank.stats)
        write('task-compat.json',changes)
