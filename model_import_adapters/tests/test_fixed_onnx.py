import unittest

import torch
from onnx2torch.node_converters.cumsum import OnnxCumSum
from onnx2torch.node_converters.split import OnnxSplit13
from model_import_adapters.fixed_onnx import specialize_constants


def make_fx(op, parameter=None):
    root = torch.nn.Module()
    root.add_module('op', op)
    graph = torch.fx.Graph()
    data = graph.placeholder('data')
    if parameter is None:
        arg = graph.placeholder('arg')
    else:
        root.register_buffer('param', parameter)
        arg = graph.get_attr('param')
    graph.output(graph.call_module('op', (data, arg)))
    return torch.fx.GraphModule(root, graph)


class FixedOnnxTest(unittest.TestCase):
    def test_cumsum_flags(self):
        x = torch.tensor([[1, 3, 8]], dtype=torch.int32)
        for exclusive, reverse, result in [(False, False, [1, 4, 12]), (True, False, [0, 1, 4]),
                                           (False, True, [12, 11, 8]), (True, True, [11, 8, 0])]:
            fx = make_fx(OnnxCumSum(exclusive, reverse), torch.tensor(-1))
            specialize_constants(fx)
            ep = torch.export.export(fx, (x,), strict=False)
            torch.testing.assert_close(ep.module()(x), x.new_tensor([result]))

    def test_split(self):
        x = torch.arange(12).reshape(2, 2, 3)
        fx = make_fx(OnnxSplit13(num_splits=3, axis=2), torch.tensor([1, 1, 1]))
        specialize_constants(fx)
        ep = torch.export.export(fx, (x,), strict=False)
        torch.testing.assert_close(ep.module()(x), x.chunk(3, dim=2))

    def test_input_parameter_rejected(self):
        for op in (OnnxCumSum(), OnnxSplit13(num_splits=3, axis=2)):
            with self.assertRaisesRegex(ValueError, 'constant'):
                specialize_constants(make_fx(op))


if __name__ == '__main__':
    unittest.main()
