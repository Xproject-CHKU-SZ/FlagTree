"""Prove that a pure pointwise scalar program returns an unchanged tensor operand."""
import ast
import ctypes
from functools import lru_cache
import inspect
import math
import textwrap

import torch

from ._model_inductor import _value


UNKNOWN = object()


class _Input:
    """A symbolic FP32 or boolean scalar, identified by its source node."""
    def __init__(self, dtype, *, comparison=False):
        self.dtype = dtype
        self.comparison = comparison


def _compare(op, a, b):
    if a is UNKNOWN or b is UNKNOWN:
        return UNKNOWN
    if isinstance(op, ast.Gt):
        return _compare(ast.Lt(), b, a)
    if isinstance(op, ast.Lt):
        if not isinstance(a,_Input) and not isinstance(b,_Input):
            return a < b
        if a is b or a == math.inf or b == -math.inf:
            return False
    if isinstance(op, (ast.NotEq,ast.Eq)) and not isinstance(a,_Input) and not isinstance(b,_Input):
        return a != b if isinstance(op,ast.NotEq) else a == b
    return UNKNOWN


def _either(a,b):
    if a is True or b is True:
        return True
    return b if a is False else a if b is False else UNKNOWN


@lru_cache(maxsize=64)
def _helper(fn):
    """Cache the parsed implementation, never a binding that can be replaced."""
    if fn is None:
        return None
    try:
        return ast.parse(textwrap.dedent(inspect.getsource(fn))).body[0]
    except (OSError,TypeError,SyntaxError):
        return None


def _expr(n, env, depth):
    if isinstance(n,ast.Name):
        return env.get(n.id,UNKNOWN)
    if isinstance(n,ast.Constant) and type(n.value) in (float,int,bool):
        return n.value
    if isinstance(n,ast.Compare) and len(n.ops)==1:
        return _compare(n.ops[0],_expr(n.left,env,depth),_expr(n.comparators[0],env,depth))
    if isinstance(n,ast.BinOp) and isinstance(n.op,ast.BitOr):
        return _either(_expr(n.left,env,depth),_expr(n.right,env,depth))
    if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.BitAnd,ast.BitXor)):
        a,b=_expr(n.left,env,depth),_expr(n.right,env,depth)
        identity=isinstance(n.op,ast.BitAnd)
        source = a if b is identity else b if a is identity else None
        # A bool tensor can contain noncanonical bytes. Only a comparison
        # supplies the canonical 0/1 values needed for these identities.
        if isinstance(source,_Input) and source.dtype == torch.bool and source.comparison:
            return source
        return UNKNOWN
    if not isinstance(n,ast.Call) or n.keywords:
        return UNKNOWN
    name=ast.unparse(n.func)
    args=[_expr(v,env,depth) for v in n.args]
    if name.startswith('ops.') and depth == 0:
        fn = _emitted_expression(n.func.attr, len(args))
        return _expr(fn, {f'x{i}': v for i, v in enumerate(args)}, 1) if fn is not None else UNKNOWN
    if name=='tl.where' and len(args)==3:
        pred,left,right=args
        return left if pred is True or left is right else right if pred is False else UNKNOWN
    if name=='is_floating' and len(args)==1 and args[0] is not UNKNOWN:
        return args[0].dtype == torch.float32 if isinstance(args[0], _Input) else isinstance(args[0], float)
    if name.startswith('triton_helpers.') and depth <= 1:
        from torch._inductor.runtime import triton_helpers
        helper = getattr(triton_helpers, n.func.attr, None)
        fn = _helper(getattr(helper, 'fn', None))
        if isinstance(fn,ast.FunctionDef) and len(fn.args.args)==len(args):
            local={p.arg:v for p,v in zip(fn.args.args,args)}
            return _block(fn.body, local, 2)[1]
    return UNKNOWN


def _block(body, env, depth):
    for stmt in body:
        if isinstance(stmt,ast.Assign) and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
            env[stmt.targets[0].id]=_expr(stmt.value,env,depth)
        elif isinstance(stmt,ast.AugAssign) and isinstance(stmt.target,ast.Name) and isinstance(stmt.op,ast.BitOr):
            env[stmt.target.id]=_either(env.get(stmt.target.id,UNKNOWN),_expr(stmt.value,env,depth))
        elif isinstance(stmt,ast.If):
            cond=_expr(stmt.test,env,depth)
            if type(cond) is not bool:
                return True,UNKNOWN
            done,value=_block(stmt.body if cond else stmt.orelse,env,depth)
            if done:
                return True,value
        elif isinstance(stmt,ast.Return):
            return True,_expr(stmt.value,env,depth)
        else:
            return True,UNKNOWN
    return False,UNKNOWN


@lru_cache(maxsize=128)
def _emitted_expression(name, count):
    from torch._inductor.codegen.triton import TritonKernelOverrides
    generate = getattr(TritonKernelOverrides, name, None)
    if generate is None or not isinstance(inspect.getattr_static(TritonKernelOverrides, name), staticmethod):
        return None
    try:
        method = ast.parse(textwrap.dedent(inspect.getsource(generate))).body[0]
        if len(method.body) != 1 or not isinstance(method.body[0], ast.Return):
            return None
        expr = method.body[0].value
        simple = (ast.Constant, ast.Name, ast.Load, ast.JoinedStr, ast.FormattedValue)
        if not isinstance(expr, ast.JoinedStr) or any(not isinstance(v, simple) for v in ast.walk(expr)):
            return None
        form = generate(*(f'x{i}' for i in range(count)))
        return ast.parse(form, mode='eval').body
    except (OSError, TypeError, ValueError, SyntaxError):
        return None


@lru_cache(maxsize=256)
def _scalar_body(lowering, specs, constant, out_spec):
    """Run the registered lowering on abstract buffers; preserve the actual read indices."""
    import sympy
    from torch._inductor import ir
    from torch._inductor.graph import GraphLowering
    from torch._inductor.ops_handler import MockHandler
    from torch._inductor.virtualized import V
    indices = sympy.symbols(f'i:{len(out_spec[1])}', integer=True, nonnegative=True)
    class Reads(MockHandler):
        def load(self, name, index):
            i = int(name[1:])
            # A broadcast constant may be read anywhere. A projected data
            # operand must use exactly its original index at every output lane.
            if constant[i]:
                return name
            if specs[i][1] != out_spec[1]:
                return 'unknown'
            expected = sum(a*b for a,b in zip(indices,specs[i][2]))
            return name if sympy.expand(index - expected) == 0 else 'unknown'

    graph = torch.fx.Graph()
    graph.output(())
    try:
        with V.set_graph_handler(GraphLowering(torch.fx.GraphModule({}, graph))):
            inputs = [ir.TensorBox.create(ir.InputBuffer(name=f'x{i}',layout=ir.FixedLayout(device,dtype,
                          list(shape),list(stride)))) for i,(device,shape,stride,dtype) in enumerate(specs)]
            output = lowering(*inputs)
            loop = output.data.data if isinstance(output, ir.TensorBox) else None
            if (not isinstance(loop, ir.Pointwise) or tuple(loop.get_size()) != out_spec[1]
                    or loop.get_dtype() != out_spec[-1]):
                return None
            with V.set_ops_handler(Reads()):
                value = loop.make_loader()(list(indices))
            return ast.parse(str(value), mode='eval').body
    except (AttributeError, IndexError, KeyError, RuntimeError, TypeError, ValueError, SyntaxError):
        return None


def _spec(value):
    if (isinstance(value, torch.Tensor) and value.layout == torch.strided
            and value.dtype in (torch.float32, torch.bool) and not value.is_neg() and not value.is_conj()
            and all(type(i) is int for i in (*value.shape, *value.stride(), value.storage_offset()))
            and value.storage_offset() == 0):
        return value.device, tuple(value.shape), tuple(value.stride()), value.dtype


def _fresh_result(node):
    schema = getattr(node.target, '_schema', None)
    if (not schema or schema.is_mutable or len(schema.returns) != 1
            or schema.returns[0].alias_info is not None or node.target == torch.ops.aten._unsafe_view.default):
        return False
    value = _value(node)
    return not any(isinstance(_value(arg), torch.Tensor) and torch._C._is_alias_of(value, _value(arg))
                   for arg in node.all_input_nodes)


def fold_scalar_projections(gm, *, device_type='cuda', candidates=None):
    from torch._inductor.lowering import lowerings

    changed = 0
    for node in list(gm.graph.nodes if candidates is None else candidates):
        args = node.args
        if node.kwargs:
            if node.target not in (torch.ops.aten.maximum.default, torch.ops.aten.minimum.default):
                continue
            from ._patterns import _bind
            bound = _bind(node, ('self', 'other'))
            if not bound:
                continue
            args = (bound['self'], bound['other'])
        if (node.op != 'call_function' or not node.users
                or torch.Tag.pointwise not in getattr(node.target, 'tags', ())
                or node.target not in lowerings or node.target._schema.name.split('::')[0] not in ('aten', 'prims')
                or not args or any(not isinstance(arg, torch.fx.Node) for arg in args)):
            continue
        spec = _spec(_value(node))
        inputs = tuple(_spec(_value(arg)) for arg in args)
        if (spec is None or spec[0].type != device_type or not _fresh_result(node)
                or any(item is None or item[0] != spec[0] for item in inputs)):
            continue

        env = {}
        symbols = {}
        for i, arg in enumerate(args):
            if arg.target == torch.ops.aten.full.default and len(arg.args) >= 2 and type(arg.args[1]) in (int, float, bool):
                literal = arg.args[1]
                env[f'x{i}'] = bool(literal) if inputs[i][-1] == torch.bool else ctypes.c_float(literal).value
            else:
                comparison = arg.target in (torch.ops.aten.gt.Scalar, torch.ops.aten.lt.Scalar,
                                            torch.ops.aten.ge.Scalar, torch.ops.aten.le.Scalar,
                                            torch.ops.aten.eq.Scalar, torch.ops.aten.ne.Scalar)
                env[f'x{i}'] = symbols.setdefault(arg, _Input(inputs[i][-1], comparison=comparison))
        if not symbols or len(symbols) == len(args):
            continue
        body = _scalar_body(lowerings[node.target], inputs, tuple(arg not in symbols for arg in args), spec)
        if body is None:
            continue
        result = _expr(body, env, 0)
        source = next((arg for arg, symbol in symbols.items() if symbol is result), None)
        if source is None or _spec(_value(source)) != spec or set(source.users) != {node} or not _fresh_result(source):
            continue
        node.replace_all_uses_with(source)
        gm.graph.erase_node(node)
        changed += 1
    return changed
