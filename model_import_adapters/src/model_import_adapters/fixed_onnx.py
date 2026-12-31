"""Lossless fixed-parameter rewrites before exporting an onnx2torch FX graph."""

import torch
from torch import nn
from torch.fx import GraphModule, Node


class FixedCumSum(nn.Module):
    def __init__(self, axis: int, exclusive: bool, reverse: bool):
        super().__init__()
        self.axis = axis
        self.exclusive = exclusive
        self.reverse = reverse

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        axis = self.axis
        if self.reverse:
            x = x.flip((axis,))
        if self.exclusive and x.size(axis):
            first = torch.zeros_like(x.narrow(axis, 0, 1))
            x = torch.cat((first, x.narrow(axis, 0, x.size(axis) - 1)), dim=axis)
        result = torch.cumsum(x, dim=axis, dtype=x.dtype)
        return result.flip((axis,)) if self.reverse else result


def _constant(graph: GraphModule, node: Node) -> torch.Tensor:
    from onnx2torch.node_converters.constant import OnnxConstant

    if node.op == 'get_attr':
        value = graph.get_buffer(node.target)
    elif (node.op == 'call_module' and not node.args and not node.kwargs
          and isinstance(graph.get_submodule(node.target), OnnxConstant)):
        value = graph.get_submodule(node.target)()
    else:
        raise ValueError(f'{node.name}: expected a constant axis or split vector')
    if not torch.is_tensor(value) or value.dtype not in (torch.int32, torch.int64):
        raise TypeError(f'{node.name}: expected int32 or int64')
    return value


def specialize_constants(graph: GraphModule) -> list[dict]:
    """Do not infer constants from sample values, even for a static signature."""
    from onnx2torch.node_converters.cumsum import OnnxCumSum
    from onnx2torch.node_converters.split import OnnxSplit13
    from onnx2torch.node_converters.scatter_nd import OnnxScatterND, ReductionOnnxAttr
    from model_import_adapters.onnx_standard_ops import StandardOp

    changes = []
    for node in graph.graph.nodes:
        if node.op != 'call_module':
            continue
        op = graph.get_submodule(node.target)
        # Older ScatterND converters call tolist() on the complete index tensor.
        if isinstance(op, OnnxScatterND) and op._reduction == ReductionOnnxAttr.NONE:
            graph.set_submodule(node.target, StandardOp('ScatterND'))
            changes.append({'node': node.name, 'op': 'OnnxScatterND'})
            continue
        if not isinstance(op, (OnnxCumSum, OnnxSplit13)) or len(node.args) != 2:
            continue
        data, arg = node.args
        value = _constant(graph, arg)
        if isinstance(op, OnnxCumSum):
            if value.numel() != 1:
                raise ValueError(f'{node.name}: CumSum needs one axis')
            axis = int(value.item())
            name = f'_fixed_{node.name}'
            if hasattr(graph, name):
                raise ValueError(f'Name collision: {name}')
            graph.add_module(name, FixedCumSum(axis, op.exclusive, op.reverse))
            node.target, node.args = name, (data,)
        else:
            if value.ndim != 1 or value.numel() != op.num_splits or (value < 0).any():
                raise ValueError(f'{node.name}: invalid Split sizes')
            node.op = 'call_function'
            node.target = torch.split
            node.args = (data, tuple(value.tolist()), op.axis)
        changes.append({'node': node.name, 'op': type(op).__name__, 'value': value.tolist()})
    if changes:
        graph.graph.eliminate_dead_code()
        graph.graph.lint()
        graph.recompile()
    return changes
