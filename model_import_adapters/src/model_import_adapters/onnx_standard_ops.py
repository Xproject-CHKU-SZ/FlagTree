"""Standard-domain converters missing from the pinned onnx2torch registry."""
import torch
from torch import nn


class OnnxLiteralReshape(nn.Module):
    def forward(self, data, shape):
        return data.reshape(tuple(shape.tolist()))


class StandardOp(nn.Module):
    def __init__(self, operation, *, axis=0, axes=(), keep=True, noop=False):
        super().__init__()
        self.operation = operation
        self.axis = axis
        self.axes = axes
        self.keep = keep
        self.noop = noop

    def forward(self, data, indices=None, updates=None):
        if self.operation == 'IsNaN':
            return torch.isnan(data)
        if self.operation == 'LessOrEqual':
            return torch.le(data, indices)
        if self.operation == 'ScatterElements':
            idx = indices.long()
            idx = torch.where(idx < 0, idx + data.shape[self.axis], idx)
            return data.scatter(self.axis, idx, updates)
        if self.operation == 'ScatterND':
            return torch.index_put(data, indices.long().unbind(-1), updates)
        if not self.axes and self.noop:
            return data.abs() if self.operation == 'ReduceL2' else data
        axes = self.axes or tuple(range(data.ndim))
        if self.operation == 'ReduceMean':
            return torch.mean(data, dim=axes, keepdim=self.keep)
        if self.operation == 'ReduceMax':
            return torch.amax(data, dim=axes, keepdim=self.keep)
        if self.operation == 'ReduceL2':
            return torch.linalg.vector_norm(data, dim=axes, keepdim=self.keep)
        raise NotImplementedError(self.operation)


def _convert(node, graph):
    from onnx2torch.utils.common import (OnnxMapping, OperationConverterResult,
                                         get_const_value, onnx_mapping_from_node)
    op, attrs = node.operation_type, node.attributes
    mapping = onnx_mapping_from_node(node)
    if op == 'Reshape':
        from onnx2torch.node_converters.reshape import OnnxReshape
        module = OnnxLiteralReshape() if attrs.get('allowzero', 0) else OnnxReshape()
    elif op == 'Split':
        from onnx2torch.node_converters.registry import get_converter
        if len(node.input_values) != 2 or not node.input_values[1] or 'num_outputs' in attrs:
            raise NotImplementedError('Split-18 requires explicit split lengths in this importer')
        return get_converter('Split',13)(node,graph)
    elif op in ('ReduceMean', 'ReduceL2', 'ReduceMax'):
        axes = ()
        if len(node.input_values) == 2 and node.input_values[1]:
            try:
                axes = tuple(get_const_value(node.input_values[1], graph).tolist())
            except KeyError as exc:
                raise NotImplementedError(f'{op}: nonconstant axes') from exc
            mapping = OnnxMapping(inputs=(node.input_values[0],), outputs=node.output_values)
        module = StandardOp(op, axes=axes, keep=bool(attrs.get('keepdims', 1)),
                            noop=bool(attrs.get('noop_with_empty_axes', 0)))
    else:
        if attrs.get('reduction', 'none') not in ('none', b'none'):
            raise NotImplementedError(f'{op}: unsupported reduction')
        module = StandardOp(op, axis=int(attrs.get('axis', 0)))
    return OperationConverterResult(torch_module=module, onnx_mapping=mapping)


def standard_converters():
    from onnx2torch.node_converters.registry import get_converter

    for op, version in [('Shape', 15), ('Cast', 13)]:
        yield op, 19, get_converter(op, version)
    for op, version in [('Reshape', 19), ('ReduceMean', 18), ('ReduceL2', 18),
                        ('Split', 18), ('ReduceMax', 18), ('ReduceMax', 20),
                        ('IsNaN', 20), ('LessOrEqual', 16), ('ScatterElements', 18),
                        ('ScatterND', 18)]:
        yield op, version, _convert
