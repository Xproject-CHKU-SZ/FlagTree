"""Exercise the released runner with CPU tensors and CUDA FakeTensor metadata."""
from types import SimpleNamespace
from unittest.mock import patch
import operator
import torch
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
from reunion_routes import sum_variant, widen_means, SUMS, FP32_SUMS
from reunion_timing import complete_block, recheck, graph_timing
from bucket_policy import executed


def graph(n, width, dtype, *, dense=False, explicit=False, share=False, axis=1):
    g = torch.fx.Graph()
    data, mask = g.placeholder('data'), g.placeholder('mask')
    mode = FakeTensorMode()
    shape = (3, n, width)
    raw = torch.empty(shape if dense else (3, n, 1), device='meta', dtype=torch.long)
    mask.meta['example_value'] = FakeTensor(mode, raw.expand(shape), torch.device('cuda:0'))
    cast = g.call_method('to', (mask, dtype))
    prod = g.call_function(operator.mul, (data, cast))
    options = {'dtype': dtype} if explicit else {}
    top = g.call_function(torch.sum, (prod, axis), options)
    bot = g.call_method('sum', (cast, axis))
    floor = g.call_function(torch.clamp, (bot,), {'min': .001})
    out = g.call_function(operator.truediv, (top, floor))
    for node in (data, cast, prod, top, bot, floor, out):
        value = torch.empty(shape if node in (data, cast, prod) else (3, width), device='meta', dtype=dtype)
        node.meta['example_value'] = FakeTensor(mode, value, torch.device('cuda:0'))
    g.output((out, top) if share else out)
    return torch.fx.GraphModule({}, g)


def check():
    tests = widened = 0
    for n, width in [(23, 17), (90, 5), (189, 48)]:
        for dtype in (torch.float32, torch.float16, torch.bfloat16):
            gm = graph(n, width, dtype)
            before = gm.code
            value = (torch.arange(3*n*width).reshape(3,n,width) % 11 - 6).to(dtype)
            raw = torch.arange(3*n).view(3,n,1) % 3
            raw[0].zero_()
            mask = raw.expand_as(value)
            expected = gm(value, mask)
            variant, info = sum_variant(gm)
            assert len(info) == 1 and variant.code.count('precision_native_') >= 2
            assert gm.code == before and torch.equal(expected, variant(value, mask))
            changes = widen_means(variant, info)
            assert bool(changes) == (dtype != torch.float32)
            if changes:
                val = (value*mask.to(dtype)).sum(1, dtype=torch.float32)
                den = raw.to(dtype).sum(1, dtype=torch.float32)
                ref = (val/den.clamp_min(.001)).to(dtype)
                assert torch.equal(variant(value, mask), ref)
                widened += 1
            tests += 1
    for gm in (graph(131, 9, torch.float16, dense=True), graph(131, 9, torch.float16, axis=2),
               graph(32, 13, torch.float16)):
        assert sum_variant(gm) == (None, [])
    for kwargs in ({'explicit':True}, {'share':True}):
        variant, info = sum_variant(graph(137, 5, torch.float16, **kwargs))
        assert info and not widen_means(variant, info)
    for name in (SUMS, FP32_SUMS):
        row = dict(route=name, applied=name, calls=1, graph_count=1, bucket=[3,21], inside=0)
        assert not executed(row) and executed(dict(row, sum_frames=[1]))
    # Verify both alternatives share one capture, without sharing its selected function.
    from triton.experimental.graph_fusion import _resource_benchmark as bench, _model, _model_inductor
    from reunion_routes import Masked, _use_sums
    calls = []
    def lower(**kwargs):
        def capture(gm, inputs):
            calls.append(gm.code)
            return gm.forward
        return capture
    def compile_one(model, **kw):
        factory = _model_inductor.inductor_backend(audit=[])
        return factory(graph(189, 48, torch.bfloat16), [value, mask])
    bank = Masked({})
    with patch.object(_model_inductor, 'inductor_backend', lower), patch.object(_model, 'compile_model', compile_one):
        bound = bank.compile('run', torch.nn.Identity())
    assert len(calls) == 3 and len(set(calls)) == 3
    for route, target in ((SUMS, expected), (FP32_SUMS, ref), ('bucket14', expected)):
        token = _use_sums.set(route)
        try:
            assert torch.equal(bound(value, mask), target)
        finally:
            _use_sums.reset(token)
    assert bank.sum_frames['run',1] == 2 and bank.count['run','calls'] == 3
    history = []
    def timer(functions, inputs, **options):
        # A stable first block in the wrong state, no within-block variance.
        return {k: [100 if k == 'a' else (130 if options['seed'] == 719 else 77)] * 32 for k in functions}
    with patch.object(bench, 'paired_end_to_end', timer), graph_timing(history):
        got = bench.paired_end_to_end(dict(a=None, b=None), (), seed=719, count=32, warmup=5)
    assert len(history[0]) == 3 and got['b'] == [77]*32 and history[0][1]['order'] == ['b', 'a']
    for x in [float('inf'), float('nan'), 0, -1]:
        try:
            recheck(lambda *_a, **_k: {'a':[x]*2}, {'a':None}, (), [], count=2)
        except RuntimeError:
            continue
        raise AssertionError('invalid timer not rejected')
    runs = []
    task = SimpleNamespace(write=lambda *a:None)
    def measure(label, routes):
        second = getattr(task, 'reverse_pairs', False)
        runs.append(second)
        return dict(rows=[dict(ns=t, vendor_ns=100, instrumented=False, group='g', digest=i,
                               route=SUMS) for i,t in enumerate([81]*8 if second else [81]*7+[360])])
    task.measure = measure
    evidence, label, audit = complete_block(task,'original', {}, lambda:None)
    assert runs == [False, True] and label == 'original-reverse' and not task.reverse_pairs
    assert not audit['remaining'] and audit['reasons'] and sum(x['ns'] for x in evidence['rows']) == 648
    assert runs == [False, True]
    assert not _use_sums.get()
    return dict(native=tests, fp32=widened, negative=5, invalid=4,
                timing_blocks=3, task_blocks=2, bindings=len(calls))
