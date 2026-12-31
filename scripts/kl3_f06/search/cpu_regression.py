"""CPU-only regression on the actual F06 wheel. Timings and lease data are fixtures."""
import f06
import os
import torch
import json
import ctypes
import tempfile
from pathlib import Path
from types import SimpleNamespace

assert os.environ['CUDA_VISIBLE_DEVICES'] == os.environ['XPU_VISIBLE_DEVICES'] == ''
f06.activate()
assert f06.verify() == 147
from model_policy import (PolicyCache, local_passed as qualified, eligible, search, acceptable_task,
                          NoQualifiedPlan, official_score)
from model_search import batch_plan, candidate_specs, decision, measure_task, Trial
from precision_gate import check_public
from source_plans import pack_source, schedules, instantiate
from triton.experimental.graph_fusion import _model_inductor as ind

tol = dict(atol=.003, rtol=.003)
ref = torch.ones(5)
template = ref.half()
results = []


def test(label, condition):
    assert condition, label
    results.append(label)


def fails(fn, errors):
    try:
        fn()
    except errors:
        return True
    return False


def invalid(fn):
    try:
        return not qualified(fn())
    except (AssertionError, ValueError):
        return True


def proof(n):
    return check_public((ref + n).half(), ref, template, tol)


class Fixture:
    def __init__(self, name):
        self.name = name
        self.calls = 0

    def call(self, value):
        self.calls += 1
        if self.name == 'fault':
            raise ValueError('NoC timeout')
        if self.name == 'bad' or self.name == 'drift' and self.calls > 2:
            return value[:1].half()
        return (value + .2 if self.name == 'local_error' else value).half()

    def verify(self, value):
        return check_public(value, ref, template, tol)

    def validate(self, value):
        checks = {'forward': self.verify(self.call(value))}
        if self.name == 'tower':
            checks['auxiliary'] = dict(contract_passed=False)
        return checks


def run(names, cached=None, prior_order=None):
    log = []
    stats = {}

    def measure(fn):
        name = fn.__self__.name
        log.append(name)
        assert torch.equal(fn(ref), template) or name in ('drift', 'local_error')
        return [dict(slow=3., fast=2., drift=1., local_error=1.)[name]] * 3

    factories = {n: lambda n=n: Fixture(n) for n in names}
    winner = search(factories, ref, measure, stats, cached, prior_order)
    return winner.name, stats, log


def exercise():
    test('valid interval', qualified(proof(0)))
    test('old structural pass', not qualified(dict(proof(0), numerical_passed=False, passed=True)))
    test('contradictory row', not qualified(dict(proof(0), complete_outputs=[
        dict(passed=True, elements_outside_uncast_tolerance=1)])))
    test('ambiguous FP16 preimage', invalid(lambda: proof(.0059)))
    pre = ref + .0059
    test('observed valid store', qualified(check_public(pre.half(), ref, template, tol, before=pre)))
    x = torch.tensor([1.00601])
    test('stored value hides pre-store drift', invalid(lambda: check_public(
        x.half(), ref[:1], template[:1], tol, before=x)))
    z = torch.zeros(1)
    test('signed zero write', invalid(lambda: check_public(-z.half(), z, z.half(), tol, before=z)))
    test('nonfinite', invalid(lambda: proof(float('inf'))))
    test('wrong shape', invalid(lambda: check_public(template[:1], ref, template, tol)))
    for dtype in (torch.bool, torch.int32, torch.int64):
        i = ref.to(dtype)
        test('index ' + str(dtype), invalid(lambda: check_public((template, i), (ref, torch.zeros_like(i)),
                                                                (template, i), tol)))
    win, stats, log = run(['bad', 'slow', 'tower', 'fast'])
    test('contract before latency', win == 'fast' and set(log) == {'fast', 'slow'})
    test('local drift still competes', run(['slow', 'local_error'])[0] == 'local_error')
    test('diagnostic eligibility', eligible(proof(.2)) and not qualified(proof(.2)))
    test('four alternating rounds', len(log) == 8 and log[:4] == ['slow', 'fast', 'fast', 'slow'])
    test('all bad', fails(lambda: run(['bad', 'tower']), NoQualifiedPlan))
    test('device fault stops', fails(lambda: run(['fault', 'fast']), (ValueError, RuntimeError)))
    test('warm recheck', run(['fast', 'slow'], 'fast')[2] == [])
    win, stats, timed = run(['fast', 'bad'], 'bad')
    test('stale recipe', win == 'fast' and stats['cache_rejected'] == 'bad' and timed)
    win, stats, _ = run(['drift', 'slow'])
    test('post-timing drift', win == 'slow' and stats['attempts']['drift']['state'] == 'rejected_after_timing')
    win, stats, timed = run(['slow'], prior_order=['fast', 'slow'])
    test('next best without retiming', win == 'slow' and not timed and stats['reused_ranking'])
    test('exhausted ranking', fails(lambda: run(['slow'], prior_order=['fast']), NoQualifiedPlan))
    weights = batch_plan(dict(tasks=['Flickr30kT2IRetrieval'], batch_size=32),
                         ['forward', 'encode_texts', 'encode_images'])
    stub = SimpleNamespace(samples=dict(encode_texts='texts', encode_images='images'),
                           invoke=lambda entry, x: 1 if x == 'texts' else 3)
    mean, raw = measure_task(stub, weights, lambda fn, args, count: [fn(*args)*1e6]*count)
    test('dual tower weighting', mean == [(157 + 3*32) / 189] * 3 and raw['encode_images'] == [3.] * 3)
    test('unverified batch count', not batch_plan(dict(tasks=['Flickr30kT2IRetrieval'], batch_size=16),
                                                  ['encode_texts', 'encode_images']))
    entry = Trial.__new__(Trial)
    entry.mixed = entry.checking = True
    entry.templates = dict(forward=template)
    entry.reference = dict(forward=ref)
    entry.bindings = dict(forward=lambda x: x + .0059)
    entry.tolerance = tol
    test('verified mixed forward', qualified(entry.verify(entry.call(ref))))
    entry.task, entry.checking = True, False
    test('dynamic task shape', torch.equal(entry.call(ref[:2]), (ref[:2]+.0059).half()) and entry._pre is None)

    model = torch.nn.Module()
    model.hidden = torch.nn.ModuleList([torch.nn.Linear(4, 4) for _ in range(2)])
    model.head = torch.nn.Linear(4, 4)
    model.other = torch.nn.Linear(4, 4)
    for p in model.parameters():
        p.fill_(.5)
    model.other.weight.fill_(.19)
    adapter = SimpleNamespace(model=model.eval().requires_grad_(False))
    packed, meta = pack_source(adapter)
    test('structural candidates', meta['outside'] == ['head'] and len(meta['packed']) == 3)
    plans = schedules(meta)
    low = instantiate(packed, plans['packed_outer'])
    wide = instantiate(packed, plans['packed_wide'])
    test('independent arithmetic', low.model.head.half_math and not wide.model.head.half_math
         and not low.model.hidden[0].half_math and type(model.head) is torch.nn.Linear)
    test('non-exact weight retained', low.model.other.weight.dtype == torch.float32)
    model.other.weight = model.head.weight
    test('tied weight excluded', pack_source(adapter)[0] is None)
    test('fp32 no mixed', all(x['precision'] == 'original' for x in candidate_specs('float32', {}, ind)))
    specs = list(candidate_specs('float16', plans, ind))
    test('candidate ids unique', len({x['id'] for x in specs}) == len(specs))
    # Instantiate actual v26 wrappers. No dispatch or emulated P800 launch.
    adapter = SimpleNamespace(forward=lambda x: x * 2)
    counter = ctypes.CFUNCTYPE(ctypes.c_uint64)(lambda: 0)
    for dtype, choices in [('float16', specs), ('float32', list(candidate_specs('float32', {}, ind)))]:
        for spec in choices:
            wrapper = Trial(spec, adapter, [], {'forward': (template, ref, ref)},
                            dict(dtype=dtype), SimpleNamespace(pr32_count=counter),
                            {'forward': 320}, tol, len(choices))
            assert callable(wrapper.bindings['forward'])
        test('construct ' + str(len(choices)) + ' ' + dtype + ' bindings', True)
    task = dict(completed=True, matched=True, public=True, bound=True, calls=3,
                covered=3, batches_complete=True, no_errors=True, score=.96, baseline=1.)
    test('one-sided inclusive floor', all(acceptable_task(dict(task, score=n))
         for n in (.95, .96, 1., 1.05, 1.3)) and not any(acceptable_task(dict(task, score=n))
         for n in (.9499999, 0, float('nan'), None)))
    test('missing score or baseline', official_score(.8, None)['passed'] is None and
         official_score(.8, 0)['passed'] is None and official_score(None, .9)['passed'] is None)
    test('real x-bench boundaries', official_score(.925, .9252)['passed'] and
         official_score(.87894, .9252)['passed'] and not official_score(.878939, .9252)['passed'])
    test('no partial jobs', not any(acceptable_task(dict(task, **{k: False})) for k in task))
    with tempfile.TemporaryDirectory() as tmp:
        identity = dict(revision='one', checkpoint='a', precision='half', input='b',
                        software='c', device='d', tolerances=tol)
        c = PolicyCache(tmp, identity, ['slow', 'fast'])
        test('cold start', c.lookup() is None)
        test('version and input isolation', all(PolicyCache(tmp, dict(identity, **{k: None}),
             ['slow', 'fast']).key != c.key for k in identity))
        job = Path(tmp) / 'fixture'
        job.mkdir()
        def put(path, obj):
            (job / (path + '.json')).write_text(json.dumps(obj))
        trial = SimpleNamespace(plan={'id': 'fast'}, proof=SimpleNamespace(
            batches=[dict(inside=2, failed=0)] * 3))
        rec = dict(calls={'forward': {'batches': 3}}, matches_archived_input=True,
                   public_finite=True, public_contract=True, tensor_diagnostic=True,
                   bound_contract=True, bound_tensor_diagnostic=True, task_calls=3,
                   covered_batches=3, a100=1.)
        result = dict(status='Success', main_score=.96, datasets=['fixture'])
        data = decision(c, trial, dict(forward=3), rec, result, job)
        test('task provenance', data['task'] == task)
        test('diagnostic failure does not block reuse', data == decision(c, trial, dict(forward=3),
             dict(rec, tensor_diagnostic=False, bound_tensor_diagnostic=False), result, job))
        test('fast but below floor rejected', decision(c, trial, dict(forward=3),
             rec, dict(result, main_score=.94), job) is None)
        test('coverage separate from x-bench', official_score(.96, 1.)['passed'] and
             decision(c, trial, dict(forward=3), dict(rec, covered_batches=2), result, job) is None)
        test('incomplete launches', decision(c, trial, dict(forward=4), rec, result, job) is None)
        test('no invalid save', fails(lambda: c.save(dict(data, task=dict(task, covered=1))), ValueError))
        c.save(data)
        test('unsealed job', c.lookup() is None)
        put('execution', dict(phase='done', policy='fast', model_policy=data, a100=1.,
                              xbench=official_score(.96, 1.), task_calls=3, covered_batches=3,
                              task_triton_launches=6))
        put('eval', result)
        put('sealed', dict(name=job.name, archive='fixture', rc=0))
        put('completion', dict(rc=0, binary_count=1))
        put('lease', dict(host=0, card=1))
        put('release', dict(host=0, card=1, closed=True))
        for n in ('native-health', 'native-health-after'):
            put(n, {'rc': 0, 'health-progress.json': {'state': 'passed'}})
        for n in ('before', 'pre-run', 'post-run', 'after'):
            put(n, dict(lease=True, native=[], physical_card=1, checks=dict(idle=True)))
        test('verified warm hit', c.lookup() == 'fast')
        put('eval', dict(result, main_score=.8))
        test('mismatched task result', c.lookup() is None)
        put('eval', result)
        put('native-health-after', dict(rc=1))
        test('failed post-check', c.lookup() is None)
        put('native-health-after', {'rc': 0, 'health-progress.json': {'state': 'passed'}})
        assert c.lookup() == 'fast'
        c.invalidate()
        test('revoked result skipped', c.lookup() is None and c.status == 'revoked')
        c.file.write_text('{')
        test('partial record rejected', c.lookup() is None)
    print(json.dumps(dict(version=f06.__version__, tests=results, count=len(results), cpu_only=True,
                          timing='deterministic test fixture', fp16_plans=len(specs))))


with torch.no_grad():
    exercise()
