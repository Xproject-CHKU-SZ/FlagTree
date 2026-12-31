import unittest

import numpy as np
import onnx
import onnxruntime as ort
import torch
from onnx import helper, numpy_helper
from onnx2torch import convert

from model_import_adapters.ort_fusion_compat import prepare_onnx2torch_compat


class StandardOps(unittest.TestCase):
    def compare(self, op, x, args=(), **attrs):
        initializers = [numpy_helper.from_array(np.asarray(a), str(i)) for i, a in enumerate(args)]
        names = ['y','z'] if op=='Split' else ['y']
        domain = 'com.microsoft' if op=='QuickGelu' else ''
        node = helper.make_node(op, ['x', *(v.name for v in initializers)], names, domain=domain, **attrs)
        spec = helper.make_tensor_value_info('x', helper.np_dtype_to_tensor_dtype(x.dtype), x.shape)
        graph = helper.make_graph([node], 'test', [spec], [helper.make_empty_tensor_value_info(k) for k in names],
                                  initializer=initializers)
        model = helper.make_model(graph, opset_imports=[helper.make_opsetid('', 20)], ir_version=9)
        if domain:
            model.opset_import.append(helper.make_opsetid(domain,1))
            graph_out = model.graph.output[0]
            graph_out.type.CopyFrom(spec.type)
        model = onnx.shape_inference.infer_shapes(model)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        session = ort.InferenceSession(model.SerializeToString(), options, providers=['CPUExecutionProvider'])
        expected = session.run(None, {'x': x})
        prepare_onnx2torch_compat(model)
        actual = convert(model)(torch.from_numpy(x))
        for value,reference in zip([actual] if torch.is_tensor(actual) else actual,expected,strict=True):
            torch.testing.assert_close(value, torch.from_numpy(reference))

    def test_ops(self):
        x = np.arange(6, dtype=np.float32).reshape(2, 3)
        for op, args, attrs in [
            ('Shape', (), dict(start=-1, end=2)), ('Cast', (), dict(to=10)),
            ('Reshape', ([0, -1],), dict(allowzero=0)),
            ('Reshape', ([3, 2],), dict(allowzero=1)),
            ('ReduceMean', ([-1],), dict(keepdims=1)), ('ReduceL2', ([1],), dict(keepdims=0)),
            ('ReduceMax', ([-1],), dict(keepdims=1)), ('Split', ([1,2],), dict(axis=1)),
            ('QuickGelu', (), dict(alpha=1.0)),
            ('IsNaN', (), {}), ('LessOrEqual', (x + 1,), {}),
            ('ScatterND', ([[1]], np.array([[9, 8, 7]], dtype=np.float32)), {}),
            ('ScatterElements', ([[-1, 1, 0]], x[:1]), dict(axis=1)),
        ]:
            with self.subTest(op=op, attrs=attrs):
                self.compare(op, x, args, **attrs)
        self.compare('Reshape', x[:0], ([3, 0],), allowzero=1)

    def test_reduce_max_empty_axes_keeps_negative_values(self):
        self.compare('ReduceMax', np.array([-2, 1], dtype=np.float32), noop_with_empty_axes=1)


if __name__ == '__main__':
    unittest.main()
