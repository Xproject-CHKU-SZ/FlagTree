"""Two phases of GraphLowering: implementation-free Inductor IR, then materialization."""
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import json
import math
import os
from threading import get_ident
from unittest.mock import patch

import torch
from torch._inductor import ir
from torch._inductor.graph import GraphLowering
from torch._inductor.virtualized import V
from torch.utils._pytree import tree_flatten, tree_map

import f06_full_ops as logical
from f06_full_cover import Value, whole
from f06_ir_lowering import expr, readonly, value, preserve_fp32_attention

aten = torch.ops.aten
MAP = {aten.add.Tensor: "add", aten.sub.Tensor: "sub", aten.mul.Tensor: "mul"}
VIEW = (aten.view.default, aten.reshape.default, aten._unsafe_view.default)
NATIVE = (*MAP, *VIEW, aten.permute.default, aten.t.default, aten.expand.default,
          aten.sum.dim_IntList, aten.relu.default, aten.sigmoid.default, aten.sin.default,
          aten.neg.default, aten.abs.default, aten.unsqueeze.default, aten.squeeze.dim)
FROZEN = ("kl3_f06.vendor_sdpa", "flagtree_p800.vendor_layernorm", "kl3_f06.extent_linear",
          "flagtree_p800.vendor_gelu", "f06_deferred.", "kl3_f06.extent_norm")


def leaves(tree):
    return tree_flatten(tree)[0]


class Semantic(ir.InputsKernel):
    """A typed Inductor operation with ordered arguments and no kernel binding.

    Preserve the full call (including scalar kwargs), layout and dependency
    edges for operations whose standard lowering may already choose a backend.
    No address, kernel, external choice or allocation is assigned here.
    """
    def codegen(self, *args, **kwargs):
        raise RuntimeError("Unresolved operation in code generation")


class LogicalGraph(GraphLowering):
    def call_function(self, target, args, kwargs):
        node = self.current_node
        if any(str(target).startswith(s) for s in FROZEN):
            raise ValueError("A physical F06 boundary reached the logical graph")
        if target in NATIVE and target in self.native:
            return super().call_function(target, args, kwargs)
        meta = node.meta.get("val")
        if meta is None:
            if node.users:
                raise ValueError("Missing typed value in logical IR")
            return None
        boxes = [t for t in leaves((args, kwargs)) if isinstance(t, ir.TensorBox)]
        for box in boxes:
            box.realize()

        def make(t):
            if not isinstance(t, torch.Tensor):
                return expr(t)
            if t.layout != torch.strided:
                raise ValueError("Non-strided logical result")
            layout = ir.FixedLayout(t.device, t.dtype, list(map(expr, t.shape)),
                                    list(map(expr, t.stride())), expr(t.storage_offset()))
            logical_op = Semantic(name=None, layout=layout, inputs=boxes)
            logical_op.schema_target = target
            logical_op.operands = (args, kwargs)
            logical_op.name = self.register_buffer(logical_op)
            self.register_operation(logical_op)
            return ir.TensorBox.create(logical_op)

        return tree_map(make, meta)

    def run_node(self, n):
        if n.op == "call_function":
            self.arguments[n] = self.fetch_args_kwargs_from_env(n)
            for source in n.all_input_nodes:
                if self.env[source] is not self.results[source]:
                    raise ValueError("IR argument identity changed")
        result = super().run_node(n)
        self.results[n] = result
        return result

    def capture(self, run, inputs):
        from torch._inductor.lowering import lowerings
        self.native = lowerings
        self.results, self.arguments = {}, {}
        with V.set_graph_handler(self), V.set_extern_kernel_nodes([]):
            run(self, *inputs)
            if (not self.graph_outputs or len(self.results) != len(self.module.graph.nodes)
                    or any(isinstance(op, (ir.ExternKernel, ir.TemplateBuffer)) for op in self.operations)):
                raise ValueError("Missing complete unbound graph")
            self.order = tuple(n for n in self.results if n.op != "output")
            index = {n: i for i, n in enumerate(self.order)}
            self.output_ids = tuple(index[n] for n in self.module.graph.output_node().all_input_nodes)
            self.values = tuple(self.describe(n, index) for n in self.order)
            self.kinds = Counter(type(k).__name__ for k in self.operations)
            self.fingerprint = sha256(json.dumps(
                [(str(n.target), vars(v)) for n, v in zip(self.order, self.values)],
                sort_keys=True).encode()).hexdigest()

    def hint(self, x):
        return int(self.sizevars.size_hint(x, fallback=1))

    def describe(self, n, ids):
        result = self.results[n]
        args, kw = self.arguments.get(n, ((), {}))
        idx = ids[n]
        inputs = tuple(ids[p] for p in n.all_input_nodes)
        tensors = [t for t in leaves(result) if isinstance(t, ir.TensorBox)]
        def nbytes(t):
            return max(0, self.hint(math.prod(t.get_size()))) * t.get_dtype().itemsize
        if not tensors:
            return Value(idx, n.name, "scalar", inputs, "", (), 0, 0, 0)
        t = tensors[0]
        shape = tuple(map(str, t.get_size()))
        dtype = str(t.get_dtype()).split(".")[-1]
        size = sum(nbytes(v) for v in tensors)
        work = size // t.get_dtype().itemsize
        traffic = size + sum(nbytes(v) for v in leaves((args, kw)) if isinstance(v, ir.TensorBox))
        kind, attrs = "aten", ()
        target = n.target
        if n.op != "call_function":
            kind = "input"
            traffic = work = 0
        elif target in VIEW:
            kind = "view"
            traffic = work = 0
        elif (target in MAP and len(args) == 2 and set(kw) <= {"alpha"}
              and kw.get("alpha", 1) == 1 and isinstance(result, ir.TensorBox)
              and all(isinstance(x, ir.TensorBox) and x.get_device() == t.get_device()
                      and x.get_dtype() == t.get_dtype() and tuple(x.get_size()) == tuple(t.get_size())
                      for x in args)):
            # Use the real Pointwise body, including the realized case.
            data = result.data.data if isinstance(result.data, ir.StorageBox) else None
            if isinstance(data, ir.ComputedBuffer):
                data = data.data
            if isinstance(data, ir.Pointwise):
                kind, attrs = MAP[target], (bool(value(n).is_contiguous()),)
        elif target is aten.clone.default and len(args) == 1 and kw == {"memory_format": torch.contiguous_format}:
            from torch._prims_common import is_non_overlapping_and_dense
            from f06_ir_lowering import eligible
            src, dst = value(n.args[0]), value(n)
            if (eligible(src) and eligible(dst) and src.dtype == dst.dtype
                    and (src.dtype == torch.float32 or os.getenv("F06_NATIVE_COPY") == "1")
                    and src.ndim == 4 and src.device == dst.device
                    and not src.is_contiguous() and dst.is_contiguous()
                    and tuple(map(expr, src.shape)) == tuple(map(expr, dst.shape))
                    and any(isinstance(i, torch.SymInt) for i in src.shape)
                    and is_non_overlapping_and_dense(src)):
                kind = "transpose_copy" if src.dtype == torch.float32 else "native_copy"
        elif target is logical.softmax:
            kind, attrs = "softmax", (args[1],)
            work *= 6
        elif target in (aten.mul.Tensor, aten.mul.Scalar, aten.div.Tensor, aten.div.Scalar):
            if (not kw and len(args) == 2 and dtype == "float32" and len(shape) == 4
                    and type(args[1]) in (float, int) and math.isfinite(args[1])
                    and 0 < abs(args[1]) <= 2**53 and isinstance(args[0], ir.TensorBox)
                    and args[0].get_dtype() == t.get_dtype()
                    and tuple(args[0].get_size()) == tuple(t.get_size()) and value(n).is_contiguous()):
                kind = "scale"
                attrs = (float(args[1]), target in (aten.mul.Tensor, aten.mul.Scalar))
        elif target is aten.add.Tensor and len(args) == 2 and not kw and len(shape) == 4:
            if (dtype == "float32" and all(isinstance(a, ir.TensorBox) and a.get_device() == t.get_device()
                    and a.get_dtype() == t.get_dtype() for a in args)
                    and self.sizevars.statically_known_list_equals(args[0].get_size(), t.get_size())
                    and 1 <= len(args[1].get_size()) <= len(shape)
                    and all(i == 1 or self.sizevars.statically_known_equals(i, j)
                            for i, j in zip(reversed(args[1].get_size()), reversed(t.get_size())))):
                kind = "mask"
        elif target is logical.norm:
            x, dims, w, b, eps = args
            kind = "norm"
            work *= 9
            if (len(dims) == 1 and len(shape) >= 2 and isinstance(dims[0], int)
                    and dims[0] > 0 and dims[0] == x.get_size()[-1] and dtype in ("float16", "float32")
                    and all(isinstance(z, ir.TensorBox) and z.get_device() == x.get_device()
                            and z.get_dtype() == x.get_dtype() and list(z.get_size()) == list(dims)
                            for z in (w, b)) and math.isfinite(eps) and eps > 0):
                attrs = (dims[0], self.hint(math.prod(x.get_size()[:-1])))
        elif target is logical.projection:
            x, w, b = args
            if (b is not None and len(shape) >= 2 and len(w.get_size()) == 2
                    and list(b.get_size()) == [w.get_size()[0]]
                    and x.get_size()[-1] == w.get_size()[1] and dtype in ("float16", "float32")
                    and all(v.get_device() == t.get_device() and v.get_dtype() == t.get_dtype()
                            for v in (x, w, b))):
                kind = "projection"
                work *= 2*self.hint(w.get_size()[1])
        elif target is logical.gelu and args[1] == "none":
            kind = "gelu"
            work *= 8
        elif target is logical.attention:
            q, k, v, mask, drop, causal, scale, gqa = args
            if (len(shape) == 4 and not drop and not gqa and (scale is None or math.isfinite(scale))
                    and all(len(z.get_size()) == 4 and z.get_device() == t.get_device()
                            and z.get_dtype() == t.get_dtype() and z.get_size()[:2] == q.get_size()[:2]
                            for z in (q, k, v))):
                kind = "attention"
                positions = math.prod(q.get_size()[:3])*k.get_size()[2]
                attrs = (self.hint(positions)*4,)
                work = 2*self.hint(positions*(q.get_size()[-1]+v.get_size()[-1]))
        return Value(idx, n.name, kind, inputs, dtype, shape, size, work, traffic, attrs)


def plan(graph, inputs, run, rates, audit, alternate):
    if graph.is_backward or graph.is_const_graph or not readonly(graph.module.graph):
        raise ValueError("Only read-only inference graphs can be re-materialized")
    draft = LogicalGraph(graph.module, example_inputs=inputs, shape_env=graph._shape_env,
                         layout_opt=False, graph_id=graph.graph_id, is_inference=True)
    draft.capture(run, inputs)
    audit.update(logical=draft.fingerprint, operations=dict(draft.kinds),
                 trace=[dict(phase="complete_ir", values=len(draft.order),
                             outputs=len(draft.output_ids), extern_bindings=0)])
    draft.edges = None
    if os.environ.get("F06_TENSOR_IR") == "1":
        from f06_edge_search import Extension, instructions
        draft.edges = Extension(instructions(draft),draft)
    primary, first = whole(draft.values, draft.output_ids, rates, extension=draft.edges)
    other, second = whole(draft.values, draft.output_ids, rates, alternate=True, extension=draft.edges)
    selected, info = (other, second) if alternate else (primary, first)
    if draft.edges:
        audit["edge_search"] = draft.edges.report(selected)
    different = first["cover"] != second["cover"]
    audit.update(proposed=different, applied=alternate and different)
    audit.update(primary=first['cover'], challenger=second['cover'], selected=info,
                 alternate=alternate, values=[vars(v) for v in draft.values])
    audit["trace"].extend([dict(phase="offers", count=len(info["offers"])),
                           dict(phase="global_cover", digest=info["cover"])])
    return draft, selected


@contextmanager
def lowering(audit, rates):
    from triton.experimental.graph_fusion import _model_inductor as ind
    from f06_total_plan import alternative
    phase = dict(full={}, preserved_fp32=0, materialized=0, shared=0)
    audit.append(phase)
    original, expose = GraphLowering.run, ind.expose_linear
    owner = get_ident()
    alternate = alternative.get()

    def keep(gm):
        result = expose(gm)
        if get_ident() == owner:
            logical.retain(gm)
        return result

    def run(graph, *args):
        if get_ident() != owner or type(graph) is not GraphLowering:
            return original(graph, *args)
        from f06_full_emit import emit
        if phase["full"]:
            raise ValueError("Unexpected nested compilation")
        draft, selected = plan(graph, args, original, rates, phase["full"], alternate)
        return emit(graph, args, original, draft, selected, phase)

    with preserve_fp32_attention(phase), patch.object(ind, "expose_linear", keep), \
            patch.object(GraphLowering, "run", run):
        yield
