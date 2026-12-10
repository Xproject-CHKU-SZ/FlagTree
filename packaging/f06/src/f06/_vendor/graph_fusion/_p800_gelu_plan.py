"""Choose between numerically verified exact GELU routes on the enclosing static inference graph."""
from contextvars import ContextVar
from functools import wraps
from statistics import median
from threading import Lock

import torch


# Each compiled graph owns its plan. Other graphs, threads and reentrant calls
# retain their own scopes, including when validation or a device call raises.
active_plan = ContextVar('p800_exact_gelu_plan', default=None)


def scoped(call, policy):
    @wraps(call)
    def run(*args):
        token = active_plan.set(policy)
        try:
            return call(*args)
        finally:
            active_plan.reset(token)
    return run


def observe_site(observed, key, normal):
    # A native call and a compiled out call may share an input layout but pick
    # different defaults. In that case both uniform overrides are alternatives.
    if observed.setdefault(key, normal) is not normal:
        observed[key] = None


def relevant_layout(shape, strides):
    from math import prod
    from ._p800_fp32_gelu import _row_pitch
    # Dense 8–12 MiB inputs straddle the crossover measured on complete
    # encoder forwards. Pitched rows can also save a separate packing copy.
    if _row_pitch(shape, strides) is not None:
        return True
    if not 8 * 1024**2 <= 4 * prod(shape) <= 12 * 1024**2:
        return False
    expected = 1
    for size, stride in zip(reversed(shape), reversed(strides)):
        if size != 1 and stride != expected:
            return False
        expected *= size
    return True


def _balanced_disabled_autocast(graph):
    """Recognize complete, statically disabled autocast scopes in execution order."""
    enter = torch.amp.autocast_mode._enter_autocast
    leave = torch.amp.autocast_mode._exit_autocast
    stack = []
    matched = set()
    for node in graph.nodes:
        if node.op != 'call_function':
            continue
        if node.target is enter:
            # A context handle must stay private to its matching exit. Require
            # the static disabled CUDA spelling, which performs no dtype conversion.
            if node.args != ('cuda', None, False, None) or node.kwargs or len(node.users) != 1:
                return set()
            stack.append(node)
        elif node.target is leave:
            if not stack or node.args != (stack[-1],) or node.kwargs or node.users:
                return set()
            matched.update((stack.pop(), node))
    return set() if stack else matched


def eligible_graph(gm):
    from ._model_inductor import _calibration_writes, _value
    from ._p800_guard_combinations import has_implicit_replay_effect
    from ._p800_fp32_gelu import _is_kl3_device
    from ._p800_model_layernorm import _gelu_arguments
    if has_implicit_replay_effect(gm.graph):
        return None
    found = None
    devices = set()
    autocast_markers = _balanced_disabled_autocast(gm.graph)
    for n in gm.graph.nodes:
        value = _value(n)
        if isinstance(value, torch.Tensor) and value.device.type == 'cuda':
            devices.add(value.device)
        if n in autocast_markers or n.op not in ('call_function', 'call_method', 'call_module'):
            continue
        target = n.target
        if n.op == 'call_module' or n.is_impure() or torch.Tag.nondeterministic_seeded in getattr(target, 'tags', ()):
            return False
        name = getattr(target, '__name__', str(target))
        if name == 'embedding' and n.kwargs.get('max_norm',n.args[3] if len(n.args)>3 else None) is not None:
            return False
        if name == 'scaled_dot_product_attention' and n.kwargs.get('dropout_p',n.args[4] if len(n.args)>4 else 0.) != 0.:
            return False
        if 'dropout' in name:
            if n.kwargs.get('training', n.args[2] if len(n.args)>2 else True) is not False:
                return False
        elif any(s in name for s in ('rand', 'bernoulli', 'multinomial', 'normal_', 'manual_seed')):
            return False
        if n.op == 'call_function':
            module = getattr(target, '__module__', '') or ''
            if module == 'builtins' and name not in ('getattr','len','min','max','abs','round'):
                return False
            if not (module in ('_operator','operator','builtins','math') or module.startswith('torch')):
                return False
        args = _gelu_arguments(n)
        if args is None or args[1] != 'none':
            continue
        x = _value(args[0])
        if (isinstance(x,torch.Tensor) and x.device.type == 'cuda' and x.layout == torch.strided
                and x.dtype in (torch.float32, torch.float16, torch.bfloat16) and _is_kl3_device(x.device)
                and all(type(n) is int for n in (*x.shape,*x.stride())) and relevant_layout(x.shape,x.stride())):
            found = x.device
    if found is not None and len(devices) == 1 and not any(_calibration_writes(gm.graph, recognize_functional_allocations=True)):
        return found
    return None


def select_on_graph(call, gm, record):
    device = eligible_graph(gm)
    if not device:
        return call
    from torch.utils._pytree import tree_leaves, tree_map_only
    from ._p800_guard_combinations import check_input_aliases
    from ._p800_fp32_gelu import run_into, vendor_into
    from ._resource_benchmark import paired_end_to_end, raise_if_device_fault

    lock = Lock()
    selected = None

    # Return a plain callable. Dynamo unwraps a backend callable decorated with
    # wraps() if the original exposes _torchdynamo_orig_callable.
    def execute(*args):
        nonlocal selected
        if active_plan.get() is not None or torch.is_grad_enabled():
            return call(*args)
        if selected is not None:
            return selected(*args)
        with torch.cuda.device(device), lock:
            if torch.cuda.is_current_stream_capturing():
                return call(*args)
            if selected is not None:
                return selected(*args)
            observed = {}
            observe = scoped(call, (observed, None))
            expected = observe(*args)
            if observed:
                # Cold preparation can reach candidates that subsequently lose.
                observed.clear()
                expected = observe(*args)
            if not observed:
                selected = call
                return expected
            # Get an independent, ordinary invocation. Discovery can traverse
            # a different Python path or prepare nested selectors.
            expected = call(*args)
            reference = tree_map_only(torch.Tensor, lambda x: x.detach().clone(), expected)
            layouts = [tuple(t.stride()) if isinstance(t, torch.Tensor) and t.layout == torch.strided else None
                       for t in tree_leaves(expected)]
            incumbent = call
            choices = {}
            sites = []
            report = dict(sites=sites, rejected={}, layouts=[])
            record['exact_gelu_graph_selection'] = report
            for index, (key, normal) in enumerate(observed.items()):
                shape, stride = key
                sites.append(dict(shape=list(shape), stride=list(stride), normal=normal.__name__ if normal else 'mixed'))
                step = dict(site=index, selected='normal')
                report['layouts'].append(step)
                options = {'normal': incumbent}
                overrides = {}
                for label, other in (('vendor', vendor_into), ('vector', run_into)):
                    if other is normal:
                        continue
                    trial_choices = {**choices, key: other}
                    trial = scoped(call, (observed, trial_choices))
                    try:
                        actual = trial(*args)
                        torch.testing.assert_close(actual, reference, rtol=0., atol=0., equal_nan=True)
                        check_input_aliases(actual, expected, args)
                        for value, ref, stride in zip(tree_leaves(actual), tree_leaves(reference), layouts):
                            if stride is not None and value.stride() != stride:
                                raise ValueError('GELU route changed an output stride')
                            if stride is not None and ref.is_floating_point():
                                if torch.any((ref == 0) & (value.signbit() != ref.signbit())):
                                    raise ValueError('GELU route changed the sign of a zero output')
                    except (AssertionError, ValueError, RuntimeError) as error:
                        raise_if_device_fault(error)
                        report['rejected'][f'{index}:{label}'] = str(error)[:512]
                        continue
                    options[label], overrides[label] = trial, trial_choices
                if len(options) > 1:
                    times = paired_end_to_end(options, args, count=8, warmup=1, seed=719)
                    step['timings_us'] = times
                    winners = [name for name in overrides if all(
                        median(times[name][i::2]) < median(times['normal'][i::2]) for i in (0, 1))]
                    if winners:
                        winner = min(winners, key=lambda name: median(times[name]))
                        incumbent, choices = options[winner], overrides[winner]
                        step['selected'] = winner
            selected = incumbent
            report['selected'] = (report['layouts'][0]['selected'] if len(sites) == 1
                                  else 'per_layout' if choices else 'normal')
            return selected(*args)
    return execute
