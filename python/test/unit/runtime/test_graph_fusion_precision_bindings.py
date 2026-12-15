"""Local precision choices must preserve actual use of state and sharing."""
import copy

import pytest
import torch

from triton.experimental.graph_fusion._local_precision import LocalPrecisionSpace, _state


class _Weight(torch.nn.Module):

    def __init__(self, weight):
        super().__init__()
        self.weight = weight

    def forward(self, x):
        return x * self.weight


class _Branch(torch.nn.Module):

    def __init__(self, scenario):
        super().__init__()
        self.scenario = scenario
        w = torch.nn.Parameter(torch.tensor([0.1, 1.25, -0.2, -0.75]))
        self.entry = _Weight(w)
        if scenario == 'shared_child':
            self.out = self.entry
        elif scenario == 'tied':
            self.out = _Weight(w)
        elif scenario == 'direct':
            self.position = torch.nn.Embedding(2, 2)
        elif scenario == 'branch':
            self.anchor = _Weight(torch.nn.Parameter(-w.detach().clone()))
            self.positive = _Weight(torch.nn.Parameter(2 * w.detach()))

    def forward(self, x, key=None):
        x = self.entry(x)
        if self.scenario == 'direct':
            return x + self.position.weight.reshape(1, 4)
        if self.scenario == 'branch':
            if key == 'anchor':
                return self.anchor(x)
            if key == 'positive':
                return self.positive(x)
            return x
        return self.out(x)


def _space(master, native, dtype, x, keys, record, source=None):
    return LocalPrecisionSpace(native, source_tensors=_state(master) if source is None else source,
                               prepare=lambda t, key: ((t.to(dtype), key), {}),
                               source_prepare=lambda t, key: ((t, key), {}),
                               validation_inputs=[((x, k), {}) for k in keys],
                               record=record, granularity='operator')


def check_binding(scenario, dtype, device):
    torch.manual_seed(7)
    master = _Branch(scenario).eval().requires_grad_(False).to(device)
    native = copy.deepcopy(master).to(dtype)
    x = torch.tensor([[1.125, 2., -3., 4.25]], device=device)
    record = {}
    space = _space(master, native, dtype, x, [None], record)
    assert record['zero_promotion_bitwise_equal']
    if scenario in ('shared_child', 'tied'):
        assert space.close_selected(['entry']) == set(space.groups)
        assert space.remove_regions(set(space.groups), {'entry'}) == set()
        assert native.entry.weight is native.out.weight
    if scenario == 'direct':
        assert record['direct_state_regions'] == ['position']
        assert space.groups['position']['kind'] == 'state'
    if scenario == 'branch':
        assert set(record['inactive_regions']) == {'anchor', 'positive'}
        assert set(space.groups) == {'entry'}
        with pytest.raises(ValueError, match='Undiscovered precision region'):
            space.build({'anchor'})
    before = space.build(())
    after = space.build(space.groups)
    if scenario in ('shared_child', 'tied'):
        assert after.entry.region.weight is after.out.region.weight
        assert after.entry.region.weight is master.entry.weight
        assert before.entry.region.weight is native.entry.weight
        assert (after.entry is after.out) == (scenario == 'shared_child')
    if scenario == 'direct':
        assert after.position.weight is master.position.weight
    if scenario == 'branch':
        assert after.anchor.weight is native.anchor.weight
        assert after.positive.weight is native.positive.weight
    torch._dynamo.reset()
    compiled = torch.compile(after, backend='eager', fullgraph=True)
    for t in [x, x + 1]:
        torch.testing.assert_close(before(t), native(t.to(dtype)), atol=0, rtol=0)
        torch.testing.assert_close(after(t), master(t), atol=0, rtol=0)
        torch.testing.assert_close(compiled(t), master(t), atol=0, rtol=0)
    return record


@pytest.mark.parametrize('scenario', ['shared_child', 'tied', 'direct', 'branch'])
@pytest.mark.parametrize('dtype', [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize('inference', [False, True])
def test_observed_state(scenario, dtype, inference):
    with torch.inference_mode(inference), torch.no_grad():
        check_binding(scenario, dtype, 'cpu')


@torch.no_grad()
def test_conflicting_sources():
    master = _Branch('tied').eval().requires_grad_(False)
    native = copy.deepcopy(master).half()
    for conflict in [None, master.out.weight.clone(), master.out.weight + 1e-7]:
        state = _state(master)
        state['out.weight'] = conflict
        with pytest.raises(ValueError, match='Tied'):
            _space(master, native, torch.float16, torch.ones(2, 4), [None], {}, state)


@torch.no_grad()
def test_multiple_input_branches():
    master = _Branch('branch').eval().requires_grad_(False)
    native = copy.deepcopy(master).half()
    x = torch.ones(2, 4)
    cases = [None, 'anchor', 'positive']
    record = {}
    space = _space(master, native, torch.float16, x, cases, record)
    assert set(space.groups) == {'entry', 'anchor', 'positive'}
    assert record.get('inactive_regions', []) == []
    after = space.build(space.groups)
    for key in cases:
        torch.testing.assert_close(after(x, key), master(x, key), atol=0, rtol=0)
