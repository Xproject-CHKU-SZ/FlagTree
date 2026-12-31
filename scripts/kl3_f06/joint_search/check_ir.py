"""CPU regressions for the F06 Inductor scheduler and the build13 overlay."""
import argparse
import ast
import contextlib
import hashlib
import itertools
import json
import os
import random
import sys
import time
from types import SimpleNamespace as NS
from unittest.mock import patch

from scripts.log_archive import LogPath as Path
import f06_ir_route as route
import f06_ir_scheduler as sched
from f06_ir_plan import Edge, Kernel, Rates, saving, select
import ir_release


def match():
    assert select([Edge(1, 2, 10), Edge(0, 1, 8), Edge(2, 3, 8), Edge(0, 3, -1)])[0] == [1, 2]
    assert select([Edge(0, 1, 0), Edge(1, 2, -1)])[0] == []
    rng = random.Random(19)
    for _ in range(100):
        pool = list(itertools.combinations(range(8), 2))
        edges = [Edge(i, j, rng.randrange(-2, 10)) for i, j in rng.sample(pool, 10)]
        valid = [sum(e.gain for e in subset) for n in range(5)
                 for subset in itertools.combinations(edges, n)
                 if len({x for e in subset for x in (e.left, e.right)}) == n * 2]
        chosen, _ = select(edges)
        assert sum(edges[i].gain for i in chosen) == max(valid)
    big = [Edge(i, i+1, 1.) for i in range(199)]
    result, counts = select(big)
    assert len(result) == 100 and counts['bounded'] == 1
    assert len({x for i in result for x in (big[i].left, big[i].right)}) == 200
    assert select(big, 1.)[0] == []
    rates = Rates(1, 10, 100)
    assert saving(Kernel(100, 40), Kernel(200, 50), 40, 0, rates) == 5
    assert saving(Kernel(100, 40), Kernel(200, 50), 40, 60, rates) == -1
    a = NS(reads={'x': 16, 'y': 16}, writes={'temp': 32}, read_deps={'x': {0}, 'y': {0}})
    b = NS(reads={'x': 16, 'temp': 32}, read_deps={'x': {1}, 'temp': {0}})
    assert sched.traffic(a, b, set(), {'y'}) == (0, 16)
    assert sched.traffic(a, b, {'temp'}, set()) == (64, 0)
    b.read_deps['x'] = {0}
    assert sched.traffic(a, b, set(), set()) == (16, 0)
    print('Exact matching vs exhaustive enumeration x100, bounded path, cost and lifetime checks passed')


def payload(root):
    job = json.loads((root/'job.json').read_bytes())
    before = {}
    for name, digest in job['files'].items():
        if name.endswith('.py'):
            raw = (root/name).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == digest, name
            before[name] = raw.decode()
    frozen = dict(before)
    result = ir_release.build(before)
    assert result == ir_release.build(before) and before == frozen
    assert {n for n in result if before.get(n) != result[n]} == set(ir_release.EDIT + ir_release.ADD)
    for bad in [result, dict(before, **{'reunion.py': before['reunion.py'].replace('covers(task, groups)', 'stale()')})]:
        try:
            ir_release.build(bad)
        except ValueError:
            continue
        raise AssertionError('Unexpected input admitted')
    for mode, expected in [('0', None), ('1', route.PLANNED), ('native', route.CONTROL)]:
        with patch.dict(os.environ, F06_INDUCTOR_IR=mode, F06_THREE_STAGE='0'):
            assert route.configured() == expected
    with patch.dict(os.environ, F06_INDUCTOR_IR='1', F06_THREE_STAGE='1'):
        try:
            route.configured()
        except ValueError:
            pass
        else:
            raise AssertionError('Conflicting experiments')
    print('Checked', len(before), 'source hashes, guarded overlay, independent cache identity and flags')
    return result


def deployment(sources):
    """Run the actual ScheduleBank/qualification path without a device session."""
    import torch
    from torch._inductor.compile_fx import compile_fx

    def core(x):
        return torch.tanh(x + 1), torch.cos(x) * 2

    def declarations(file, *names):
        tree = ast.parse(sources[file])
        tree.body = [d for d in tree.body if getattr(d, 'name', None) in names]
        assert len(tree.body) == len(names)
        exec(compile(tree, file, 'exec'), env)

    class Bank:
        def prepare(self, entry, name, compiler, fullgraph):
            assert fullgraph
            self.stats[entry+'|'+name] = dict(audit=[], notes={})
            return {'forward': torch.compile(core, backend=compiler, fullgraph=True, dynamic=True)}, None, {}

        def run(self, entry, values, name, **kwargs):
            event = dict(entry=entry, route=name or 'vendor', shape=values.shape, calls=1, inside=0, tuning=0,
                         builds=int((entry,name) not in self.routines))
            if name is None:
                return core(values), event
            funcs, _, _ = self.prepare(entry, name)
            return funcs['forward'](values), event

    def lower(name, state, tol, audit, notes):
        assert name == 'inductor_native'
        audit.append(dict(route=name))
        return compile_fx

    def compare(out, ref, eager, tol):
        torch.testing.assert_close(out, ref)
        return {'contract_passed': True}

    env = dict(WholeBank=Bank, Bank=Bank, projection_scope=contextlib.nullcontext,
               ROW_ROUTES=('symbolic/row_inductor', 'symbolic/row_direct'), lower=lower,
               VENDOR='vendor', group=lambda e,s: e + '/' + str(s[0]), time=time,
               nullcontext=contextlib.nullcontext, check_public=compare, valid=lambda a,b: True)
    declarations('schedule_competition.py', 'key_for', 'ScheduleBank')
    declarations('reunion_routes.py', 'probe_symbolic')
    declarations('bucket_policy.py', 'executed')
    declarations('legacy_routes.py', 'validate', 'warm')
    bank = env['ScheduleBank']()
    bank.stats, bank.routines, bank.report, bank.hot = {}, {}, {}, {}
    bank.tol, bank.state = 0.0003, {'dtype': 'float32'}
    xs = [torch.randn(n, 32) for n in (7, 23, 45)]
    records = {}
    task = NS(bank=bank, warm_inputs=[('forward', x.shape, (None,x)) for x in xs],
              phase=lambda *_: None, write=records.__setitem__, data={'native_fp32_adapter':NS(forward=core)})
    def propagate(exc):
        raise exc
    modules = {key:NS(**env) for key in ('legacy_routes','reunion_routes','schedule_competition')}
    modules['length_runner'] = NS(reject_or_raise=propagate)
    torch._dynamo.reset()
    with patch.dict(sys.modules, modules), patch.object(route, 'rates', return_value=Rates()), \
            patch.dict(os.environ, F06_INDUCTOR_IR='1', F06_THREE_STAGE='0'):
        result = route.offers(task, lambda: None, route.PLANNED)
    assert len(result[route.PLANNED]) == 3
    a, = records['inductor-ir.json']['graphs']['forward']
    assert a['mode'] == 'plan' and a['rounds'][0]['priced'] == 1
    assert len(bank.stats['forward|' + route.PLANNED]['schedule_builds']) == 1
    print('Guarded ScheduleBank + native compile_fx on CPU passed across 3 shapes and 3 warm calls')


def run():
    import torch
    from torch._inductor import config
    from torch._inductor.scheduler import Scheduler
    from torch._inductor.compile_fx import compile_fx
    print('Torch', torch.__version__)
    torch.set_num_threads(1)
    torch.manual_seed(42)
    original = (config._pre_fusion_custom_pass, config._post_fusion_custom_pass, Scheduler.get_possible_fusions)

    def four(x):
        return torch.sin(x), torch.cos(x), torch.relu(x), torch.tanh(x)

    x = torch.randn(64, 64)
    for mode, gate, expected in [('native', 0, 2), ('1', 0, 2), ('1', 1e6, 4)]:
        torch._dynamo.reset()
        checked = []
        def pre(nodes):
            checked.append('pre')
            return nodes
        def post(nodes):
            checked.append('post')
            return nodes
        stats = {}
        with patch.dict(os.environ, F06_INDUCTOR_IR=mode, F06_THREE_STAGE='0'), \
                patch.object(route, 'rates', return_value=Rates(min_gain_us=gate)), \
                config.patch(max_fusion_size=2, _pre_fusion_custom_pass=pre, _post_fusion_custom_pass=post):
            def lower(gm, example):
                return route.compile_entry(route.configured(), stats, compile_fx, gm, example)
            fn = torch.compile(four, backend=lower, fullgraph=True)
            torch.testing.assert_close(fn(x), four(x))
        item, = stats['ir']
        assert checked == ['pre', 'post'] and item['before'] == 4 and item['after'] == expected, item
        assert item['rounds'][0]['native'] == 6
        if mode == '1':
            assert item['rounds'][0]['priced'] == 6
        print(mode, 'minimum', gate, 'groups', item['after'], 'inputs validated')

    def mixed(a, w):
        # A view, a retained public intermediate, mixed pointwise and
        # reduction work, and an actual external call.
        z = torch.mm(a, w)
        p = z.sin()
        return p, p[:, ::2], p.cos() + z, (p + z).sum(-1), z > 0

    audit = []
    fn = torch.compile(mixed, backend=sched.backend(audit, strict=True), dynamic=True, fullgraph=True)
    for n in (7, 19, 31, 7):
        a = torch.randn(n, 48)
        w = torch.randn(48, 32)
        out = fn(a, w)
        torch.testing.assert_close(out, mixed(a, w))
        assert out[0].data_ptr() == out[1].data_ptr() and out[1].stride() == (32, 2)
    assert len(audit) == 1 and audit[0]['after'] and audit[0]['rounds'], audit
    print('Dynamic CPU matmul, public view, boolean and reduction, one compile:', audit[0]['group_sizes'])
    try:
        with sched.scheduling([]):
            raise RuntimeError('simulated compiler error')
    except RuntimeError as err:
        assert str(err) == 'simulated compiler error'
    assert original == (config._pre_fusion_custom_pass, config._post_fusion_custom_pass,
                        Scheduler.get_possible_fusions)
    from torch._inductor.virtualized import V
    from torch._functorch import config as aot
    cache = (config.fx_graph_cache, aot.enable_autograd_cache)
    # Simulate a scheduler that aborts before calling the post-fusion hook.
    scheduler = Scheduler.__new__(Scheduler)
    scheduler.get_possible_fusions = object()
    with V.set_graph_handler(NS(scheduler=scheduler)):
        prev = V.graph.scheduler.get_possible_fusions
        try:
            with sched.scheduling([]):
                config._pre_fusion_custom_pass([])
                assert V.graph.scheduler.get_possible_fusions is not prev
                assert not config.fx_graph_cache and not aot.enable_autograd_cache
                raise RuntimeError('abort scheduling')
        except RuntimeError as err:
            assert str(err) == 'abort scheduling'
        assert V.graph.scheduler.get_possible_fusions is prev
    assert cache == (config.fx_graph_cache, aot.enable_autograd_cache)
    assert original == (config._pre_fusion_custom_pass, config._post_fusion_custom_pass,
                        Scheduler.get_possible_fusions)
    print('Prior passes, instance methods and cache flags restored after abort')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('payload', type=Path)
    args = parser.parse_args()
    match()
    sources = payload(args.payload)
    run()
    deployment(sources)
