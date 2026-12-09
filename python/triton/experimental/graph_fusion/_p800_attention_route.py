"""Identify actual Inductor attention fusions before installing FP32 score boundaries."""
import copy
import operator
from contextvars import ContextVar
from functools import wraps
from threading import Lock

import torch

from ._model_inductor import _is_call, _value, expose_linear
from ._p800_attention_layout import _fp32, _matmul, _scores, probability_users
from ._p800_softmax_schema import softmax_args

# The outer model can supply a stricter public-output oracle than a graph return.
_validation = ContextVar('f06_attention_validation', default='segment')
allow_gelu_epilogue = ContextVar('f06_validated_gelu_epilogue', default=False)
allow_linear_epilogue = ContextVar('f06_linear_epilogue', default=True)


@torch.library.custom_op('flagtree_p800::attention_route_probe', mutates_args=())
def _marker(x: torch.Tensor, site: int) -> torch.Tensor:
    raise RuntimeError('attention route markers belong only in the metadata probe')


@_marker.register_fake
def _fake_marker(x, site):
    return torch.empty_like(x)


def _sites(graph):
    sites = []
    for soft in graph.nodes:
        args = softmax_args(soft)
        if args is None or args[1] not in (-1, 3):
            continue
        score = args[0]
        v = _fp32(score)
        masked = ((getattr(score, 'op', None) == 'call_method' and score.target == 'masked_fill')
                  or _is_call(score, (torch.masked_fill, torch.ops.aten.masked_fill.Tensor,
                                       torch.ops.aten.masked_fill.Scalar)))
        if v is None or v.ndim != 4 or not (_scores(soft) or (masked and _matmul(score.args[0]))):
            continue
        probs, users = probability_users(soft)
        product = users[0] if len(users) == 1 and _matmul(users[0]) and users[0].args[0] is probs else None
        sites.append((soft, product))
    return sites


def _fused_producer(node):
    while isinstance(node, torch.fx.Node):
        name = str(node.target)
        if name.startswith(('aten._scaled_dot_product_efficient_attention.',
                            'aten._scaled_dot_product_flash_attention.',
                            'aten._scaled_dot_product_cudnn_attention.')):
            return name
        if node.target is operator.getitem and node.args[1] == 0 or name.startswith((
                'aten.view.', 'aten.reshape.', 'aten.permute.', 'aten.transpose.', 'aten.clone.',
                'aten.squeeze.', 'aten.unsqueeze.', 'aten.alias.', 'aten._unsafe_view.')):
            node = node.args[0]
        else:
            break
    return None


def choose(gm, examples):
    sites = _sites(gm.graph)
    rows = {}
    for soft, _ in sites:
        score = _value(softmax_args(soft)[0])
        rows[soft.name] = dict(node=soft.name, kind='attention_route', shape=list(score.shape),
                               stride=list(score.stride()), decision='explicit')
    if _validation.get() == 'explicit' or not any(p is not None for _,p in sites):
        return rows
    products = {product.name: soft.name for soft, product in sites if product is not None}
    try:
        observed = probe_products(gm, examples, products)
    except Exception as error:
        for row in rows.values():
            row['probe_error'] = repr(error)[:512]
    else:
        for name, (kernel, producer) in observed.items():
            row = rows[products[name]]
            row['product'] = name
            if kernel:
                row.update(decision='original_fused', target=kernel)
            else:
                row['producer'] = producer
    return rows


def probe_products(gm, examples, names):
    """Observe the original AOT producer of each terminal product before changing its users."""
    from torch._inductor.compile_fx import compile_fx

    probe = copy.deepcopy(gm)
    expose_linear(probe)
    marked = []
    for product in list(probe.graph.nodes):
        if product.name not in names:
            continue
        users = list(product.users)
        with probe.graph.inserting_after(product):
            marker = probe.graph.call_function(_marker._opoverload, (product, len(marked)))
        marker.meta = product.meta.copy()
        for user in users:
            user.replace_input_with(product, marker)
        marked.append(product.name)
    probe.recompile()
    observed = {}

    def inspect(graph, inputs, **kwargs):
        for node in graph.graph.nodes:
            if node.target is _marker._opoverload:
                producer, index = node.args
                observed[marked[index]] = (_fused_producer(producer), str(producer.target))

        def unused(args):
            raise AssertionError('metadata probe cannot execute')
        unused._boxed_call = True
        return unused

    compile_fx(probe, examples, inner_compile=inspect, config_patches={'fx_graph_cache': False})
    return observed


def has_fusion(records):
    return any(r.get('decision') == 'original_fused' for r in records)


def calibrate(build, inputs, validate, sync, audit, history):
    """Select a compiled route against the caller's complete-output reference."""
    from ._p800_gemm_candidates import next_matrix_choice, public_matrix_choice
    matrix = ()
    tried = set()
    mode, fused_gelu = 'public', True
    linear_epilogue = True
    while True:
        token = _validation.set(mode)
        gelu_token = allow_gelu_epilogue.set(fused_gelu)
        linear_token = allow_linear_epilogue.set(linear_epilogue)
        matrix_token = public_matrix_choice.set(matrix)
        try:
            call = build()
            output = call(inputs)
            sync()
            try:
                validate(output)
            except AssertionError as error:
                projections = [r for graph in audit for r in graph.get('layout_regions', ())
                               if r.get('kind') == 'sdnn_linear_epilogue']
                gelu_sites = [r for r in projections if r.get('epilogue') == 'gelu_bias']
                sites = [r for graph in audit for r in graph.get('fp32_compute_regions', ())
                         if r.get('kind') == 'attention_route']
                if fused_gelu and gelu_sites:
                    reason, rejected = 'sdnn_gelu_public_fp32', gelu_sites
                    fused_gelu = False
                elif mode == 'public' and has_fusion(sites):
                    reason, rejected = 'public_fp32', sites
                    mode = 'explicit'
                else:
                    alternate = next_matrix_choice(audit, tried)
                    if alternate is not None:
                        tried.add(alternate)
                        matrix = alternate
                        mode, fused_gelu = 'public', linear_epilogue
                        op, inputs_key, choice = alternate
                        reason = 'measured_matrix_public_fp32'
                        rejected = [dict(operator=op, inputs=inputs_key, next_choice=choice)]
                    elif linear_epilogue and projections:
                        # After splitting GELU, SDNN bias-only projections can
                        # still miss the public tolerance. Restore the original
                        # linear operators and their ordinary measured choices.
                        linear_epilogue, fused_gelu = False, False
                        mode, matrix = 'public', ()
                        reason, rejected = 'sdnn_linear_public_fp32', projections
                    else:
                        raise
                history.append(dict(reason=reason, error=str(error)[:1000], sites=rejected))
                audit.clear()
            else:
                return call
        finally:
            public_matrix_choice.reset(matrix_token)
            allow_linear_epilogue.reset(linear_token)
            allow_gelu_epilogue.reset(gelu_token)
            _validation.reset(token)


def _symbolic_inputs(graph):
    """Use Dynamo's static guard for fixed inputs and distinguish variable dimensions."""
    slots = []
    for i, node in enumerate(n for n in graph.nodes if n.op == 'placeholder'):
        val = _value(node)
        if isinstance(val, torch.SymInt):
            slots.append((i, 'scalar', None))
        elif isinstance(val, torch.Tensor):
            for kind, dims in (('size', val.shape), ('stride', val.stride())):
                slots.extend((i, kind, j) for j, d in enumerate(dims) if isinstance(d, torch.SymInt))
    return slots


def checked_segment(candidate, reference, fallback, rows, tolerance, *, graph, record):
    if _validation.get() != 'segment' or not has_fusion(rows):
        return candidate
    from ._model_inductor import _calibration_writes, _compare, _isolated_calibration_inputs
    from torch.utils._pytree import tree_leaves
    writes, mutable_state = _calibration_writes(graph)
    checks = record['attention_segment_validation'] = []
    compiled_route = record['route']
    if mutable_state:
        # Replaying this graph to compare outputs would also update live state.
        checks.append(dict(selected='original_fx', reason='mutable_module_state', attributes=mutable_state))
        record.update(compiled_route=compiled_route, route='original')
        return reference
    slots = _symbolic_inputs(graph)
    plans = {}
    lock = Lock()

    @wraps(candidate)
    def first_call(*args):
        key = tuple(args[i] if kind == 'scalar' else
                    (args[i].shape if kind == 'size' else args[i].stride())[axis]
                    for i, kind, axis in slots)
        if key in plans:
            return plans[key](*args)
        with lock:
            if key in plans:
                return plans[key](*args)
            def operands():
                return _isolated_calibration_inputs(args, writes) if writes else args

            expected = reference(*operands())
            check = dict(guard_values=list(key),
                         output_shapes=[list(x.shape) for x in tree_leaves(expected) if isinstance(x, torch.Tensor)],
                         rejected=[])
            checks.append(check)
            chosen = candidate
            route = 'original_fused'
            result = candidate(*operands())
            try:
                _compare(result, expected, tolerance)
            except AssertionError as error:
                check['rejected'].append(dict(route=route, error=str(error)[:1000]))
                token = _validation.set('explicit')
                try:
                    explicit = fallback(args)
                finally:
                    _validation.reset(token)
                chosen, route = explicit, 'explicit'
                result = explicit(*operands())
                try:
                    _compare(result, expected, tolerance)
                except AssertionError as error:
                    check['rejected'].append(dict(route=route, error=str(error)[:1000]))
                    chosen, route, result = reference, 'original_fx', expected
            check['selected'] = route
            record['compiled_route'] = compiled_route
            record['route'] = ('guarded_attention' if slots else
                               'original' if route == 'original_fx' else
                               'explicit_attention' if route == 'explicit' else compiled_route)
            plans[key] = chosen
            return chosen(*args) if writes else result
    return first_call
