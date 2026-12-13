"""Depth, data dependence, rounding and storage contracts for optional FP32 islands."""
from unittest.mock import patch

import pytest
import torch
from torch import fx
from torch.fx.experimental.proxy_tensor import make_fx

from triton.experimental.graph_fusion._fp32_compute_regions import propose_fp32_islands


def capture(fn, *args):
    gm = fx.symbolic_trace(fn)
    class Record(fx.Interpreter):
        def run_node(self, n):
            result = super().run_node(n)
            n.meta['example_value'] = result
            return result
    Record(gm).run(*[arg.clone() for arg in args])
    return gm


@pytest.mark.parametrize("capture_fn", [capture, lambda fn, *args: make_fx(fn)(*args)])
def test_explicit_roundtrips_use_the_wide_producer_on_connected_edges(capture_fn):
    def model(x):
        return ((x.float() + 1).half().float() - 2048).half()

    x = torch.tensor([2048, 512], dtype=torch.float16)
    gm = capture_fn(model, x)
    original = gm.code
    rows = propose_fp32_islands(gm, [x])
    assert gm.code == original
    assert len(rows) == 1 and len(rows[0]['compute_nodes']) == 2
    edge, = rows[0]['removed_rounding_edges']
    assert len(edge['casts']) == 2
    assert {edge['producer'], edge['consumer']} == set(rows[0]['compute_nodes'])
    assert propose_fp32_islands(gm, [x], apply=True) == rows
    assert gm(x).dtype == model(x).dtype == torch.float16
    assert gm(x).tolist() == [1, -1535]
    assert model(x).tolist() == [0, -1535]


def test_an_explicit_public_rounded_branch_and_its_view_remain_shared():
    def model(x):
        rounded = (x.float() + 1).half()
        return rounded, rounded.view(-1), (rounded.float() - 2048).half()

    x = torch.full((2, 3), 2048, dtype=torch.float16)
    gm = capture(model, x)
    assert len(propose_fp32_islands(gm, [x], apply=True)) == 1
    base, view, wide_result = gm(x)
    assert base.dtype == view.dtype == wide_result.dtype == torch.float16
    assert base.untyped_storage().data_ptr() == view.untyped_storage().data_ptr()
    torch.testing.assert_close(base, model(x)[0], rtol=0, atol=0)
    assert torch.equal(wide_result, torch.ones_like(wide_result))
    view.add_(2)
    assert bool((base == 2050).all())


@pytest.mark.parametrize('barrier', [
    lambda x: torch.relu(x), lambda x: torch.clamp(x, 0, 2048),
    lambda x: torch.mm(x, x), lambda x: x.to(dtype=torch.float32, copy=True),
    lambda x: x.to(dtype=torch.float16, copy=True),
    lambda x: torch.ops.aten._to_copy.default(x, dtype=torch.float16),
])
def test_fp16_compute_and_explicit_storage_copy_separate_islands(barrier):
    def model(x):
        v = (x.float() + 1).half()
        return (barrier(v).float() - 2048).half()

    x = torch.eye(4, dtype=torch.float16)
    gm = capture(model, x)
    original = gm.code
    assert not propose_fp32_islands(gm, [x], apply=True)
    assert gm.code == original
    torch.testing.assert_close(gm(x), model(x), rtol=0, atol=0)


def test_parallel_use_of_the_same_input_does_not_connect_arithmetic():
    def model(x):
        wide = x.float()
        return (wide + 1).half(), (wide * 2).half()

    x = torch.randn(19).half()
    gm = capture(model, x)
    code = gm.code
    assert not propose_fp32_islands(gm, [x], apply=True)
    assert gm.code == code


def test_writing_via_alias_keeps_a_later_read_on_the_updated_half_value():
    def model(x):
        rounded = (x.float() + 1).half()
        updated = rounded.view(-1)
        updated.add_(2)
        return rounded, (rounded.float() - 2048).half()

    x = torch.full((2, 3), 2048., dtype=torch.float16)
    gm = capture(model, x)
    assert not propose_fp32_islands(gm, [x], apply=True)
    rounded, result = gm(x)
    assert bool((rounded == 2050).all()) and bool((result == 2).all())


def tag_device(nodes, device):
    from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
    mode = FakeTensorMode()
    for node in nodes:
        v = node.meta.get('example_value')
        if isinstance(v, torch.Tensor):
            meta = torch.empty_strided(v.size(), v.stride(), dtype=v.dtype, device='meta')
            node.meta['example_value'] = FakeTensor(mode, meta, torch.device(device))


def test_half_arithmetic_proof_is_specific_to_the_runtime_and_node_device():
    def model(x, y):
        return (x + 1) * 2, (y + 1) * 2

    x = torch.ones(3, dtype=torch.float16)
    runtime = 'triton.experimental.graph_fusion._p800_arithmetic_runtime.reviewed_runtime'
    device_check = 'triton.experimental.graph_fusion._p800_inductor_gelu._on_p800'
    gm = capture(model, x, x)
    with patch(runtime, return_value={'matched': True}):
        assert not propose_fp32_islands(gm, [x, x])
    source = next(n for n in gm.graph.nodes if n.name == 'x')
    add, = source.users
    mul, = add.users
    tag_device((source, add, mul), 'cuda:0')
    with patch(device_check, return_value=True), patch(runtime, return_value={'matched': False}):
        assert not propose_fp32_islands(gm, [x, x])
    with patch(device_check, return_value=False), patch(runtime, return_value={'matched': True}):
        assert not propose_fp32_islands(gm, [x, x])
    with patch(device_check, return_value=True), patch(runtime, return_value={'matched': True}):
        rows = propose_fp32_islands(gm, [x, x])
        assert len(rows) == 1 and set(rows[0]['contracts'].values()) == {'P800_M06'}
        assert rows[0]['compute_nodes'] == [add.name, mul.name]


def test_explicit_rounding_chain_with_repeated_input_shares_one_ingress():
    def model(x):
        return ((x.float() + 1).half().float() * x.float()).half()

    x = torch.tensor([1, 2, 3], dtype=torch.float16)
    gm = capture(model, x)
    assert len(propose_fp32_islands(gm, [x], apply=True)) == 1
    source = next(n for n in gm.graph.nodes if n.op == 'placeholder')
    casts = [user for user in source.users if user.op == 'call_method' and user.target == 'float']
    assert len(casts) == 1
    torch.testing.assert_close(gm(x), model(x), rtol=0, atol=0)


def test_positional_inplace_relu_must_not_reuse_prewrite_negative_values():
    def model(x):
        rounded = (x.float() - 1).half()
        torch.nn.functional.relu(rounded, True)
        return (rounded.float() + 2).half()

    x = torch.tensor([-3, 0, 1, 4], dtype=torch.float16)
    gm = capture(model, x)
    assert not propose_fp32_islands(gm, [x], apply=True)
    assert gm(x).tolist() == [2, 2, 2, 5]


def test_positional_inplace_silu_is_also_an_effect_barrier():
    def model(x):
        rounded = (x.float() - 1).half()
        torch.nn.functional.silu(rounded, True)
        return (rounded.float() + 2).half()

    x = torch.tensor([-3, 0, 1, 4], dtype=torch.float16)
    gm = capture(model, x)
    assert not propose_fp32_islands(gm, [x], apply=True)
    torch.testing.assert_close(gm(x), model(x), rtol=0, atol=0)


@pytest.mark.parametrize('op', [lambda t: t / 3, torch.erf, torch.rsqrt])
def test_explicit_float_arithmetic_is_eligible_only_with_a_rounding_seam(op):
    def with_seam(x):
        return (op((x.float() + 2).half().float()) + 1).half()

    def wide_only(x):
        return (op(x.float() + 2) + 1).half()

    x = torch.tensor([0, 1, 2], dtype=torch.float16)
    gm = capture(with_seam, x)
    assert len(propose_fp32_islands(gm, [x], apply=True)) == 1
    torch.testing.assert_close(gm(x), with_seam(x), rtol=0, atol=0)
    assert not propose_fp32_islands(capture(wide_only, x), [x], apply=True)


@pytest.mark.parametrize('sample', [1, 2048])
def test_graph_candidate_selection_uses_unrounded_fp32_arithmetic(sample):
    from triton.experimental.graph_fusion import _model_inductor as ind

    def model(x):
        return ((x.float() + 1).half().float() - 2048).half()

    x = torch.full((3,), sample, dtype=torch.float16)
    original = capture(model, x)
    candidate = capture(model, x)
    regions = propose_fp32_islands(candidate, [x], apply=True)
    name = ind.FP16_ISLAND_ROUTE
    audit = dict(rejected=[], candidate_regions={'inductor_native': [], name: regions})
    plan = ind._fp16_guard_decisions(original, {'inductor_native': original, name: candidate},
                                     audit, {'atol': .003, 'rtol': .003}, compare_native=False)
    with torch.no_grad():
        actual = plan(x)
    assert actual.dtype == torch.float16
    assert torch.equal(actual.float(), x.float() + 1 - 2048)
    assert audit['route'] == name
    assert [r['route'] for r in audit['rejected']] == (['inductor_native'] if sample == 2048 else [])


def test_changed_public_output_alias_is_rejected_even_with_identical_values():
    from triton.experimental.graph_fusion import _model_inductor as ind

    def original(x):
        y = (x + 1).half()
        return y, y.view(-1)

    def copied_alias(x):
        y = (x + 1).half()
        return y, y.flatten().clone()

    x = torch.ones(4, 5, dtype=torch.float16)
    name = ind.FP16_ISLAND_ROUTE
    audit = dict(rejected=[], candidate_regions={name: []})
    selector = ind._fp16_guard_decisions(capture(original, x), {name: copied_alias}, audit,
                                         {'atol': .003, 'rtol': .003}, compare_native=False)
    with torch.no_grad(), pytest.raises(RuntimeError):
        selector(x)
    assert audit['route'] is None and audit['state'] == 'rejected'
    assert [r['route'] for r in audit['rejected']] == [name]


@pytest.mark.parametrize('repeat', [lambda x: x.half(), lambda x: x.to(dtype=torch.float16),
                                    lambda x: x.float().float()])
def test_repeated_dtype_cast_keeps_a_rounding_candidate(repeat):
    x = torch.full((4,), 2048, dtype=torch.float16)
    gm = capture(lambda t: (repeat((t.float()+1).half()).float()-2048).half(), x)
    assert len(propose_fp32_islands(gm, [x], apply=True)) == 1
    assert torch.equal(gm(x), torch.ones_like(x))


@pytest.mark.parametrize('fn', [
    lambda x: torch.multiply(input=x + 1, other=2.),
    lambda x: (x + 1).multiply(2.),
    lambda x: torch.ops.aten.multiply.Scalar(x + 1, 2.),
    lambda x: torch.ops.aten.multiply.Tensor(x + 1, x),
])
def test_multiply_aliases_require_the_same_half_contract(fn):
    x = torch.ones(3, dtype=torch.float16)
    gm = capture(fn, x)
    assert not propose_fp32_islands(gm, [x])
    tag_device(list(gm.graph.nodes), 'cuda:0')
    prefix = 'triton.experimental.graph_fusion.'
    with patch(prefix + '_p800_arithmetic_runtime.reviewed_runtime', return_value={'matched': True}), \
            patch(prefix + '_p800_inductor_gelu._on_p800', return_value=True):
        rows = propose_fp32_islands(gm, [x])
    assert len(rows) == 1 and len(rows[0]['compute_nodes']) == 2
    assert set(rows[0]['contracts'].values()) == {'P800_M06'}


@pytest.mark.parametrize('dtype', [torch.float16, torch.bfloat16, torch.float32])
def test_aligned_flat_relu_slices_only(dtype):
    from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
    from triton.experimental.graph_fusion import _p800_shared_fp32 as shared
    gm = fx.symbolic_trace(lambda x, b: torch.relu(x + b))
    other = fx.symbolic_trace(lambda x, b: torch.nn.functional.silu(x + b))
    mode = FakeTensorMode()
    def fake(t):
        return FakeTensor(mode, t, torch.device('cuda:0'))
    with patch('triton.experimental.graph_fusion._resource_codegen.baidu_target',
               return_value={'arch': 3, 'warp_size': 1}):
        x = fake(torch.empty(10, 8, dtype=dtype, device='meta')[1:])
        b = torch.empty(16, dtype=dtype, device='meta')
        pair = (x, fake(b[8:]))
        assert (shared.region(gm, pair) is not None) == (dtype != torch.float32)
        assert shared.region(gm, (x, fake(b[1:9]))) is None
        assert shared.region(gm, (x, fake(b[::2]))) is None
        assert shared.region(other, pair) is None


@pytest.mark.parametrize('convert', [lambda x: x.bfloat16(), lambda x: x.to(dtype=torch.bfloat16),
                                      lambda x: torch.ops.aten.to.dtype(x, torch.bfloat16)])
def test_private_bf16_storage_between_fp32_operations(convert):
    from triton.experimental.graph_fusion import _model_inductor as mi

    x = torch.full((5,), 256.)
    gm = capture(lambda t: -convert(t + 1).float(), x)
    expected = mi._fp16_island_sites(gm, [x])
    assert len(expected) == 1 and set(expected[0]['contracts'].values()) == {'explicit_fp32'}
    assert propose_fp32_islands(gm, [x], apply=True) == expected
    assert torch.equal(gm(x), -(x + 1))


@pytest.mark.parametrize('tag', ['public', 'users', 'arith', 'copy', 'view', 'write'])
def test_bf16_rounding_must_be_private_and_pure(tag):
    def fn(x):
        if tag == 'arith':
            return (x.bfloat16() + 1).float() * 2
        a = (x + 1).to(torch.bfloat16, copy=tag == 'copy')
        if tag == 'write':
            a.add_(1)
        y = a.float()
        if tag == 'public':
            return y * 2, a
        if tag == 'users':
            return y * 2, y
        if tag == 'view':
            return y.view(-1) * 2
        return y * 2

    x = torch.ones(5)
    gm = capture(fn, x)
    before = gm.code
    assert not propose_fp32_islands(gm, [x], apply=True)
    assert before == gm.code


@pytest.mark.parametrize('op', [torch.neg, torch.negative, torch.ops.aten.neg.default, lambda x: x.neg()])
def test_negation_requires_explicit_fp32_math(op):
    x = torch.ones(4)
    assert propose_fp32_islands(capture(lambda a: op((a + 1).half().float()), x), [x])
    assert not propose_fp32_islands(capture(lambda a: op((a + 1).half()), x), [x])
