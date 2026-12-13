"""Discover pure row producers by walking FX data dependencies; lower their SSA into a KL3 tile."""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
import hashlib
import json
import math
import operator
import os
from pathlib import Path

import torch
import torch.nn.functional as F
from torch._inductor import ir
from torch._inductor.lowering import empty_strided, register_lowering
from torch._inductor.select_algorithm import TritonTemplate, TritonTemplateKernel
from torch._inductor.virtualized import V

from ._model_inductor import _value
from ._p800_inductor_gelu import _on_p800
from ._p800_layernorm import toolchain_available
from ._p800_tile_codegen import (NORM_WIDTHS, fits_softmax, norm_rows_per_program,
                                 row_index, symbol, uses_welford, validate_expression)

_PRIMITIVES = {fn: name for name, funcs in {
    'add': (operator.add, torch.add, torch.ops.aten.add.Tensor, torch.ops.aten.add.Scalar),
    'sub': (operator.sub, torch.sub, torch.subtract, torch.ops.aten.sub.Tensor, torch.ops.aten.sub.Scalar),
    'mul': (operator.mul, torch.mul, torch.multiply, torch.ops.aten.mul.Tensor, torch.ops.aten.mul.Scalar),
    'neg': (operator.neg, torch.neg, torch.negative, torch.ops.aten.neg.default),
    'abs': (operator.abs, torch.abs, torch.absolute, torch.ops.aten.abs.default),
}.items() for fn in funcs}
_EVAL = dict(add=operator.add, sub=operator.sub, mul=operator.mul, neg=operator.neg, abs=operator.abs)
_prefer_rows = ContextVar('p800_prefer_row_producers', default=False)


@contextmanager
def prefer_row_producers():
    token = _prefer_rows.set(True)
    try:
        yield
    finally:
        _prefer_rows.reset(token)


def mode():
    if _prefer_rows.get():
        return 'auto'
    choice = os.getenv('FLAGTREE_P800_TILE_FUSION', 'global')
    if choice not in ('off', 'hand', 'auto', 'auto-softmax', 'graph', 'global'):
        raise ValueError(f'Unknown P800 tile fusion mode {choice}')
    return choice


def _metadata(n):
    v = _value(n)
    if (isinstance(v, torch.Tensor) and v.dtype == torch.float32 and v.device.type == 'cuda'
            and v.layout == torch.strided and all(type(d) is int and d > 0 for d in v.shape)
            and v.ndim > 0 and v.numel() <= 2**31-1 and v.is_contiguous()
            and not v.is_neg() and not v.is_conj()):
        return v
    return None


def _point(n):
    if not isinstance(n, torch.fx.Node) or not (
            n.op == 'call_function' and n.target in _PRIMITIVES or n.op == 'call_method' and n.target in _EVAL):
        return False
    op = _PRIMITIVES.get(n.target, n.target)
    if n.kwargs and not (op in ('add','sub') and dict(n.kwargs) == {'alpha': 1}):
        return False
    return len(n.args) == (1 if op in ('abs','neg') else 2) and all(
        isinstance(a, torch.fx.Node) or type(a) in (float,int) and abs(a) <= float.fromhex('0x1.fffffep127')
        for a in n.args)


def _program(root, members, opcode=None):
    steps, leaves, refs = [], [], {}
    def visit(x):
        key = x if isinstance(x, torch.fx.Node) else float(x).hex()
        if key in refs:
            return refs[key]
        if isinstance(x, torch.fx.Node):
            if x in members:
                step = [opcode(x) if opcode else _PRIMITIVES.get(x.target, x.target), *(visit(a) for a in x.args)]
            else:
                step = ['input', len(leaves)]
                leaves.append(x)
        else:
            step = ['constant', float(x)]
        idx = len(steps)
        steps.append(step)
        refs[key] = idx
        return idx
    visit(root)
    return steps, leaves


def _leaf_plan(root, members, shape, device, kind):
    steps, leaves = _program(root, members)
    if len(leaves) > 4 or (kind == 'softmax' and not fits_softmax(shape[-1], len(leaves))):
        return None
    sizes = []
    for leaf in leaves:
        v = _metadata(leaf)
        if v is None or v.device != device:
            return None
        try:
            row_index(v.shape, shape)
        except ValueError:
            return None
        sizes.append(list(v.shape))
    if not sizes or tuple(torch.broadcast_shapes(*sizes)) != tuple(shape):
        return None
    return steps, leaves, sizes


def _may_cross(n):
    if n.op in ('placeholder','get_attr') or _point(n) or n.target is operator.getitem:
        return True
    schema = getattr(n.target, '_schema', None)
    return bool(schema and schema.name.startswith('aten::') and not schema.is_mutable)


@lru_cache(None)
def _revision():
    base=Path(__file__).parent
    return hashlib.sha256(b''.join((base/name).read_bytes() for name in (
        '_p800_row_fusion.py','_p800_tile_codegen.py','_p800_layernorm.xpu','_p800_vector_rows.xpu'))).hexdigest()


def _anchor(n, kind):
    if n.op != 'call_function':
        return None
    if kind == 'softmax':
        packet = getattr(torch.ops.flagtree_p800, 'model_short_softmax', None)
        if packet is None or n.target != packet.default:
            return None
        args = dict(zip(('x','dim','revision'), n.args), **n.kwargs)
        x = args['x']
        v = _metadata(x)
        if v is not None and args['dim'] in (-1, v.ndim-1) and fits_softmax(v.shape[-1], 1):
            return x, None, None, 0.
    else:
        packet = getattr(torch.ops.flagtree_p800, 'vendor_layernorm', None)
        if packet is not None and n.target == packet.default:
            args = dict(zip(('x','shape','w','b','eps'),n.args), **n.kwargs)
            x, shape, w, b, eps = (args[k] for k in ('x','shape','w','b','eps'))
        elif n.target in (F.layer_norm, torch.ops.aten.layer_norm.default):
            args = dict(zip(('input','normalized_shape','weight','bias','eps','cudnn_enable'),n.args), **n.kwargs)
            x, shape = args['input'], args['normalized_shape']
            w,b,eps = args.get('weight'),args.get('bias'),args.get('eps',1e-5)
        else:
            return None
        v = _metadata(x)
        if (v is not None and tuple(shape) == (v.shape[-1],) and v.shape[-1] in NORM_WIDTHS
                and type(eps) in (int,float) and math.isfinite(eps)
                and all(_metadata(a) is not None and _value(a).device == v.device
                        and tuple(_value(a).shape) == tuple(shape) for a in (w,b) if a is not None)):
            return x,w,b,float(eps)
    return None


def _plans(gm, kind):
    graph = gm.graph
    for anchor in list(graph.nodes):
        target = _anchor(anchor, kind)
        if target is None:
            continue
        root,w,b,eps = target
        if not _point(root):
            continue
        v = _metadata(root)
        if not _on_p800(v.device) or not toolchain_available():
            continue
        # Only the root may escape; reconstruct live outputs in their original order.
        outside = [u for u in root.users if u is not anchor]
        position = {node:i for i,node in enumerate(graph.nodes)}
        if any(position[u] < position[anchor] for u in outside):
            continue
        members = {root}
        plan = _leaf_plan(root, members, v.shape, v.device, kind)
        if not plan:
            continue
        # Walk backwards. A second use within the region is legal. Cut the
        # edge when an intermediate is live outside, exceeds LM, or crosses a write.
        ordered = list(position)
        def can_move(n):
            return all(k in members or _may_cross(k) for k in ordered[position[n]+1:position[anchor]])
        if not can_move(root):
            continue
        for _ in range(7):
            extended = False
            for producer in plan[1]:
                if not _point(producer) or not set(producer.users) <= members or not can_move(producer):
                    continue
                if _metadata(producer) is None:
                    continue
                trial = _leaf_plan(root, members | {producer}, v.shape, v.device, kind)
                if trial:
                    members.add(producer)
                    plan = trial
                    extended = True
                    break
            if not extended:
                break
        yield anchor, target, members, plan, position


def layernorm_comparison(gm):
    """Calibrate a pure FP32 row tile once, without using SDK statistics as ground truth."""
    for anchor, (root, w, b, eps), members, _, nodes in _plans(gm, 'layernorm'):
        if not uses_welford(eps) or any(n.op not in ('placeholder', 'get_attr', 'output')
                              and n is not anchor and n not in members for n in nodes):
            continue
        output = next(n for n in nodes if n.op == 'output').args[0]
        boxed = isinstance(output, (tuple, list))
        leaves = tuple(output) if boxed else (output,)
        if anchor not in leaves or any(n is not anchor and n is not root for n in leaves):
            continue
        # Replay the original FP32 operations in FX order, preserving broadcast and rounding.
        graph = torch.fx.Graph()
        env = {}
        for n in nodes:
            if n is not anchor and n.op != 'output':
                env[n] = graph.node_copy(n, env.__getitem__)
        graph.output((env[root], env.get(w), env.get(b)))
        operands = torch.fx.GraphModule(gm, graph)

        def prepare(args):
            residual, weight, bias = operands(*args)

            def fp64(t):
                return None if t is None else t.detach().cpu().double()

            gold = F.layer_norm(fp64(residual), (residual.size(-1),), fp64(weight), fp64(bias), eps)

            def compare(result, tolerance):
                if boxed != isinstance(result, (tuple, list)):
                    raise ValueError('LayerNorm output structure changed')
                for node, value in zip(leaves, result if boxed else (result,), strict=True):
                    if value.device != residual.device or value.dtype != torch.float32 or value.shape != residual.shape:
                        raise ValueError('LayerNorm output contract changed')
                    if node is anchor:
                        torch.testing.assert_close(fp64(value), gold, equal_nan=True, **tolerance)
                    elif not torch.equal(value.contiguous().view(torch.int32), residual.contiguous().view(torch.int32)):
                        raise ValueError('LayerNorm residual bits changed')
            return compare
        return prepare
    return None


def has_residual_norm_plan(gm):
    for _, target, _, _, _ in _plans(gm, 'layernorm'):
        root = target[0]
        if _PRIMITIVES.get(root.target, root.target) == 'add':
            return True
    return False


def discover(gm, kind):
    graph = gm.graph
    records = [emit(graph, anchor, kind, target, members, plan, position)
               for anchor, target, members, plan, position in _plans(gm, kind)]
    if records:
        graph.lint()
        gm.recompile()
    return records


def emit(graph, anchor, kind, target, members, plan, position):
    root, w, b, eps = target
    v = _metadata(root)
    outside = [u for u in root.users if u is not anchor]
    steps, leaves, sizes = plan
    affine = {(False,False):0,(True,True):1,(True,False):2,(False,True):3}[w is not None,b is not None]
    spec = json.dumps([kind, steps, sizes, bool(outside), affine, eps], separators=(',',':'))
    with graph.inserting_before(anchor):
        call = graph.call_function(torch.ops.flagtree_p800.tile_row.default,
                                   (leaves,w,b,spec,_revision()))
        out = graph.call_function(operator.getitem,(call,0))
        out.meta = dict(anchor.meta)
        if outside:
            extra = graph.call_function(operator.getitem,(call,1))
            extra.meta = dict(root.meta)
            for u in outside:
                u.replace_input_with(root,extra)
    anchor.replace_all_uses_with(out)
    record = dict(kind=kind, symbol=symbol(spec), steps=steps, shape=list(v.shape),
                        input_shapes=sizes, extra_output=bool(outside), outputs=1+bool(outside),
                        broadcast=any(s != list(v.shape) for s in sizes))
    graph.erase_node(anchor)
    for n in sorted(members, key=position.get, reverse=True):
        graph.erase_node(n)
    return record


@torch.library.custom_op('flagtree_p800::tile_row', mutates_args=())
def _op(inputs: list[torch.Tensor], weight: torch.Tensor | None, bias: torch.Tensor | None,
        spec: str, revision: str) -> tuple[torch.Tensor, torch.Tensor]:
    kind,steps,_,dual,_,eps = json.loads(spec)
    validate_expression(steps, len(inputs))
    values = []
    for op,*args in steps:
        if op == 'input': result = inputs[args[0]]
        elif op == 'constant': result = args[0]
        else: result = _EVAL[op](*(values[i] for i in args))
        values.append(result)
    x = values[-1]
    y = x.softmax(-1) if kind == 'softmax' else F.layer_norm(x, (x.shape[-1],), weight,bias,eps)
    return y, x.clone() if dual else x.new_empty((0,))


@_op.register_fake
def _fake(inputs, weight, bias, spec, revision):
    shape = torch.broadcast_shapes(*(x.shape for x in inputs))
    return inputs[0].new_empty(shape), inputs[0].new_empty(shape if json.loads(spec)[3] else (0,))


class _Kernel(TritonTemplateKernel):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._register_extra_template_env_fns(self.emit_row)

    def emit_row(self, name, args):
        with self.create_subgraph_body('<STORE_OUTPUT>'):
            out = self.args.output(self.output_node.get_name())
        return self._register_hook('<STORE_OUTPUT>', lambda: f'tle.raw.call({name}, ({args}, {out}, tl.program_id(0)))')


class _Template(TritonTemplate):
    kernel_type = _Kernel


@lru_cache(None)
def _template(spec, names):
    name = symbol(spec)
    args = ', '.join(names)
    kernel_inputs = ', '.join(f'"{n}"' for n in names)
    source = ('\nimport triton.experimental.tle as tle\n'
              'from triton.experimental.graph_fusion._p800_tile_codegen import raw_handle\n'
              f'{name} = raw_handle({spec!r})\n'
              '{{def_kernel('+kernel_inputs+')}}\n    {{emit_row("'+name+'", "'+args+'")}}\n')
    return _Template(name, lambda *args:(args[-1]['PROGS'],1,1), source)


@register_lowering(torch.ops.flagtree_p800.tile_row.default,type_promotion_kind=None)
def _lower(inputs, weight, bias, spec, revision):
    from torch._inductor.lowering import fallback_handler
    from ._p800_model_layernorm import _ResidualBuffer
    kind, steps, shapes, dual, affine, eps = json.loads(spec)
    validate_expression(steps, len(inputs))
    device = inputs[0].get_device()
    if ([list(x.get_size()) for x in inputs] != shapes or device.type != 'cuda'
            or not _on_p800(device) or not toolchain_available()
            or any(x.get_device()!=device or x.get_dtype()!=torch.float32 for x in inputs)):
        return fallback_handler(torch.ops.flagtree_p800.tile_row.default,add_to_fallback_set=False)(
            inputs,weight,bias,spec,revision)
    shape = list(torch.broadcast_shapes(*shapes))
    strides = list(ir.FlexibleLayout.contiguous_strides(shape))
    rows = math.prod(shape[:-1])
    layout = ir.FixedLayout(device, torch.float32, shape, strides)
    names = [f'X{i}' for i in range(len(inputs))]
    # An exact-stride request on a lazy Pointwise can make a consumer-private
    # copy. Realize a reused FX producer once, before selecting its ABI layout.
    fx_inputs = V.graph.current_node.args[0]
    for source, x in zip(fx_inputs, inputs):
        if isinstance(source, torch.fx.Node) and len(source.users) > 1:
            ir.ExternKernel.realize_input(x)
    args = [ir.ExternKernel.require_exact_strides(x,list(ir.FlexibleLayout.contiguous_strides(x.get_size()))) for x in inputs]
    reuse = None
    if ':private-row:' in revision:
        from ._p800_storage_contract import owned_ir_buffer, private_slot
        slot = private_slot(V.graph.current_node)
        if (slot is not None and revision.endswith(':private-row:' + str(slot))
                and owned_ir_buffer(args, slot) and args[slot].get_name() == inputs[slot].get_name()):
            layout = ir.MutationLayoutSHOULDREMOVE(args[slot])
            reuse = inputs[slot]
    for name,x in [('W',weight),('S',bias)]:
        if x is not None:
            names.append(name)
            args.append(ir.ExternKernel.require_exact_strides(x,[1]))
    expected = {(False,False):0,(True,True):1,(True,False):2,(False,True):3}[weight is not None,bias is not None]
    if affine!=expected or any(x.get_device()!=device or x.get_dtype()!=torch.float32 or list(x.get_size())!=[shape[-1]]
                              for x in (weight,bias) if x is not None):
        raise ValueError('Tile affine input mismatch')
    extra = empty_strided(shape if dual else [0], strides if dual else [1],dtype=torch.float32,device=device)
    if dual:
        extra.realize()
        args.append(extra)
        names.append('R')
    if kind == 'softmax':
        programs = min(rows, 12)
    else:
        block = norm_rows_per_program(rows)
        programs = (rows + block - 1) // block
    choice = _template(spec, tuple(names)).generate(args, layout, num_stages=1, num_warps=4,
            mutated_inputs=[extra] if dual else None, PROGS=programs)
    out = ir.TensorBox.create(_ResidualBuffer(choice,extra)) if dual else choice.output_node()
    V.graph.no_fuse_buffer_names.add(out.get_name())
    if dual:
        V.graph.no_fuse_buffer_names.add(extra.get_name())
    # The mutation is registered as an operation above. Downstream extern
    # kernels must receive the actual storage, not the mutation's virtual name.
    return (out if reuse is None else reuse),extra
