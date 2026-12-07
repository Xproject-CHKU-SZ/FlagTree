"""P800 FP32 softmax over complete rows in core-private local memory."""
import math

import sympy
import torch
import triton.experimental.tle as tle
from torch._inductor import ir
from torch._inductor.lowering import fallback_handler
from torch._inductor.select_algorithm import TritonTemplate, TritonTemplateKernel
from torch._inductor.virtualized import V

from ._p800_inductor_gelu import _on_p800
from ._p800_layernorm import toolchain_available


@tle.raw.dialect('xpu3', file='_p800_vector_rows.xpu')
def kl3_row_softmax_f32(src, out, pid, programs, rows, cols):
    ...


@tle.raw.dialect('xpu3', file='_p800_vector_rows.xpu')
def kl3_scaled_add_softmax_f32(src, bias, out, pid, programs, rows, cols, repeat, inner, scale):
    ...


class _RowKernel(TritonTemplateKernel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._register_extra_template_env_fns(self.write_probabilities)

    def write_probabilities(self, scaled=False):
        with self.create_subgraph_body("<STORE_OUTPUT>"):
            output = self.args.output(self.output_node.get_name())
        if scaled:
            symbol, inputs = "kl3_scaled_add_softmax_f32", "A, B"
            extra = ", tl.full((), REPEAT, tl.int32), tl.full((), INNER, tl.int32), tl.full((), SCALE, tl.float32)"
        else:
            symbol, inputs, extra = "kl3_row_softmax_f32", "A", ""
        call = (f"tle.raw.call({symbol}, ({inputs}, {output}, tl.program_id(0), "
                f"tl.full((), PROGS, tl.int32), tl.full((), ROWS, tl.int32), tl.full((), COLS, tl.int32){extra}))")
        return self._register_hook("<STORE_OUTPUT>", lambda: call)


class _RowTemplate(TritonTemplate):
    kernel_type = _RowKernel


def _grid(*args):
    return (args[-1]['PROGS'], 1, 1)


_template = _RowTemplate('flagtree_short_row_softmax', _grid, """
import triton.experimental.tle as tle
from triton.experimental.graph_fusion._p800_short_softmax import kl3_row_softmax_f32
{{def_kernel("A")}}
    {{write_probabilities()}}
""")


_scaled_template = _RowTemplate('flagtree_scaled_add_row_softmax', _grid, """
import triton.experimental.tle as tle
from triton.experimental.graph_fusion._p800_short_softmax import kl3_scaled_add_softmax_f32
{{def_kernel("A", "B")}}
    {{write_probabilities(True)}}
""")


def broadcast_rows(size, bias_size):
    """Flatten dense broadcast rows as [outer, repeated, inner, columns]."""
    if not (size and bias_size and len(bias_size) <= len(size)
            and all(isinstance(n, (int, sympy.Integer)) and n > 0 for n in (*size, *bias_size))
            and 2 <= size[-1] <= 256 and bias_size[-1] == size[-1] and math.prod(size) <= 2**31-1):
        return None
    aligned = (1,) * (len(size) - len(bias_size)) + tuple(bias_size)
    repeat = inner = 1
    for extent, bias_extent in zip(size[:-1], aligned[:-1]):
        if extent == bias_extent:
            if repeat > 1:
                inner *= extent
        elif bias_extent == 1 and inner == 1:
            repeat *= extent
        else:
            return None
    return int(repeat), int(inner)


def lower_scaled_add(scores, scale, bias):
    size = scores.get_size()
    plan = broadcast_rows(size, bias.get_size())
    if (plan is None or not (2**-126 <= scale <= float.fromhex('0x1.fffffep127'))
            or scores.get_device().type != 'cuda' or scores.get_device() != bias.get_device()
            or scores.get_dtype() != torch.float32 or bias.get_dtype() != torch.float32
            or not _on_p800(scores.get_device()) or not toolchain_available()):
        return None
    inputs = []
    for x in (scores, bias):
        layout = ir.ExternKernel.realize_input(x).get_layout()
        if not isinstance(layout, ir.FlexibleLayout) and not layout.is_contiguous():
            return None
        inputs.append(ir.ExternKernel.require_exact_strides(x, list(ir.FlexibleLayout.contiguous_strides(x.get_size()))))
    rows, cols = int(math.prod(size[:-1])), int(size[-1])
    layout = ir.FixedLayout(scores.get_device(), torch.float32, size, ir.FlexibleLayout.contiguous_strides(size))
    choice = _scaled_template.generate(inputs, layout, num_stages=1, num_warps=4, ROWS=rows, COLS=cols,
                                       PROGS=min(rows, 12), REPEAT=plan[0], INNER=plan[1], SCALE=scale)
    result = choice.output_node()
    V.graph.no_fuse_buffer_names.add(result.get_name())
    return result


def lower(x, dim):
    size = x.get_size()
    if (x.get_device().type == 'cuda' and x.get_dtype() == torch.float32 and size
            and dim in (-1, len(size) - 1) and all(isinstance(n, (int, sympy.Integer)) and n > 0 for n in size)
            and size[-1] >= 2 and math.prod(size) <= 2**31 - 1
            and _on_p800(x.get_device()) and toolchain_available()):
        rows, cols = int(math.prod(size[:-1])), int(size[-1])
        layout = ir.FixedLayout(x.get_device(), x.get_dtype(), size, ir.FlexibleLayout.contiguous_strides(size))
        storage = ir.ExternKernel.realize_input(x)
        source_layout = storage.get_layout()
        # Preserve fixed strided views through a native copy. Requiring exact
        # strides directly would autotune a generated scalar gather for them.
        if not isinstance(source_layout, ir.FlexibleLayout) and not source_layout.is_contiguous():
            from ._p800_model_schedule import _lower_contiguous
            x = _lower_contiguous(x)
        inputs = [ir.ExternKernel.require_exact_strides(x, list(layout.stride))]
        choice = _template.generate(inputs, layout, num_stages=1, num_warps=4,
                                    ROWS=rows, COLS=cols, PROGS=min(rows, 12))
        output = choice.output_node()
        V.graph.no_fuse_buffer_names.add(output.get_name())
        return output
    return fallback_handler(torch.ops.aten.softmax.int, add_to_fallback_set=False)(x, dim)
