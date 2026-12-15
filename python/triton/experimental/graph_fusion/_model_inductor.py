"""Inference whole-graph scheduling, with P800 pattern exposure and host timing.

Rewrites happen before AOTAutograd; Inductor owns allocation, scheduling and
kernel generation. No Python region module remains on the warm execution path.
"""
import copy
from contextlib import nullcontext
import math
import operator
import statistics
import threading

import torch
from torch import fx
import torch.nn.functional as F

from ._resource_benchmark import raise_if_device_fault


def _value(node):
    return node.meta.get('example_value', node.meta.get('val')) if isinstance(node, fx.Node) else None


def _is_call(node, targets):
    return isinstance(node, fx.Node) and node.op == 'call_function' and node.target in targets


def expose_linear(gm):
    records = []
    for node in gm.graph.nodes:
        if node.op == 'call_function' and str(node.target) in (
                '_dynamo_workaround.linear', '_dynamo_workaround.linear.default'):
            node.target = torch.ops.aten.linear.default
            records.append(dict(kind='linear', node=node.name, state='exposed_to_inductor'))
    gm.graph.lint()
    gm.recompile()
    return records


def expose_fp32_patterns(gm):
    """Keep live residual outputs; eliminate only internal low precision casts.

    New nodes occupy the old operation's position. No topological reordering
    across masks or other mutations is performed. Inductor may choose multiple
    kernels when a supported reduction schedule is more profitable.
    """
    from ._patterns import _quickgelu
    graph = gm.graph
    records = []
    for node in list(graph.nodes):
        if _is_call(node, (F.layer_norm, torch.ops.aten.layer_norm.default)):
            names = ('input', 'normalized_shape', 'weight', 'bias', 'eps', 'cudnn_enable')
            bound = dict(zip(names, node.args), **node.kwargs)
            add = bound.get('input')
            if not _is_call(add, (operator.add, torch.add, torch.ops.aten.add.Tensor)):
                continue
            if len(add.args) != 2 or add.kwargs.get('alpha', 1) != 1 or set(add.kwargs) - {'alpha'}:
                continue
            # Adjacent pure operations only: no recomputation after intervening mutations.
            if add.next is not node:
                continue
            vals = [_value(x) for x in add.args]
            if not all(isinstance(v, torch.Tensor) for v in vals):
                continue
            dtype = vals[0].dtype
            if dtype not in (torch.float32, torch.float16, torch.bfloat16) or vals[1].dtype != dtype:
                continue
            external = [u for u in add.users if u is not node]
            record = dict(kind='residual_layernorm', node=node.name, outputs=2 if external else 1,
                          broadcast=tuple(vals[0].shape) != tuple(vals[1].shape), state='exposed_to_inductor')
            records.append(record)
            if dtype == torch.float32:
                continue
            with graph.inserting_before(add):
                a32 = graph.call_method('to', (add.args[0], torch.float32))
                b32 = graph.call_method('to', (add.args[1], torch.float32))
                sum32 = graph.call_function(operator.add, (a32, b32))
                if external:
                    residual = graph.call_method('to', (sum32, dtype))
                    residual.meta = dict(add.meta)
                    for user in external:
                        user.replace_input_with(add, residual)
            with graph.inserting_before(node):
                w, b = bound.get('weight'), bound.get('bias')
                w32 = graph.call_method('to', (w, torch.float32)) if w is not None else None
                b32 = graph.call_method('to', (b, torch.float32)) if b is not None else None
                norm32 = graph.call_function(F.layer_norm, (sum32, bound['normalized_shape'],
                    w32, b32, bound.get('eps', 1e-5)))
                result = graph.call_method('to', (norm32, dtype))
                result.meta = dict(node.meta)
            node.replace_all_uses_with(result)
            graph.erase_node(node)
            graph.erase_node(add)
        elif (match := _quickgelu(node)) is not None:
            x, = match.inputs
            scale, sig, _ = match.nodes
            if len(scale.users) != 1 or len(sig.users) != 1 or scale.next is not sig or sig.next is not node:
                continue
            value = _value(x)
            if not isinstance(value, torch.Tensor) or value.dtype not in (torch.float32, torch.float16, torch.bfloat16):
                continue
            records.append(dict(kind='quick_gelu', node=node.name, state='exposed_to_inductor'))
            if value.dtype == torch.float32:
                continue
            with graph.inserting_before(scale):
                x32 = graph.call_method('to', (x, torch.float32))
                mul = graph.call_function(operator.mul, (x32, 1.702))
                sigmoid = graph.call_function(torch.sigmoid, (mul,))
                product = graph.call_function(operator.mul, (x32, sigmoid))
                result = graph.call_method('to', (product, value.dtype))
                result.meta = dict(node.meta)
            node.replace_all_uses_with(result)
            for dead in (node, sig, scale):
                graph.erase_node(dead)
    graph.lint()
    gm.recompile()
    return records


def _output_value_source(node):
    """Skip shape-only views without crossing an arithmetic or dtype operation."""
    if not isinstance(node, fx.Node):
        return None
    aten = torch.ops.aten
    views = ('reshape', 'transpose', 'permute', 'flatten', 'unsqueeze', 'squeeze', 'expand', 'detach')
    while (node.op == 'call_method' and (node.target in views or node.target == 'view'
           and 'dtype' not in node.kwargs and not any(isinstance(arg, torch.dtype) for arg in node.args[1:]))
           or node.op == 'call_function' and node.target in (
               torch.reshape, torch.transpose, torch.permute, torch.flatten, torch.unsqueeze, torch.squeeze,
               aten.view.default, aten.reshape.default, aten.transpose.int, aten.permute.default,
               aten.flatten.using_ints, aten.unsqueeze.default, aten.squeeze.dim, aten.squeeze.default,
               aten.alias.default, aten.detach.default, aten.expand.default)):
        node = node.args[0] if node.args else node.kwargs.get('input', node.kwargs.get('self'))
        if not isinstance(node, fx.Node):
            return None
    return node


def _declared_output_storage(node):
    """Find an explicit low-precision output cast, through dtype-preserving views."""
    node = _output_value_source(node)
    if node is None:
        return None
    aten = torch.ops.aten
    if node.op == 'call_method' and node.target in ('half', 'bfloat16'):
        return torch.float16 if node.target == 'half' else torch.bfloat16
    if (node.op == 'call_method' and node.target == 'to' or node.op == 'call_function' and node.target in
            (aten.to.dtype, aten.to.device, aten._to_copy.default, torch.ops.prims.convert_element_type.default)):
        dtype = node.kwargs.get('dtype', next((arg for arg in node.args[1:] if isinstance(arg, torch.dtype)), None))
        if dtype in (torch.float16, torch.bfloat16):
            return dtype
    return None


_FP32_OPERAND_ORACLE = 'eager FP32 graph on the same device, using supplied operands promoted to FP32'


def _verified_fp16_graph_exits(graph, regions):
    from torch.utils._pytree import tree_leaves
    from ._fp32_compute_regions import _effect
    from ._explicit_rounding import _cast

    output = next(n for n in graph.graph.nodes if n.op == 'output')
    reviewed = {name for region in regions for name, kind in region.get('contracts', {}).items() if kind == 'P800_M06'}

    def unchanged_storage(source):
        # From this fresh value follow only potential aliases. A pure, allocating
        # consumer such as Linear cannot mutate the earlier store via its result.
        pending, seen = [source], set()
        while pending:
            base = pending.pop()
            if base in seen:
                continue
            seen.add(base)
            for user in base.users:
                if user.op == 'output':
                    continue
                # Same-dtype casts can be identities. A dtype view aliases
                # storage even though it is not a numerical value-preserving view.
                if user.op == 'call_method' and user.target == 'view' or (
                        _cast(user) or user.target in ('float', torch.Tensor.float)
                        ) and getattr(_value(base), 'dtype', None) == getattr(_value(user), 'dtype', None):
                    pending.append(user)
                    continue
                if user.op == 'call_function' and user.target is operator.getitem and isinstance(_value(base), torch.Tensor):
                    pending.append(user)
                    continue
                if (user.is_impure() or _effect(user) or user.target in (F.relu, F.silu)
                        and len(user.args) > 1 and user.args[1] is not False):
                    return False
                schema = getattr(user.target, '_schema', None)
                if (_output_value_source(user) is not user or schema is not None
                        and any(ret.alias_info is not None for ret in schema.returns)):
                    pending.append(user)
        return True

    exits, widened_stores = {}, {}
    for index, leaf in enumerate(tree_leaves(output.args[0])):
        source = _output_value_source(leaf)
        if source is None:
            continue
        ingress = None
        if (_cast(source) or source.op == 'call_method' and source.target == 'float' or
                source.op == 'call_function' and source.target is torch.Tensor.float):
            operand = source.args[0] if source.args else source.kwargs.get('self', source.kwargs.get('input'))
            before, after = _value(operand), _value(source)
            if (isinstance(before, torch.Tensor) and isinstance(after, torch.Tensor) and before.device == after.device
                    and before.layout == after.layout == torch.strided and
                    {before.dtype, after.dtype} == {torch.float16, torch.float32}):
                ingress = operand
        dtype = getattr(_value(source), 'dtype', None)
        if (dtype == torch.float32 and ingress is not None and getattr(_value(ingress), 'dtype', None) == torch.float16
                and unchanged_storage(source)):
            widened_stores[index] = dict(producer=source.name, output=leaf.name, storage='torch.float16')
        if dtype != torch.float16:
            continue
        if ingress is not None and getattr(_value(ingress), 'dtype', None) == torch.float32:
            proof = 'explicit_fp32_to_fp16'
        elif source.name in reviewed:
            proof = 'P800_M06_FP32_arithmetic_FP16_store'
        else:
            continue
        if unchanged_storage(source):
            exits[index] = dict(producer=source.name, output=leaf.name, storage='torch.float16', proof=proof)
    return exits, widened_stores


def _fp32_reference(gm, example_inputs=(), *, check_storage=False):
    """Evaluate FP32 arithmetic before the model's public storage rounding."""
    from torch.utils._pytree import tree_leaves, tree_map

    low = (torch.float16, torch.bfloat16)
    bound = (*gm.parameters(), *gm.buffers())
    # Lifted tensors come from each actual call. Keep module-bound weights
    # live as well; recompiling a shape must not read stale captured weights.
    reference = copy.deepcopy(gm, {id(t): t for t in bound})
    output = next(n for n in reference.graph.nodes if n.op == 'output')
    leaves = tree_leaves(output.args[0])
    public_casts = {i: dtype for i, n in enumerate(leaves)
                    if (dtype := _declared_output_storage(n)) is not None}

    def promote(value):
        if isinstance(value, torch.dtype) and value in low:
            return torch.float32
        return value

    mixed = check_storage or bool(public_casts) or any(
        isinstance(x, torch.Tensor) and x.dtype in low for x in example_inputs
    ) or any(t.dtype in low for t in bound) or any(getattr(_value(n), 'dtype', None) in low for n in gm.graph.nodes)
    for node in reference.graph.nodes:
        # dtype-valued .to, ATen and prims calls carry their target dtype in
        # arguments. Tensor.half()/bfloat16() encode it in the operator itself.
        if node.op == 'call_method' and node.target in ('half', 'bfloat16'):
            node.target = 'float'
            mixed = True
        elif node.op == 'call_function' and node.target in (torch.Tensor.half, torch.Tensor.bfloat16):
            node.target = torch.Tensor.float
            mixed = True
        node.args = tree_map(promote, node.args)
        node.kwargs = tree_map(promote, node.kwargs)
    reference.recompile()

    from torch.utils._python_dispatch import TorchDispatchMode

    class CheckedFP32(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            kwargs = kwargs or {}
            if any(isinstance(t, torch.Tensor) and t.is_floating_point() and t.dtype != torch.float32
                   for t in tree_leaves((args, kwargs))):
                raise ValueError(f'eager FP32 reference unavailable: {func} received a non-FP32 floating tensor')
            result = func(*args, **kwargs)
            if any(isinstance(t, torch.Tensor) and t.is_floating_point() and t.dtype != torch.float32
                   for t in tree_leaves(result)):
                raise ValueError(f'eager FP32 reference unavailable: {func} produced a non-FP32 floating tensor')
            return result

    def as_fp32(x):
        return x.float() if isinstance(x, torch.Tensor) and x.is_floating_point() else x

    lock = threading.RLock()
    def call(*args):
        with torch.autocast('cuda', enabled=False), torch.autocast('cpu', enabled=False):
            values = tree_map(as_fp32, args)
            state = ({name: as_fp32(t) for name, t in (*gm.named_parameters(), *gm.named_buffers())}
                     if bound else None)
            with CheckedFP32() if mixed else nullcontext():
                if state is None:
                    return reference(*values)
                with lock:
                    return torch.func.functional_call(reference, state, values)
    call._f06_output_storage = public_casts
    if mixed:
        call._f06_storage_reference = gm.forward
        # Representability is a requirement on every candidate returning
        # the value of FP16 storage as FP32, including a cached plan.
        _, call._f06_widened_stores = _verified_fp16_graph_exits(gm, ())
    return call


def refresh_graph_metadata(gm, example_inputs=None):
    """Infer rewritten graph values without retaining pre-rewrite dtype facts."""
    from torch._guards import detect_fake_mode
    from torch._subclasses.fake_tensor import FakeTensorMode
    from torch.fx.passes.fake_tensor_prop import FakeTensorProp
    from torch.fx.passes.shape_prop import _extract_tensor_metadata
    from torch.utils._pytree import tree_map

    if example_inputs is None:
        placeholders = [n for n in gm.graph.nodes if n.op == 'placeholder']
        if any('example_value' not in n.meta and 'val' not in n.meta for n in placeholders):
            raise RuntimeError('Rewritten graph metadata requires example inputs')
        example_inputs = [_value(n) for n in placeholders]
    mode = detect_fake_mode(example_inputs)
    if mode is None:
        mode = FakeTensorMode(allow_non_fake_inputs=True)

    class Values(FakeTensorProp):
        def call_function(self, target, args, kwargs):
            if target == torch.ops.aten.linear.default:
                values = dict(zip(('input', 'weight', 'bias'), args), **kwargs)
                x, w, bias = (values.get(k) for k in ('input', 'weight', 'bias'))
                from torch._subclasses.fake_tensor import FakeTensor
                from ._p800_inductor_gelu import _on_p800
                if (isinstance(x, FakeTensor) and isinstance(w, FakeTensor) and x.ndim >= 1 and w.ndim == 2
                        and x.device.type == 'cuda' and x.device == w.device and _on_p800(x.device)
                        and x.layout == w.layout == torch.strided and x.dtype == torch.float32
                        and not torch.is_autocast_enabled('cuda')
                        and (bias is None or isinstance(bias, FakeTensor) and bias.ndim == 1
                             and bias.device == x.device and bias.layout == torch.strided)
                        and any(isinstance(n, torch.SymInt) for t in (x, w) for n in (*t.shape, *t.stride()))):
                    # The installed backend's composite linear calls native matmul.numel()
                    # on a symbolic FakeTensor. Reuse the FP32 linear fake result contract.
                    # This interpreter runs only to refresh metadata after an FX rewrite.
                    torch._check(x.dtype == w.dtype and (bias is None or bias.dtype == x.dtype),
                                 lambda: 'linear input, weight and bias must have the same dtype')
                    torch._check(x.shape[-1] == w.shape[1], lambda: 'linear contraction dimension mismatch')
                    if bias is not None:
                        torch._check((bias.shape[0] == w.shape[0]) | (bias.shape[0] == 1),
                                     lambda: 'linear bias dimension mismatch')
                    from ._operator_precision import _linear_fake
                    return _linear_fake(x, w, bias)
            return super().call_function(target, args, kwargs)

        def fetch_attr(self, target):
            value = super().fetch_attr(target)
            return mode.from_tensor(value) if isinstance(value, torch.Tensor) else value

        def run_node(self, node):
            value = super().run_node(node)
            # FakeTensorProp stores val, but the region passes prefer
            # example_value. Update both, including nested/non-tensor results.
            node.meta['example_value'] = node.meta.get('val', value)
            if 'tensor_meta' in node.meta:
                node.meta['tensor_meta'] = tree_map(
                    lambda x: _extract_tensor_metadata(x) if isinstance(x, torch.Tensor) else x,
                    node.meta['example_value'])
            return value

    Values(gm, mode=mode).propagate(*example_inputs)
    return gm


def promote_whole_graph(gm, example_inputs=None):
    """Optional strict FP32 arithmetic candidate; cast model outputs once."""
    from torch.utils._pytree import tree_map
    from ._p800_model_layernorm import _final_cast
    graph=gm.graph
    output=next(n for n in graph.nodes if n.op=='output')
    dtypes={n: _value(n).dtype for n in graph.nodes if isinstance(_value(n),torch.Tensor)}
    def dtype32(v):
        return torch.float32 if isinstance(v,torch.dtype) and v in (torch.float16,torch.bfloat16) else v
    for node in list(graph.nodes):
        node.args=tree_map(dtype32,node.args);node.kwargs=tree_map(dtype32,node.kwargs)
        if node.op == 'call_method' and node.target in ('half', 'bfloat16'):
            node.target = 'float'
    first=next(n for n in graph.nodes if n.op not in ('placeholder','get_attr'))
    for node in list(graph.nodes):
        if node.op in ('placeholder','get_attr') and dtypes.get(node) in (torch.float16,torch.bfloat16):
            users=list(node.users)
            insertion = graph.inserting_after(node) if node.op == 'get_attr' else graph.inserting_before(first)
            with insertion:
                cast=graph.call_method('to',(node,torch.float32))
            for user in users:user.replace_input_with(node,cast)
    def final_cast(n):
        if isinstance(n,fx.Node) and dtypes.get(n) in (torch.float16,torch.bfloat16):
            with graph.inserting_before(output):
                return graph.call_function(torch.ops.flagtree_p800.final_cast.default,(n,dtypes[n]))
        return n
    output.args=tree_map(final_cast,output.args)
    graph.lint();gm.recompile()
    return refresh_graph_metadata(gm, example_inputs)


def split_output_allocations(graph_module, examples, lower, audit):
    """Materialize fresh output buffers outside candidate comparisons for layout-only graphs."""
    import copy
    import torch

    nodes = list(graph_module.graph.nodes)
    output = nodes[-1]
    if output.op != 'output' or type(output.args[0]) not in (tuple, list, torch.fx.immutable_collections.immutable_list):
        return None
    outputs = output.args[0]
    allocators = (torch.empty, torch.ops.aten.empty.memory_format)
    strided = (torch.empty_strided, torch.ops.aten.empty_strided.default)
    positions = {}
    factories = {}
    for node in nodes[:-1]:
        if node.op == 'placeholder':
            continue
        if node.op == 'call_method' and node.target == 'contiguous' and len(node.args) == 1 and not node.kwargs:
            continue
        if not (node.op == 'call_function' and node.target in allocators + strided and set(node.users) == {output}
                and not node.all_input_nodes and 'out' not in node.kwargs):
            return None
        # Explicit constant dtype/device keep allocations independent of ambient defaults.
        if not isinstance(node.kwargs.get('dtype'), torch.dtype) or node.kwargs.get('device') is None:
            return None
        # Keep the original allocator, stride, memory format and keyword form.
        # An allocation is private only when it has no reader inside the graph.
        is_strided = node.target in strided
        size = node.args[0] if node.args else node.kwargs.get('size')
        if node.target is torch.empty and type(size) is int:
            size = node.args
        elif len(node.args) > (2 if is_strided else 1):
            return None
        if not isinstance(size, (tuple, list)) or any(type(n) is not int or n < 0 for n in size):
            return None
        if is_strided:
            stride = node.args[1] if len(node.args) == 2 else node.kwargs.get('stride')
            if (not isinstance(stride, (tuple, list)) or len(stride) != len(size)
                    or any(type(n) is not int or n < 0 for n in stride)):
                return None
        factories[node] = (node.target, node.args, dict(node.kwargs))
    if not factories or not all(isinstance(node, torch.fx.Node) for node in outputs):
        return None
    initialized = []
    for index, node in enumerate(outputs):
        if node in factories:
            positions.setdefault(node, []).append(index)
        else:
            initialized.append(index)
    if not initialized or set(positions) != set(factories):
        return None

    data_graph = copy.deepcopy(graph_module)
    data_output = next(node for node in data_graph.graph.nodes if node.op == 'output')
    data_output.args = (tuple(data_output.args[0][i] for i in initialized),)
    data_graph.graph.eliminate_dead_code()
    data_graph.graph.lint()
    data_graph.recompile()
    audit_start = len(audit)
    compiled = lower(data_graph, examples)
    original_type = tuple if type(outputs) is tuple else list
    arity = len(outputs)
    layout = [(factories[node], slots) for node, slots in positions.items()]
    if len(audit) > audit_start:
        audit[-1]['output_allocations'] = dict(output_slots=[slots for _, slots in layout],
                                               validated_slots=initialized)

    def materialize(*args):
        values = compiled(*args)
        if not isinstance(values, (tuple, list)) or len(values) != len(initialized):
            raise RuntimeError('Compiled layout graph returned unexpected output arity')
        result = [None] * arity
        for index, value in zip(initialized, values):
            result[index] = value
        for (factory, argspec, kwargs), slots in layout:
            buffer = factory(*argspec, **kwargs)
            for index in slots:
                result[index] = buffer
        return original_type(result)

    return materialize


def _compare(got, expected, tolerance):
    from ._model_precision import compare_model_outputs
    compare_model_outputs(got, expected, tolerance, allow_boxed_sequence=True)


class _ParameterPack:
    """Cache only immutable-version parameter conversions, never activations."""
    def __init__(self, fn, indices, transform=None):
        self.fn, self.indices = fn, tuple(indices)
        self.transform = transform
        self.entries = {}
        self.lock = threading.RLock()
        self.ready = None
        self.streams = set()

    @staticmethod
    def key(x):
        # Inference tensors have no version counter. A stable substitute would
        # hide legal updates made inside inference_mode, so never reuse them.
        if torch.is_inference(x):
            return None
        return (id(x), x.data_ptr(), x._version, x.dtype, x.device, tuple(x.shape), tuple(x.stride()))

    def __call__(self, *args):
        with self.lock:
            values=list(args);changed=False;device=None
            stream = None
            first_use = False
            # A partial refresh on a new stream must also wait for the cached,
            # unchanged weights. The new ready event must cover both batches.
            if self.ready is not None and self.entries:
                previous=next(iter(self.entries.values()))[2]
                stream=torch.cuda.current_stream(previous.device)
                if stream.cuda_stream not in self.streams:
                    stream.wait_event(self.ready)
                    first_use = True
            for i in self.indices:
                x=args[i]
                if not isinstance(x,torch.nn.Parameter) or x.requires_grad:
                    raise RuntimeError('Cached inference weights must remain frozen Parameters')
                key=self.key(x);entry=self.entries.get(i)
                if key is None or entry is None or entry[0]!=key:
                    entry=(key,x,x.float() if self.transform is None else self.transform(x))
                    self.entries[i]=entry;changed=True
                values[i]=entry[2]
                if x.device.type=='cuda':device=x.device
            if device is not None:
                if changed or stream is None or stream.device != device:
                    stream=torch.cuda.current_stream(device)
                if changed:
                    self.ready=torch.cuda.Event()
                    self.ready.record(stream)
                    self.streams.clear()
                elif not first_use and stream.cuda_stream not in self.streams:
                    stream.wait_event(self.ready)
                # The allocator tracks a storage/stream pair until the storage
                # is freed. Register once per stream for this cache generation.
                if stream.cuda_stream not in self.streams:
                    for i in self.indices:values[i].record_stream(stream)
                    self.streams.add(stream.cuda_stream)
            return self.fn(*values)


def _calibration_writes(graph, *, recognize_functional_allocations=False):
    """Find candidate writes that can reach a lifted input or module state."""
    from torch.utils._pytree import tree_leaves
    from ._inference import _mutation_reason, _pure_tensor_method

    placeholders = {n: i for i, n in enumerate(n for n in graph.nodes if n.op == 'placeholder')}
    destinations = set()
    for node in graph.nodes:
        schema = getattr(node.target, '_schema', None)
        if schema is not None and schema.is_mutable:
            for i, arg in enumerate(schema.arguments):
                if arg.alias_info is not None and arg.alias_info.is_write:
                    value = node.args[i] if i < len(node.args) else node.kwargs.get(arg.name)
                    destinations.update(x for x in tree_leaves(value) if isinstance(x, fx.Node))
        elif _mutation_reason(node):
            target = node.kwargs.get('out')
            if target is None:
                target = node.args[0] if node.args else node.kwargs.get('input', node.kwargs.get('self'))
            destinations.update(x for x in tree_leaves(target) if isinstance(x, fx.Node))

    indices, state = set(), set()
    seen = set()
    while destinations:
        node = destinations.pop()
        if node in seen:
            continue
        seen.add(node)
        if node in placeholders:
            indices.add(placeholders[node])
        elif node.op == 'get_attr':
            state.add(str(node.target))
        elif not (node.op == 'call_method' and node.target == 'clone' or
                  node.op == 'call_function' and node.target == torch.clone):
            schema = getattr(node.target, '_schema', None)
            # Dynamo may keep builtin arithmetic instead of ATen overloads. Without
            # out= these operations allocate their result, even when it is mutated later.
            fresh = (recognize_functional_allocations and node.op == 'call_function'
                     and node.kwargs.get('out') is None and node.target in
                     (operator.mul, operator.add, operator.sub, operator.truediv, operator.matmul,
                      torch.mul, torch.add, torch.sub, torch.div, torch.matmul, F.linear))
            if recognize_functional_allocations and _pure_tensor_method(node):
                continue
            if not fresh and (schema is None or any(r.alias_info is not None for r in schema.returns)):
                destinations.update(node.all_input_nodes)
    return sorted(indices), sorted(state)


def _isolated_calibration_inputs(args, indices):
    """Copy writable input storages together, retaining aliased, strided views."""
    from torch.utils._pytree import tree_leaves

    tensors = {id(x): x for x in tree_leaves(args) if isinstance(x, torch.Tensor)}
    writable = [x for i in indices for x in tree_leaves(args[i]) if isinstance(x, torch.Tensor)]
    shared = {key: x for key, x in tensors.items() if any(torch._C._is_alias_of(x, y) for y in writable)}
    # Tensor deepcopy preserves shared storage. Parameter's own deepcopy clones
    # it separately, so take all the tensor views in one operation first.
    copies = copy.deepcopy([x.detach() for x in shared.values()])
    memo = dict(tensors)
    for (key, original), cloned in zip(shared.items(), copies):
        if isinstance(original, torch.nn.Parameter):
            cloned = torch.nn.Parameter(cloned, requires_grad=original.requires_grad)
        elif original.requires_grad:
            cloned.requires_grad_(True)
        memo[key] = cloned
    return copy.deepcopy(args, memo)


class _SelectGraph:
    def __init__(self, candidates, reference, tolerance, record, deferred=None, cache_path=None, retry=None,
                 propose=None, retain_valid=None, preferred_valid=None, prepare_comparison=None):
        self.prepare_comparison = prepare_comparison
        self.preferred_valid = preferred_valid
        self.retain_valid = retain_valid
        self.propose = propose
        self.cache_path, self.retry = cache_path, retry
        self.deferred = deferred
        self.candidates, self.reference = candidates, reference
        self.tolerance, self.record = tolerance, record
        self.output_storage = getattr(reference, '_f06_output_storage', {})
        if self.output_storage:
            record['reference_output_storage'] = {i: str(dtype) for i, dtype in self.output_storage.items()}
        self.selected = None
        self.lock = threading.RLock()

    def __call__(self, *args):
        if self.selected is None:
            with self.lock:
                if self.selected is None:
                    self.prepare(args)
        return self.selected(*args)

    def prepare(self, args):
        from ._resource_benchmark import paired_end_to_end
        if torch.is_grad_enabled():
            raise RuntimeError('F06 whole-graph selection is inference-only')
        writes = self.record.get('calibration_writable_inputs', ())
        def private_args():
            return _isolated_calibration_inputs(args, writes) if writes else args
        storage_reference = getattr(self.reference, '_f06_storage_reference', None)
        if storage_reference is not None:
            self.record.update(validation_reference=_FP32_OPERAND_ORACLE,
                               reference_scope='captured graph; FP16 operands retain their supplied information',
                               comparison='uncast_eager_fp32', storage_reference='original dtype FX')
        try:
            expected = self.reference(*private_args())
            compare = self.prepare_comparison(args) if self.prepare_comparison is not None else None
        except Exception as exc:
            self.record.update(state='reference_failed', reference_error=str(exc))
            raise
        template_args = private_args()
        template = storage_reference(*template_args) if storage_reference is not None else expected
        if self.propose is not None:
            self.candidates.update(self.propose(private_args()))
            self.record['compiled_candidates'] = sorted(self.candidates)
            self.propose = None
        valid = {}
        def validate(functions):
            for name, fn in functions.items():
                self.record['preparing'] = 'validate:' + name
                try:
                    candidate_args = private_args()
                    result = fn(*candidate_args)
                    if self.output_storage:
                        from torch.utils._pytree import tree_leaves
                        leaves = tree_leaves(result)
                        for i, dtype in self.output_storage.items():
                            if i >= len(leaves) or getattr(leaves[i], 'dtype', None) != dtype:
                                raise ValueError(f'public output {i} requires its declared storage dtype {dtype}')
                    if storage_reference is not None:
                        from ._model_precision import compare_fp16_subgraph_outputs
                        public = tuple(template) if isinstance(template, (tuple, list)) else template
                        exits = getattr(self.reference, '_f06_rounded_exits', {})
                        widened = getattr(self.reference, '_f06_widened_stores', {})
                        checks = self.record.setdefault('candidate_output_checks', {}).setdefault(name, [])
                        if exits:
                            self.record.update(comparison='eager_fp32_with_verified_subgraph_stores',
                                               subgraph_output_rounding=exits)
                        compare_fp16_subgraph_outputs(result, expected, self.tolerance, output_template=public,
                                                      rounded_exits=exits, widened_stores=widened, records=checks)
                    elif compare is not None:
                        compare(result, self.tolerance)
                    else:
                        _compare(result, expected, self.tolerance)
                    regions = self.record.get('candidate_regions', {}).get(name, ())
                    grouped = any(isinstance(r, dict) and r.get('kind') == 'fp32_grouped_projections'
                                  for r in regions)
                    check_storage = grouped or self.record.get('subgraph_candidate_family') or storage_reference is not None
                    if check_storage or name in self.record.get('layout_candidate_audits', {}):
                        from ._p800_consumer_layout import check_output_storage
                        check_output_storage(result, template)
                    if check_storage:
                        if writes:
                            from torch.utils._pytree import tree_leaves
                            for actual, source in zip(tree_leaves(result), tree_leaves(template), strict=True):
                                if not isinstance(source, torch.Tensor) or source.layout != torch.strided:
                                    continue
                                for arg, ref_arg in zip(tree_leaves(candidate_args), tree_leaves(template_args), strict=True):
                                    if (isinstance(arg, torch.Tensor) and arg.layout == torch.strided
                                            and torch._C._is_alias_of(actual, arg) != torch._C._is_alias_of(source, ref_arg)):
                                        raise ValueError('public output changed its alias relationship to a writable input')
                        else:
                            from ._p800_guard_combinations import check_input_aliases
                            check_input_aliases(result, template, args)
                except Exception as exc:
                    raise_if_device_fault(exc)
                    self.record['rejected'].append(dict(route=name, reason=self.record.get('validation_reference',
                                                        'FP32 validation'), error=str(exc)))
                else:
                    valid[name] = fn
        validate(self.candidates)
        if self.retry is not None:
            retry, self.retry = self.retry, None
            if valid:
                name, self.selected = next(iter(valid.items()))
                self.record.update(state='selected', route=name, calibration_us={}, median_us={},
                                   validated_against=self.record.get('validation_reference', 'FP32 eager, no intermediate narrowing'),
                                   regions=self.record['candidate_regions'].get(name, []))
                self.record['route_cache']['state'] = 'hit'
                self.record.pop('preparing', None)
                self.candidates = self.reference = None
                return
            failed = list(self.record['rejected'])
            full = retry()
            full.record['route_cache'].update(state='reselected', replay_rejections=failed)
            full.prepare(args)
            self.selected = full.selected
            self.candidates = self.reference = None
            return
        if self.deferred and not any(name != 'original' for name in valid):
            self.record['resource_cost_search']['fallback'] = True
            for name, build in self.deferred.items():
                self.record['preparing'] = 'compile:' + name
                try:
                    fn = build()
                except Exception as exc:
                    raise_if_device_fault(exc)
                    self.record['rejected'].append(dict(route=name, reason='compile', error=str(exc)))
                else:
                    validate({name: fn})
        self.deferred = None
        if not valid:
            self.record.update(state='rejected', route=None)
            gate = self.record['validation_reference'] if compare is not None else 'FP32 validation'
            raise RuntimeError(f"No whole-graph candidate passed {gate}: {self.record['rejected']}")
        if self.preferred_valid is not None:
            # The outer selector times the full adapter. Keep this guard's
            # validated variant, or its validated native implementation.
            route = self.preferred_valid if self.preferred_valid in valid else next(iter(valid))
            self.selected = valid[route]
            self.record.update(state='selected', route=route,
                               validated_against=self.record['validation_reference'],
                               regions=self.record['candidate_regions'][route])
            self.record.pop('preparing', None)
            self.candidates = self.reference = None
            return
        del expected, template, template_args
        canonical = {}
        for name, fn in valid.items():
            canonical.setdefault(id(fn), name)
        distinct = {name: valid[name] for name in canonical.values()}
        timer = {'synchronous': True} if self.record.get('cpu_only') else {}
        if writes:
            samples = list(args)
            def reset(_):
                samples[:] = private_args()
            measured = paired_end_to_end(distinct, samples, count=32, warmup=5, seed=719, before_call=reset, **timer)
        else:
            measured = paired_end_to_end(distinct, args, count=32, warmup=5, seed=719, **timer)
        timing = {name: measured[canonical[id(fn)]] for name, fn in valid.items()}
        self.record['timing_aliases'] = {name: canonical[id(fn)] for name, fn in valid.items()
                                         if name != canonical[id(fn)]}
        medians = {name: statistics.median(samples) for name, samples in timing.items()}
        if any(not math.isfinite(t) or t <= 0 for t in medians.values()):
            raise RuntimeError('Invalid whole-graph host timing; selection was not cached')
        route = min(medians, key=medians.get)
        self.selected = valid[route]
        if self.retain_valid is not None:
            self.retain_valid(valid, route)
            self.retain_valid = None
        self.record.update(state='selected', route=route, calibration_us=timing,
                           median_us=medians, validated_against=self.record.get('validation_reference',
                                                                            'FP32 eager, no intermediate narrowing'))
        if self.cache_path is not None:
            from ._p800_route_cache import write_route
            self.record['route_cache']['written'] = write_route(self.cache_path, route)
        self.record['regions'] = self.record['candidate_regions'].get(route, [])
        self.record.pop('preparing', None)
        self.candidates = None
        self.reference = None
        self.prepare_comparison = None


def compile_native_inductor(graph, examples, *, on_p800, config_patches=None, vendor_fp16_linear=False, vendor_fp16_gelu=False,
                            vendor_fp16_norm=False, vendor_fp16_softmax=False, engine_audit=None, fp16_lm_audit=None,
                            direct_launch=False):
    """Pass the captured graph to Inductor's own lowering, scheduler and choice generator."""
    from torch._inductor.compile_fx import compile_fx
    # Keep Dynamo metadata and the identity of bound module tensors, including
    # buffers written by a graph which must execute exactly once per user call.
    bindings = {id(t): t for t in (*graph.parameters(), *graph.buffers())}
    captured = copy.deepcopy(graph, bindings)
    from ._explicit_rounding import protect_explicit_rounding
    protect_explicit_rounding(captured)
    options = {}
    aot_scope = nullcontext()
    lm_scope = nullcontext()
    checked_embedding = False
    if on_p800:
        from ._p800_model_schedule import preserve_masked_mean_sums
        from ._operator_precision import protect_p800_rms
        protect_p800_rms(captured)
        preserve_masked_mean_sums(captured)
        if direct_launch:
            from ._operator_precision import protect_p800_direct
            config_patches = protect_p800_direct(captured, config_patches)
        if fp16_lm_audit is not None:
            # M58 is a distinct schedule of the same arithmetic graph. Never
            # reuse the stock AOT wrapper for this temporary codegen policy.
            from torch._functorch import config as aot_config
            from ._p800_model_schedule import (p800_lm_schedule, prepare_attention_copies, prepare_attention_keys,
                                               preserve_block_transpose)
            if _fp16_replay_safe(captured.graph):
                prepare_attention_copies(captured)
                prepare_attention_keys(captured)
                preserve_block_transpose(captured, dtypes=(torch.float16, torch.bfloat16))
            aot_scope = aot_config.patch(enable_autograd_cache=False, enable_remote_autograd_cache=False)
            lm_scope = p800_lm_schedule(buffer_bytes=1024, split_addmm=False, fp16_pointwise_only=True,
                                        buffer_audit=fp16_lm_audit)
        if vendor_fp16_linear and _fp16_replay_safe(captured.graph):
            from ._operator_precision import retain_vendor_fp16_linear
            retain_vendor_fp16_linear(captured)
        # M01: the vendor Dynamo alias touches data_ptr under FakeTensor.
        # Expose the equivalent ATen operator before AOT traces its implementation.
        expose_linear(captured)
        from ._native_candidate_scope import native_candidate_scope
        from ._p800_native_embedding import embedding_compile_options
        options = embedding_compile_options(captured)
        checked_embedding = bool(options)
        if (vendor_fp16_gelu or vendor_fp16_norm) and _fp16_replay_safe(captured.graph):
            from ._p800_model_layernorm import preserve_unmatched_norms, preserve_vendor_gelu
            if vendor_fp16_gelu:
                preserve_vendor_gelu(captured, fp16_exact=True)
            if vendor_fp16_norm:
                preserve_unmatched_norms(captured, fp16_only=True)
        if vendor_fp16_softmax and _fp16_replay_safe(captured.graph):
            from ._p800_fp16_softmax import preserve
            preserve(captured)
        if engine_audit is not None:
            from torch._functorch import config as aot_config
            from torch._inductor.compile_fx import compile_fx_inner
            from ._engine_runtime import compile_plans
            inner = options.get('inner_compile', compile_fx_inner)

            def physical_plans(gm, *args, **kwargs):
                if kwargs.get('is_inference', True) and not kwargs.get('is_backward'):
                    return compile_plans(gm, args, kwargs, inner, engine_audit, fuse_graph=False)
                return inner(gm, *args, **kwargs)

            # These CompiledFxGraph callables bind the current audit and stream
            # selector. An AOT cache hit bypasses this inner compiler entirely.
            aot_scope = aot_config.patch(enable_autograd_cache=False, enable_remote_autograd_cache=False)
            options['inner_compile'] = physical_plans
    scope = (native_candidate_scope(captured, checked_embedding=checked_embedding,
                                    packet_search=engine_audit is not None)
             if on_p800 else nullcontext())
    if config_patches:
        options['config_patches'] = config_patches
    with scope, aot_scope, lm_scope:
        # Explicit native delegation must preserve stock compile_fx options.
        if on_p800 and direct_launch:
            from ._p800_wrapper_launch import whole_graph_compiler
            compile_fx = whole_graph_compiler(compile_fx)
        return compile_fx(captured, examples, **options)


def _cpu_only_graph(graph, examples):
    """Dispatch on the captured tensors even if an accelerator is visible."""
    tensors = [x for x in examples if isinstance(x, torch.Tensor)]
    if not tensors or any(t.device.type != 'cpu' for t in tensors):
        return False
    if any(t.device.type != 'cpu' for t in (*graph.parameters(), *graph.buffers())):
        return False
    for node in graph.graph.nodes:
        device = node.kwargs.get('device')
        if device is not None and (not isinstance(device, (str, torch.device)) or torch.device(device).type != 'cpu'):
            return False
        value = node.meta.get('example_value', node.meta.get('val'))
        if isinstance(value, torch.Tensor) and value.device.type != 'cpu':
            return False
    return True


def native_inductor_backend(*, audit, environment_key, dynamic=False, discover_fp16_islands=False, vendor_fp16_linear=False,
                            vendor_fp16_gelu=False, vendor_fp16_norm=False, vendor_fp16_softmax=False, engine_schedule=False,
                            fp16_lm=False):
    """Let Inductor generate and select kernels for each Dynamo graph."""
    def backend(graph, examples, *, mode=None, options=None):
        devices = [x.device for x in examples if isinstance(x, torch.Tensor)]
        cuda_devices = {d for d in devices if d.type == 'cuda'}
        on_p800 = False
        if cuda_devices:
            from ._p800_inductor_gelu import _on_p800
            on_p800 = any(_on_p800(d) for d in cuda_devices)
        route = 'inductor_cpu' if devices and all(d.type == 'cpu' for d in devices) else 'inductor_native'
        record = dict(backend='inductor', environment_key=environment_key, route=route,
                      p800_inputs=on_p800, state='compiling', regions=[])
        audit.append(record)
        if discover_fp16_islands:
            record['fp16_replay_safe'] = _fp16_replay_safe(graph.graph)
            if not record['fp16_replay_safe']:
                # Other segments must not invite replay of this stateful forward.
                record['fp16_replay_unsafe'] = True
        if discover_fp16_islands and on_p800:
            proposals = _fp16_island_sites(graph, examples, record)
            if proposals:
                record.update(precision_proposals=[FP16_ISLAND_ROUTE], precision_sites=proposals)
        vendor_fp16 = vendor_fp16_gelu or vendor_fp16_norm or vendor_fp16_softmax or engine_schedule
        linears = (_fp16_linear_regions(graph) if on_p800 and (discover_fp16_islands or vendor_fp16_linear) else [])
        if linears:
            if discover_fp16_islands:
                record.setdefault('precision_proposals', []).append(FP16_LINEAR_ROUTE)
            if vendor_fp16_linear:
                record.update(route=FP16_LINEAR_ROUTE, regions=linears)
        sites = (_fp16_gelu_regions(graph) if on_p800 and (discover_fp16_islands or vendor_fp16) else [])
        norms = (_fp16_norm_regions(graph) if on_p800 and (discover_fp16_islands or vendor_fp16_norm or vendor_fp16_softmax or engine_schedule)
                 else [])
        matrices = (_fp16_engine_regions(graph) if on_p800 and (discover_fp16_islands or engine_schedule) else [])
        if sites:
            if discover_fp16_islands:
                record.setdefault('precision_proposals', []).append(FP16_GELU_ROUTE)
            if vendor_fp16:
                record.update(route=FP16_GELU_ROUTE, regions=sites)
        if norms:
            if discover_fp16_islands:
                record.setdefault('precision_proposals', []).append(FP16_NORM_ROUTE)
            if vendor_fp16_norm or vendor_fp16_softmax or engine_schedule:
                record.update(route=FP16_NORM_ROUTE, regions=sites + norms)
        if matrices:
            if discover_fp16_islands:
                record.setdefault('precision_proposals', []).append(FP16_ENGINE_ROUTE)
            if engine_schedule:
                record.update(route=FP16_ENGINE_ROUTE, regions=record['regions'] + matrices)
        softmax = (_fp16_softmax_regions(graph) if on_p800 and (discover_fp16_islands or vendor_fp16_softmax) else [])
        if softmax:
            if discover_fp16_islands:
                record.setdefault('precision_proposals', []).append(FP16_SOFTMAX_ROUTE)
            if vendor_fp16_softmax:
                record.update(route=FP16_SOFTMAX_ROUTE, regions=sites + norms + softmax)
        lm = _fp16_lm_regions(graph) if on_p800 and (discover_fp16_islands or fp16_lm) else []
        if discover_fp16_islands and (linears or norms or lm):
            record.setdefault('precision_proposals', []).extend(_fp16_combinations(linears, norms, lm, softmax))
        if fp16_lm or (vendor_fp16_linear and vendor_fp16_norm):
            enabled = dict(vendor_fp16_linear=bool(vendor_fp16_linear and linears),
                           vendor_fp16_softmax=bool(vendor_fp16_softmax and softmax),
                           vendor_fp16_norm=bool(vendor_fp16_norm and norms), fp16_lm=bool(fp16_lm and lm))
            if vendor_fp16_softmax and not softmax and norms:
                enabled['vendor_fp16_norm'] = True
            # A task tower can contain only a subset of the original sites.
            # Attribute only the options actually applied in this graph.
            route_options = {k: True for k, v in enabled.items() if v}
            for name, flags in FP16_SCHEDULE_ROUTES.items():
                if flags == route_options:
                    regions = (linears if vendor_fp16_linear else []) + (sites + norms if vendor_fp16_norm or vendor_fp16_softmax else [])
                    if vendor_fp16_softmax:
                        regions += softmax
                    record.update(route=name, regions=regions + (lm if fp16_lm else []))
                    break
        try:
            patches = None
            if mode not in (None, 'default') or options:
                patches = torch._TorchCompileInductorWrapper(mode, options, dynamic).config
            options = {'vendor_fp16_gelu': True} if vendor_fp16 and sites else {}
            if vendor_fp16_linear and linears:
                options['vendor_fp16_linear'] = True
            if (vendor_fp16_norm or vendor_fp16_softmax or engine_schedule) and norms:
                options['vendor_fp16_norm'] = True
            if vendor_fp16_softmax and softmax:
                options['vendor_fp16_softmax'] = True
            if engine_schedule and matrices:
                options['engine_audit'] = record
            if fp16_lm and lm:
                options['fp16_lm_audit'] = record.setdefault('lm_codegen', [])
            compiled = compile_native_inductor(graph, examples, on_p800=on_p800, config_patches=patches, **options)
        except Exception as exc:
            record.update(state='failed', error=str(exc))
            raise
        record['state'] = 'compiled'
        return compiled

    def wrap(compiled):
        compiled._f06_audit = audit
        return compiled

    backend._flagtree_wrap_module = wrap
    return backend


FP16_ISLAND_ROUTE = 'inductor_p800_fp32_islands'
FP16_LOCAL_ROUTE = 'inductor_p800_source_local_precision'
FP16_LINEAR_ROUTE = 'inductor_p800_vendor_fp16_linear'
FP16_GELU_ROUTE = 'inductor_p800_vendor_fp16_gelu'
FP16_NORM_ROUTE = 'inductor_p800_vendor_fp16_layernorm'
FP16_SOFTMAX_ROUTE = 'inductor_p800_vendor_fp16_softmax'
FP16_ENGINE_ROUTE = 'inductor_p800_fp16_engine_schedule'


# Independent M58 scheduling and M60 operator boundaries. Shared by whole
# graphs, segmented capture and task towers. Existing singletons stay intact.
FP16_LM_ROUTE = 'inductor_p800_fp16_lm'
FP16_LINEAR_NORM_ROUTE = 'inductor_p800_vendor_fp16_linear_layernorm'
FP16_SCHEDULE_ROUTES = {
    FP16_LM_ROUTE: dict(fp16_lm=True),
    FP16_LINEAR_ROUTE + '_lm': dict(vendor_fp16_linear=True, fp16_lm=True),
    FP16_NORM_ROUTE + '_lm': dict(vendor_fp16_norm=True, fp16_lm=True),
    FP16_LINEAR_NORM_ROUTE: dict(vendor_fp16_linear=True, vendor_fp16_norm=True),
    FP16_LINEAR_NORM_ROUTE + '_lm': dict(vendor_fp16_linear=True, vendor_fp16_norm=True, fp16_lm=True),
    FP16_SOFTMAX_ROUTE + '_lm': dict(vendor_fp16_softmax=True, fp16_lm=True),
}


def _fp16_combinations(linears, norms, lm, softmax=()):
    available = {k for k, sites in (('vendor_fp16_linear', linears), ('vendor_fp16_norm', norms),
                                     ('fp16_lm', lm), ('vendor_fp16_softmax', softmax)) if sites}
    return [key for key, flags in FP16_SCHEDULE_ROUTES.items() if flags.keys() <= available]


def _fp16_lm_regions(graph):
    """Invite scheduling only. Final tile legality is decided before mask codegen."""
    from ._p800_guard_combinations import has_cuda_autocast
    from ._p800_inductor_gelu import _on_p800
    if has_cuda_autocast(graph.graph) or not _fp16_replay_safe(graph.graph):
        return []
    elementary = (operator.add, operator.mul, operator.sub, operator.truediv, torch.add, torch.mul,
                  torch.sub, torch.div, torch.multiply, torch.subtract, torch.divide, torch.true_divide,
                  torch.abs, torch.neg, torch.negative, torch.sigmoid, torch.relu, torch.tanh, torch.exp,
                  F.gelu, F.silu, F.relu)
    for n in graph.graph.nodes:
        if n.op == 'call_function':
            if n.target not in elementary and torch.Tag.pointwise not in getattr(n.target, 'tags', ()):
                continue
        elif n.op != 'call_method' or n.target not in (
                'add', 'mul', 'sub', 'div', 'sigmoid', 'tanh', 'exp', 'relu', 'multiply', 'subtract', 'divide',
                'true_divide', 'abs', 'neg', 'negative', '__mul__', '__add__', '__sub__', '__truediv__',
                '__neg__', '__abs__'):
            continue
        value = _value(n)
        if (isinstance(value, torch.Tensor) and value.device.type == 'cuda' and value.dtype == torch.float16
                and value.layout == torch.strided and all(isinstance(d, int) for d in value.shape)
                and value.numel() >= 65536 and _on_p800(value.device)):
            return [dict(kind='fp16_pointwise_schedule', anchor=n.name, xblock=32768, buffer_bytes=1024)]
    return []


def _fp16_linear_regions(graph):
    from ._operator_precision import vendor_fp16_linear_sites
    sites = [dict(kind='vendor_fp16_linear', node=node.name) for node, _ in vendor_fp16_linear_sites(graph)]
    return sites if sites and _fp16_replay_safe(graph.graph) else []


def _fp16_gelu_regions(graph):
    if (not any(_is_call(n, (F.gelu, torch.ops.aten.gelu, torch.ops.aten.gelu.default)) for n in graph.graph.nodes)
            or not _fp16_replay_safe(graph.graph)):
        return []
    from ._p800_model_layernorm import vendor_gelu_sites
    return [dict(kind='vendor_fp16_exact_gelu', node=node.name) for node, _ in vendor_gelu_sites(graph, fp16_exact=True)]


def _fp16_norm_regions(graph):
    targets = (F.layer_norm, torch.ops.aten.layer_norm, torch.ops.aten.layer_norm.default)
    if not any(_is_call(n, targets) for n in graph.graph.nodes) or not _fp16_replay_safe(graph.graph):
        return []
    from ._p800_model_layernorm import vendor_norm_sites
    return [dict(kind='vendor_fp16_layernorm', node=n.name) for n, _ in vendor_norm_sites(graph, fp16_only=True)]


def _fp16_softmax_regions(graph):
    if not _fp16_replay_safe(graph.graph):
        return []
    from ._p800_fp16_softmax import sites
    return [dict(kind='vendor_fp16_softmax', node=n.name, dim=dim) for n, _, dim in sites(graph)]


def _fp16_engine_regions(graph):
    # A pre-AOT anchor only invites the physical scheduling pass. All actual
    # storage, liveness and engine proofs take place after memory planning.
    anchors = {'linear', 'mm', 'bmm', 'addmm', 'matmul', '__matmul__'}
    regions = []
    for n in graph.graph.nodes:
        if n.op not in ('call_function', 'call_method'):
            continue
        schema = getattr(n.target, '_schema', None)
        name = schema.name.rsplit('::', 1)[-1] if schema else getattr(n.target, '__name__', n.target)
        if name not in anchors:
            continue
        if any(isinstance(v := _value(arg), torch.Tensor) and v.dtype == torch.float16
               and v.device.type == 'cuda' for arg in n.all_input_nodes):
            regions.append(dict(kind='physical_schedule_anchor', node=n.name))
    if regions and not _fp16_replay_safe(graph.graph):
        return []
    return regions


def _append_fp16_vendor(candidates, graph, examples, record, route):
    if route == FP16_LINEAR_ROUTE:
        regions, options = _fp16_linear_regions(graph), {'vendor_fp16_linear': True}
    else:
        regions, options = _fp16_gelu_regions(graph), {'vendor_fp16_gelu': True}
    if regions:
        try:
            candidates[route] = compile_native_inductor(graph, examples, on_p800=True, direct_launch=True, **options)
        except Exception as exc:
            raise_if_device_fault(exc)
            record['rejected'].append(dict(route=route, reason='compile', error=str(exc)))
        else:
            record['candidate_regions'][route] = regions


def _append_fp16_norm_and_schedule(candidates, graph, examples, record, wanted):
    routes = (FP16_NORM_ROUTE, FP16_ENGINE_ROUTE, FP16_SOFTMAX_ROUTE, *FP16_SCHEDULE_ROUTES)
    if wanted is not None and wanted.isdisjoint(routes):
        return
    norms = _fp16_norm_regions(graph)
    matrices = _fp16_engine_regions(graph) if wanted is None or FP16_ENGINE_ROUTE in wanted else []
    need_softmax = (wanted is None or FP16_SOFTMAX_ROUTE in wanted
                    or any(flags.get('vendor_fp16_softmax') for name, flags in FP16_SCHEDULE_ROUTES.items()
                           if name in wanted))
    softmax = _fp16_softmax_regions(graph) if need_softmax else []
    gelu = _fp16_gelu_regions(graph)
    if wanted is None or not wanted.isdisjoint(FP16_SCHEDULE_ROUTES):
        linears, lm = _fp16_linear_regions(graph), _fp16_lm_regions(graph)
        for route in _fp16_combinations(linears, norms, lm, softmax):
            if wanted is not None and route not in wanted:
                continue
            options = dict(FP16_SCHEDULE_ROUTES[route])
            regions = list(linears) if options.get('vendor_fp16_linear') else []
            if options.get('vendor_fp16_softmax'):
                regions += softmax
                options['vendor_fp16_norm'] = bool(norms)
            if options.get('vendor_fp16_norm') or options.get('vendor_fp16_softmax'):
                options['vendor_fp16_gelu'] = bool(gelu)
                regions += gelu + norms
            if options.pop('fp16_lm', False):
                options['fp16_lm_audit'] = record.setdefault('lm_codegen', {}).setdefault(route, [])
                regions += lm
            try:
                candidates[route] = compile_native_inductor(graph, examples, on_p800=True, direct_launch=True, **options)
            except Exception as exc:
                raise_if_device_fault(exc)
                record['rejected'].append(dict(route=route, reason='compile', error=str(exc)))
            else:
                record['candidate_regions'][route] = regions
    for route, sites in ((FP16_NORM_ROUTE, norms), (FP16_ENGINE_ROUTE, matrices), (FP16_SOFTMAX_ROUTE, softmax)):
        if not sites or wanted is not None and route not in wanted:
            continue
        engine = route == FP16_ENGINE_ROUTE
        options = {'engine_audit': record.setdefault('physical_schedule', {})} if engine else {}
        if route == FP16_SOFTMAX_ROUTE:
            options['vendor_fp16_softmax'] = True
        try:
            candidates[route] = compile_native_inductor(graph, examples, on_p800=True, vendor_fp16_gelu=bool(gelu),
                                                         vendor_fp16_norm=bool(norms), direct_launch=True, **options)
        except Exception as exc:
            raise_if_device_fault(exc)
            record['rejected'].append(dict(route=route, reason='compile', error=str(exc)))
        else:
            record['candidate_regions'][route] = gelu + norms + (matrices if engine else softmax if route == FP16_SOFTMAX_ROUTE else [])


def _fp16_replay_safe(graph):
    from ._p800_guard_combinations import has_implicit_replay_effect, uses_randomness
    return (not any(n.op == 'call_module' for n in graph.nodes) and not uses_randomness(graph)
            and not has_implicit_replay_effect(graph)
            and not any(_calibration_writes(graph, recognize_functional_allocations=True)))


def _fp16_residual_candidate(gm):
    """Keep same-shape internal residual sums wide until their FP32 consumers.

    Run on a private candidate. The FP32 reference policy permits changing
    implicit storage of the sum, never an explicit cast or a public output.
    """
    if not _fp16_replay_safe(gm.graph):
        return []
    carries = {}
    for n in reversed(list(gm.graph.nodes)):
        if (not _is_call(n, (operator.add, torch.add, torch.ops.aten.add.Tensor))
                or len(n.args) != 2 or n.kwargs or not n.users):
            continue
        out = _value(n)
        if (not isinstance(out, torch.Tensor) or out.dtype != torch.float16
                or out.layout != torch.strided or out.ndim < 2
                or any(type(size) is not int for size in out.shape)):
            continue
        args = [_value(arg) for arg in n.args]
        if any(not isinstance(t, torch.Tensor) or t.dtype != out.dtype or t.device != out.device
               or t.layout != out.layout or any(type(size) is not int for size in t.shape)
               or t.shape != out.shape for t in args):
            continue
        casts = []
        observers = []
        for user in n.users:
            if user in carries:
                continue
            if user.op != 'call_method' or user.kwargs:
                break
            if user.target == 'float' and user.args == (n,):
                # An identity float() after promotion can alias the add.
                # Require fresh arithmetic results before any further use.
                if not user.users or not all(
                    not u.kwargs and (_is_call(u, (operator.mul, torch.mul, operator.pow, torch.pow, torch.square))
                                      or u.op == 'call_method' and u.target in ('pow', 'square'))
                    for u in user.users
                ):
                    break
                observers.append(user)
            elif (user.target == 'type_as' and len(user.args) == 2 and user.args[1] is n
                  and user.args[0] is not n and isinstance(_value(user.args[0]), torch.Tensor)
                  and _value(user.args[0]).device == out.device):
                casts.append(user)
            else:
                break
        else:
            if observers:
                carries[n] = (observers[0], casts)
    if not carries:
        return []
    regions = []
    for n, (observer, casts) in reversed(carries.items()):
        for cast in casts:
            cast.target = 'to'
            cast.args = (cast.args[0], torch.float16)
        if not any(arg in carries for arg in n.args):
            source = n.args[0]
            with gm.graph.inserting_before(n):
                widened = gm.graph.call_method('float', (source,))
            widened.meta = dict(source.meta)
            for key in ('val', 'example_value'):
                if key in widened.meta:
                    widened.meta[key] = widened.meta[key].float()
            widened.meta.pop('tensor_meta', None)
            n.args = (widened, n.args[1])
        for key in ('val', 'example_value', 'tensor_meta'):
            n.meta.pop(key, None)
            if key in observer.meta:
                n.meta[key] = observer.meta[key]
        regions.append(dict(kind='fp16_residual_accumulator', node=n.name,
                            restored_casts=[t.name for t in casts]))
    gm.graph.lint()
    gm.recompile()
    return regions


def _fp16_island_sites(graph, examples, record=None):
    if not any(getattr(_value(n), 'dtype', None) in (torch.float16, torch.bfloat16)
               for n in graph.graph.nodes):
        return []
    from ._fp32_compute_regions import propose_fp32_islands

    if not _fp16_replay_safe(graph.graph):
        return []
    try:
        return propose_fp32_islands(graph, examples)
    except Exception as exc:
        raise_if_device_fault(exc)
        if record is not None:
            record['precision_probe_error'] = str(exc)
        return []


def _compile_fp16_island_graph(graph, examples):
    from ._fp32_compute_regions import propose_fp32_islands
    bindings = {id(t): t for t in (*graph.parameters(), *graph.buffers())}
    candidate = copy.deepcopy(graph, bindings)
    regions = propose_fp32_islands(candidate, examples, apply=True)
    return (compile_native_inductor(candidate, examples, on_p800=True), regions) if regions else (None, [])


def guarded_fp16_backend(*, tolerance, environment_key, audit, compare_native=False, public_fp32_validation=False):
    """Compare a changed half-precision graph to its original operator semantics."""
    def backend(graph, examples):
        from ._p800_inductor_gelu import _on_p800
        on_p800 = any(isinstance(x, torch.Tensor) and x.device.type == 'cuda' and _on_p800(x.device)
                      for x in examples)
        native_log = []
        native = native_inductor_backend(audit=native_log, environment_key=environment_key)(graph, examples)
        if not on_p800 or not _fp16_island_sites(graph, examples, native_log[0]):
            audit.extend(native_log)
            return native
        record = dict(backend='inductor', state='compiled', route='inductor_native', p800_inputs=True,
                      environment_key=environment_key, native_graph=native_log[0], rejected=[], regions=[],
                      validation_reference=_FP32_OPERAND_ORACLE, candidate_regions={'inductor_native': []})
        audit.append(record)
        try:
            rewritten, regions = _compile_fp16_island_graph(graph, examples)
        except Exception as exc:
            raise_if_device_fault(exc)
            record['rejected'].append(dict(route=FP16_ISLAND_ROUTE, reason='compile', error=str(exc)))
            rewritten, regions = None, []
        candidates = {'inductor_native': native}
        if rewritten is not None:
            record['candidate_regions'][FP16_ISLAND_ROUTE] = regions
            candidates[FP16_ISLAND_ROUTE] = rewritten
        record['compiled_candidates'] = list(candidates)
        return _fp16_guard_decisions(graph, candidates, record, tolerance, compare_native,
                                     public_fp32_validation=public_fp32_validation)
    return backend


def _fp16_guard_decisions(graph, candidates, record, tolerance, compare_native, *, public_fp32_validation=False):
    from ._p800_attention_route import _symbolic_inputs
    slots = _symbolic_inputs(graph.graph)
    reference = _fp32_reference(graph, check_storage=True)
    exits, widened = _verified_fp16_graph_exits(graph, record['candidate_regions'].get(FP16_ISLAND_ROUTE, ()))
    reference._f06_widened_stores = widened
    if public_fp32_validation:
        reference._f06_rounded_exits = exits
    def selector(log):
        return _SelectGraph(dict(candidates), reference, tolerance, log,
                            preferred_valid=None if compare_native else FP16_ISLAND_ROUTE)
    if not slots:
        return selector(record)
    # Dynamically compiled functions can be reused, while the numerical
    # decision belongs to the actual scalar values, sizes and strides.
    plans = {}
    record['precision_guards'] = []
    lock = threading.RLock()
    def dispatch(*args):
        key = tuple(args[i] if kind == 'scalar' else
                    (args[i].shape if kind == 'size' else args[i].stride())[axis]
                    for i, kind, axis in slots)
        if key not in plans:
            with lock:
                if key not in plans:
                    guard = dict(candidate_regions=record['candidate_regions'], rejected=[],
                                 validation_reference=_FP32_OPERAND_ORACLE, guard_values=list(key))
                    plan = selector(guard)
                    record['precision_guards'].append(guard)
                    try:
                        plan.prepare(args)
                    finally:
                        record.update(state=guard.get('state'), route=guard.get('route'), regions=guard.get('regions', []))
                    plans[key] = plan.selected
        return plans[key](*args)
    return dispatch


def _append_fp16_island(candidates, graph, examples, tolerance, record):
    try:
        compiled, regions = _compile_fp16_island_graph(graph, examples)
        if compiled is not None:
            # Fail this alternative if its first real geometry fails the original
            # FP16 contract. The enclosing selector retains all original choices.
            log = record['precision_candidate_audit'] = dict(
                candidate_regions={FP16_ISLAND_ROUTE: regions}, rejected=[], validation_reference=_FP32_OPERAND_ORACLE)
            candidates[FP16_ISLAND_ROUTE] = _fp16_guard_decisions(
                graph, {FP16_ISLAND_ROUTE: compiled}, log, tolerance, compare_native=False)
            record['candidate_regions'][FP16_ISLAND_ROUTE] = regions
    except Exception as exc:
        raise_if_device_fault(exc)
        record['rejected'].append(dict(route=FP16_ISLAND_ROUTE, reason='compile', error=str(exc)))


DEFAULT_P800_INDUCTOR_CANDIDATES = (
    'inductor_native', 'inductor_p800_tuned', 'inductor_p800_consumer_layout', 'inductor_p800_joint_projection',
    'inductor_p800_row_producers', 'inductor_p800_subgraph_layout',
)


def _tuned_compiler(tolerance, environment_key, producer_kinds=(), subgraph_schedule=None):
    def compile_tuned(gm, examples, log):
        from ._p800_subgraph_schedule import schedule_scope
        backend = inductor_backend(tolerance=tolerance, environment_key=environment_key, audit=log,
            precision_policy='fuse_fp32_internals', resource_policy='cluster',
            precision_options=dict(linear_schedule='inductor', pointwise_policy='generated', matmul_policy='tuned',
                                   pointwise_buffer_bytes=2048, require_compiled=True, producer_kinds=producer_kinds,
                                   subgraph_schedule=subgraph_schedule))
        with schedule_scope(subgraph_schedule):
            return backend(gm, examples)
    return compile_tuned


def guarded_row_backend(*, tolerance, environment_key, audit, fallback=None):
    """Time legal producer choices independently for each capture and input geometry."""
    def backend(gm, examples):
        baseline_log = []
        baseline = fallback if fallback is not None else _tuned_compiler(tolerance, environment_key)(
            gm, examples, baseline_log)
        baseline_record = baseline_log if fallback is None else audit
        kinds = {kind for entry in baseline_record for kind in entry.get('row_producer_kinds', ())}
        writes, state = _calibration_writes(gm.graph)
        if not kinds or state:
            if fallback is None:
                audit.extend(baseline_log)
            return baseline
        record = dict(rejected=[], candidate_regions={}, row_producer_attempts={}, layout_changed=False,
                      route='tuned', state='compiled', baseline_graphs=baseline_log,
                      p800_inputs=any(entry.get('p800_inputs') for entry in baseline_record))
        if writes:
            record['calibration_writable_inputs'] = writes
        audit.append(record)
        candidates = {'tuned': baseline}
        for active in [('softmax',), ('weighted_max',), ('softmax', 'weighted_max')]:
            if not set(active) <= kinds:
                continue
            name = '+'.join(active)
            attempt = record['row_producer_attempts'][name] = []
            try:
                candidates[name] = _tuned_compiler(tolerance, environment_key, active)(gm, examples, attempt)
            except Exception as exc:
                raise_if_device_fault(exc)
                record['rejected'].append(dict(route=name, reason='compile', error=str(exc)))
        if len(candidates) == 1:
            return baseline
        choice = _SelectGraph(candidates, baseline, tolerance, record)

        def run(*args):
            result = choice(*args)
            record['validated_against'] = 'same-input tuned segment outputs'
            record['layout_changed'] = record['route'] != 'tuned'
            return result
        return run
    return backend


def _layout_proposals(gm, examples, requested, record, attention_routes=None):
    from ._p800_layout_candidates import discover
    opportunities, protected = discover(gm, examples, requested, attention_routes)
    record['layout_proposals'] = list(opportunities)
    record['protected_product_boundaries'] = protected
    return opportunities


def _capture_geometry(examples):
    layouts = {}
    for x in examples:
        if isinstance(x, torch.Tensor):
            key = (tuple(x.shape), tuple(x.stride()), str(x.dtype), str(x.device))
            layouts[key] = layouts.get(key, 0) + 1
    return [dict(shape=shape, stride=stride, dtype=dtype, device=device, count=count)
            for (shape, stride, dtype, device), count in layouts.items()]


def guarded_subgraph_backend(*, tolerance, environment_key, audit, fallback=None, baseline_audit=None):
    """Select schedules independently for static captures; leave their public outputs to the model oracle."""
    from ._p800_layout_candidates import COMPOSE, compile_plans
    compile_base = _tuned_compiler(tolerance, environment_key)

    def backend(gm, examples):
        log = [] if baseline_audit is None else baseline_audit
        baseline = fallback if fallback is not None else compile_base(gm, examples, log)
        opportunities = {route for entry in log for route in entry.get('layout_proposals', ())}
        writes, state = _calibration_writes(gm.graph, recognize_functional_allocations=True)
        dynamic = any(isinstance(x, torch.SymInt) or isinstance(x, torch.Tensor)
                      and any(type(n) is not int for n in (*x.shape, *x.stride())) for x in examples)
        from ._p800_guard_combinations import Guard, exclude_guard_combinations, uses_randomness
        stochastic = uses_randomness(gm.graph)
        unsafe = writes or state or dynamic or stochastic
        if unsafe:
            exclude_guard_combinations()
            for entry in log:
                entry['subgraph_exclusions'] = dict(writable_inputs=writes, writable_attributes=state,
                                                     dynamic=dynamic, stochastic=stochastic)
        if COMPOSE not in opportunities or unsafe:
            if fallback is None:
                audit.extend(log)
            return baseline
        record = dict(state='compiled', route='tuned', subgraph_candidate_family=COMPOSE, layout_changed=False,
                      p800_inputs=True, baseline_graphs=log, rejected=[], candidate_regions={}, schedule_families={})
        audit.append(record)
        sites = _layout_proposals(gm, examples, (COMPOSE,), record)

        from ._p800_candidate_capture import deferred_compiler
        compile_later = deferred_compiler(examples)
        guard = Guard(record)

        def propose(args):
            record['geometry'] = _capture_geometry(args)
            choices = {}
            kinds = {kind for entry in log for kind in entry.get('row_producer_kinds', ())}
            modes = []
            if any(entry.get('subgraph_schedule_eligible') for entry in log):
                modes.extend((schedule, ()) for schedule in ('auto', 'global'))
            if kinds:
                modes.append((None, tuple(sorted(kinds))))
            for schedule, producers in modes:
                mode = '+'.join((schedule or 'tuned', *producers))
                attempt = []
                record['schedule_families'][mode] = dict(layout='original', schedule=schedule or 'tuned',
                                                         row_producers=list(producers), graphs=attempt)
                try:
                    compiler = _tuned_compiler(tolerance, environment_key, producers, schedule)
                    choices[mode] = compile_later(lambda inputs: compiler(gm, inputs, attempt), args)
                except Exception as exc:
                    raise_if_device_fault(exc)
                    record['rejected'].append(dict(route=mode, reason='subgraph compile', error=str(exc)))
            if sites:
                compiled_layouts = {}
                def compile_layout(graph, operands, attempt):
                    fn = compile_later(lambda inputs: compile_base(graph, inputs, attempt), args)
                    compiled_layouts[id(fn)] = graph
                    return fn
                layouts = compile_plans(gm, examples, args, sites, compile_base, tolerance, record,
                                        compile_candidate=compile_layout, max_compositions=2)
                choices.update(layouts)
                # Explore one cross-family plan on the best distinct regional layout.
                # The full capture, not the sum of regional estimates, decides its value.
                if layouts and any(entry.get('subgraph_schedule_eligible') for entry in log):
                    layout, body = next(iter(layouts.items()))
                    name = layout + '/global'
                    attempts = []
                    record['schedule_families'][name] = dict(layout=layout, schedule='global', row_producers=[],
                                                             graphs=attempts)
                    try:
                        compiler = _tuned_compiler(tolerance, environment_key, (), 'global')
                        choices[name] = compile_later(lambda inputs: compiler(
                            compiled_layouts[id(body)], inputs, attempts), args)
                        record['candidate_regions'][name] = record['candidate_regions'][layout]
                    except Exception as exc:
                        raise_if_device_fault(exc)
                        record['rejected'].append(dict(route=name, reason='layout schedule compile', error=str(exc)))
            return choices

        from ._p800_row_fusion import layernorm_comparison
        comparison = layernorm_comparison(gm)
        if comparison is not None:
            record['validation_reference'] = 'CPU FP64 LayerNorm on the same FP32 residual'
        selector = _SelectGraph({'tuned': baseline}, baseline, tolerance, record, propose=propose,
                                retain_valid=guard.observe, prepare_comparison=comparison)

        def run(*args):
            override = guard.override()
            if override is not None:
                return override(*args)
            out = selector(*args)
            if 'selected_subgraph_plan' not in record:
                name = record['route']
                family = record['schedule_families'].get(name, {})
                record['selected_subgraph_plan'] = dict(route=name, layout=family.get('layout',
                    'original' if name == 'tuned' else name), schedule=family.get('schedule', 'tuned'),
                    row_producers=family.get('row_producers', []))
                record['layout_changed'] = name != 'tuned'
                record['validated_against'] = record.get('validation_reference', 'same-input tuned segment outputs')
            return out
        return run
    return backend


def guarded_layout_backend(*, tolerance, environment_key, audit, route, fallback, prepare_graph=None,
                           compile_tuned=None):
    """Build one layout family for an outer complete-model validator, retaining untouched segments."""
    from ._p800_layout_candidates import ROUTES, compile_plans
    from ._p800_inductor_gelu import _on_p800
    if route not in ROUTES:
        raise ValueError('Unknown P800 layout route: ' + str(route))
    if compile_tuned is None:
        compile_tuned = _tuned_compiler(tolerance, environment_key)

    def backend(gm, examples):
        if not any(isinstance(x, torch.Tensor) and x.device.type == 'cuda' and _on_p800(x.device) for x in examples):
            return fallback(gm, examples)
        writes, state = _calibration_writes(gm.graph)
        record = dict(route=route, layout_changed=False, candidate_regions={}, rejected=[])
        audit.append(record)
        if state:
            record['calibration_mutable_attributes'] = state
            return fallback(gm, examples)
        graph = prepare_graph(gm) if prepare_graph else gm
        sites = _layout_proposals(graph, examples, (route,), record)
        if not sites:
            return fallback(gm, examples)
        lock = threading.RLock()
        selected = None

        def run(*args):
            nonlocal selected
            if selected is None:
                with lock:
                    if selected is None:
                        isolated = _isolated_calibration_inputs(args, writes) if writes else args
                        choices = compile_plans(graph, examples, isolated, sites, compile_tuned, tolerance, record,
                                                primary_only=True)
                        selected = choices.get(route)
                        record['layout_changed'] = selected is not None
                        if selected is None:
                            selected = fallback(gm, examples)
            return selected(*args)
        return run
    return backend


def _select_p800_graph(gm, examples, requested, tolerance, environment_key, audit, on_p800, prepare_graph, *,
                       protect_rounding=False):
    from ._p800_layout_candidates import COMPOSE, ROUTES, compile_plans
    writes, state = _calibration_writes(gm.graph)
    record = dict(backend='inductor_whole_graph', environment_key=environment_key, p800_inputs=on_p800,
                  requested_candidates=sorted(requested), candidate_regions={}, rejected=[], regions=[])
    audit.append(record)
    candidates = {}
    if 'inductor_native' in requested:
        try:
            candidates['inductor_native'] = compile_native_inductor(
                gm, examples, on_p800=on_p800, direct_launch=not state and requested != {'inductor_native'})
            record['candidate_regions']['inductor_native'] = []
        except Exception as exc:
            raise_if_device_fault(exc)
            record['rejected'].append(dict(route='inductor_native', reason='compile', error=str(exc)))
    if state or requested == {'inductor_native'}:
        if 'inductor_native' not in candidates:
            raise RuntimeError('Native Inductor did not compile or the graph mutates captured state: ' + str(record))
        record.update(state='compiled', route='inductor_native', compiled_candidates=['inductor_native'])
        if state:
            record['calibration_mutable_attributes'] = state
        return candidates['inductor_native']
    propose = None
    if on_p800:
        for route in (FP16_LINEAR_ROUTE, FP16_GELU_ROUTE):
            if route in requested:
                _append_fp16_vendor(candidates, gm, examples, record, route)
        _append_fp16_norm_and_schedule(candidates, gm, examples, record, requested)
        if FP16_ISLAND_ROUTE in requested:
            _append_fp16_island(candidates, gm, examples, tolerance, record)
        graph = gm
        if protect_rounding:
            from ._explicit_rounding import explicit_narrowings, protect_explicit_rounding
            if any(explicit_narrowings(gm)):
                bindings = {id(t): t for t in (*gm.parameters(), *gm.buffers())}
                graph = copy.deepcopy(gm, bindings)
                protect_explicit_rounding(graph)
        graph = prepare_graph(graph) if prepare_graph else graph
        compile_tuned = _tuned_compiler(tolerance, environment_key)
        tuned_log = []
        if 'inductor_p800_tuned' in requested:
            record['tuned_candidate_audit'] = tuned_log
            try:
                candidates['inductor_p800_tuned'] = compile_tuned(graph, examples, tuned_log)
                record['candidate_regions']['inductor_p800_tuned'] = []
            except Exception as exc:
                raise_if_device_fault(exc)
                record['rejected'].append(dict(route='inductor_p800_tuned', reason='compile', error=str(exc)))
        from ._p800_row_producers import ROUTE as producer_route
        if producer_route in requested:
            baseline = candidates.get('inductor_p800_tuned')
            if baseline is None and not tuned_log:
                baseline = compile_tuned(graph, examples, tuned_log)
            if baseline is not None and any(r.get('row_producer_kinds') for r in tuned_log):
                row_log = list(tuned_log)
                candidates[producer_route] = guarded_row_backend(tolerance=tolerance, environment_key=environment_key,
                    audit=row_log, fallback=baseline)(graph, examples)
                record['row_producer_audits'] = row_log
        if COMPOSE in requested:
            baseline = candidates.get('inductor_p800_tuned')
            if baseline is None and not tuned_log:
                baseline = compile_tuned(graph, examples, tuned_log)
            if baseline is not None and any(COMPOSE in r.get('layout_proposals', ()) for r in tuned_log):
                plan_log = record['subgraph_audit'] = []
                candidates[COMPOSE] = guarded_subgraph_backend(tolerance=tolerance, environment_key=environment_key,
                    audit=plan_log, fallback=baseline, baseline_audit=tuned_log)(graph, examples)
        layouts = requested.intersection(ROUTES) - {COMPOSE}
        # The tuned graph's audit can rule out both layouts without a second AOT probe.
        if layouts and (not tuned_log or any('layout_proposals' not in r or
                        layouts.intersection(r['layout_proposals']) for r in tuned_log)):
            sites = _layout_proposals(graph, examples, layouts, record)
            if sites:
                def propose(args):
                    return compile_plans(graph, examples, args, sites, compile_tuned, tolerance, record)
        elif layouts:
            record['layout_proposals'] = []
    if not candidates and propose is None:
        raise RuntimeError('No requested Inductor candidate compiled: ' + str(record))
    record['compiled_candidates'] = sorted(candidates)
    if writes:
        record['calibration_writable_inputs'] = writes
    return _SelectGraph(candidates, _fp32_reference(gm, examples), tolerance, record, propose=propose)


def inductor_backend(*, tolerance, environment_key, audit, precision_policy='fp32_reference',
                     precision_options=None, resource_policy='auto', graph_choice=None, candidate_names=None,
                     _cost_graph_observer=None, _capture_cost_graph=False, _execution_plans=None, _prepare_tuned_graph=None):
    """Compile whole-graph candidates, optionally restricted to an outer selector's routes."""
    if precision_policy not in ('fp32_reference', 'preserve_operator', 'fuse_fp32_internals', 'source_fp32_mixed'):
        raise ValueError('Unknown operator precision policy: ' + str(precision_policy))
    if precision_options and precision_policy not in ('source_fp32_mixed', 'preserve_operator', 'fuse_fp32_internals'):
        raise ValueError('Precision module scopes require the original FP32 mixed policy')
    if _capture_cost_graph and (_cost_graph_observer is None or precision_policy not in (
            'source_fp32_mixed', 'preserve_operator', 'fuse_fp32_internals')):
        raise ValueError('Cost capture requires an observer and an explicit precision policy')
    if resource_policy not in ('auto','cluster','sdnn'):
        raise ValueError('Unknown whole-graph pointwise resource policy')
    if graph_choice is not None and (precision_policy != 'fp32_reference' or resource_policy == 'auto'):
        raise ValueError('An explicit resource candidate is required for a fixed graph choice')
    requested = None if candidate_names is None else frozenset(candidate_names)
    if requested is not None and (not requested or isinstance(candidate_names, str)
            or not all(isinstance(name, str) for name in requested)
            or precision_policy != 'fp32_reference' or graph_choice is not None):
        raise ValueError('Expected a nonempty set of candidates for FP32 reference selection')

    def backend(gm, example_inputs, *, retry_record=None, attention_retry_audit=None):
        cpu_only = _cpu_only_graph(gm, example_inputs)
        if (cpu_only and requested is None and resource_policy == 'auto' and precision_policy == 'fp32_reference'
                and _cost_graph_observer is None and _execution_plans is None and _prepare_tuned_graph is None
                and retry_record is None):
            # A declared low-precision output or an internal rounding point can
            # require the FP32 oracle even on a synchronous host.
            from ._explicit_rounding import explicit_narrowings
            low_inputs = any(isinstance(t, torch.Tensor) and t.dtype in (torch.float16, torch.bfloat16)
                             for t in example_inputs)
            if not tolerance or (not low_inputs and not any(explicit_narrowings(gm))):
                return native_inductor_backend(audit=audit, environment_key=environment_key)(gm, example_inputs)
        from torch._inductor.compile_fx import compile_fx
        from torch._inductor.lowering import make_fallback
        # XPU's embedding bounds assertion currently has no __assert_fail device
        # symbol. Keep this op in the vendor runtime, including its bounds checks.
        # Registration is local to this explicitly activated inference process.
        from ._p800_inductor_gelu import _on_p800
        on_p800 = any(isinstance(x, torch.Tensor) and x.device.type == 'cuda' and _on_p800(x.device)
                       for x in example_inputs)
        if on_p800:
            from ._p800_wrapper_launch import whole_graph_compiler
            compile_fx = whole_graph_compiler(compile_fx)
            if any(n.op == 'call_function' and str(n.target) in (
                    'custom_ops.rms_layer_norm', 'custom_ops.rms_layer_norm.default') for n in gm.graph.nodes):
                from ._operator_precision import protect_p800_rms
                bindings = {id(t): t for t in (*gm.parameters(), *gm.buffers())}
                gm = copy.deepcopy(gm, bindings)
                protect_p800_rms(gm)
        direct = set(DEFAULT_P800_INDUCTOR_CANDIDATES)
        fp32_inputs = [x for x in example_inputs if isinstance(x, torch.Tensor) and x.is_floating_point()]
        default_direct = (on_p800 and requested is None and precision_policy == 'fp32_reference'
                          and resource_policy == 'auto' and graph_choice is None and fp32_inputs
                          and all(x.dtype == torch.float32 for x in fp32_inputs))
        propose_islands = False
        if on_p800 and precision_policy == 'fp32_reference' and resource_policy == 'auto' and graph_choice is None:
            propose_islands = requested is None and bool(_fp16_island_sites(gm, example_inputs))
            if requested is not None:
                direct.update(requested & {FP16_LINEAR_ROUTE, FP16_GELU_ROUTE, FP16_NORM_ROUTE, FP16_ENGINE_ROUTE,
                                           FP16_SOFTMAX_ROUTE, *FP16_SCHEDULE_ROUTES})
            if propose_islands and default_direct:
                direct.add(FP16_ISLAND_ROUTE)
            if requested is not None and FP16_ISLAND_ROUTE in requested and requested <= {FP16_ISLAND_ROUTE, 'inductor_native'}:
                return guarded_fp16_backend(tolerance=tolerance, audit=audit, environment_key=environment_key,
                                            compare_native='inductor_native' in requested)(gm, example_inputs)
        if default_direct or requested is not None and requested <= direct:
            return _select_p800_graph(gm, example_inputs, direct if requested is None else requested,
                                      tolerance, environment_key, audit, on_p800, _prepare_tuned_graph,
                                      protect_rounding=bool(default_direct))
        if on_p800:
            make_fallback(torch.ops.aten.embedding.default, warn=False)
            make_fallback(torch.ops.aten.index.Tensor, warn=False)
            # Indexed writes also emit bounds checks that require __assert_fail.
            make_fallback(torch.ops.aten.index_put.default, warn=False, override_decomp=True)
            make_fallback(torch.ops.aten.index_put_.default, warn=False, override_decomp=True)
            # Noncontiguous transpose + cat is miscompiled by this XPU backend.
            make_fallback(torch.ops.aten.cat.default, warn=False, override_decomp=True)
        if resource_policy == 'sdnn' and not on_p800:
            raise ValueError('SDNN whole-graph candidates require a P800 device')
        original = copy.deepcopy(gm)
        from ._graph_cleanup import prune_graph
        if precision_policy == 'source_fp32_mixed':
            from ._source_precision import source_mixed_candidate, SourceParameterPack
            from ._operator_precision import preserve_native_compute, _linear
            from ._p800_model_layernorm import rewrite, preserve_unmatched_norms, preserve_vendor_gelu, preserve_vendor_tanh
            options = dict(precision_options or {})
            schedule = options.pop('fp32_schedule', 'native')
            pointwise_policy = options.pop('pointwise_policy', 'generated')
            if schedule not in ('native', 'inductor', 'grouped'):
                raise ValueError('Unknown source FP32 schedule: ' + str(schedule))
            mixed, examples, indices, scopes = source_mixed_candidate(
                copy.deepcopy(gm), example_inputs, **options)
            from ._p800_projection_precision import preserve_projection_order
            regions = preserve_projection_order(mixed) if on_p800 else []
            regions += rewrite(mixed, fp32_only=True)
            refresh_graph_metadata(mixed, examples)
            preserve_unmatched_norms(mixed)
            preserve_vendor_gelu(mixed)
            preserve_vendor_tanh(mixed)
            contracts = preserve_native_compute(mixed)
            packs, groups = [], []
            if schedule != 'native':
                # Expose only FP32 contractions to the already validated
                # Inductor layouts. Half contractions retain native matrix mode.
                for node in mixed.graph.nodes:
                    if node.op == 'call_function' and node.target is _linear._opoverload and (
                            not node.meta.get('f06_vendor_projection') and _value(node.args[0]).dtype == torch.float32):
                        node.target = torch.ops.aten.linear.default
                mixed.recompile()
                from ._p800_model_schedule import preserve_block_transpose, preserve_short_softmax
                regions += preserve_block_transpose(mixed) + preserve_short_softmax(mixed)
                if schedule == 'grouped':
                    from ._p800_model_gemm import packed_weight_candidate, grouped_projection_candidate
                    packed = packed_weight_candidate(mixed, examples)
                    if packed is not None:
                        mixed, examples, packs, additions = packed
                        regions += additions
                    grouped = grouped_projection_candidate(mixed, examples)
                    if grouped is not None:
                        mixed, examples, groups, additions = grouped
                        regions += additions
            from ._pointwise_candidates import preserve_pointwise
            if _cost_graph_observer is not None:
                _cost_graph_observer(mixed, examples)
            pointwise = preserve_pointwise(mixed, pointwise_policy)
            cleanup = prune_graph(mixed)
            record = dict(backend='inductor_whole_graph', environment_key=environment_key, p800_inputs=on_p800,
                precision_policy=precision_policy, precision_options=precision_options,
                precision_contracts=contracts, source_precision_scopes=scopes,
                fp32_compute_regions=regions, cached_half_parameter_indices=list(indices),
                original_fp32_sources_retained=True, graph_code=mixed.code, regions=regions,
                rejected=[], state='awaiting_complete_model_validation',
                route='inductor_source_fp32_mixed_'+schedule, requires_original_fp32_model_validation=True)
            record.update(pointwise_implementation=pointwise_policy, native_pointwise_regions=pointwise)
            record.update(pointwise_resource_policy=resource_policy, pointwise_resource_candidates=[])
            record['graph_cleanup'] = cleanup
            audit.append(record)
            unresolved = [r['node'] for r in contracts if r['action']=='native_candidate_required']
            if unresolved:raise ValueError('Unreviewed mixed boundary: '+', '.join(unresolved))
            from ._p800_model_schedule import p800_lm_schedule
            patches = {'triton.cudagraphs': False, 'graph_partition': False, 'compile_threads': 1,
                       'max_autotune': False, 'max_autotune_gemm': False,
                       'triton.autotune_pointwise': False, 'shape_padding': False}

            def build_mixed():
                with p800_lm_schedule(buffer_bytes=2048, split_addmm=True, resource_kind=resource_policy,
                                      resource_audit=record['pointwise_resource_candidates']):
                    body = mixed.forward if _capture_cost_graph else compile_fx(mixed, examples, config_patches=patches)
                if groups:
                    from ._p800_model_gemm import GroupedProjectionPack
                    body = GroupedProjectionPack(body, groups)
                if packs:
                    from ._p800_model_gemm import pack_column_major
                    body = _ParameterPack(body, packs, transform=pack_column_major)
                return SourceParameterPack(body, len(example_inputs), indices) if indices else body

            if _capture_cost_graph or _execution_plans is None:
                return build_mixed()
            schedule_key = ('source_fp32_mixed', resource_policy, 2048, True, packs, groups, indices,
                            len(example_inputs), patches)
            return _execution_plans.compile(mixed, examples, schedule_key, build_mixed, record)
        if precision_policy in ('preserve_operator', 'fuse_fp32_internals'):
            proposal_audit = {}
            # This is a separate original-dtype candidate, never a renamed
            # FP32-source graph. Protected operator semantics are tested
            # separately; original-FP32 accuracy and timing are evaluated at the
            # complete model entry, before selecting or caching this candidate.
            from ._operator_precision import preserve_native_compute
            from ._p800_model_layernorm import preserve_unmatched_norms, preserve_vendor_gelu, preserve_vendor_tanh
            options = dict(precision_options or {})
            pointwise_policy = options.pop('pointwise_policy', 'generated')
            producer_kinds = options.pop('producer_kinds', ())
            subgraph_schedule = options.pop('subgraph_schedule', None)
            if subgraph_schedule not in (None, 'auto', 'global'):
                raise ValueError('Unknown P800 subgraph schedule: ' + str(subgraph_schedule))
            if not isinstance(producer_kinds, (tuple, list)) or not set(producer_kinds) <= {'softmax', 'weighted_max'}:
                raise ValueError('Unknown row producer kinds')
            require_compiled = options.pop('require_compiled', False)
            fp32_arithmetic_only = options.pop('fp32_arithmetic_only', False)
            arithmetic_boundaries = options.pop('arithmetic_boundaries', None)
            if type(fp32_arithmetic_only) is not bool:
                raise ValueError('fp32_arithmetic_only must be a bool')
            linear_schedule = options.pop('linear_schedule', 'native')
            weight_layout = options.pop('weight_layout', None)
            if weight_layout not in (None, 'auto', 'column_major') or (weight_layout and linear_schedule != 'native'):
                raise ValueError('Weight-layout alternatives require the native Linear schedule')
            matmul_policy = options.pop('matmul_policy', 'native')
            if matmul_policy not in ('native', 'tuned', 'full_k'):
                raise ValueError('Unknown captured matrix policy')
            if matmul_policy in ('tuned', 'full_k') and (not on_p800 or linear_schedule not in ('inductor', 'grouped')):
                raise ValueError('Tuned matrix candidates require the P800 Inductor schedule')
            pointwise_buffer_bytes = options.pop('pointwise_buffer_bytes', 2048)
            if pointwise_buffer_bytes not in (512, 1024, 2048):
                raise ValueError('Unsupported captured pointwise buffer size')
            if linear_schedule not in ('native', 'inductor', 'grouped'):
                raise ValueError('Unknown captured Linear schedule: '+str(linear_schedule))
            if options:
                raise ValueError('Unknown captured-precision options: ' + str(sorted(options)))
            protected = copy.deepcopy(gm)
            # The vendor capture alias invokes its actual linear implementation
            # even during fake propagation. Normalize it before any precision or
            # layout analysis replays a symbolic input through that operator.
            capture_aliases = (expose_linear(protected) if on_p800 and linear_schedule == 'inductor'
                               and precision_policy == 'fuse_fp32_internals' else [])
            arithmetic_boundary_audit = None
            if arithmetic_boundaries is not None:
                from ._arithmetic_boundaries import check_arithmetic_boundaries
                arithmetic_boundaries = dict(arithmetic_boundaries)
                if on_p800 and arithmetic_boundaries['reviewed_sdk']:
                    from ._p800_arithmetic_runtime import reviewed_runtime
                    arithmetic_boundaries['reviewed_sdk'] = reviewed_runtime()['matched']
                arithmetic_boundary_audit = check_arithmetic_boundaries(
                    protected, **arithmetic_boundaries)
            if fp32_arithmetic_only:
                if any(isinstance(x, torch.Tensor) and x.is_floating_point() and x.dtype != torch.float32
                       for x in example_inputs):
                    raise ValueError('FP32-only graph requires original FP32 inputs and state')
                # Dynamo can produce a new graph for a new shape/branch. The
                # initial preflight does not authorize unknown future compute.
                from ._arithmetic_search import graph_arithmetic
                rows = graph_arithmetic(protected, reviewed_sdk=True)
                unresolved = [r['node'] for r in rows if r['arithmetic'] not in ('none', 'conversion', 'fp32')
                              and r['operator'] != 'flagtree_p800.final_cast.default']
                if unresolved:
                    raise ValueError('FP32-only graph gained unreviewed arithmetic: ' + ', '.join(unresolved))
                promote_whole_graph(protected, example_inputs)
            fp32_regions = list(capture_aliases)
            if on_p800:
                from ._p800_model_schedule import preserve_short_softmax
                from ._p800_attention_route import choose
                from ._p800_projection_precision import preserve_projection_order
                fp32_regions += preserve_projection_order(protected)
                attention_routes = choose(protected, example_inputs) if (precision_policy == 'fuse_fp32_internals'
                    and linear_schedule == 'inductor' and not _capture_cost_graph) else {}
                fp32_regions.extend(attention_routes.values())
                if precision_policy == 'fuse_fp32_internals' and linear_schedule == 'inductor' and not _capture_cost_graph:
                    from ._p800_layout_candidates import COMPOSE, ROUTES
                    from ._p800_subgraph_schedule import has_schedule_opportunity
                    _layout_proposals(protected, example_inputs, ROUTES, proposal_audit, attention_routes)
                    proposal_audit['subgraph_schedule_eligible'] = has_schedule_opportunity(protected)
                fp32_regions += preserve_short_softmax(protected, encoder_attention_only=True,
                                                       attention_routes=attention_routes)
                if precision_policy == 'fuse_fp32_internals' and linear_schedule == 'inductor' and not _capture_cost_graph:
                    from ._p800_attention_layout import fuse_scheduled_softmax
                    fp32_regions += fuse_scheduled_softmax(protected)
                    from ._p800_row_producers import ROUTE, find_sites, rewrite as rewrite_rows
                    from ._p800_weighted_rectified_max import has_weighted_rectified_log_max
                    sites = find_sites(protected.graph)
                    kinds = []
                    if sites:
                        kinds.append('softmax')
                    if has_weighted_rectified_log_max(protected):
                        kinds.append('weighted_max')
                    if kinds:
                        proposal_audit['layout_proposals'].append(ROUTE)
                    if kinds or proposal_audit['subgraph_schedule_eligible']:
                        if COMPOSE not in proposal_audit['layout_proposals']:
                            proposal_audit['layout_proposals'].append(COMPOSE)
                    proposal_audit.update(row_producer_kinds=kinds, row_producer_targets=[n.name for n, _ in sites])
                    if 'softmax' in producer_kinds and sites:
                        rewrite_rows(protected, sites)
                        fp32_regions += [dict(kind='scaled_add_row_softmax', node=node.name) for node, _ in sites]
            if precision_policy == 'fuse_fp32_internals':
                from ._fp32_compute_regions import fuse_fp32_compute_regions
                fp32_regions += fuse_fp32_compute_regions(protected, example_inputs)
                from ._p800_model_layernorm import rewrite as rewrite_layernorm
                fp32_regions += rewrite_layernorm(protected, fp32_only=True)
                refresh_graph_metadata(protected, example_inputs)
                from ._fp32_compute_regions import fold_layernorm_boundary_casts
                fp32_regions += fold_layernorm_boundary_casts(protected, example_inputs)
            preserve_unmatched_norms(protected)
            preserve_vendor_gelu(protected)
            preserve_vendor_tanh(protected)
            if on_p800 and linear_schedule == 'inductor' and precision_policy == 'fuse_fp32_internals':
                from ._p800_model_schedule import expose_embedding_mask_floor
                fp32_regions += expose_embedding_mask_floor(protected)
            elif on_p800:
                from ._p800_model_schedule import preserve_masked_mean_sums
                fp32_regions += preserve_masked_mean_sums(protected)
            precision = preserve_native_compute(protected)
            exposed = []
            if linear_schedule in ('inductor', 'grouped'):
                from ._operator_precision import _linear
                for node in protected.graph.nodes:
                    if node.op == 'call_function' and node.target is _linear._opoverload:
                        if node.meta.get('f06_vendor_projection'):
                            continue
                        if matmul_policy in ('tuned', 'full_k') and _value(node.args[0]).dtype != torch.float32:
                            continue
                        # Packing is an implementation choice for an existing
                        # FP32 contraction. Never widen a captured low-precision
                        # contraction to make it eligible for this schedule.
                        if linear_schedule == 'grouped' and _value(node.args[0]).dtype != torch.float32:
                            continue
                        # Keep the captured input/weight/output dtypes. The
                        # candidate changes lowering, not the precision graph.
                        exposed.append(dict(node=node.name, input_dtype=str(_value(node.args[0]).dtype),
                                            output_dtype=str(_value(node).dtype)))
                        node.target = torch.ops.aten.linear.default
                protected.recompile()
            packs, groups, layout_regions = [], [], []
            column_major_proposals = []
            if on_p800 and weight_layout == 'auto':
                from ._p800_model_gemm import column_major_weight_sites
                column_major_proposals = column_major_weight_sites(protected, example_inputs, include_native=True)
            elif on_p800 and weight_layout == 'column_major':
                from ._p800_model_gemm import packed_weight_candidate
                packed = packed_weight_candidate(protected, example_inputs, include_native=True)
                if packed is not None:
                    protected, example_inputs, packs, layout_regions = packed
            if on_p800 and linear_schedule == 'inductor' and precision_policy == 'fuse_fp32_internals':
                from ._p800_linear_epilogue import rewrite as fuse_linear_epilogues
                from ._p800_encoder_io import route_column_affines
                # Preserve the trailing channel scale before a bias-only epilogue consumes the linear.
                layout_regions += route_column_affines(protected)
                layout_regions += fuse_linear_epilogues(protected)
            if linear_schedule == 'grouped':
                from ._p800_model_gemm import packed_weight_candidate, grouped_projection_candidate
                packed = packed_weight_candidate(protected, example_inputs)
                if packed is not None:
                    protected, example_inputs, packs, additions = packed
                    layout_regions += additions
                grouped = grouped_projection_candidate(protected, example_inputs)
                if grouped is not None:
                    protected, example_inputs, groups, additions = grouped
                    layout_regions += additions
            from ._pointwise_candidates import preserve_pointwise
            if _cost_graph_observer is not None:
                _cost_graph_observer(protected, example_inputs)
            pointwise_domain = preserve_pointwise(protected, 'native', dry_run=True)
            pointwise = preserve_pointwise(protected, pointwise_policy)
            cleanup = prune_graph(protected)
            candidate_name = ('inductor_fp32_compute_regions' if precision_policy == 'fuse_fp32_internals'
                              else 'inductor_preserve_precision')
            record = dict(backend='inductor_whole_graph', environment_key=environment_key, p800_inputs=on_p800,
                          precision_policy=precision_policy, precision_contracts=precision,
                          fp32_compute_regions=fp32_regions,
                          compute_nodes=sum(n.op.startswith('call_') for n in gm.graph.nodes),
                          regions=[], rejected=[], candidate_regions={'original': [],
                          candidate_name: precision + fp32_regions}, graph_code=protected.code,
                          requires_original_fp32_model_validation=True)
            record.update(pointwise_implementation=pointwise_policy,
                          native_pointwise_regions=pointwise,
                          pointwise_choice_domains=pointwise_domain,
                          execution_precision='captured_per_operator',
                          forced_fp32_inputs=False, capture_source='original_dtype',
                          captured_input_dtypes=[str(x.dtype) for x in example_inputs if isinstance(x, torch.Tensor)],
                          original_graph_code=original.code,
                          linear_schedule=linear_schedule, exposed_linears=exposed,
                          matmul_policy=matmul_policy, matrix_candidates=[],
                          layout_regions=layout_regions)
            if weight_layout:
                record.update(weight_layout=weight_layout, column_major_proposals=column_major_proposals)
            record.update(proposal_audit)
            if arithmetic_boundary_audit is not None:
                record['arithmetic_boundaries'] = arithmetic_boundary_audit
            if fp32_arithmetic_only:
                record.update(execution_precision='fp32_arithmetic_only',
                    capture_source='verified_fp32_arithmetic', forced_fp32_inputs=True)
            record['graph_cleanup'] = cleanup
            (audit if attention_retry_audit is None else attention_retry_audit).append(record)
            prepared = original.forward
            record.update(state='awaiting_complete_model_validation', route='original')
            try:
                unresolved = [r['node'] for r in precision if r['action'] == 'native_candidate_required']
                if unresolved:
                    raise ValueError('Native precision boundary has no reviewed lowering: ' + ', '.join(unresolved))
                from ._p800_model_schedule import p800_lm_schedule
                # These graphs retain native contraction precision, but their
                # generated pointwise kernels need the same P800 tiling as the
                # FP32 candidates. Do not split addmm across precision boundaries.
                record.update(pointwise_resource_policy=resource_policy, pointwise_resource_candidates=[])
                record.update(pointwise_buffer_bytes=pointwise_buffer_bytes, fp16_buffer_kernels=[])
                patches = {'triton.cudagraphs': False, 'graph_partition': False, 'compile_threads': 1,
                           'max_autotune': False, 'max_autotune_gemm': False,
                           'triton.autotune_pointwise': False, 'shape_padding': False}

                if on_p800 and linear_schedule == 'inductor' and precision_policy == 'fuse_fp32_internals':
                    from ._p800_encoder_io import SharedAttentionPadding
                    from torch._inductor import config as inductor_config
                    previous = inductor_config.post_grad_custom_pre_pass
                    if 'weighted_max' in producer_kinds:
                        from ._p800_row_producers import RowProducerPass
                        parent = previous.previous if type(previous) is SharedAttentionPadding else previous
                        patches['post_grad_custom_pre_pass'] = RowProducerPass(parent)
                    elif not isinstance(previous, SharedAttentionPadding):
                        patches['post_grad_custom_pre_pass'] = SharedAttentionPadding(previous)

                from ._p800_gemm_candidates import public_matrix_choice
                matrix_validation = public_matrix_choice.get()
                if matrix_validation and matmul_policy in ('tuned', 'full_k'):
                    # This alternate has a separate reduction order even when
                    # the FX and its input layouts match the previous attempt.
                    patches['fx_graph_cache'] = False

                def wrap(body):
                    if groups:
                        from ._p800_model_gemm import GroupedProjectionPack
                        body = GroupedProjectionPack(body, groups)
                    if packs:
                        from ._p800_model_gemm import pack_column_major
                        body = _ParameterPack(body, packs, transform=pack_column_major)
                    return body

                def build():
                    schedule = (p800_lm_schedule(buffer_bytes=pointwise_buffer_bytes, fp16_buffer_bytes=pointwise_buffer_bytes, split_addmm=linear_schedule == 'grouped',
                                resource_kind=resource_policy, resource_audit=record['pointwise_resource_candidates'],
                                buffer_audit=record['fp16_buffer_kernels'])
                                if on_p800 else nullcontext())
                    matrix_scope = nullcontext()
                    if matmul_policy in ('tuned', 'full_k'):
                        from ._p800_gemm_candidates import p800_gemm_candidates
                        device = next(x.device for x in example_inputs
                                      if isinstance(x, torch.Tensor) and x.device.type == 'cuda')
                        matrix_scope = p800_gemm_candidates(device, record['matrix_candidates'],
                            full_k=matmul_policy == 'full_k', native_bias=linear_schedule == 'grouped')
                    with schedule, matrix_scope:
                        kwargs = {}
                        if on_p800 and linear_schedule == 'inductor' and precision_policy == 'fuse_fp32_internals':
                            from torch._inductor.compile_fx import compile_fx_inner
                            from ._p800_broadcast_trig import with_broadcast_trig
                            from ._p800_strided_max import with_strided_maxima
                            # Run on functional ATen before Inductor fuses the per-token producer chain.
                            inner = compile_fx_inner
                            if 'weighted_max' in producer_kinds:
                                from ._p800_weighted_rectified_max import optimize_weighted_rectified_log_max
                                def inner(gm, example_inputs, **options):
                                    if options.get('is_inference') and not options.get('is_backward'):
                                        record['weighted_max_rewrites'] = optimize_weighted_rectified_log_max(gm, audit=record)
                                    return compile_fx_inner(gm, example_inputs, **options)
                            if subgraph_schedule is None:
                                kwargs['inner_compile'] = with_broadcast_trig(with_strided_maxima(inner))
                            else:
                                from ._p800_subgraph_schedule import scheduled_inner
                                kwargs['inner_compile'] = scheduled_inner(inner, subgraph_schedule, record)
                        if subgraph_schedule is None:
                            body = compile_fx(protected, example_inputs, config_patches=patches, **kwargs)
                        else:
                            # AOT and FX persistent caches cannot otherwise see the Python inner compiler.
                            from torch._dynamo.convert_frame import compile_lock
                            from ._p800_route_cache import _compiler_identity
                            with compile_lock:
                                tag = torch.compiler.config.cache_key_tag
                                namespace = f'{tag}:f06:{_compiler_identity()[0]}:{subgraph_schedule}:{",".join(producer_kinds)}'
                                with torch.compiler.config.patch(cache_key_tag=namespace):
                                    body = compile_fx(protected, example_inputs, config_patches=patches, **kwargs)
                    return wrap(body)

                if _capture_cost_graph:
                    prepared = wrap(protected.forward)
                elif _execution_plans is None:
                    prepared = build()
                else:
                    # The same FX operations can emit different kernels under a resource,
                    # matrix or buffer schedule. Packing also changes the external ABI.
                    schedule_key = (on_p800, resource_policy, pointwise_buffer_bytes,
                                    linear_schedule == 'grouped' and on_p800, matmul_policy,
                                    packs, groups, patches, tuple(producer_kinds), subgraph_schedule)
                    if matrix_validation:
                        schedule_key += (matrix_validation,)
                    prepared = _execution_plans.compile(protected, example_inputs, schedule_key, build, record)
                record['pointwise_schedule'] = 'p800_lm' if on_p800 else 'default'
                record['route'] = candidate_name
            except Exception as exc:
                raise_if_device_fault(exc)
                record['rejected'].append(dict(route=candidate_name, reason='compile', error=str(exc)))
                if resource_policy != 'auto' or require_compiled:
                    raise
            # The original native route is already an independent whole-model
            # candidate. Do not choose between them using an inner FP16 gate or
            # subgraph timing: that could hide a faster FP32-accurate candidate.
            if on_p800 and attention_routes:
                from ._p800_attention_route import checked_segment
                from ._p800_candidate_capture import deferred_compiler
                compile_later = deferred_compiler(example_inputs)

                def explicit(args):
                    retry_audit = record.setdefault('explicit_attention_compile', [])
                    return compile_later(lambda xs: backend(gm, xs, attention_retry_audit=retry_audit), args)

                return checked_segment(prepared, gm.forward, explicit, attention_routes.values(), tolerance,
                                       graph=gm.graph, record=record)
            return prepared
        if on_p800 and _cost_graph_observer is None:
            separated = split_output_allocations(gm, example_inputs, backend, audit)
            if separated is not None:
                return separated
        writes, bound_state = _calibration_writes(gm.graph) if graph_choice is None else ([], [])
        if bound_state:
            # Replaying a mutation on a captured module buffer would update user
            # state during tuning. A fixed graph choice already executes once.
            if requested is not None and 'original' not in requested:
                raise ValueError('Cannot replay a graph that mutates captured module state: '+str(bound_state))
            audit.append(dict(backend='inductor_whole_graph', environment_key=environment_key, p800_inputs=on_p800,
                              state='selected', route='original', regions=[], rejected=[], graph_code=gm.code,
                              calibration_mutable_attributes=bound_state))
            return gm.forward
        reference = _fp32_reference(gm, example_inputs)
        native = copy.deepcopy(gm)
        from ._explicit_rounding import explicit_narrowings, protect_explicit_rounding, protected_promotion_sites
        original_rounding = (requested is None and graph_choice is None and precision_policy == 'fp32_reference'
                             and any(explicit_narrowings(gm)))
        blocked_promotion = []
        if original_rounding:
            # A benign calibration input cannot prove a surviving round is
            # redundant for later, same-shaped inputs. Preserve it before rewrites.
            protect_explicit_rounding(native)
            if any(isinstance(x, torch.Tensor) and x.dtype in (torch.float16, torch.bfloat16) for x in example_inputs):
                blocked_promotion = protected_promotion_sites(gm, _fp16_island_sites(gm, example_inputs))
        linear = expose_linear(native)
        if on_p800:
            from ._p800_model_schedule import preserve_short_softmax
            linear += preserve_short_softmax(native, encoder_attention_only=True)
        optimized = copy.deepcopy(native)
        from ._p800_model_layernorm import rewrite as rewrite_layernorm, preserve_unmatched_norms, preserve_vendor_gelu, preserve_vendor_tanh
        preserve_vendor_tanh(native)
        preserve_vendor_tanh(optimized)
        patterns = rewrite_layernorm(optimized)
        patterns += expose_fp32_patterns(optimized)
        vendor_norms = preserve_unmatched_norms(optimized)
        record = dict(backend='inductor_whole_graph', environment_key=environment_key, p800_inputs=on_p800,
                      compute_nodes=sum(n.op.startswith('call_') for n in gm.graph.nodes),
                      regions=[], rejected=[], candidate_regions={
                          'original': [], 'inductor': linear, 'inductor_f06': linear + patterns},
                      graph_code=optimized.code, vendor_norm_fallbacks=vendor_norms)
        if cpu_only:
            record['cpu_only'] = True
        if writes:
            record['calibration_writable_inputs'] = writes
        record['graph_cleanup'] = {}
        if retry_record is None:
            audit.append(record)
        else:
            retry_record.clear()
            retry_record.update(record)
            record = retry_record
        record.update(pointwise_resource_policy=resource_policy, pointwise_resource_candidates=[])
        candidates = {'original': original.forward}
        patches = {'triton.cudagraphs': False, 'graph_partition': False, 'compile_threads': 1,
                   'max_autotune': False, 'max_autotune_gemm': False,
                   # The XPU event/cache-flush pointwise calibration can stall
                   # at synchronization even with valid-timestamp guards (F41).
                   # Compile one native tile per candidate; whole-graph host
                   # timing still compares the ordinary and LM schedules.
                   'triton.autotune_pointwise': False,
                   # pad_mm performs a separate GPU-graph benchmark even when
                   # GEMM autotuning is off; that SDK capture can stall on P800.
                   'shape_padding': False}
        # Identical FP32 graphs share generated code but still carry the pattern
        # audit. Avoid treating measurement noise as a choice between aliases.
        graphs = [('inductor_f06', optimized)]
        if native.code != optimized.code:
            graphs.insert(0, ('inductor', native))
        sdk_norm = copy.deepcopy(native)
        preserve_unmatched_norms(sdk_norm)
        preserve_vendor_gelu(sdk_norm)
        graphs.append(('inductor_sdk_norm', sdk_norm))
        record['candidate_regions']['inductor_sdk_norm'] = linear
        sdk_math = copy.deepcopy(optimized)
        if preserve_vendor_gelu(sdk_math):
            graphs.append(('inductor_f06_sdk_math', sdk_math))
            record['candidate_regions']['inductor_f06_sdk_math'] = linear + patterns
        fp32_inputs = [x for x in example_inputs if isinstance(x, torch.Tensor) and x.is_floating_point()]
        if on_p800 and fp32_inputs and all(x.dtype == torch.float32 for x in fp32_inputs):
            from ._p800_model_schedule import schedule_variants
            for name, scheduled, regions in schedule_variants([
                    ('inductor_p800_lm', sdk_math, linear + patterns),
                    ('inductor_p800_lm_sdk_norm', sdk_norm, linear)]):
                if '_native_bias_mm' not in name:
                    from ._p800_linear_epilogue import rewrite as fuse_linear_epilogues
                    regions = regions + fuse_linear_epilogues(scheduled)
                graphs.append((name, scheduled))
                record['candidate_regions'][name] = regions
        # Only offer the new arithmetic when explicitly requested. As with
        # every FP32-reference candidate, require complete output validation.
        residual_route = 'inductor_fp16_residual'
        if requested is not None and residual_route in requested:
            residual = copy.deepcopy(gm)
            changes = _fp16_residual_candidate(residual)
            if changes:
                protect_explicit_rounding(residual)
                graphs.append((residual_route, residual))
                record['candidate_regions'][residual_route] = changes
            else:
                record['rejected'].append(dict(route=residual_route, reason='no private FP16 residual stream'))
        if blocked_promotion:
            record['rejected'].append(dict(route='inductor_f06_fp32', reason='observable intermediate rounding',
                                           nodes=blocked_promotion))
        elif any(isinstance(x, torch.Tensor) and x.dtype in (torch.float16, torch.bfloat16) for x in example_inputs):
            promoted_name = 'inductor_f06_fp32'
            try:
                promoted = copy.deepcopy(sdk_math)
                if original_rounding:
                    from ._explicit_rounding import remove_compiler_rounding_markers
                    remove_compiler_rounding_markers(promoted)
                promoted = promote_whole_graph(promoted, example_inputs)
                graphs.append((promoted_name, promoted))
                record['candidate_regions'][promoted_name] = linear + patterns
                if on_p800:
                    # Metadata at the native entry still describes half-precision scores.
                    # Reuse the existing FP32 matcher after promotion and retain the
                    # unmodified graph in the same accuracy and latency comparison.
                    promoted_name = 'inductor_f06_fp32_attention'
                    attention = copy.deepcopy(promoted)
                    regions = preserve_short_softmax(attention, encoder_attention_only=True)
                    if regions:
                        graphs.append((promoted_name, attention))
                        record['candidate_regions'][promoted_name] = linear + patterns + regions
            except Exception as exc:
                raise_if_device_fault(exc)
                record['rejected'].append(dict(route=promoted_name, reason='metadata inference', error=str(exc)))
        from ._execution_plan import ExecutionPlans
        plans = ExecutionPlans()
        plan_sources = {}
        record['execution_plan_aliases'] = {}

        cost_pruning = on_p800 and resource_policy == 'auto' and graph_choice is None and bool(fp32_inputs) and all(
            x.dtype == torch.float32 for x in fp32_inputs)
        cache_path = replay = None
        if requested is None and on_p800 and resource_policy == 'auto' and graph_choice is None and all(
                x.dtype == torch.float32 for x in fp32_inputs):
            from ._p800_route_cache import route_file, read_route
            device = next(x.device for x in example_inputs if isinstance(x, torch.Tensor) and x.device.type == 'cuda')
            search_key = (environment_key, FP16_ISLAND_ROUTE) if propose_islands else environment_key
            if original_rounding:
                search_key = (search_key, 'M67_observable_rounding')
            cache_path = route_file(gm, example_inputs, device, tolerance, search_key)
            if retry_record is None:
                replay = read_route(cache_path)
            record['route_cache'] = dict(state='miss' if cache_path else 'ineligible',
                                         key=cache_path.stem if cache_path else None)
        chosen = graph_choice if replay is None else replay
        deferred = {}
        defer_bias = False
        if cost_pruning:
            from ._p800_search_cost import bias_traffic_estimate
            estimate = bias_traffic_estimate(native)
            # The SDK-normalization split-bias route remains available. Spend
            # the second split-bias compilation only on graphs with high bias traffic.
            defer_bias = (estimate is not None and estimate['estimated_bias_share'] < 0.35
                          and any(n == 'inductor_p800_lm_sdk_norm_native_bias_mm2048' for n, _ in graphs))
            record['resource_cost_search'] = dict(projection_cost=estimate, deferred=[], fallback=False)

        def compile_base(name, graph):
            record['graph_cleanup'][name] = prune_graph(graph)
            lm = name.startswith('inductor_p800_lm')
            buffer_bytes = (2048 if name.endswith('2048') else None) if lm else 2048
            split_addmm = lm and '_native_bias_mm' in name
            scheduled = lm or (resource_policy != 'auto' and on_p800)
            physical = (resource_policy, buffer_bytes, split_addmm) if scheduled else ()
            facts = {'pointwise_resource_candidates': []}

            def build():
                scope = nullcontext()
                if scheduled:
                    from ._p800_model_schedule import p800_lm_schedule
                    scope = p800_lm_schedule(buffer_bytes=buffer_bytes, split_addmm=split_addmm,
                                             resource_kind=resource_policy,
                                             resource_audit=facts['pointwise_resource_candidates'], cost_pruning=cost_pruning)
                with scope:
                    return compile_fx(graph, example_inputs, config_patches=patches)

            body = plans.compile(graph, example_inputs, (physical, patches), build, facts)
            token = facts.get('execution_plan_id')
            if token is not None and token in plan_sources:
                record['execution_plan_aliases'][name] = plan_sources[token]
            else:
                if token is not None:
                    plan_sources[token] = name
                record['pointwise_resource_candidates'].extend(facts['pointwise_resource_candidates'])
            return body

        if requested is not None:
            record['requested_candidates'] = sorted(requested)
            if 'original' not in requested:
                candidates.pop('original', None)
        wanted = requested if chosen is None else {chosen}
        if propose_islands:
            if wanted is None or 'inductor_native' in wanted:
                try:
                    candidates['inductor_native'] = compile_native_inductor(gm, example_inputs, on_p800=True, direct_launch=True)
                    record['candidate_regions']['inductor_native'] = []
                except Exception as exc:
                    raise_if_device_fault(exc)
                    record['rejected'].append(dict(route='inductor_native', reason='compile', error=str(exc)))
            if wanted is None or FP16_ISLAND_ROUTE in wanted:
                _append_fp16_island(candidates, gm, example_inputs, tolerance, record)
        if on_p800 and (wanted is None or 'native_fp32_gelu' in wanted):
            from ._p800_fp32_gelu import native_graph_candidate
            native_gelu = native_graph_candidate(original)
            if native_gelu is not None:
                candidates['native_fp32_gelu'], record['candidate_regions']['native_fp32_gelu'] = native_gelu
        if on_p800 and graph_choice is None:
            for route in (FP16_LINEAR_ROUTE, FP16_GELU_ROUTE):
                if wanted is None or route in wanted:
                    _append_fp16_vendor(candidates, gm, example_inputs, record, route)
            _append_fp16_norm_and_schedule(candidates, gm, example_inputs, record, wanted)
            if (wanted is None and 'inductor_native' not in candidates
                    and candidates.keys() & {FP16_LINEAR_ROUTE, FP16_NORM_ROUTE, FP16_ENGINE_ROUTE, *FP16_SCHEDULE_ROUTES}):
                try:
                    candidates['inductor_native'] = compile_native_inductor(gm, example_inputs, on_p800=True, direct_launch=True)
                    record['candidate_regions']['inductor_native'] = []
                except Exception as exc:
                    raise_if_device_fault(exc)
                    record['rejected'].append(dict(route='inductor_native', reason='compile', error=str(exc)))
        for name, graph in graphs:
            if wanted is not None:
                related = {name}
                if name.startswith('inductor_p800_lm') and name.endswith('2048'):
                    related.add(name[:-4]+'_packed_gemm2048')
                    if '_native_bias_mm' in name:
                        related.add(name[:-4]+'_grouped_proj2048')
                if name in ('inductor_f06_fp32', 'inductor_f06_fp32_attention'):
                    related.add(name + '_packed')
                if wanted.isdisjoint(related):
                    continue
            # Keep the 2 KiB graphs available as inputs for packed GEMM variants.
            # Their standalone schedules participate only when explicitly requested.
            prune_base = name in ('inductor_p800_lm2048', 'inductor_p800_lm_sdk_norm2048') and chosen != name
            if requested is not None:
                prune_base = name not in requested
            defer_base = requested is None and replay is None and defer_bias and name == 'inductor_p800_lm_native_bias_mm2048'
            if defer_base:
                deferred[name] = lambda name=name, graph=graph: compile_base(name, graph)
                record['resource_cost_search']['deferred'].append(name)
                prune_graph(graph)
            elif prune_base:
                parent_regions = record['candidate_regions'][name]
                if requested is None:
                    del record['candidate_regions'][name]
                prune_graph(graph)
            elif replay is not None and name != replay:
                prune_graph(graph)
            else:
                record['preparing'] = 'compile:' + name
                try:
                    candidates[name] = compile_base(name, graph)
                except Exception as exc:
                    raise_if_device_fault(exc)
                    record['rejected'].append(dict(route=name, reason='compile', error=str(exc)))
            if name.startswith('inductor_p800_lm') and name.endswith('2048') and name != replay:
                if not prune_base:
                    parent_regions = record['candidate_regions'][name]
                packed_name = name[:-4] + '_packed_gemm2048'
                try:
                    from ._p800_model_gemm import packed_weight_candidate, pack_column_major
                    wants_packed = requested is None or packed_name in requested
                    packed = None
                    if wants_packed and replay in (None, packed_name):
                        packed = packed_weight_candidate(graph, example_inputs)
                    if packed is not None:
                        packed_graph, examples, indices, regions = packed
                        record['preparing'] = 'compile:' + packed_name
                        from ._p800_model_schedule import p800_lm_schedule
                        with p800_lm_schedule(buffer_bytes=2048, split_addmm='_native_bias_mm' in name,
                                resource_kind=resource_policy, resource_audit=record['pointwise_resource_candidates'], cost_pruning=cost_pruning):
                            body = compile_fx(packed_graph, examples, config_patches=patches)
                        candidates[packed_name] = _ParameterPack(body, indices, transform=pack_column_major)
                        record['candidate_regions'][packed_name] = parent_regions + regions
                except Exception as exc:
                    raise_if_device_fault(exc)
                    record['rejected'].append(dict(route=packed_name, reason='compile', error=str(exc)))
                grouped_name = name[:-4] + '_grouped_proj2048'
                if '_native_bias_mm' in name and replay != packed_name and (requested is None or grouped_name in requested):
                    from ._p800_model_schedule import p800_lm_schedule
                    try:
                        from ._p800_model_gemm import grouped_projection_candidate, GroupedProjectionPack
                        # Reuse the validated contraction layout where eligible.
                        base_graph, base_examples, packed_indices = graph, example_inputs, []
                        base_regions = record['candidate_regions'][name]
                        packed_base = packed_weight_candidate(graph, example_inputs)
                        if packed_base is not None:
                            base_graph, base_examples, packed_indices, pack_regions = packed_base
                            base_regions = base_regions + pack_regions
                        grouped = grouped_projection_candidate(base_graph, base_examples)
                        if grouped is not None:
                            grouped_graph, examples, groups, regions = grouped
                            record['preparing'] = 'compile:' + grouped_name
                            with p800_lm_schedule(buffer_bytes=2048, split_addmm=True,
                                    resource_kind=resource_policy, resource_audit=record['pointwise_resource_candidates']):
                                body = compile_fx(grouped_graph, examples, config_patches=patches)
                            body = GroupedProjectionPack(body, groups)
                            if packed_indices:
                                body = _ParameterPack(body, packed_indices, transform=pack_column_major)
                            candidates[grouped_name] = body
                            record['candidate_regions'][grouped_name] = base_regions + regions
                    except Exception as exc:
                        raise_if_device_fault(exc)
                        record['rejected'].append(dict(route=grouped_name, reason='compile', error=str(exc)))
            if name in ('inductor_f06_fp32','inductor_f06_fp32_attention') and (requested is None or name+'_packed' in requested):
                # Hoist only parameter casts. Dynamo still guards the original
                # model dtypes; this private callable receives guarded FP32 packs.
                indices=[i for i,x in enumerate(example_inputs) if isinstance(x,torch.nn.Parameter)
                         and not x.requires_grad and x.dtype in (torch.float16,torch.bfloat16)]
                if indices:
                    try:
                        packed_name=name+'_packed'
                        record['preparing'] = 'compile:'+packed_name
                        from torch._guards import detect_fake_mode
                        mode=detect_fake_mode()
                        if mode is None:continue
                        with mode:
                            examples=[torch.empty_strided(x.shape,x.stride(),dtype=torch.float32,device=x.device)
                                      if i in indices else x for i,x in enumerate(example_inputs)]
                        packed_graph=copy.deepcopy(graph)
                        # AOTAutograd re-executes the graph with these examples.
                        # Replace the input metadata, leaving intermediate
                        # inference to AOT rather than reusing half input facts.
                        inputs=[n for n in packed_graph.graph.nodes if n.op=='placeholder']
                        for node,value in zip(inputs,examples):
                            node.meta['example_value']=value
                            node.meta.pop('val',None)
                        refresh_graph_metadata(packed_graph, examples)
                        body=compile_fx(packed_graph,examples,config_patches=patches)
                        candidates[packed_name]=_ParameterPack(body,indices)
                        record['candidate_regions'][packed_name]=record['candidate_regions'][name]
                        record['packed_parameters']=len(indices)
                    except Exception as exc:
                        raise_if_device_fault(exc)
                        record['rejected'].append(dict(route=packed_name,reason='compile',error=str(exc)))
        if requested is not None:
            record['candidate_regions'] = {name: regions for name, regions in record['candidate_regions'].items()
                                           if name in requested}
            record['compiled_candidates'] = sorted(candidates)
        if graph_choice is not None:
            if graph_choice not in candidates:
                raise RuntimeError('Requested whole-graph resource candidate did not compile: '+str(record['rejected']))
            record.update(route=graph_choice, state='awaiting_complete_model_validation',
                          requires_original_fp32_model_validation=True)
            record.pop('preparing', None)
            if getattr(reference, '_f06_widened_stores', {}):
                writes, bound_state = _calibration_writes(gm.graph)
                if bound_state:
                    raise ValueError('Cannot validate a fixed FP16 storage export while replaying mutable module state')
                if writes:
                    record['calibration_writable_inputs'] = writes
                return _SelectGraph({graph_choice: candidates[graph_choice]}, reference, tolerance, record,
                                    preferred_valid=graph_choice)
            return candidates[graph_choice]
        if replay is not None:
            replay_candidates = {replay: candidates[replay]} if replay in candidates else {}
            return _SelectGraph(replay_candidates, reference, tolerance, record, cache_path=cache_path,
                                retry=lambda: backend(gm, example_inputs, retry_record=record))
        return _SelectGraph(candidates, reference, tolerance, record, deferred, cache_path=cache_path)
    # Only calibrate the F06 tuned graph. The native Inductor competitor
    # reaches compile_native_inductor directly and keeps its original kernels.
    if precision_policy == 'fuse_fp32_internals' and resource_policy == 'cluster' and graph_choice is None:
        def select_activation(graph, examples):
            prepared = backend(graph, examples)
            if not any(isinstance(x, torch.Tensor) and x.device.type == 'cuda' for x in examples):
                return prepared
            from ._p800_gelu_plan import select_on_graph
            return select_on_graph(prepared, graph, audit[-1] if audit else {})
        return select_activation
    return backend
