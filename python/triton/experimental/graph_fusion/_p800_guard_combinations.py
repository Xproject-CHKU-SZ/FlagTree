"""Reuse validated guarded forwards for bounded, complete-model schedule comparisons."""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from inspect import Parameter, signature
from math import prod


_search = ContextVar('f06_subgraph_search', default=None)
_overrides = ContextVar('f06_selected_guard_schedules', default=None)


def has_cuda_autocast(graph, *, ignore_disabled=False):
    import torch
    disabled = ()
    if ignore_disabled:
        from ._p800_gelu_plan import _balanced_disabled_autocast
        disabled = _balanced_disabled_autocast(graph)
    return torch.is_autocast_enabled('cuda') or any(
        n not in disabled and n.op == 'call_function' and getattr(n.target, '__name__', None) in
        ('_enter_autocast', '_exit_autocast', 'wrap_with_autocast') for n in graph.nodes)


@lru_cache(maxsize=128)
def _inplace_position(target):
    try:
        positional = [p.name for p in signature(target).parameters.values()
                      if p.kind in (Parameter.POSITIONAL_ONLY, Parameter.POSITIONAL_OR_KEYWORD)]
        return positional.index('inplace') if 'inplace' in positional else None
    except (TypeError, ValueError):
        return None


def _deterministic_dropout(node):
    # ATen's seeded tag covers stochastic and deterministic dropout alike.
    # Only bypass it for the non-mutating overloads with static arguments.
    import torch
    import torch.nn.functional as F
    if node.op != 'call_function' or node.target not in (
            F.dropout, torch.dropout, torch.ops.aten.dropout.default):
        return False
    functional = node.target is F.dropout
    names = ('input', 'p', 'training', 'inplace') if functional else (
        'input', 'p', 'train')
    from ._patterns import _bind
    defaults = {'p': .5, 'training': True, 'inplace': False} if functional else None
    args = _bind(node, names, defaults)
    if args is None:
        return False
    p, train = args['p'], args['training' if functional else 'train']
    return (args.get('inplace', False) is False and type(train) is bool
            and type(p) in (int, float) and 0 <= p <= 1 and (not train or p in (0, 1)))


def has_implicit_replay_effect(graph):
    """Identify effects hidden behind functional FX nodes before timing a graph repeatedly."""
    import torch
    import torch.nn.functional as F
    for node in graph.nodes:
        if node.op not in ('call_function', 'call_method'):
            continue
        target = node.target
        name = getattr(target, '__name__', str(target)).split('.')[0]
        def arg(key, index, default=None):
            return node.kwargs.get(key, node.args[index] if len(node.args) > index else default)

        if name in ('batch_norm', 'native_batch_norm', 'instance_norm'):
            batch = name != 'instance_norm'
            # F puts its running stats before weight/bias. ATen puts them after.
            stats = (1, 2) if target in (F.batch_norm, F.instance_norm) else (3, 4)
            if (arg('training' if batch else 'use_input_stats', 5, not batch) is not False
                    and (arg('running_mean', stats[0]) is not None or arg('running_var', stats[1]) is not None)):
                return True
        if target in (F.fractional_max_pool2d, F.fractional_max_pool3d,
                      F.fractional_max_pool2d_with_indices, F.fractional_max_pool3d_with_indices):
            if arg('_random_samples', 5) is None:
                return True
        if target in (F.embedding, F.embedding_bag) and arg('max_norm', 3) is not None:
            return True
        if name == 'scaled_dot_product_attention' and arg('dropout_p', 4, 0.) != 0.:
            return True
        if target is F.multi_head_attention_forward and arg('training', 13, True) is not False and arg('dropout_p', 10) != 0.:
            return True
        if 'dropout' in name and arg('training', 2, True) is not False and not _deterministic_dropout(node):
            return True
        if name == 'rrelu' and arg('training', 3, False) is not False:
            return True
        if name in ('set_state', 'seed', 'manual_seed', 'record_stream', 'backward', 'retain_grad'):
            return True
        if node.op == 'call_function' and getattr(target, '__module__', '') == F.__name__:
            position = _inplace_position(target)
            if position is not None and arg('inplace', position, False) is not False:
                return True
    return False


def uses_randomness(graph):
    import torch
    for node in graph.nodes:
        if node.op in ('call_method', 'call_function'):
            if _deterministic_dropout(node):
                continue
            if torch.Tag.nondeterministic_seeded in getattr(node.target, 'tags', ()):
                return True
            name = getattr(node.target, '__name__', node.target)
            if name in ('rand', 'randn', 'randint', 'rand_like', 'randn_like', 'randperm',
                        'bernoulli', 'multinomial', 'normal', 'random_', 'uniform_', 'normal_'):
                return True
            if name == 'dropout' and node.kwargs.get('training', node.args[2] if len(node.args) > 2 else True) is not False:
                return True
    return False


def check_input_aliases(actual, reference, args):
    import torch
    from torch.utils._pytree import tree_leaves
    inputs = [x for x in tree_leaves(args) if isinstance(x, torch.Tensor) and x.layout == torch.strided]
    for left, right in zip(tree_leaves(actual), tree_leaves(reference), strict=True):
        if isinstance(right, torch.Tensor) and right.layout == torch.strided:
            if any(torch._C._is_alias_of(left, x) != torch._C._is_alias_of(right, x) for x in inputs):
                raise ValueError('guarded output changed its storage relationship with an input')


class Guard:
    def __init__(self, record):
        self.record = record

    def observe(self, valid, winner):
        search = _search.get()
        if search is not None and {'auto', 'global'} <= valid.keys():
            if valid['auto'] is not valid['global']:
                search.available[self] = (valid['auto'], valid['global'], valid[winner])

    def override(self):
        overrides = _overrides.get()
        return overrides.get(self) if overrides is not None else None


class _GuardSearch:
    def __init__(self):
        self.available = {}
        self.supported = True

    def variants(self, call, name, preparation):
        if not self.supported or len(self.available) < 2:
            return {}
        work = {guard: sum(prod(row['shape']) * row['count'] for row in guard.record['geometry'])
                for guard in self.available}
        levels = sorted(set(work.values()))
        if len(levels) < 2:
            return {}
        split = levels[(len(levels) - 1) // 2]
        variants = {}
        seen = {tuple(id(fns[2]) for fns in self.available.values()): name}
        for first, second in (('auto', 'global'), ('global', 'auto')):
            route = f'{name}__small_{first}_large_{second}'
            funcs, guards = {}, []
            for guard, fns in self.available.items():
                schedule = first if work[guard] <= split else second
                funcs[guard] = fns[0 if schedule == 'auto' else 1]
                guards.append(dict(geometry=guard.record['geometry'], input_elements=work[guard], schedule=schedule,
                                   measured_us=guard.record['median_us'][schedule]))
            key = tuple(id(fn) for fn in funcs.values())
            item = preparation[route] = dict(parent=name, guards=guards, split_input_elements=split)
            if key in seen:
                item.update(state='same_compiled_path', alias=seen[key])
                continue
            seen[key] = route

            def run(*args, overrides=funcs, **kwargs):
                token = _overrides.set(overrides)
                try:
                    return call(*args, **kwargs)
                finally:
                    _overrides.reset(token)

            run._f06_guard_selection = [(guard.record, value['schedule'])
                                        for guard, value in zip(funcs, guards, strict=True)]
            item['state'] = 'prepared'
            variants[route] = run
        return variants


def begin_guard_attempt():
    search = _search.get()
    if search is not None:
        search.available.clear()
        search.supported = True


def exclude_guard_combinations():
    search = _search.get()
    if search is not None:
        search.supported = False


@contextmanager
def collect_guards():
    search = _GuardSearch()
    token = _search.set(search)
    try:
        yield search
    finally:
        _search.reset(token)
