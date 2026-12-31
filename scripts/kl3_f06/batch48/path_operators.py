"""Synchronized operator probes for a *separate* replay of warmed task inputs."""
import sys
import time
from collections import Counter

# Keep dispatch, specialization and FX graphs unmodified. Report outermost calls,
# their CPU submission and their drain. Do not add this time to model latency.
_BUILTINS = frozenset((
    'linear', 'addmm', 'mm', 'bmm', 'matmul', 'gelu', 'silu', 'layer_norm',
    'native_layer_norm', 'softmax', 'sigmoid', 'scaled_dot_product_attention',
    '_scaled_dot_product_attention_math', 'conv2d', 'convolution', 'embedding',
    'cat', 'stack', 'contiguous', 'copy_', 'clone', 'add', 'mul', 'to',
    'index_select', 'masked_fill', 'where', 'sum', 'norm', 'mean', 'normalize',
))
_SCOPE = {
    ('row_fusion', 'affine'): 'row.writeback',
    ('row_fusion', 'direct_pair'): 'row.add_norm',
    ('joint_ft', 'project'): 'joint.writeback',
    ('vendor_projections', 'forward'): 'packed.projection',
    ('residual_rows', 'run_pair'): 'residual.norm',
    ('_p800_linear_sdk', 'run'): 'sdk.writeback',
    ('_p800_linear_sdk', 'linear'): 'sdk.linear',
    ('live_extent', 'linear'): 'live.writeback',
    ('live_extent', 'norm'): 'live.norm',
    ('ft_tiles', 'launch'): 'tile.projection',
}


class Operations:
    def __init__(self, sync):
        self.sync = sync
        self.events = []
        self.active = None
        self.names = {}

    def profile(self, frame, event, arg):
        if self.active is not None:
            f, c, name, shape, start = self.active
            if f is frame and ((c is None and event == 'return') or
                               (event in ('c_return', 'c_exception') and arg is c)):
                submitted = time.perf_counter_ns()
                self.sync()
                end = time.perf_counter_ns()
                self.events.append((name, shape, submitted-start, end-submitted))
                self.active = None
            return
        if event not in ('call', 'c_call'):
            return
        shape = ()
        if event == 'c_call':
            name = getattr(arg, '__name__', '')
            if name not in _BUILTINS:
                return
            module = getattr(arg, '__module__', '') or type(getattr(arg, '__self__', None)).__module__
            if not module.startswith('torch'):
                return
            name = 'torch.'+name
        else:
            code = frame.f_code
            if code not in self.names:
                fn = code.co_name
                module = frame.f_globals.get('__name__', '').rsplit('.', 1)[-1]
                name = _SCOPE.get((module, fn))
                if fn == '__call__' and module == '_ops':
                    name = 'aten'
                elif fn == 'run' and module in ('triton_heuristics', 'driver', 'jit', 'autotuner'):
                    name = 'triton'
                self.names[code] = name
            name = self.names[code]
            if not name:
                return
            local = frame.f_locals
            if name == 'aten':
                name = str(local.get('self'))
            if name == 'triton':
                name += '.'+str(getattr(getattr(local.get('self'), 'fn', None), '__name__', 'kernel'))
            if local.get('gelu') is True:
                name += '+gelu'
            shape = tuple(tuple(x.shape) for x in (local.get('x'), local.get('w')) if hasattr(x, 'shape'))
        self.sync()
        self.active = (frame, arg if event == 'c_call' else None, name, shape, time.perf_counter_ns())

    def run(self, invoke):
        if sys.getprofile() is not None:
            raise ValueError('A profiler is already installed')
        self.sync()
        try:
            sys.setprofile(self.profile)
            value = invoke()
        finally:
            sys.setprofile(None)
        self.sync()
        if self.active or not self.events:
            raise ValueError('No completed operator trace')
        return value


def sample_ids(rows):
    # Frequent full batches plus a different observed length per entry.
    chosen = []
    for entry in dict.fromkeys(row['entry'] for row in rows):
        shapes = Counter(tuple(r['shape']) for r in rows if r['entry'] == entry)
        main = shapes.most_common(1)[0][0]
        others = sorted(s for s in shapes if s != main and s[0] == main[0])
        picks = [main] + ([others[len(others)//2]] if others else [])
        for s in picks:
            indexes = [i for i, row in enumerate(rows) if row['entry'] == entry and tuple(row['shape']) == s]
            chosen.append(indexes[0])
    return chosen


def compare(y, z):
    import torch
    from torch.utils._pytree import tree_flatten
    va, spec = tree_flatten(y)
    vb, other = tree_flatten(z)
    return spec == other and all(
        torch.is_tensor(b) and a.dtype == b.dtype and a.shape == b.shape and torch.equal(a, b)
        if torch.is_tensor(a) else a == b for a, b in zip(va, vb))


def series(entry, digest, shape, calls, sink, write):
    import torch
    refs = {label: call() for label, call in calls.items()}
    for sweep in range(4):
        for name in (list(calls) if sweep % 2 == 0 else list(calls)[::-1]):
            op = Operations(torch.cuda.synchronize)
            y = op.run(calls[name])
            sink.append(dict(entry=entry, digest=digest, shape=shape, route=name, sweep=sweep,
                             equal=compare(y, refs[name]), events=op.events))
        write('operator-traces.json', sink)
    from row_capture import capture
    capture(entry,digest,shape,calls,refs,write)


def diagnose(task, plans, selected):
    from bucket_policy import executed
    from length_runner import fingerprint
    samples = []
    inputs = {(e, shape): v for e, shape, (_, v) in task.warm_inputs}
    for i in sample_ids(task.trace):
        r = task.trace[i]
        entry, shape = r['entry'], r['shape']
        v = inputs[entry, tuple(shape)]
        if fingerprint(entry, v) != r['digest']:
            raise ValueError('Sample was not retained from the actual stream')
        routes = dict.fromkeys(['eager', selected[r['group']]] + [p.get(r['group'], 'eager') for p in plans.values()])
        def invoke(route):
            out, ev = task.bank.run(entry, v, route)
            if ev['route'] != route or ev['builds'] or ev['tuning'] or not executed(ev):
                raise ValueError('Diagnostic binding changed')
            return out
        series(entry, r['digest'], shape,
               {route: lambda name=route: invoke(name) for route in routes}, samples, task.write)
