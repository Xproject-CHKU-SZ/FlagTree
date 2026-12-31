"""Use F06's residual LayerNorm kernel on the actual symbolic row extent."""
import copy
import math
import operator
import torch
from torch.fx import Node
from torch.nn import functional as F


def run_pair(x, y, w, b, eps, dual):
    from row_kernel import execute
    return execute(x, y, w, b, eps, dual)


def rewrite(gm, *, pair=run_pair, cpu=False, choose=None):
    """Pure, adjacent add/LayerNorm only. Dual output retains a later residual use."""
    module = torch.fx.GraphModule(gm, copy.deepcopy(gm.graph))
    graph = module.graph
    sites = []
    for norm in list(graph.nodes):
        if norm.op != 'call_function' or norm.target not in (F.layer_norm, torch.ops.aten.layer_norm.default):
            continue
        keys = ('input', 'normalized_shape', 'weight', 'bias', 'eps', 'cudnn_enable')
        if len(norm.args) > len(keys) or set(norm.kwargs) - set(keys):
            continue
        args = dict(zip(keys, norm.args), **norm.kwargs)
        add = args.get('input')
        if not (isinstance(add, Node) and add.op == 'call_function' and add.next is norm
                and add.target in (operator.add, torch.add, torch.ops.aten.add.Tensor)
                and len(add.args) == 2 and set(add.kwargs) <= {'alpha'} and add.kwargs.get('alpha', 1) == 1):
            continue
        w, b, eps = args.get('weight'), args.get('bias'), args.get('eps', 1e-5)
        if type(eps) not in (float, int) or not math.isfinite(eps) or eps <= 0:
            continue
        values = (*add.args, w, b)
        if not all(isinstance(t, Node) for t in values):
            continue
        tv = [t.meta.get('example_value', t.meta.get('val')) for t in values]
        if not all(isinstance(t, torch.Tensor) and t.layout == torch.strided and t.dtype in (torch.float16, torch.float32)
                   and (cpu or t.is_cuda) and t.device == tv[0].device and t.dtype == tv[0].dtype for t in tv):
            continue
        x, y, weight, bias = tv
        if x.ndim < 2 or y.ndim != x.ndim or type(x.size(-1)) is not int:
            continue
        n = x.size(-1)
        if n not in range(64, 769, 64) or tuple(args.get('normalized_shape', ())) != (n,) or weight.shape != (n,) or bias.shape != (n,):
            continue
        if str(tuple(x.shape)) != str(tuple(y.shape)):
            continue
        users = [u for u in add.users if u is not norm]
        if users and not (x.is_contiguous() and y.is_contiguous()):
            continue
        if choose is not None and not choose(norm, add, n, bool(users)):
            continue
        with graph.inserting_before(norm):
            result = graph.call_function(pair, (*values, float(eps), bool(users)))
            primary = graph.call_function(operator.getitem, (result, 0))
            primary.meta = dict(norm.meta)
            if users:
                secondary = graph.call_function(operator.getitem, (result, 1))
                secondary.meta = dict(add.meta)
                for user in users:
                    user.replace_input_with(add, secondary)
        norm.replace_all_uses_with(primary)
        graph.erase_node(norm)
        graph.erase_node(add)
        sites.append(dict(width=n, dual=bool(users), dtype=str(x.dtype), eps=float(eps)))
    if not sites:
        raise ValueError('no supported residual LayerNorm region')
    graph.lint()
    module.recompile()
    return module, sites
