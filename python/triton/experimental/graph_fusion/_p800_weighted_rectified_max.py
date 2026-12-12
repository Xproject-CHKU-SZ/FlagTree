"""An optional reduction over a private FP32 multiply, ReLU and log1p chain."""
import math
import operator

import torch
import triton
import triton.experimental.tle as tle
import triton.language as tl
from torch._inductor.lowering import fallback_handler, register_lowering


@tle.raw.dialect('xpu3', file='_p800_weighted_rectified_max.xpu')
def kl3_weighted_rectified_max(x, weights, y, outer, rows, cols, pid, programs):
    ...


@triton.jit
def _weighted_max(X, W, Y, B: tl.constexpr, R: tl.constexpr, C: tl.constexpr, N: tl.constexpr):
    tle.raw.call(kl3_weighted_rectified_max, (X, W, Y, tl.full((), B, tl.int32), tl.full((), R, tl.int32),
                 tl.full((), C, tl.int32), tl.program_id(0), tl.full((), N, tl.int32)))


def _legal(x, weights, dim):
    if not (isinstance(x, torch.Tensor) and isinstance(weights, torch.Tensor)
            and x.dtype == weights.dtype == torch.float32 and x.layout == weights.layout == torch.strided
            and x.device.type == 'cuda' and x.device == weights.device and x.ndim >= 2
            and type(dim) is int and -x.ndim <= dim < x.ndim and dim % x.ndim == x.ndim - 2
            and all(type(i) is int and i > 0 for i in (*x.shape, *weights.shape))
            and all(type(s) is int for s in x.stride())):
        return False
    return (x.is_contiguous() and 1 < x.shape[-2] <= 1024 and x.numel() < 2**31
            and tuple(weights.shape) == (*x.shape[:-1], 1))


def _split(x, weights, dim, keepdim):
    return torch.log1p(torch.relu(x * weights)).max(dim=dim, keepdim=keepdim).values


def _meta(x, weights, dim, keepdim):
    shape = list(x.shape)
    if keepdim:
        shape[dim] = 1
    else:
        del shape[dim]
    return x.new_empty(shape)


def _pool(x, weights, dim, keepdim):
    if not _legal(x, weights, dim):
        return _split(x, weights, dim, keepdim)
    y = _meta(x, weights, dim, keepdim)
    outer, rows, cols = math.prod(x.shape[:-2]), *x.shape[-2:]
    programs = min(12, outer * triton.cdiv(cols, 256))
    _weighted_max[(programs,)](x, weights.contiguous(), y, outer, rows, cols, programs, num_warps=4, num_stages=1)
    return torch.log1p(y)


_lib = torch.library.Library('flagtree_p800', 'FRAGMENT')
_name = _lib.define('weighted_rectified_log_max(Tensor x, Tensor weights, int dim, bool keepdim) -> Tensor')
_lib.impl(_name, _split, 'CompositeExplicitAutograd')
_lib.impl(_name, _pool, 'CUDA')
torch.library.register_fake('flagtree_p800::' + _name)(_meta)
pool_op = torch.ops.flagtree_p800.weighted_rectified_log_max.default
register_lowering(pool_op, type_promotion_kind=None)(fallback_handler(pool_op, add_to_fallback_set=False))


def has_weighted_rectified_log_max(gm):
    """Check common Dynamo spellings before constructing a candidate AOT graph."""
    from ._p800_strided_max import _wide_strided_axis

    def value(node):
        return node.meta.get('example_value', node.meta.get('val')) if isinstance(node, torch.fx.Node) else None

    def private(node, targets):
        return (isinstance(node, torch.fx.Node) and node.op in ('call_function', 'call_method')
                and node.target in targets and len(node.users) == 1 and not node.kwargs)

    aten = torch.ops.aten
    for reduction in gm.graph.nodes:
        if (reduction.op not in ('call_function', 'call_method') or reduction.target not in ('max', torch.max, aten.max.dim)
                or not reduction.args or not reduction.users or 'out' in reduction.kwargs
                or any(user.target is not operator.getitem or user.args != (reduction, 0) for user in reduction.users)):
            continue
        log = reduction.args[0]
        if not private(log, ('log1p', 'log1p_', torch.log1p, aten.log1p.default, aten.log1p_.default)):
            continue
        relu = log.args[0]
        if not private(relu, ('relu', 'relu_', torch.relu, aten.relu.default, aten.relu_.default)):
            continue
        product = relu.args[0]
        if not private(product, ('mul', operator.mul, torch.mul, aten.mul.Tensor)) or len(product.args) != 2:
            continue
        dim = reduction.args[1] if len(reduction.args) > 1 else reduction.kwargs.get('dim')
        keep = reduction.args[2] if len(reduction.args) > 2 else reduction.kwargs.get('keepdim', False)
        if type(keep) is not bool:
            continue
        a, b = (value(n) for n in product.args)
        # The dense product has the data operand's shape. If it cannot enter
        # strided routing the subsequent rewrite would compile another baseline.
        if any(_legal(x, w, dim) and _wide_strided_axis(x, dim) for x, w in ((a, b), (b, a))):
            return True
    return False


def _fold_pool_consumer(gm, pooled):
    """Extend this candidate only through a private, proven identity."""
    from ._p800_storage_contract import storage_policy
    from ._scalar_projection import fold_scalar_projections

    if len(pooled.users) != 1 or storage_policy() not in ('both', 'overwrite'):
        return 0
    consumer, = pooled.users
    # Unlike the global cover, this pass can run without a graph-wide purity
    # check. A shared constant could have been modified through another use.
    constants = [arg for arg in consumer.all_input_nodes if arg is not pooled]
    if not constants or any(arg.target != torch.ops.aten.full.default or len(arg.users) != 1 for arg in constants):
        return 0
    if not fold_scalar_projections(gm, candidates=(consumer,)):
        return 0
    for arg in constants:
        if not arg.users:
            gm.graph.erase_node(arg)
    return 1


def optimize_weighted_rectified_log_max(gm, *, audit=None):
    from . import _p800_strided_max as routing

    graph = gm.graph
    rewritten = 0
    folded = 0
    for reduction in list(graph.nodes):
        if reduction.target != routing._reductions[torch.ops.aten.max.dim]:
            continue
        if not reduction.users or any(user.target is not operator.getitem or user.args != (reduction, 0)
                                      for user in reduction.users):
            continue
        dim = reduction.args[1] if len(reduction.args) > 1 else reduction.kwargs.get('dim')
        keep = reduction.args[2] if len(reduction.args) > 2 else reduction.kwargs.get('keepdim', False)
        if type(keep) is not bool:
            continue
        log = reduction.args[0]
        chain = []
        node = log
        for target in (torch.ops.aten.log1p.default, torch.ops.aten.relu.default, torch.ops.aten.mul.Tensor):
            if (not isinstance(node, torch.fx.Node) or node.target != routing._pointwise[target]
                    or len(node.users) != 1 or node.kwargs):
                break
            chain.append(node)
            node = node.args[0]
        if len(chain) != 3 or len(chain[-1].args) != 2:
            continue
        a, b = chain[-1].args
        if not isinstance(a, torch.fx.Node) or not isinstance(b, torch.fx.Node):
            continue
        operands = next(((x, w) for x, w in ((a, b), (b, a)) if _legal(x.meta.get('val'), w.meta.get('val'), dim)), None)
        if operands is None:
            continue
        users = list(reduction.users)
        with graph.inserting_before(reduction):
            pooled = graph.call_function(pool_op, (*operands, dim, keep))
            pooled.meta = dict(users[0].meta)
        for user in users:
            user.replace_all_uses_with(pooled)
            graph.erase_node(user)
        graph.erase_node(reduction)
        for node in chain:
            graph.erase_node(node)
        folded += _fold_pool_consumer(gm, pooled)
        rewritten += 1
    if audit is not None:
        audit['weighted_max_scalar_projections'] = folded
    if rewritten:
        graph.lint()
        gm.recompile()
    return rewritten
