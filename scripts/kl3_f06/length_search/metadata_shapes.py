"""Use the actual symbolic inputs for a mask expand, not an FP16 arithmetic boundary."""
import copy
import torch
from torch.fx import Node


def hoist_expand_sizes(gm, evidence):
    # Never turn a concrete example into a constant in a symbolic graph.
    # A dimension is available only if represented by the very same SymInt
    # expression in the same ShapeEnv, or fixed by the Dynamo guards.
    module = torch.fx.GraphModule(gm, copy.deepcopy(gm.graph))
    graph = module.graph
    args = {}

    def scalar(d):
        if type(d) is int:
            return d
        if type(d) is torch.SymInt:
            return args.get((id(d.node.shape_env),d.node.expr))

    for node in list(graph.nodes):
        value = node.meta.get('example_value',node.meta.get('val'))
        if node.op=='placeholder' and type(value) is torch.SymInt:
            args[(id(value.node.shape_env),value.node.expr)] = node
        if (node.op!='call_method' or node.target!='size' or node.kwargs or len(node.args)!=1
                or not node.users or not isinstance(node.args[0],Node)):
            continue
        t=node.args[0]
        source=t.meta.get('example_value',t.meta.get('val'))
        if (not isinstance(source,torch.Tensor) or source.dtype not in (torch.float16,torch.bfloat16)
                or source.layout!=torch.strided or source.ndim<1
                or any(u.op!='call_method' or u.target!='expand' or len(u.args)!=2
                       or u.args[1] is not node or u.kwargs for u in node.users)):
            continue
        dims=tuple(scalar(d) for d in source.shape)
        if any(d is None for d in dims):
            continue
        evidence.append(dict(query=node.name,rank=len(dims),symbolic=sum(isinstance(d,Node)for d in dims)))
        for u in list(node.users):
            u.args=(u.args[0],dims)
        graph.erase_node(node)
    if not evidence:
        return gm
    graph.lint()
    module.recompile()
    return module
