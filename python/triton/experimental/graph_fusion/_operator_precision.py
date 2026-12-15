"""Precision boundaries for an original-dtype graph, before fusion rewrites.

Storage dtype is not an arithmetic or accumulator contract. In particular a
native half Linear must not be replaced by a widened aten.mm merely because
some pointwise kernels compute in float. This policy keeps native compute
nodes opaque and lets Inductor schedule explicit conversions around them.
"""
import operator
import hashlib
import threading

import torch
import torch.nn.functional as F
from torch import fx
from torch.utils._pytree import tree_leaves


LOW = (torch.float16, torch.bfloat16)
_LIBRARIES = {}
_REGISTRATION_LOCK = threading.RLock()


def _lower_direct(target, native):
    # The custom schema is an AOT boundary, not a runtime Python wrapper.
    # Emit the exact native ATen entry after scheduling has kept that boundary.
    from torch._inductor.lowering import register_lowering, fallback_handler
    @register_lowering(target, type_promotion_kind=None)
    def lower(*args, **kwargs):
        return fallback_handler(native, add_to_fallback_set=False)(*args, **kwargs)


def _lower_reviewed(target, op):
    from torch._inductor.lowering import register_lowering, fallback_handler
    if op is _relu:
        _lower_direct(target, torch.ops.aten.relu.default)
    elif op is _clamp:
        _lower_direct(target, torch.ops.aten.clamp.default)
    elif op is _embedding_bag:
        @register_lowering(target, type_promotion_kind=None)
        def lower(ids, weight, offsets, mode, last, padding, sample_weights):
            if offsets is None:
                # F.embedding_bag builds the implicit offsets for a 2D input.
                return fallback_handler(target, add_to_fallback_set=False)(
                    ids, weight, offsets, mode, last, padding, sample_weights)
            native = torch.ops.aten.embedding_bag.padding_idx
            return fallback_handler(native, add_to_fallback_set=False)(
                weight, ids, offsets, False, {'sum': 0, 'mean': 1, 'max': 2}[mode],
                False, sample_weights, last, padding)[0]
    elif op is _matmul:
        @register_lowering(target, type_promotion_kind=None)
        def lower(x, y, kind):
            native = getattr(torch.ops.aten, kind).default
            return fallback_handler(native, add_to_fallback_set=False)(x, y)
    elif op is _linear and hasattr(torch.ops._dynamo_workaround, 'linear'):
        @register_lowering(target, type_promotion_kind=None)
        def lower(x, w, b):
            # Only the vendor entry preserves P800 Linear's matrix mode and
            # bias behavior. aten.linear is not an interchangeable substitute.
            native = torch.ops._dynamo_workaround.linear.default if x.get_device().type == 'cuda' else target
            return fallback_handler(native, add_to_fallback_set=False)(x, w, b)


def _native_schema(op):
    """Keep an unreviewed pure ATen operation opaque instead of promoting it."""
    schema = getattr(op, '_schema', None)
    if schema is None or any(a.alias_info is not None for a in (*schema.arguments, *schema.returns)):
        return None
    with _REGISTRATION_LOCK:
        if op not in _LIBRARIES:
            text = str(schema)
            name = 'precision_native_' + hashlib.sha256(text.encode()).hexdigest()[:24]
            lib = torch.library.Library('flagtree_p800', 'FRAGMENT')
            lib.define(name + text[text.index('('):])
            lib.impl(name, op, 'CompositeExplicitAutograd')
            torch.library.register_fake('flagtree_p800::' + name)(lambda *args, **kwargs: op(*args, **kwargs))
            _LIBRARIES[op] = (lib, getattr(torch.ops.flagtree_p800, name).default)
        return _LIBRARIES[op][1]


def _value(node):
    return node.meta.get('example_value', node.meta.get('val')) if isinstance(node, fx.Node) else node


# The XMLIR forward schema returns aliases of two private output buffers.
# AOT can functionalize the writes, but cannot functionalize aliased returns.
@torch.library.custom_op('flagtree_p800::rms_write', mutates_args=('y', 'rstd'))
def _rms_write(x: torch.Tensor, eps: float, is_rstd: bool, scale: torch.Tensor | None,
               y: torch.Tensor, rstd: torch.Tensor) -> None:
    torch.ops.custom_ops.rms_layer_norm.default(x, eps, is_rstd, scale, y=y, rstd=rstd)


@_rms_write.register_fake
def _rms_write_fake(x, eps, is_rstd, scale, y, rstd):
    return None


def protect_p800_rms(gm):
    """Keep the vendor writes and redirect returned aliases to their owners."""
    packet = getattr(torch.ops.custom_ops, 'rms_layer_norm', None)
    target = getattr(packet, 'default', None)
    schema = ('custom_ops::rms_layer_norm(Tensor x, float eps, bool is_rstd=False, '
              'Tensor? scale=None, *, Tensor(a!) y, Tensor(b!) rstd) -> (Tensor(a!), Tensor(b!))')
    if target is None or str(target._schema) != schema:
        return 0
    count = 0
    for node in list(gm.graph.nodes):
        if node.op != 'call_function' or node.target not in (packet, target):
            continue
        keys = ('x', 'eps', 'is_rstd', 'scale')
        if len(node.args) > len(keys) or set(node.kwargs).intersection(keys[:len(node.args)]):
            continue
        bound = dict(zip(keys, node.args), **node.kwargs)
        if set(bound) - {*keys, 'y', 'rstd'} or not {'x', 'eps', 'y', 'rstd'} <= bound.keys():
            continue
        args = (bound['x'], bound['eps'], bound.get('is_rstd', False), bound.get('scale'))
        outputs = (bound['y'], bound['rstd'])
        # Restrict this rewrite to fresh storage. Never hide an input mutation
        # or change the graph's public output/alias contract.
        if (outputs[0] is outputs[1] or any(not isinstance(out, fx.Node) or out.op != 'call_method'
                or out.target != 'new_empty' or any(user < node for user in out.users) for out in outputs)):
            continue
        users = list(node.users)
        if any(user.op != 'call_function' or user.target is not operator.getitem
               or len(user.args) != 2 or type(user.args[1]) is not int or user.args[1] not in (-2, -1, 0, 1)
               for user in users):
            continue
        for user in users:
            user.replace_all_uses_with(outputs[user.args[1]])
            gm.graph.erase_node(user)
        node.target = _rms_write._opoverload
        node.args, node.kwargs = (*args, *outputs), {}
        node.meta.pop('example_value', None)
        node.meta.pop('val', None)
        count += 1
    if count:
        gm.graph.lint()
        gm.recompile()
    return count


def protect_p800_direct(gm, config_patches):
    """Apply the P800 graph policies before the direct candidate returns."""
    from torch._inductor.lowering import make_fallback
    aten = torch.ops.aten
    cat = (torch.cat, torch.concat, torch.concatenate, aten.cat, aten.cat.default,
           aten.concat, aten.concat.default, aten.concatenate, aten.concatenate.default)
    matrices = ('mm', 'bmm', 'addmm', 'baddbmm', 'matmul', 'linear')
    entries = {torch.mm, torch.bmm, torch.addmm, torch.baddbmm, torch.matmul, operator.matmul, F.linear}
    for name in matrices:
        packet = getattr(aten, name)
        entries.update((packet, packet.default))
    changed = False
    matrix = False
    for node in gm.graph.nodes:
        if node.op == 'call_method' and node.target in matrices:
            matrix = True
        if node.op != 'call_function':
            continue
        matrix |= node.target in entries or str(node.target) in (
            '_dynamo_workaround.linear', '_dynamo_workaround.linear.default')
        if node.target not in cat or len(node.args) > 2:
            continue
        kw = dict(node.kwargs)
        if 'axis' in kw and 'dim' not in kw and node.target in (torch.cat, torch.concat, torch.concatenate):
            kw['dim'] = kw.pop('axis')
        if set(kw) - {'tensors', 'dim'} or set(kw).intersection(('tensors', 'dim')[:len(node.args)]):
            continue
        tensors = node.args[0] if node.args else kw.get('tensors')
        dim = node.args[1] if len(node.args) == 2 else kw.get('dim', 0)
        if not isinstance(tensors, (list, tuple)) or not tensors or type(dim) is not int:
            continue
        # A missing or symbolic stride is not evidence of contiguous storage.
        values = [_value(x) for x in tensors]
        if all(isinstance(x, torch.Tensor) and x.layout == torch.strided
               and all(type(d) is int for d in (*x.shape, *x.stride())) and x.is_contiguous()
               for x in values):
            continue
        opaque = _native_schema(aten.cat.default)
        make_fallback(opaque, warn=False)
        _lower_direct(opaque, aten.cat.default)
        node.target, node.args, node.kwargs = opaque, (list(tensors), dim), {}
        changed = True
    if changed:
        gm.graph.lint()
        gm.recompile()
    if matrix:
        # M08: avoid a separate shape-padding graph capture in cold selection.
        # Keep explicit caller choices and the independent whole-graph timer.
        config_patches = dict(config_patches or {})
        config_patches.setdefault('shape_padding', False)
    return config_patches


def _tensors(tree):
    return [v for n in tree_leaves(tree) for v in tree_leaves(_value(n)) if isinstance(v, torch.Tensor)]


def _minmax_call(node):
    """Resolve pure ReLU and clamp spellings without changing their ATen overload."""
    target = node.target
    aten = torch.ops.aten
    if node.op == 'call_method':
        if target not in ('clamp', 'relu'):
            return None
        clamp = target == 'clamp'
    elif node.op == 'call_function':
        if target not in (torch.clamp, aten.clamp.default, aten.clamp.Tensor,
                          F.relu, torch.relu, aten.relu.default):
            return None
        clamp = target in (torch.clamp, aten.clamp.default, aten.clamp.Tensor)
    else:
        return None
    first = 'self' if hasattr(target, '_schema') or node.op == 'call_method' else 'input'
    names = (first, 'min', 'max') if clamp else ((first, 'inplace') if target is F.relu else (first,))
    if (len(node.args) > len(names) or set(node.kwargs) - set(names)
            or set(node.kwargs).intersection(names[:len(node.args)])):
        return None
    bound = dict(zip(names, node.args), **node.kwargs)
    if first not in bound or not isinstance(_value(bound[first]), torch.Tensor):
        return None
    if not clamp:
        return (aten.relu.default, (bound[first],)) if bound.get('inplace', False) is False else None
    limits = (bound.get('min'), bound.get('max'))
    supplied = [v for v in limits if v is not None]
    if not supplied:
        return None
    if all(isinstance(_value(v), torch.Tensor) for v in supplied) and target is not aten.clamp.default:
        return aten.clamp.Tensor, (bound[first], *limits)
    if all(type(v) in (int, float) for v in supplied) and target is not aten.clamp.Tensor:
        return aten.clamp.default, (bound[first], *limits)
    return None


def review_precision(gm):
    """Audit every compute node, without inferring arithmetic from its name."""
    records = []
    for node in gm.graph.nodes:
        if not node.op.startswith('call_'):
            continue
        inputs, outputs = _tensors((node.args, node.kwargs)), _tensors(node)
        low = any(v.dtype in LOW for v in inputs + outputs)
        known = bool(outputs) and all(not v.is_floating_point() or v.dtype == torch.float32
                                      for v in inputs + outputs)
        row = dict(node=node.name, operator=str(node.target),
                   input_dtypes=[str(v.dtype) for v in inputs],
                   output_dtypes=[str(v.dtype) for v in outputs],
                   consumer_dtypes={n.name: [str(v.dtype) for v in _tensors(n)] for n in node.users},
                   internal_arithmetic='not_established', accumulator='not_established',
                   rounding='preserve_graph_casts',
                   action='review_fp32_region' if known else 'preserve_native_precision',
                   contains_low_precision=low)
        # These statements refer to the decoded P800 samples, not a claim
        # about every shape, dtype, SDK version or internal accumulator stage.
        minmax = _minmax_call(node)
        if minmax and any(v.dtype == torch.float16 for v in inputs):
            target, args = minmax
            if target is torch.ops.aten.relu.default or (
                    target is torch.ops.aten.clamp.default and None not in args[1:]):
                row['evidence'] = 'P800 FP16 ReLU and two-scalar clamp samples contain half min/max instructions (M06)'
            elif target is torch.ops.aten.clamp.default:
                row['evidence'] = 'P800 one-sided scalar clamp uses half min/max and the missing bound saturates infinity at the half finite limit (M64)'
            else:
                row['evidence'] = 'P800 tensor clamp basic has FP32 min/max; omitted bounds still depend on storage dtype (M64)'
        elif low and ('linear' in str(node.target) or node.target in
                      (torch.mm, torch.matmul, torch.bmm, torch.addmm)):
            row['evidence'] = 'P800 sampled Linear modes 37/8 differ; FP16 mm mode 5; accumulator not inferred (M60)'
        node.meta['f06_precision_contract'] = dict(row)
        records.append(row)
    return records


# Explicit op boundaries survive AOT decomposition. The implementations use
# the original vendor entry and original dtype, including its rounding. No
# tensor values, model parameters or outputs are cached by these wrappers.
@torch.library.custom_op('flagtree_p800::precision_linear', mutates_args=())
def _linear(x: torch.Tensor, w: torch.Tensor, b: torch.Tensor | None) -> torch.Tensor:
    return F.linear(x, w, b)


@_linear.register_fake
def _linear_fake(x, w, b):
    return torch.empty((*x.shape[:-1], w.shape[0]), dtype=x.dtype, device=x.device)


def _linear_operands(node):
    names = ('input', 'weight', 'bias')
    kwargs = node.kwargs
    if node.target is F.linear and 'out' in kwargs and kwargs['out'] is None:
        kwargs = {k: v for k, v in kwargs.items() if k != 'out'}
    if (len(node.args) > len(names) or set(kwargs) - set(names)
            or set(kwargs).intersection(names[:len(node.args)])):
        return None
    bound = dict(zip(names, node.args), **kwargs)
    if 'input' in bound and 'weight' in bound:
        return bound['input'], bound['weight'], bound.get('bias')


def vendor_fp16_linear_sites(gm):
    from torch.fx.experimental.symbolic_shapes import statically_known_true
    from ._p800_guard_combinations import has_cuda_autocast
    from ._p800_inductor_gelu import _on_p800

    vendor = getattr(torch.ops._dynamo_workaround, 'linear', None)
    if vendor is None or has_cuda_autocast(gm.graph):
        return
    devices = {}
    for node in gm.graph.nodes:
        if node.op != 'call_function' or node.target not in (vendor, vendor.default, F.linear):
            continue
        args = _linear_operands(node)
        if args is None or args[0] is None or args[1] is None:
            continue
        tensors = [_value(arg) for arg in args if arg is not None]
        if not all(isinstance(t, torch.Tensor) and t.dtype == torch.float16 and t.layout == torch.strided
                   for t in tensors) or len(tensors) < 2:
            continue
        x, w = tensors[:2]
        if (x.device.type != 'cuda' or any(t.device != x.device for t in tensors)
                or (torch.is_grad_enabled() and any(t.requires_grad for t in tensors))
                or not x.ndim or w.ndim != 2 or not statically_known_true(x.shape[-1] == w.shape[1])):
            continue
        if len(tensors) == 3 and (tensors[2].ndim != 1 or not statically_known_true(tensors[2].shape[0] == w.shape[0])):
            continue
        if x.device not in devices:
            devices[x.device] = _on_p800(x.device)
        if devices[x.device]:
            yield node, args


def retain_vendor_fp16_linear(gm):
    from torch._inductor.lowering import make_fallback
    sites = list(vendor_fp16_linear_sites(gm))
    if sites:
        target = _linear._opoverload
        make_fallback(target, warn=False)
        _lower_reviewed(target, _linear)
        for node, args in sites:
            node.target, node.args, node.kwargs = target, args, {}


@torch.library.custom_op('flagtree_p800::precision_matmul', mutates_args=())
def _matmul(x: torch.Tensor, y: torch.Tensor, kind: str) -> torch.Tensor:
    return {'mm': torch.mm, 'bmm': torch.bmm, 'matmul': torch.matmul}[kind](x, y)


@_matmul.register_fake
def _matmul_fake(x, y, kind):
    return {'mm': torch.mm, 'bmm': torch.bmm, 'matmul': torch.matmul}[kind](x, y)


@torch.library.custom_op('flagtree_p800::precision_relu', mutates_args=())
def _relu(x: torch.Tensor) -> torch.Tensor:
    return torch.relu(x)


@_relu.register_fake
def _relu_fake(x):
    return torch.relu(x)


@torch.library.custom_op('flagtree_p800::precision_clamp', mutates_args=())
def _clamp(x: torch.Tensor, minimum: float | None, maximum: float | None) -> torch.Tensor:
    return torch.clamp(x, min=minimum, max=maximum)


@_clamp.register_fake
def _clamp_fake(x, minimum, maximum):
    return torch.clamp(x, min=minimum, max=maximum)


@torch.library.custom_op('flagtree_p800::precision_conv2d', mutates_args=())
def _conv2d(x: torch.Tensor, w: torch.Tensor, b: torch.Tensor | None,
            stride: list[int], padding: list[int], dilation: list[int], groups: int) -> torch.Tensor:
    return F.conv2d(x, w, b, stride, padding, dilation, groups)


@_conv2d.register_fake
def _conv2d_fake(x, w, b, stride, padding, dilation, groups):
    return F.conv2d(x, w, b, stride, padding, dilation, groups)


@torch.library.custom_op('flagtree_p800::precision_embedding', mutates_args=())
def _embedding(ids: torch.Tensor, w: torch.Tensor, padding: int | None,
               norm_type: float, scale_grad: bool, sparse: bool) -> torch.Tensor:
    return F.embedding(ids, w, padding, None, norm_type, scale_grad, sparse)


@_embedding.register_fake
def _embedding_fake(ids, w, padding, norm_type, scale_grad, sparse):
    return F.embedding(ids, w, padding, None, norm_type, scale_grad, sparse)


@torch.library.custom_op('flagtree_p800::precision_norm', mutates_args=())
def _norm(x: torch.Tensor, p: float, dim: list[int] | None, keepdim: bool) -> torch.Tensor:
    return x.norm(p=p, dim=dim, keepdim=keepdim)


@_norm.register_fake
def _norm_fake(x, p, dim, keepdim):
    return x.norm(p=p, dim=dim, keepdim=keepdim)


@torch.library.custom_op('flagtree_p800::precision_normalize', mutates_args=())
def _normalize(x: torch.Tensor, p: float, dim: int, eps: float) -> torch.Tensor:
    return F.normalize(x, p=p, dim=dim, eps=eps)


@_normalize.register_fake
def _normalize_fake(x, p, dim, eps):
    return F.normalize(x, p=p, dim=dim, eps=eps)


@torch.library.custom_op('flagtree_p800::precision_embedding_bag', mutates_args=())
def _embedding_bag(ids: torch.Tensor, weight: torch.Tensor, offsets: torch.Tensor | None,
                   mode: str, last: bool, padding: int | None, sample_weights: torch.Tensor | None) -> torch.Tensor:
    return F.embedding_bag(ids, weight, offsets, mode=mode, include_last_offset=last,
                           padding_idx=padding, per_sample_weights=sample_weights)


@_embedding_bag.register_fake
def _bag_fake(ids, weight, offsets, mode, last, padding, sample_weights):
    return F.embedding_bag(ids, weight, offsets, mode=mode, include_last_offset=last,
                           padding_idx=padding, per_sample_weights=sample_weights)


def _bag_operands(node):
    names = ('input', 'weight', 'offsets', 'max_norm', 'norm_type', 'scale_grad_by_freq',
             'mode', 'sparse', 'per_sample_weights', 'include_last_offset', 'padding_idx')
    if (len(node.args) > len(names) or set(node.kwargs) - set(names)
            or set(names[:len(node.args)]) & node.kwargs.keys()):
        return None
    bound = dict(zip(names, node.args), **node.kwargs)
    ids, weight, offsets = (bound.get(k) for k in names[:3])
    x, w, o = map(_value, (ids, weight, offsets))
    mode = bound.get('mode', 'mean')
    last = bound.get('include_last_offset', False)
    pad = bound.get('padding_idx')
    sample = bound.get('per_sample_weights')
    # max_norm mutates the weight. Sparse gradients, malformed indices,
    # and mixed sample weights must retain the original functional call.
    if (bound.get('max_norm') is not None or bound.get('sparse', False) is not False
            or bound.get('scale_grad_by_freq', False) is not False
            or type(mode) is not str or mode not in ('sum', 'mean', 'max')
            or type(last) is not bool or (pad is not None and type(pad) is not int)
            or not isinstance(x, torch.Tensor) or not isinstance(w, torch.Tensor)
            or w.ndim != 2 or w.dtype not in LOW or x.dtype not in (torch.int32, torch.int64)
            or x.device != w.device):
        return None
    if offsets is None:
        if x.ndim != 2:
            return None
    elif (x.ndim != 1 or not isinstance(o, torch.Tensor) or o.ndim != 1
          or o.dtype != x.dtype or o.device != w.device):
        return None
    if sample is not None:
        v = _value(sample)
        if (mode != 'sum' or not isinstance(v, torch.Tensor) or v.device != w.device
                or v.dtype != w.dtype or v.shape != x.shape):
            return None
    return ids, weight, offsets, mode, last, pad, sample


def preserve_native_compute(gm):
    """Protect reviewed pure native entries; retain all other original nodes.

No cast is removed here. In-place/out= forms are never replaced with pure
ops. Unknown arithmetic is not authorized for FP32 promotion by this pass.
"""
    from torch._inductor.lowering import make_fallback
    from ._fp32_compute_regions import _scaled_add_args
    records = review_precision(gm)
    by_name = {r['node']: r for r in records}
    mm = {torch.mm: 'mm', torch.bmm: 'bmm', torch.matmul: 'matmul', operator.matmul: 'matmul',
          torch.ops.aten.mm.default: 'mm', torch.ops.aten.bmm.default: 'bmm',
          torch.ops.aten.matmul.default: 'matmul'}
    pure = {torch.sigmoid: torch.ops.aten.sigmoid.default, torch.exp: torch.ops.aten.exp.default,
            torch.sqrt: torch.ops.aten.sqrt.default, torch.cat: torch.ops.aten.cat.default,
            torch.stack: torch.ops.aten.stack.default,
            F.scaled_dot_product_attention: torch.ops.aten.scaled_dot_product_attention.default}
    views = {'view', 'reshape', 'flatten', 'transpose', 'permute', 'expand', 'unsqueeze',
             'squeeze', 't', 'contiguous', 'clone', 'detach', 'to', 'type_as', 'float', 'half', 'bfloat16'}
    widened_pointwise = (operator.add, operator.mul, torch.add, torch.mul)
    for node in gm.graph.nodes:
        row = by_name.get(node.name)
        if row is None:
            continue
        # The captured vendor entry needs the reviewed fake ABI for FP32 too.
        # Otherwise AOT can execute Hydra's data_ptr checks on FakeTensors.
        # Preserve only an already captured vendor/custom Linear here; this
        # must not turn an ordinary FP32 aten.linear into a forced fallback.
        if node.op == 'call_function' and (node.target is _linear._opoverload or
                str(node.target) in ('_dynamo_workaround.linear', '_dynamo_workaround.linear.default')):
            args = _linear_operands(node)
            if args is not None:
                node.target = _linear._opoverload
                node.args = args
                node.kwargs = {}
                make_fallback(node.target, warn=False)
                _lower_reviewed(node.target, _linear)
                row.update(action='native_compute_boundary', retained_entry=str(node.target))
            else:
                row['action'] = 'native_candidate_required'
            node.meta['f06_precision_contract'] = dict(row)
            continue
        minmax = _minmax_call(node)
        native_clamp = (minmax and (minmax[0] is torch.ops.aten.clamp.Tensor or
                        minmax[0] is torch.ops.aten.clamp.default and None in minmax[1][1:])
                        and set(row['input_dtypes']) <= {'torch.float16', 'torch.float32'})
        if not row['contains_low_precision'] and not native_clamp:
            continue
        if native_clamp:
            # Keep tensor bounds live and preserve the Scalar ABI for one-sided
            # bounds. Both are lowered by the generic native-schema path below.
            node.op, node.target, node.args, node.kwargs = 'call_function', minmax[0], minmax[1], {}
            minmax = None
        if 'torch.float16' in row['input_dtypes'] and (
                node.op == 'call_function' and node.target is torch.add or
                node.op == 'call_method' and node.target == 'add'):
            scaled = _scaled_add_args(node)
            if scaled is not None:
                left, right, alpha = scaled
                if (set(node.kwargs) <= {'input', 'other', 'alpha'}
                        and isinstance(_value(left), torch.Tensor) and isinstance(_value(right), torch.Tensor)
                        and type(_value(alpha)) in (int, float)):
                    # Keep the Tensor overload opaque through AOT, including its scalar argument.
                    node.op, node.target = 'call_function', torch.ops.aten.add.Tensor
                    node.args, node.kwargs = (left, right), {'alpha': alpha}
                else:
                    row['action'] = 'native_candidate_required'
                    node.meta['f06_precision_contract'] = dict(row)
                    continue
        op, args = None, None
        if node.op == 'call_function' and node.target is F.dropout:
            bound = dict(zip(('input', 'p', 'training', 'inplace'), node.args), **node.kwargs)
            if (len(node.args) <= 4 and not set(bound)-{'input', 'p', 'training', 'inplace'}
                    and 'input' in bound and bound.get('training', True) is False):
                # Evaluation dropout aliases its input. Leave the original
                # operation for AOT, rather than pretending it returns a copy.
                row['action'] = 'retain_inference_identity'
                node.meta['f06_precision_contract'] = dict(row)
                continue
        if node.op == 'call_function' and node.target is operator.iadd:
            if (len(node.args) == 2 and not node.kwargs and
                    all(isinstance(_value(n), torch.Tensor) for n in node.args)):
                # AOT functionalization must see the mutation and its aliases.
                # Do not replace this with the pure add custom operator.
                row['action'] = 'retain_dtype_mutation'
                node.meta['f06_precision_contract'] = dict(row)
                continue
        if ((node.op == 'call_function' and node.target is torch.sum) or
                (node.op == 'call_method' and node.target == 'sum')):
            bound = dict(zip(('input', 'dim', 'keepdim'), node.args), **node.kwargs)
            dim = bound.get('dim')
            if (len(node.args) <= 3 and not set(bound)-{'input', 'dim', 'keepdim', 'dtype'}
                    and 'input' in bound and type(bound.get('keepdim', False)) is bool
                    and (dim is None or type(dim) is int or isinstance(dim, (tuple, list))
                         and all(type(d) is int for d in dim))):
                target = torch.ops.aten.sum.dim_IntList
                opaque = _native_schema(target)
                make_fallback(opaque, warn=False)
                _lower_direct(opaque, target)
                node.op, node.target = 'call_function', opaque
                node.args = (bound['input'], [dim] if type(dim) is int else dim,
                             bound.get('keepdim', False))
                node.kwargs = {'dtype': bound['dtype']} if 'dtype' in bound else {}
                row.update(action='native_compute_boundary', retained_entry=str(opaque))
                node.meta['f06_precision_contract'] = dict(row)
                continue
        if node.op == 'call_function' and str(node.target) == 'flagtree_p800.model_layernorm.default':
            row.update(action='reviewed_fp32_template', internal_arithmetic='FP32', accumulator='FP32',
                       rounding='template final stores only', retained_entry=str(node.target))
            node.meta['f06_precision_contract'] = dict(row)
            continue
        if node.op == 'call_function' and str(node.target).startswith('flagtree_p800.vendor_'):
            row['action'] = 'native_compute_boundary'
            row['retained_entry'] = str(node.target)
            node.meta['f06_precision_contract'] = dict(row)
            continue
        if node.op == 'call_function' and (node.target in (F.linear, torch.ops.aten.linear.default)
                or str(node.target) in ('_dynamo_workaround.linear', '_dynamo_workaround.linear.default')):
            operands = _linear_operands(node)
            if operands is not None:
                op, args = _linear, operands
        elif node.op == 'call_function' and node.target in mm and len(node.args) == 2 and not node.kwargs:
            op, args = _matmul, (*node.args, mm[node.target])
        elif minmax and minmax[0] is torch.ops.aten.relu.default:
            op, args = _relu, minmax[1]
        elif minmax and minmax[0] is torch.ops.aten.clamp.default:
            op, args = _clamp, minmax[1]
        elif node.op == 'call_function' and node.target is F.conv2d:
            names = ('input', 'weight', 'bias', 'stride', 'padding', 'dilation', 'groups')
            bound = dict(zip(names, node.args), **node.kwargs)
            def pair(value):
                return [value, value] if type(value) is int else list(value)
            if (len(node.args) <= 7 and not set(bound) - set(names) and 'input' in bound and 'weight' in bound
                    and all(type(bound.get(k, default)) is int or
                            (isinstance(bound.get(k), (tuple, list)) and len(bound[k]) == 2
                             and all(type(v) is int for v in bound[k]))
                            for k, default in (('stride', 1), ('padding', 0), ('dilation', 1)))):
                op, args = _conv2d, (bound['input'], bound['weight'], bound.get('bias'),
                    pair(bound.get('stride', 1)), pair(bound.get('padding', 0)),
                    pair(bound.get('dilation', 1)), bound.get('groups', 1))
        elif node.op == 'call_function' and node.target is F.embedding_bag:
            bound = _bag_operands(node)
            if bound is not None:
                op, args = _embedding_bag, bound
        elif node.op == 'call_function' and node.target is F.embedding:
            names = ('input', 'weight', 'padding_idx', 'max_norm', 'norm_type', 'scale_grad_by_freq', 'sparse')
            bound = dict(zip(names, node.args), **node.kwargs)
            if (len(node.args) <= 7 and not set(bound) - set(names) and 'input' in bound and 'weight' in bound
                    and bound.get('max_norm') is None):
                op, args = _embedding, (bound['input'], bound['weight'], bound.get('padding_idx'),
                    float(bound.get('norm_type', 2.)), bound.get('scale_grad_by_freq', False), bound.get('sparse', False))
        elif node.op == 'call_method' and node.target == 'norm':
            names = ('input', 'p', 'dim', 'keepdim')
            bound = dict(zip(names, node.args), **node.kwargs)
            dim = bound.get('dim')
            if (len(node.args) <= 4 and not set(bound) - set(names) and type(bound.get('p', 2)) in (int, float)
                    and (dim is None or type(dim) is int or
                         isinstance(dim, (list, tuple)) and all(type(v) is int for v in dim))):
                op, args = _norm, (bound['input'], float(bound.get('p', 2)),
                    [dim] if type(dim) is int else list(dim) if dim is not None else None, bound.get('keepdim', False))
        elif node.op == 'call_function' and node.target is F.normalize:
            bound = dict(zip(('input', 'p', 'dim', 'eps', 'out'), node.args), **node.kwargs)
            if (len(node.args) <= 5 and not set(bound)-{'input', 'p', 'dim', 'eps', 'out'}
                    and 'input' in bound and bound.get('out') is None
                    and type(bound.get('p', 2.)) in (int, float)
                    and type(bound.get('dim', 1)) is int
                    and type(bound.get('eps', 1e-12)) in (int, float)):
                op, args = _normalize, (bound['input'], float(bound.get('p', 2.)),
                                       bound.get('dim', 1), float(bound.get('eps', 1e-12)))
        if op is not None:
            target = op._opoverload
            make_fallback(target, warn=False)
            _lower_reviewed(target, op)
            node.op, node.target, node.args, node.kwargs = 'call_function', target, args, {}
            row['action'] = 'native_compute_boundary'
            row['retained_entry'] = str(target)
        elif node.op == 'call_function' and (node.target in pure or hasattr(node.target, '_schema')):
            target = pure.get(node.target, node.target)
            opaque = _native_schema(target)
            if opaque is not None:
                make_fallback(opaque, warn=False)
                _lower_direct(opaque, target)
                node.target = opaque
                row.update(action='native_compute_boundary', retained_entry=str(opaque))
            else:
                row['action'] = 'native_candidate_required'
        elif ((node.op == 'call_method' and node.target in ('exp', 'masked_fill'))
              or (node.op == 'call_function' and node.target in (operator.sub, operator.truediv))):
            if node.target == 'exp' and len(node.args) == 1 and not node.kwargs:
                target = torch.ops.aten.exp.default
            elif node.target == 'masked_fill' and len(node.args) == 3 and not node.kwargs:
                target = (torch.ops.aten.masked_fill.Tensor if isinstance(_value(node.args[2]), torch.Tensor)
                          else torch.ops.aten.masked_fill.Scalar)
            elif node.target in (operator.sub, operator.truediv) and len(node.args) == 2 and not node.kwargs:
                packet = torch.ops.aten.sub if node.target is operator.sub else torch.ops.aten.div
                target = packet.Tensor if isinstance(_value(node.args[1]), torch.Tensor) else packet.Scalar
                if not isinstance(_value(node.args[0]), torch.Tensor):
                    if node.target is operator.sub and isinstance(_value(node.args[1]), torch.Tensor):
                        target = torch.ops.aten.rsub.Scalar
                        node.args = (node.args[1], node.args[0])
                    else:
                        target = None
            else:
                target = None
            if target is None:
                row['action'] = 'native_candidate_required'
            else:
                opaque = _native_schema(target)
                make_fallback(opaque, warn=False)
                _lower_direct(opaque, target)
                node.op, node.target = 'call_function', opaque
                row.update(action='native_compute_boundary', retained_entry=str(opaque))
        elif node.op == 'call_method' and node.target in views:
            row['action'] = 'retain_layout_or_conversion'
        elif node.op == 'call_function' and node.target is operator.getitem:
            row['action'] = 'retain_indexing'
        elif (node.op == 'call_function' and node.target in widened_pointwise
              and all(v.dtype in (torch.float16, torch.float32) for v in _tensors((node.args, node.kwargs)))):
            # This permits scheduling only. It does not authorize removing an
            # intervening cast or changing the result dtype. The complete-model FP32
            # reference gate decides whether the resulting candidate is admissible.
            row['action'] = 'retain_dtype_pointwise_candidate'
        else:
            row['action'] = 'native_candidate_required'
        node.meta['f06_precision_contract'] = dict(row)
    gm.graph.lint()
    gm.recompile()
    return records
