from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import torch
from torch._subclasses.fake_tensor import FakeTensorMode

from triton.experimental.graph_fusion import _engine_runtime, _p800_graph_fusion
from triton.experimental.graph_fusion._p800_subgraph_schedule import has_schedule_opportunity


def matrix_graph(device, dtype):
    graph = torch.fx.Graph()
    left, right = graph.placeholder('left'), graph.placeholder('right')
    with FakeTensorMode():
        left.meta['val'] = torch.empty((8, 4), device=device, dtype=dtype)
        right.meta['val'] = torch.empty((4, 7), device=device, dtype=dtype)
        product = graph.call_function(torch.ops.aten.mm.default, (left, right))
        product.meta['val'] = torch.empty((8, 7), device=device, dtype=dtype)
    graph.output(product)
    return torch.fx.GraphModule({}, graph)


def test_opportunity_checks_actual_device_and_precision():
    assert has_schedule_opportunity(matrix_graph('cuda:0', torch.float32))
    assert not has_schedule_opportunity(matrix_graph('cpu', torch.float32))
    assert not has_schedule_opportunity(matrix_graph('cuda:0', torch.float16))


def test_two_concurrent_compilers_keep_their_own_schedule(monkeypatch):
    graph = matrix_graph('cuda:0', torch.float32)
    monkeypatch.setenv('FLAGTREE_P800_TILE_FUSION', 'auto')
    monkeypatch.setattr(_p800_graph_fusion.row, '_on_p800', lambda _: True)
    monkeypatch.setattr(_p800_graph_fusion.row, 'toolchain_available', lambda: True)
    def local(*args, **kwargs):
        return 'ordinary'

    with patch.object(_engine_runtime, 'compile_plans', return_value='global') as global_compile:
        functions = [_p800_graph_fusion.with_graph_fusion(local, schedule=mode)
                     for mode in ('global', 'auto')]
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert list(pool.map(lambda fn: fn(graph, [], is_inference=True), functions)) == ['global', 'ordinary']
    global_compile.assert_called_once()
