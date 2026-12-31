"""CPU Dynamo and packed projection checks on an independently staged build13 bundle."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
from unittest.mock import patch

import torch
from torch import nn
from torch.utils._python_dispatch import TorchDispatchMode

import fx_work_release
import tier_release


class Mixed(nn.Module):
    def __init__(self):
        super().__init__()
        self.sites = nn.ModuleList(nn.ModuleList(nn.Linear(64, n) for n in (64, 64, 32)) for _ in range(6))

    def forward(self, x):
        exposed = []
        for a, b, c in self.sites:
            p, q, r = a(x), b(x), c(x)
            x = p + q
            exposed.append(r)
        return x, tuple(exposed)


class Copies(TorchDispatchMode):
    def __init__(self):
        super().__init__()
        self.count = self.nbytes = 0

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        out = func(*args, **(kwargs or {}))
        if func == torch.ops.aten.clone.default:
            self.count += 1
            self.nbytes += out.numel() * out.element_size()
        return out


def guards():
    from f06_fx_work import projection, weak_sites, reject
    from joint_cuts import reads_only

    # Use real FX use-lists including an escaped view, an unsafe flatten and
    # a write. All must keep their independent result allocation.
    graph = torch.fx.Graph()
    x = graph.placeholder('x')
    x.meta['val'] = torch.empty(3, 64)
    nodes = []
    for i in range(4):
        w = graph.placeholder('weight' + str(i))
        w.meta['val'] = torch.empty(16, 64)
        nodes.append(graph.call_function(torch.nn.functional.linear, (x, w)))
    fresh = graph.call_function(torch.add, (nodes[0], 1.))
    flatten = graph.call_method('view', (nodes[1], -1))
    add = graph.call_function(torch.add, (flatten, 2.))
    mutated = graph.call_method('add_', (nodes[2], 1.))
    public = graph.call_method('transpose', (nodes[3], 0, 1))
    graph.output((fresh, add, mutated, public))
    site = projection(nodes, True, reads_only)
    assert site['views'] == (True, False, False, False)
    assert weak_sites({'0': site}) == 0  # Even dense packing saves reads for this geometry.
    del x.meta['val']
    assert projection(nodes, True, reads_only) is None
    sp = NS(families={'delegate': 16}, direct=8, borrow=4)
    assert reject(1, sp, 1, {}, {1: 0})['reference'] == '0x0'
    assert reject(1, sp, 1, {}, {1: -.1}) is None
    assert reject(3, sp, 1, {}, {3: 0}) is None
    assert reject(3, sp, 1, {2: 1}, {2: 0, 3: .1})['reference'] == '0x2'
    for mask in (5, 9, 17):
        assert reject(mask, sp, 1, {}, {}) is None


def exercise(dtype):
    from joint_cuts import CutProgram
    from joint_graph import selection
    from joint_ft import JointSession
    import ft_runtime
    import tier_search

    net = Mixed().eval().to(dtype)
    # Packing changes GEMM width. Compare that existing rounding difference
    # separately from the exact equality required of the storage rewrite.
    eps = .0003 if dtype == torch.float32 else .003
    peak = 0.
    xs = [torch.randn(b, m, 64, dtype=dtype) for b, m in ((3, 39), (4, 47), (2, 22))]
    captures, operands = [], []
    def lower(gm, examples):
        with patch.dict(os.environ, F06_THREE_STAGE='0'):
            old = CutProgram(gm, examples, [], cpu=True)
            assert not old.space.borrow and 'fx_work' not in old.record
        program = CutProgram(gm, examples, [], cpu=True)
        assert program.signature != old.signature
        captures.append(program)
        def execute(*args):
            operands[:] = args
            return program(*args)
        return execute

    compiled = torch.compile(net, backend=lower, fullgraph=True, dynamic=True)
    def run(x, policy):
        token = selection.set(policy)
        try:
            return compiled(x)
        finally:
            selection.reset(token)

    def vendor(kind, x, w, b):
        return ft_runtime.native(kind, x, w, b)

    run(xs[0], 'probe')
    program, = captures
    assert json.loads(json.dumps(program.record))['fx_work']
    dense = program.space.families['parallel']
    borrowed = dense | program.space.borrow
    groups = dense.bit_count()
    assert groups >= 5 and dense != borrowed
    for site in program.fx_work.values():
        assert site['views'] == (True, True, False)
        assert site['matmul_flops_per_row'] == 2 * 64 * 160
        assert site['saved_flops_per_row'] == 0
        assert site['avoided_storage_per_row'] == 128 * xs[0].element_size()
    samples = []
    for x in xs:
        reference = run(x, (program.signature, dense))
        result = run(x, (program.signature, borrowed))
        # Dispatch modes can bypass Dynamo. Inspect the exact compiled FX
        # modules directly after the packed weights have been materialized.
        with Copies() as before:
            program.cache[dense](*operands)
        with Copies() as after:
            program.cache[borrowed](*operands)
        torch.testing.assert_close(result, reference, rtol=0, atol=0, check_stride=True)
        for a, b in zip((result[0], *result[1]), (reference[0], *reference[1])):
            assert torch.equal(a.view(torch.uint8), b.view(torch.uint8))
        expected = net(x)
        torch.testing.assert_close(reference, expected, rtol=eps, atol=eps, check_stride=True)
        for ref, out in zip((expected[0], *expected[1]), (reference[0], *reference[1])):
            peak = max(peak, (ref.float() - out.float()).abs().max().item())
        assert all(r.is_contiguous() and r.untyped_storage().nbytes() == r.numel() * r.element_size()
                   for r in result[1])
        assert before.count - after.count == 2 * groups, (before.count, after.count, groups)
        assert before.nbytes - after.nbytes == groups * 2 * x.numel() * x.element_size()
        samples.append(dict(shape=list(x.shape), dense_bytes=before.nbytes, mixed_bytes=after.nbytes))
    assert program.record['sites'][hex(borrowed)]['changed']['elided_clones'] == 2 * groups
    ledger = dict(counts={'x': len(xs)}, trials={})
    task = NS(m=dict(dtype=str(dtype).split('.')[-1]), trace=[dict(group='x', shape=x.shape[:2]) for x in xs])
    def measure(mask):
        for x in xs:
            actual = run(x, (program.signature, mask))
            torch.testing.assert_close(actual, net(x), rtol=eps, atol=eps, check_stride=True)
        ledger['trials'][hex(mask)] = dict(attempt=hex(mask))
        return 1  # Synthetic control flow only.
    with ft_runtime.session({}, factory=JointSession) as session, patch.object(session, 'product', vendor):
        order, _ = tier_search.admit(task, {'x': program}, ['x'], ledger, measure)
    assert len(captures) == 1 and dense in order and borrowed in order
    log = ledger['tiered']
    assert log['tested'] == len(order) == len(ledger['trials'])
    assert set(log['fx_pruned']).isdisjoint(program.record['policies'])
    assert set(log['fx_pruned']).isdisjoint(ledger['trials'])
    assert log['proposals'][hex(borrowed)]['launches_saved'] == groups
    assert log['proposals'][hex(dense)]['launches_saved'] == -groups
    assert log['proposals'][hex(borrowed)]['split_copy_proxy'] * 5 == log['proposals'][hex(dense)]['split_copy_proxy']
    print(json.dumps(dict(dtype=str(dtype), groups=groups, clones_saved=groups*2, trials=len(order),
                          skipped=log['fx_pruned'], max_dense_vs_eager=peak, copies=samples)))
    torch._dynamo.reset()
    return len(log['fx_pruned'])


def main(payload):
    assert not torch.cuda.is_initialized()
    torch.manual_seed(9701)
    torch.set_num_threads(1)
    base = {p.name: p.read_text() for p in payload.glob('*.py')}
    legacy = tier_release.build(base)
    new = fx_work_release.build(base)
    assert tier_release.build(base) == legacy
    assert {n for n in new if new[n] != legacy.get(n)} == {
        'joint_cuts.py', 'tier_cost.py', 'vendor_projections.py', 'tier_search.py', 'f06_fx_work.py'}
    with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, F06_THREE_STAGE='1'), torch.no_grad():
        sys.path.insert(0, temp)
        for name, text in new.items():
            compile(text, name, 'exec')
            (Path(temp) / name).write_text(text)
        import tier_search
        assert tier_search.identity()['fx_work']
        guards()
        assert sum(exercise(dtype) for dtype in (torch.float32, torch.float16)) > 0
    assert not torch.cuda.is_initialized()
    print('PASS FX filtering, storage, metadata fallback, signatures, dynamic CPU outputs and strides')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('payload', type=Path)
    main(parser.parse_args().payload)
