"""P800 residual LayerNorm as an Inductor multi-output template."""
import hashlib
import math
import operator
from pathlib import Path

import torch
import torch.nn.functional as F
import triton.experimental.tle as tle
from torch._inductor import ir
from torch._inductor.lowering import register_lowering, empty_strided, fallback_handler, make_fallback
from torch._inductor.select_algorithm import TritonTemplate, TritonTemplateKernel
from torch._inductor.virtualized import V

from ._p800_fp32_gelu import select_lowering as select_fp32_gelu
from ._p800_inductor_gelu import _on_p800
from ._p800_layernorm import toolchain_available
from ._model_inductor import _value, _is_call


MODEL_WIDTHS = range(64, 769, 64)


@tle.raw.dialect('xpu3', file='_p800_layernorm.xpu')
def kl3_model_layernorm(a, b, w, s, out, residual, first, rows, n, brows, eps, affine, dual, dtype):
    """FP32 SDK-order moments with optional residual writeback."""


@torch.library.custom_op('flagtree_p800::model_layernorm', mutates_args=())
def _op(a: torch.Tensor, b: torch.Tensor, w: torch.Tensor | None, s: torch.Tensor | None,
        eps: float, dual: bool, revision: str) -> tuple[torch.Tensor, torch.Tensor]:
    z = a.float() + b.float()
    norm = F.layer_norm(z, (a.shape[-1],), None if w is None else w.float(),
                        None if s is None else s.float(), eps).to(a.dtype)
    residual = z.to(a.dtype).contiguous() if dual else torch.empty_like(a, memory_format=torch.contiguous_format)
    return norm, residual


@_op.register_fake
def _fake(a, b, w, s, eps, dual, revision):
    return (torch.empty_like(a, memory_format=torch.contiguous_format),
            torch.empty_like(a, memory_format=torch.contiguous_format))


class _Kernel(TritonTemplateKernel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._register_extra_template_env_fns(self.store_model_norm)

    def store_model_norm(self):
        with self.create_subgraph_body('<STORE_OUTPUT>'):
            out = self.args.output(self.output_node.get_name())
        call = (f'tle.raw.call(kl3_model_layernorm, (A, B, weight, shift, {out}, R, '
                'tl.program_id(0) * ROWS, count, tl.full((), N, tl.int32), '
                'tl.full((), BROWS, tl.int32), tl.full((), EPS, tl.float32), '
                'tl.full((), AFFINE, tl.int32), tl.full((), DUAL, tl.int32), '
                'tl.full((), 2 if A.dtype.element_ty == tl.bfloat16 else A.dtype.element_ty == tl.float16, tl.int32)))')
        return self._register_hook('<STORE_OUTPUT>', lambda: call)


class _Template(TritonTemplate):
    kernel_type = _Kernel


def _grid(*args):
    *sizes, meta = args
    m = math.prod(sizes[:-1])
    return ((m + meta['ROWS'] - 1) // meta['ROWS'], 1, 1)


_SOURCE = '''
import triton.experimental.tle as tle
from triton.experimental.graph_fusion._p800_model_layernorm import kl3_model_layernorm
{% if AFFINE == 1 %}
{{def_kernel("A", "B", "R", "W", "S")}}
    weight = W
    shift = S
{% elif AFFINE == 2 %}
{{def_kernel("A", "B", "R", "W")}}
    weight = W
    shift = B
{% elif AFFINE == 3 %}
{{def_kernel("A", "B", "R", "S")}}
    weight = B
    shift = S
{% else %}
{{def_kernel("A", "B", "R")}}
    weight = B
    shift = B
{% endif %}
    count = tl.minimum(ROWS, M - tl.program_id(0) * ROWS)
    {{store_model_norm()}}
'''
_template = _Template('flagtree_model_layernorm', _grid, _SOURCE)
_path = Path(__file__)
_revision = hashlib.sha256(_path.read_bytes() + _path.with_name('_p800_layernorm.xpu').read_bytes()).hexdigest()


class _ResidualBuffer(ir.TritonTemplateBuffer):
    """Extend Torch 2.9's template ABI only for a freshly allocated output.

    Upstream's constructor gates mutation outputs to FlexAttention. We use the
    same scheduler representation for our private buffer; user inputs can never
    be listed as mutation outputs by this template.
    """
    def __init__(self, choice, residual):
        assert isinstance(residual, ir.TensorBox)
        assert isinstance(residual.data.data, ir.ComputedBuffer)
        super().__init__(choice.layout, choice.input_nodes, choice.make_kernel_render,
                         mutated_inputs=None, allowed_prologue_inps=choice.allowed_prologue_inps)
        self.mutated_inputs=[residual]
        self.outputs.append(ir.MutationOutput(ir.NoneLayout(device=residual.get_device()), residual, self))


def _strides(size):
    return [math.prod(size[i+1:]) for i in range(len(size))]


@register_lowering(torch.ops.flagtree_p800.model_layernorm.default, type_promotion_kind=None)
def _lower(a, b, w, s, eps, dual, revision):
    shape = list(map(int, a.get_size()));strides = _strides(shape)
    n = shape[-1];m = math.prod(shape[:-1]);brows = math.prod(map(int, b.get_size())) // n
    a = ir.ExternKernel.require_exact_strides(a, strides)
    b = ir.ExternKernel.require_exact_strides(b, _strides(b.get_size()))
    residual = empty_strided(shape, strides, dtype=a.get_dtype(), device=a.get_device())
    residual.realize()
    inputs = [a, b, residual]
    inputs.extend(ir.ExternKernel.require_exact_strides(v, [1]) for v in (w, s) if v is not None)
    # The raw ABI preserves 0 (neither) and 1 (both); 2 and 3 identify a sole parameter.
    affine = {(False, False): 0, (True, True): 1, (True, False): 2, (False, True): 3}[w is not None, s is not None]
    layout = ir.FixedLayout(a.get_device(), a.get_dtype(), shape, strides)
    choice = _template.generate(inputs, layout, num_stages=1, num_warps=4,
        mutated_inputs=[residual], M=m, N=n, BROWS=brows, EPS=eps, AFFINE=affine,
        DUAL=dual, ROWS=64)
    norm = ir.TensorBox.create(_ResidualBuffer(choice, residual))
    V.graph.no_fuse_buffer_names.add(norm.get_name())
    V.graph.no_fuse_buffer_names.add(residual.get_name())
    return norm, residual


def rewrite(gm, *, fp32_only=False):
    from ._p800_subgraph_schedule import active_schedule
    schedule = active_schedule()
    graph = gm.graph
    records = []
    if schedule == 'auto':
        from ._p800_row_fusion import discover
        records = discover(gm, 'layernorm')
    for norm in list(graph.nodes):
        if not _is_call(norm,(F.layer_norm,torch.ops.aten.layer_norm.default)):
            continue
        names=('input','normalized_shape','weight','bias','eps','cudnn_enable')
        args=dict(zip(names,norm.args),**norm.kwargs);add=args.get('input')
        if not _is_call(add,(operator.add,torch.add,torch.ops.aten.add.Tensor)) or add.next is not norm:
            continue
        if len(add.args)!=2 or set(add.kwargs)-{'alpha'} or add.kwargs.get('alpha',1)!=1:
            continue
        a,b=add.args;av,bv=_value(a),_value(b);w,s=args.get('weight'),args.get('bias')
        if schedule in ('auto', 'global') and isinstance(av, torch.Tensor) and av.dtype == torch.float32:
            # Keep the other FP32 residual boundaries available to the AOT graph
            # cover. The standalone norm still goes through its checked SDK marker.
            continue
        if fp32_only and any(not isinstance(v,torch.Tensor) or v.dtype != torch.float32 for v in (av,bv)):
            continue
        if not all(isinstance(v,torch.Tensor) and v.device.type=='cuda' and v.layout==torch.strided
                   and v.dtype in (torch.float32,torch.float16,torch.bfloat16)
                   and all(type(d) is int for d in v.shape) for v in (av,bv)):
            continue
        if av.numel()<bv.numel():a,b,av,bv=b,a,bv,av
        if av.ndim<2 or av.dtype!=bv.dtype or av.device!=bv.device or bv.ndim>av.ndim:
            continue
        n=av.shape[-1];bs=(1,)*(av.ndim-bv.ndim)+tuple(bv.shape)
        if n not in MODEL_WIDTHS or bs[-1]!=n or not av.numel() or not bv.numel() or math.prod(av.shape)>2**31-1:
            continue
        # Modulo-row addressing admits broadcast leading dimensions only.
        active=False;valid=True
        for x,y in zip(av.shape,bs):
            active |= y!=1
            if (active and x!=y) or (not active and y!=1):valid=False
        if not valid or tuple(args['normalized_shape'])!=(n,):
            continue
        if (w is None) != (s is None) and av.dtype != torch.float32:
            continue
        if not all(isinstance(_value(v),torch.Tensor) and _value(v).shape==(n,)
             and _value(v).dtype==av.dtype and _value(v).device==av.device and _value(v).is_contiguous() for v in (w,s) if v is not None):
            continue
        if not _on_p800(av.device) or not toolchain_available():continue
        users=[u for u in add.users if u is not norm];dual=bool(users)
        # The template writes its second output in dense row-major order.
        if dual:
            residual = _value(add)
            if not isinstance(residual, torch.Tensor) or not residual.is_contiguous():
                continue
        with graph.inserting_before(norm):
            call=graph.call_function(torch.ops.flagtree_p800.model_layernorm.default,
                                    (a,b,w,s,float(args.get('eps',1e-5)),dual,_revision))
            output=graph.call_function(operator.getitem,(call,0));output.meta=dict(norm.meta)
            if dual:
                residual=graph.call_function(operator.getitem,(call,1));residual.meta=dict(add.meta)
                for user in users:user.replace_input_with(add,residual)
        norm.replace_all_uses_with(output)
        records.append(dict(kind='residual_layernorm',node=norm.name,outputs=2 if dual else 1,
                            broadcast=av.shape!=bv.shape,state='inductor_template',template='sdk_order_residual'))
        graph.erase_node(norm);graph.erase_node(add)
    graph.lint();gm.recompile();return records


@torch.library.custom_op('flagtree_p800::vendor_layernorm', mutates_args=())
def _vendor_norm(x: torch.Tensor, shape: list[int], w: torch.Tensor | None,
                 b: torch.Tensor | None, eps: float) -> torch.Tensor:
    return F.layer_norm(x, shape, w, b, eps)


@_vendor_norm.register_fake
def _vendor_norm_fake(x, shape, w, b, eps):
    return torch.empty_like(x, memory_format=torch.contiguous_format)


@register_lowering(torch.ops.flagtree_p800.vendor_layernorm.default, type_promotion_kind=None)
def _lower_vendor_norm(x, shape, w, b, eps):
    # The graph marker preserves the SDK's reduction order through AOT.
    # Its runtime implementation is the ordinary single-output ATen operation.
    return fallback_handler(torch.ops.aten.layer_norm.default, add_to_fallback_set=False)(
        x, shape, w, b, eps, torch.backends.cudnn.enabled)


def vendor_norm_sites(gm, *, fp16_only=False):
    if fp16_only and (torch.is_autocast_enabled('cuda') or any(
            n.op == 'call_function' and getattr(n.target, '__name__', None) in
            ('_enter_autocast', '_exit_autocast', 'wrap_with_autocast') for n in gm.graph.nodes)):
        return
    targets = (F.layer_norm, torch.ops.aten.layer_norm, torch.ops.aten.layer_norm.default)
    for node in gm.graph.nodes:
        if not _is_call(node, targets):
            continue
        names = ('input', 'normalized_shape', 'weight', 'bias', 'eps', 'cudnn_enable')
        args = dict(zip(names, node.args))
        if len(node.args) > len(names) or set(node.kwargs) - set(names) or args.keys() & node.kwargs.keys():
            continue
        args.update(node.kwargs)
        if 'input' not in args or 'normalized_shape' not in args:
            continue
        if fp16_only:
            x = _value(args['input'])
            shape = args['normalized_shape']
            if (not isinstance(x, torch.Tensor) or x.dtype != torch.float16 or x.device.type != 'cuda'
                    or x.layout != torch.strided or torch.is_grad_enabled() and x.requires_grad
                    or not isinstance(shape, (tuple, list)) or not shape or any(type(n) != int for n in shape)
                    or type(args.get('eps', 1e-5)) not in (int, float)
                    or args.get('cudnn_enable', torch.backends.cudnn.enabled) is not torch.backends.cudnn.enabled):
                continue
        yield node, args


def preserve_unmatched_norms(gm, *, fp16_only=False):
    # A standalone vendor LayerNorm must retain the SDK's reduction order.
    # In particular the embedding norm may follow an in-place add, which the
    # pure residual matcher deliberately does not move or delete.
    count=0
    for node, args in vendor_norm_sites(gm, fp16_only=fp16_only):
        node.target=torch.ops.flagtree_p800.vendor_layernorm.default
        node.args=(args['input'],list(args['normalized_shape']),args.get('weight'),args.get('bias'),float(args.get('eps',1e-5)))
        node.kwargs={};count+=1
    if count:
        gm.recompile()
    return count


@torch.library.custom_op('flagtree_p800::vendor_gelu', mutates_args=())
def _vendor_gelu(x: torch.Tensor, approximate: str) -> torch.Tensor:
    return F.gelu(x, approximate=approximate)


@_vendor_gelu.register_fake
def _vendor_gelu_fake(x, approximate):
    return torch.empty_like(x, memory_format=torch.contiguous_format)


@register_lowering(torch.ops.flagtree_p800.vendor_gelu.default, type_promotion_kind=None)
def _lower_gelu(x, approximate):
    if approximate == 'none' and x.get_dtype() == torch.float32 and x.get_device().type == 'cuda':
        selected = select_fp32_gelu(x, approximate)
        if selected is not None:
            return selected
    if approximate == 'none' and x.get_dtype() == torch.float16 and x.get_device().type == 'cuda':
        # AOT has already preserved the call. Emit the ATen kernel directly so
        # a separate Python custom-op dispatch is not needed on each forward.
        return fallback_handler(torch.ops.aten.gelu.default, add_to_fallback_set=False)(x, approximate=approximate)
    return fallback_handler(torch.ops.flagtree_p800.vendor_gelu.default, add_to_fallback_set=False)(x, approximate)


def _gelu_arguments(node):
    if not _is_call(node, (F.gelu, torch.ops.aten.gelu, torch.ops.aten.gelu.default)):
        return None
    # Both aten::gelu and F.gelu take a single tensor and a keyword-only
    # approximation. The overload packet can also represent the out overload.
    name = 'input' if node.target is F.gelu else 'self'
    if len(node.args) == 1 and not (node.kwargs.keys() - {'approximate'}):
        x = node.args[0]
    elif not node.args and name in node.kwargs and not (node.kwargs.keys() - {name, 'approximate'}):
        x = node.kwargs[name]
    else:
        return None
    mode = node.kwargs.get('approximate', 'none')
    if not isinstance(x, torch.fx.Node) or not isinstance(mode, str) or mode not in ('none', 'tanh'):
        return None
    return x, mode


def vendor_gelu_sites(gm, *, fp16_exact=False):
    devices = {}
    if fp16_exact and (torch.is_autocast_enabled('cuda') or any(
            n.op == 'call_function' and getattr(n.target, '__name__', None) in
            ('_enter_autocast', '_exit_autocast', 'wrap_with_autocast') for n in gm.graph.nodes)):
        return
    for node in gm.graph.nodes:
        args = _gelu_arguments(node)
        if args is None:
            continue
        if fp16_exact:
            x = _value(args[0])
            if (args[1] != 'none' or not isinstance(x, torch.Tensor) or x.device.type != 'cuda'
                    or x.dtype != torch.float16 or x.layout != torch.strided or not x.is_contiguous()
                    or x.is_neg() or x.is_conj() or (torch.is_grad_enabled() and x.requires_grad)):
                continue
            if x.device not in devices:
                devices[x.device] = _on_p800(x.device)
            if not devices[x.device]:
                continue
        yield node, args


def preserve_vendor_gelu(gm, *, fp16_exact=False):
    sites = list(vendor_gelu_sites(gm, fp16_exact=fp16_exact))
    for node, args in sites:
        node.target = torch.ops.flagtree_p800.vendor_gelu.default
        node.args = args
        node.kwargs = {}
    if sites:
        gm.recompile()
    return len(sites)


@torch.library.custom_op('flagtree_p800::vendor_tanh', mutates_args=())
def _vendor_tanh(x: torch.Tensor) -> torch.Tensor:
    return torch.tanh(x)


@_vendor_tanh.register_fake
def _vendor_tanh_fake(x):
    return torch.empty_like(x, memory_format=torch.contiguous_format)


make_fallback(torch.ops.flagtree_p800.vendor_tanh.default, warn=False)


def preserve_vendor_tanh(gm):
    count=0
    for node in gm.graph.nodes:
        if (_is_call(node,(torch.tanh,torch.ops.aten.tanh.default)) or
                (node.op=='call_method' and node.target=='tanh')):
            node.op='call_function';node.target=torch.ops.flagtree_p800.vendor_tanh.default
            node.args=(node.args[0],);node.kwargs={};count+=1
    gm.recompile();return count


@torch.library.custom_op('flagtree_p800::final_cast', mutates_args=())
def _final_cast(x: torch.Tensor, dtype: torch.dtype) -> torch.Tensor:
    # Keep the model's final narrowing separate from live FP32 intermediates.
    # This XPU backend cannot lower a fused fp16/fp32 dual-output pointwise op.
    return x.to(dtype=dtype, copy=True)


@_final_cast.register_fake
def _final_cast_fake(x, dtype):
    return torch.empty_like(x, dtype=dtype)


make_fallback(torch.ops.flagtree_p800.final_cast.default, warn=False)
