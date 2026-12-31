"""Run the real selector on synthetic CPU graphs in an isolated F06 runner."""
import json
import os
from unittest.mock import patch


def check_task_selector():
    import torch
    from bucket_task import _attach, compile_for_task, _diagnose
    from triton.experimental.graph_fusion import _model_inductor as engine, _model
    assert os.environ['XPU_VISIBLE_DEVICES'] == os.environ['CUDA_VISIBLE_DEVICES'] == ''
    controls = []

    def build(funcs, graph=None, examples=(), writable=False):
        record = dict(state='compiled', candidate_regions={k: [] for k in funcs},
                      backend='inductor_whole_graph', p800_inputs=True, rejected=[])
        if writable:
            record['calibration_writable_inputs'] = [0]
        return engine._SelectGraph(funcs, lambda t: (t.clone(),),
            dict(atol=0.0003, rtol=0.0003), record)

    def run(funcs, **kwargs):
        notes = []
        selector = _attach(lambda a, b: build(funcs, **kwargs), notes, None, ())
        with torch.no_grad(), patch.object(torch.cuda, 'synchronize'):
            a = torch.ones(4)
            v = selector(a)
            again = selector(a)
            assert torch.equal(v[0], again[0])
        return selector.record, notes

    exact = lambda x: (x.clone(),)
    drift = lambda x: [x + 0.001]
    r, notes = run(dict(good=exact, fast=drift))
    assert not notes and r['state'] == 'selected' and r['route'] == 'good'
    controls.append('strict winner')
    r, notes = run(dict(a=drift, b=drift, broken=lambda x: (x * float('nan'),)))
    assert len(notes) == 1 and r['state'] == 'pending_task_score' and len(r['rejected']) == 3
    assert set(notes[0]['median_us']) == {'a'} and not notes[0]['persistent_cache']
    assert notes[0]['diagnostics']['a']['outputs'][0]['elements_outside_uncast_tolerance'] == 4
    assert not notes[0]['diagnostics']['a']['numerical_passed']
    assert not notes[0]['diagnostics']['broken']['contract_passed']
    controls.append('numeric rejected, provisional only')
    for name, fn in [('shape', lambda t: (t[:2],)), ('storage', lambda t: (t.half() + 1,)),
                     ('nonfinite', lambda t: (t * float('nan'),)),
                     ('structure', lambda t: (t, t)), ('writable', drift)]:
        try:
            run(dict(candidate=fn), writable=name == 'writable')
        except RuntimeError as exc:
            assert str(exc).startswith('No whole-graph candidate passed '), exc
        else:
            raise AssertionError(name)
        controls.append(name)
    a = torch.ones(2)
    for name, value, expected in [('alias', a, a.clone()+.1), ('integer', a.long(), (a+1).long()),
                                  ('boolean', a.bool(), ~a.bool())]:
        try:
            _diagnose(value, expected, expected, (a,), dict(atol=.003, rtol=.003), True)
        except (AssertionError, ValueError):
            controls.append(name)
        else:
            raise AssertionError(name)
    d = _diagnose((a + .04).half(), a, a.half(), (), dict(atol=.003, rtol=.003), True)
    assert d['contract_passed'] and not d['numerical_passed']
    controls.append('FP16 diagnostic')
    with torch.no_grad(), patch.object(torch.cuda, 'synchronize'), \
            patch.object(_model, 'enable_vendor_capture', return_value='disabled'), \
            patch.object(engine, 'inductor_backend', return_value=lambda gm, x: build(dict(a=drift))) as original:
        class Identity(torch.nn.Module):
            def forward(self, x):
                return x.clone()
        notes = []
        compiled = compile_for_task(notes, Identity().eval(), tolerance=dict(atol=.0003, rtol=.0003))
        assert engine.inductor_backend is original
        a = torch.ones(2)
        assert torch.equal(compiled(a), a + .001) and len(notes) == 1
        assert torch.equal(compiled(a + 1), a + 1 + .001) and len(notes) == 1
        assert engine.inductor_backend is original
        controls.append('guard reuse')
    return controls
