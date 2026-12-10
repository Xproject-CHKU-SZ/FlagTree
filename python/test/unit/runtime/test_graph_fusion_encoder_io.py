import operator
from unittest import mock

import torch
from torch.fx import Graph, GraphModule
from torch._subclasses.fake_tensor import FakeTensorMode

from triton.experimental.graph_fusion import _p800_encoder_io as io


def test_prepare_runs_for_every_batch_before_tensor_forward():
    events = []

    def prepare(batch):
        events.append(('prepare', batch))
        return (torch.tensor(batch),), {}

    def model(x):
        events.append(('forward', x.item()))
        return x + 1

    with mock.patch.object(torch, 'compile', side_effect=lambda model, **kwargs: model):
        f = io.compile_prepared_inference(model, prepare, backend=lambda g, x: g)
        assert [f(i).item() for i in (2, 7)] == [3, 8]
    assert events == [('prepare', 2), ('forward', 2), ('prepare', 7), ('forward', 7)]


def test_shared_padding_preserves_prior_graph_pass_and_cache_identity():
    calls = []

    class Existing(io.CustomGraphPass):
        def __call__(self, graph):
            calls.append(graph)

        def uuid(self):
            return 'existing-pass-v2'

    graph = Graph()
    combined = io.SharedAttentionPadding(Existing())
    combined(graph)
    assert calls == [graph]
    assert combined.uuid() == ('existing-pass-v2', io.SharedAttentionPadding().uuid())
    assert io.SharedAttentionPadding(lambda graph: None).uuid() is None


def test_padding_shares_only_read_only_values_in_the_same_mutation_region():
    aten = torch.ops.aten
    def graph_for(mode):
        g = Graph()
        x = g.placeholder('mask')
        y = g.placeholder('other')
        q = g.placeholder('query')
        out = []
        for i in range(2):
            if i and mode == 'mutate':
                g.call_function(aten.zero_.default, (x,))
            inp = y if i and mode == 'different' else x
            padded = g.call_function(aten.constant_pad_nd.default, (inp, [0, 3], 0.0))
            with FakeTensorMode():
                padded.meta['val'] = torch.empty((2, 1, 5, 8), device='cuda')
            cut = g.call_function(aten.slice.Tensor, (padded, -1, 0, 5))
            expanded = g.call_function(aten.expand.default, (cut, [2, 3, 5, 5]))
            out.append(g.call_function(aten._scaled_dot_product_efficient_attention.default,
                                       (q, q, q, expanded, False)))
            if mode == 'escape' and not i:
                out.append(cut)
        g.output(tuple(out))
        io.SharedAttentionPadding()(g)
        g.lint()
        return [n for n in g.nodes if n.target == torch.ops.flagtree_p800.attention_pad.default]
    assert len(graph_for('shared')) == 1
    for mode in ('mutate', 'escape', 'different'):
        assert not graph_for(mode)


def test_padding_preserves_tail_holes_and_shape():
    raw = torch.tensor([[0., -100., 0., -100., 0.]])
    mask = raw.unsqueeze(1).unsqueeze(2).expand(1, 1, 5, 5)
    y = io._attention_pad(mask, 3)
    torch.testing.assert_close(y[..., :5], mask, rtol=0, atol=0)
    assert y.stride(-2) == 8 and torch.count_nonzero(y[..., 5:]).item() == 0


def test_column_route_matches_dense_float_projection_and_preserves_inputs():
    def make(dtype, shared, scale_width):
        graph = Graph()
        with FakeTensorMode():
            def input(name, shape):
                node = graph.placeholder(name)
                node.meta['val'] = torch.empty(shape, device='cuda', dtype=dtype)
                return node
            x = input('x', (3, 7))
            w = input('w', (5, 7))
            b = input('b', (5,))
            g = input('scale', (scale_width,))
            y = graph.call_function(torch.ops.aten.linear.default, (x, w, b))
            y.meta['val'] = torch.empty((3, 5), device='cuda', dtype=dtype)
            z = graph.call_function(operator.mul, (y,g))
            graph.output((y,z) if shared else z)
        return GraphModule(torch.nn.Module(),graph)
    gm = make(torch.float32, False, 5)
    args = [torch.randn(3,7),torch.randn(5,7),torch.randn(5),torch.randn(5)]
    saved = [x.clone() for x in args]
    expected = gm(*args)
    assert len(io.route_column_affines(gm)) == 1
    torch.testing.assert_close(gm(*args), expected)
    for a, b in zip(args,saved):
        torch.testing.assert_close(a,b,rtol=0,atol=0)
    for dtype, shared, width in [(torch.float16,False,5),(torch.float32,True,5),(torch.float32,False,1)]:
        assert not io.route_column_affines(make(dtype,shared,width))


def test_pack_only_complete_private_logical_masks():
    aten = torch.ops.aten
    def build(mode):
        g = Graph()
        x, q = (g.placeholder(n) for n in ('mask', 'query'))
        with FakeTensorMode():
            x.meta['val'] = torch.empty((2, 1, 1, 5), dtype=torch.float16, device='cuda')
            q.meta['val'] = torch.empty((2, 3, 4, 8), dtype=torch.float16, device='cuda')
            for i in range(3):
                if i == 1 and mode == 'mutation':
                    g.call_function(aten.zero_.default, (x,))
                p = g.call_function(aten.constant_pad_nd.default, (x, [0, 3], 0.))
                p.meta['val'] = torch.empty((2, 1, 1, 8), device='cuda', dtype=torch.float16)
                keys = 4 if mode == 'short' else 5
                view = g.call_function(aten.slice.Tensor, (p, -1, 0, keys))
                bias = g.call_function(aten.expand.default, (view, [2, 3, 4, keys]))
                g.call_function(aten._scaled_dot_product_efficient_attention.default, (q, q, q, bias, False))
            g.output(bias if mode == 'escape' else ())
        count = io.share_attention_inputs(g, pack=True)
        g.lint()
        return count, [len(n.users) for n in g.nodes if n.target == torch.ops.flagtree_p800.packed_attention_bias.default]
    assert build('all') == (2, [3])
    assert build('short') == (2, [])
    assert build('mutation') == (1, [2])
    assert build('escape') == (1, [2])


def test_packed_bias_preserves_nonbinary_values_holes_and_signed_zero():
    source = torch.tensor([float('inf'), 17, -0., -4.25, float('-inf'), float('nan'), 1.25, -9.],
                          dtype=torch.float16).reshape(2, 1, 1, 4)
    for view in (source, source[..., ::2]):
        shape = [2, 3, 5, view.shape[-1]]
        actual = io._packed_attention_bias(view, shape)
        expected = view.expand(shape).float()
        torch.testing.assert_close(actual, expected, atol=0, rtol=0, equal_nan=True)
        assert torch.equal(torch.signbit(actual), torch.signbit(expected))
        assert actual.stride() == (shape[-2]*shape[-1], 0, shape[-1], 1)
        assert actual.untyped_storage().data_ptr() != view.untyped_storage().data_ptr()


def test_sdpa_preserves_packed_bias_and_applies_all_other_constraints():
    from torch._inductor import lowering
    g = Graph()
    q, v = (g.placeholder(name) for name in ('query', 'bias'))
    packed = g.call_function(torch.ops.flagtree_p800.packed_attention_bias.default, (v, [2, 3, 4, 7]))
    target = torch.ops.aten._scaled_dot_product_efficient_attention.default
    for bias, expected in ((packed, None), (v, 'bias')):
        node = g.call_function(target, (q, q, q, bias, False))
        def constrain(node, *args, **kwargs):
            assert args[3] == expected
            return tuple(('constrained', x) for x in args), kwargs
        with mock.patch.object(lowering, 'sdpa_constraint', constrain):
            args, kw = io._packed_sdpa_constraint(node, 'q', 'k', 'v', 'bias', False, scale=.125)
        assert args[:3] == tuple(('constrained', t) for t in ('q', 'k', 'v'))
        assert args[3] == ('bias' if bias is packed else ('constrained', 'bias'))
        assert args[4] == ('constrained', False) and kw == {'scale': .125}


def test_projection_launch_orders_and_event_reuse_after_side_completion():
    from contextlib import nullcontext
    from types import SimpleNamespace
    from triton.experimental.graph_fusion import _engine_runtime as engine
    for matrix_first in (True, False):
        log = []
        ready = SimpleNamespace(record=lambda _: log.append('ready'))
        side = SimpleNamespace(wait_event=lambda _: log.append('wait'), synchronize=lambda: log.append('join'))
        with (mock.patch.object(engine, '_state', SimpleNamespace()),
              mock.patch.object(engine, '_side_stream', return_value=side),
              mock.patch.object(torch.cuda, 'current_stream', return_value=object()),
              mock.patch.object(torch.cuda, 'stream', return_value=nullcontext()),
              mock.patch.object(torch.cuda, 'Event', return_value=ready) as events,
              mock.patch.object(torch, 'mm', side_effect=lambda *a, **kw: log.append('mm')),
              mock.patch.object(torch, 'add', side_effect=lambda *a, **kw: log.append(kw['out']))):
            for _ in range(2):
                engine.projection_tail(0, [('left', 'bias'), ('right', 'bias')], 'x', 'w', 'b', 'last', matrix_first)
            ops = ['mm', 'left', 'right'] if matrix_first else ['left', 'right', 'mm']
            assert log == 2*(['ready', 'wait'] + ops + ['join', 'last'])
            events.assert_called_once_with(enable_timing=False)
