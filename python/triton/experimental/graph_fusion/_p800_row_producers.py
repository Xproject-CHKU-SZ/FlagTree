"""Keep private, broadcastable FP32 scale and bias inside a complete vector softmax row."""
from functools import lru_cache
import hashlib
import math
import operator
from pathlib import Path

import torch
from torch._inductor import ir
from torch._inductor.lowering import register_lowering
from torch._inductor.select_algorithm import TritonTemplate, TritonTemplateKernel
from torch._inductor.virtualized import V

from ._p800_encoder_io import SharedAttentionPadding
from ._p800_inductor_gelu import _on_p800
from ._p800_layernorm import toolchain_available

ROUTE = "inductor_p800_row_producers"


@lru_cache(None)
def revision():
    files = ("_p800_row_producers.py", "_p800_row_producers.xpu", "_p800_vector_rows.xpu",
             "_p800_weighted_rectified_max.py", "_p800_weighted_rectified_max.xpu")
    return hashlib.sha256(b"".join(Path(__file__).with_name(f).read_bytes() for f in files)).hexdigest()


class RowProducerPass(SharedAttentionPadding):
    """Give inference graphs with optional reduction rewrites a separate AOT cache key."""
    def uuid(self):
        from torch._inductor.custom_graph_pass import get_hash_for_files
        from ._p800_storage_contract import storage_policy

        base = super().uuid()
        proof = get_hash_for_files((str(Path(__file__).with_name('_scalar_projection.py')),))
        return (base, revision(), storage_policy(), proof) if base is not None else None


def _row_index(shape, output):
    """Flatten adjacent preserved coordinates of a broadcast FP32 row."""
    aligned = (1,) * (len(output) - len(shape)) + tuple(shape)
    if aligned[:-1] == tuple(output[:-1]):
        return "row"
    terms = []
    kept = 1
    for i, (size, extent) in enumerate(zip(aligned[:-1], output[:-1])):
        if size == extent:
            kept *= size
        if kept > 1 and (i == len(output) - 2 or aligned[i + 1] != output[i + 1]):
            divisor = math.prod(output[i + 1:-1])
            stride = math.prod(aligned[i + 1:-1])
            coord = "row" if divisor == 1 else f"(row / {divisor})"
            if math.prod(output[:i+1]) > kept:
                coord = f"({coord} % {kept})"
            terms.append(coord if stride == 1 else f"({coord} * {stride})")
            kept = 1
    return " + ".join(terms) or "0"


def _geometry(shape, bias):
    if not shape or not bias or len(bias) > len(shape):
        return False
    if any(type(x) is not int or x < 0 for x in (*shape, *bias)):
        return False
    # Keep the row resident for the maximum, exponential sum and normalization.
    # Both DMA operands must contain a complete contiguous last dimension.
    return (2 <= shape[-1] <= 256 and math.prod(shape) <= 2**31-1 and bias[-1] == shape[-1]
            and all(i == j or i == 1 for i, j in zip(reversed(bias), reversed(shape))))


def _operands(node, *, add):
    from ._patterns import _bind
    if not isinstance(node, torch.fx.Node) or len(node.args) > 2:
        return None
    if node.op == 'call_method':
        if node.target not in (('add',) if add else ('mul', 'multiply')) or not node.args:
            return None
    elif node.op == 'call_function':
        if node.target is (operator.add if add else operator.mul):
            return node.args if len(node.args) == 2 and not node.kwargs else None
        if node.target not in ((torch.add, torch.ops.aten.add.Tensor) if add else (
                torch.mul, torch.multiply, torch.ops.aten.mul.Tensor, torch.ops.aten.mul.Scalar)):
            return None
    else:
        return None
    first = 'self' if isinstance(node.target, torch._ops.OpOverload) else 'input'
    names = (first, 'other', 'alpha') if add else (first, 'other')
    args = _bind(node, names, {'alpha': 1})
    if args is None or type(args['alpha']) not in (float, int) or args['alpha'] != 1:
        return None
    return args[first], args['other']


def _parts(node):
    if node.op != "call_function":
        return None
    probs = getattr(torch.ops.flagtree_p800, 'model_attention_probs', None)
    softmax = getattr(torch.ops.flagtree_p800, 'model_short_softmax', None)
    if probs is not None and node.target == probs.default:
        if not node.kwargs and len(node.args) == 6:
            scores, scale, mask, bias, _, multiply = node.args
            if multiply is True and bias is None:
                return scores, scale, mask, ()
    elif softmax is not None and node.target == softmax.default:
        if not 1 <= len(node.args) <= 3 or set(node.kwargs) - {'dim', 'revision'}:
            return None
        if (len(node.args) >= 2 and 'dim' in node.kwargs) or (len(node.args) == 3 and 'revision' in node.kwargs):
            return None
        add = node.args[0]
        dim = node.args[1] if len(node.args) >= 2 else node.kwargs.get('dim')
        from ._model_inductor import _value
        value = _value(add) if isinstance(add, torch.fx.Node) else None
        if not isinstance(value, torch.Tensor) or dim not in (-1, value.ndim - 1):
            return None
        terms = _operands(add, add=True)
        if not terms or len(add.users) != 1 or add.next is not node:
            return None
        mul, mask = terms
        factors = _operands(mul, add=False)
        if not factors or len(mul.users) != 1 or mul.next is not add:
            return None
        scores, scale = factors
        if type(scores) in (int, float):
            scores, scale = scale, scores
        return scores, scale, mask, (add, mul)
    return None


def find_sites(graph):
    from ._model_inductor import _value
    sites = []
    for node in graph.nodes:
        parts = _parts(node)
        if parts is None:
            continue
        scores, scale, mask, _ = parts
        if not all(isinstance(n, torch.fx.Node) for n in (scores, mask)):
            continue
        x, b = _value(scores), _value(mask)
        if not all(isinstance(t, torch.Tensor) and t.device.type == "cuda" and t.dtype == torch.float32
                   and t.layout == torch.strided and t.is_contiguous() for t in (x, b)):
            continue
        if (x.device != b.device or not _on_p800(x.device) or type(scale) not in (float, int)
                or not math.isfinite(scale) or abs(scale) > float.fromhex("0x1.fffffep127")
                or not _geometry(tuple(x.shape), tuple(b.shape))):
            continue
        sites.append((node, parts))
    return sites


def rewrite(gm, sites):
    for node, (scores, scale, mask, erased) in sites:
        node.target = torch.ops.flagtree_p800.scaled_add_row_softmax.default
        node.args = (scores, float(scale), mask, revision())
        node.kwargs = {}
        for dead in erased:
            gm.graph.erase_node(dead)
    if sites:
        gm.graph.lint()
        gm.recompile()


@torch.library.custom_op("flagtree_p800::scaled_add_row_softmax", mutates_args=())
def scaled_add_row_softmax(scores: torch.Tensor, scale: float, mask: torch.Tensor, version: str) -> torch.Tensor:
    return torch.softmax(scores * scale + mask, dim=-1)


@scaled_add_row_softmax.register_fake
def _fake(scores, scale, mask, version):
    return torch.empty_like(scores, memory_format=torch.contiguous_format)


def _symbol(shape, bias, scale):
    return "kl3_scaled_row_" + hashlib.sha256(repr((shape, bias, float(scale).hex())).encode()).hexdigest()[:20]


@lru_cache(None)
def raw_handle(shape, bias, scale):
    """Specialize the historical row-producer loop on a static legal tile."""
    import triton.experimental.tle as tle
    if not _geometry(shape, bias) or 0 in shape or not math.isfinite(scale):
        raise ValueError("Invalid row geometry or multiplier")
    name = _symbol(shape, bias, scale)
    cols, rows = shape[-1], math.prod(shape[:-1])
    base = Path(__file__).with_name("_p800_vector_rows.xpu").read_text()
    code = Path(__file__).with_name("_p800_row_producers.xpu").read_text()
    for key, value in {
        "SYMBOL": name, "COLS": cols, "ROWS": rows, "PROGS": min(rows, 12),
        "PADDED": ((cols+15)//16)*16, "BIAS_ROW": _row_index(bias, shape), "SCALE": float(scale).hex()+"f",
    }.items():
        code = code.replace("$" + key, str(value))
    def entry(*args):
        pass
    entry.__name__ = name
    return tle.raw.dialect("xpu3", source=base+"\n"+code)(entry)


class _Kernel(TritonTemplateKernel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._register_extra_template_env_fns(self.emit_row)

    def emit_row(self, name):
        with self.create_subgraph_body("<STORE_OUTPUT>"):
            out = self.args.output(self.output_node.get_name())
        return self._register_hook("<STORE_OUTPUT>", lambda: f"tle.raw.call({name}, (X, B, {out}, tl.program_id(0)))")


class _Template(TritonTemplate):
    kernel_type = _Kernel


@lru_cache(None)
def _template(shape, bias, scale):
    name = _symbol(shape, bias, scale)
    source = ("\nimport triton.experimental.tle as tle\n"
              "from triton.experimental.graph_fusion._p800_row_producers import raw_handle\n"
              f"{name} = raw_handle({shape!r}, {bias!r}, {scale!r})\n"
              '{{def_kernel("X","B")}}\n    {{emit_row("' + name + '")}}\n')
    return _Template(name, lambda *args: (args[-1]["PROGS"], 1, 1), source)


@register_lowering(torch.ops.flagtree_p800.scaled_add_row_softmax.default, type_promotion_kind=None)
def _lower(scores, scale, mask, version):
    import sympy
    from ._p800_attention_layout import _lower_probs
    sizes = [tensor.get_size() for tensor in (scores, mask)]
    if (not all(isinstance(v, (int, sympy.Integer)) for size in sizes for v in size)
            or scores.get_device().type != "cuda" or scores.get_device() != mask.get_device()
            or any(t.get_dtype() != torch.float32 for t in (scores, mask))
            or not _on_p800(scores.get_device()) or not toolchain_available()):
        return _lower_probs(scores, scale, mask, multiply=True)
    shape, bias = (tuple(map(int, size)) for size in sizes)
    if not _geometry(shape, bias):
        return _lower_probs(scores, scale, mask, multiply=True)
    if 0 in shape:
        # Broadcasting has already proved the result shape. Empty batches
        # require a fresh dense result, never a zero-program launch.
        from torch._inductor.lowering import empty
        return empty(shape, dtype=scores.get_dtype(), device=scores.get_device())
    inputs = []
    for tensor in (scores, mask):
        layout = ir.ExternKernel.realize_input(tensor).get_layout()
        if not isinstance(layout, ir.FlexibleLayout) and not layout.is_contiguous():
            return _lower_probs(scores, scale, mask, multiply=True)
        inputs.append(ir.ExternKernel.require_exact_strides(tensor, list(ir.FlexibleLayout.contiguous_strides(tensor.get_size()))))
    layout = ir.FixedLayout(scores.get_device(), torch.float32, shape, ir.FlexibleLayout.contiguous_strides(shape))
    choice = _template(shape, bias, scale).generate(inputs, layout, num_stages=1, num_warps=4, PROGS=min(math.prod(shape[:-1]), 12))
    out = choice.output_node()
    V.graph.no_fuse_buffer_names.add(out.get_name())
    return out
