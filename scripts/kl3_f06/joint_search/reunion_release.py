"""Build the joint runner separately from any deployed or archived runner."""
import ast
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(parent):
    import build_joint
    src = build_joint.build_hybrid_experiment(parent)
    replace = build_joint.build_length.build_cost.replace

    def edit(file, old, new):
        src[file] = replace(src[file], old, new)

    # v26 has static compile_model. Reuse the exact 14 Dec shape normalizer
    # and its validation, without importing a second set of custom ops.
    patch = (HERE/'bucket14.patch').read_text().splitlines()
    start = patch.index('+class _MaskedSequence(torch.nn.Module):')
    end = next(i for i in range(start, len(patch)) if patch[i].startswith(' def compile_model('))
    if not all(t.startswith('+') for t in patch[start:end]):
        raise ValueError('Archived mask implementation changed')
    src['masked14.py'] = 'import torch\n' + '\n'.join(t[1:] for t in patch[start:end]) + '\n'
    for name in ('reunion', 'reunion_routes', 'reunion_timing', 'lt_plan', 'lt_resources', 'bucket_entry'):
        src[name+'.py'] = (HERE/(name+'.py')).read_text()
    # Retain the original factories for standalone historical runners. Only
    # this entry point owns a plan_scope for the entire measured task.
    edit('joint_ft.py', 'from functools import lru_cache', 'from lt_resources import joint_descriptor as _descriptor')
    edit('joint_ft.py', '''@lru_cache(maxsize=64)
def _descriptor(device, stream, m, k, n, gelu):
    from triton.experimental.graph_fusion._p800_linear_sdk import _Plan, _GELU_BIAS, _BIAS
    return _Plan(m, k, n, _GELU_BIAS if gelu else _BIAS)


''', '')
    edit('live_extent.py', 'from functools import lru_cache\nfrom threading import local',
         'from lt_resources import extent_descriptor as descriptor')
    edit('live_extent.py', 'import _Plan, _Unsupported, _BIAS, _GELU_BIAS, _library',
         'import _Unsupported, _library')
    edit('live_extent.py', '''_thread=local()


def descriptor(device,stream,m,k,n,gelu):
    # A mutable bias pointer may be set only on this thread and stream.
    if not hasattr(_thread,'get'):
        @lru_cache(maxsize=64)
        def create(device,stream,m,k,n,gelu):
            return _Plan(m,k,n,_GELU_BIAS if gelu else _BIAS)
        _thread.get=create
    return _thread.get(device,stream,m,k,n,gelu)
''', '')
    edit('bucket_entry.py', '        from triton.experimental.graph_fusion._model import compile_model',
         '        from functools import partial\n        compile_model = partial(self.compile, entry)')
    edit('bucket_entry.py', '        setattr(outer.model, method, invoke)\n        return getattr(outer, entry)',
         '        return method, invoke')
    edit('assess.py', ' from legacy_runner import execute', ' from reunion import execute')
    edit('assess.py', "  mod=sys.modules.get('flag_gems')", """  if any(n.partition('.')[0] in ('agent_ops','agent_kernels','flag_gems_agent') for n in sys.modules):
   raise RuntimeError('External operator provider loaded')
  mod=sys.modules.get('flag_gems')""")
    edit('shape_routes.py', '            funcs, proof, metrics = self.prepare(entry, route)',
         """            if route in ('bucket14', 'bucket14-sums', 'bucket14-accumulate'):
                return self.bucket(entry, method, event, *args, **kwargs)
            funcs, proof, metrics = self.prepare(entry, route)""")
    # The launch interposer is off while selecting, warming and measuring.
    # Count only in a separate full-stream replay of the confirmed policy.
    edit('shape_routes.py', '            self.prof.pr32_begin()',
         '            recording = getattr(self, "recording", False)\n            if recording:\n                self.prof.pr32_begin()')
    edit('shape_routes.py', '                self.prof.pr32_end(values, sample)',
         '                if recording:\n                    self.prof.pr32_end(values, sample)')
    edit('shape_routes.py', '        event.update(submits=list(values),',
         '        event.update(instrumented=recording, submits=list(values),')
    edit('bucket_policy.py', 'def group(entry, shape):',
         'from contextvars import ContextVar\nactual = ContextVar("actual", default=False)\n\n\ndef group(entry, shape):')
    edit('bucket_policy.py', '        n = 32 * ((n + 31) // 32)',
         '        if not actual.get():\n            n = 32 * ((n + 31) // 32)')
    edit('length_runner.py', '            if i % 2 == 0:\n                base, v = self.bank.run(entry, values)',
         '''            vendor_first = (i % 2 == 0) != getattr(self, "reverse_pairs", False)
            if vendor_first:
                base, v = self.bank.run(entry, values)''')
    edit('length_runner.py', '            if i % 2:\n                base, v = self.bank.run(entry, values)',
         '''            if not vendor_first:
                base, v = self.bank.run(entry, values)''')
    edit('bucket_policy.py', "    if 'legacy' in row:", """    if route in ('bucket14', 'bucket14-sums', 'bucket14-accumulate'):
        if (route != 'bucket14') != bool(row.get('sum_frames')):
            return False
        return (row.get('applied') == route and row.get('calls', 0) > 0
                and row['graph_count'] > 0 and row.get('bucket') and row['inside'] >= 0)
    if 'legacy' in row:""")
    edit('joint_searcher.py', '    visit(space.seeds())', '''    from reunion_routes import anchors
    # Reserve the original exploration budget in addition to protected cuts.
    seeds = list(dict.fromkeys([*space.seeds(), *anchors(space)]))
    budget += len(seeds) - len(space.seeds())
    visit(seeds)''')
    edit('joint_cuts.py', '        for mask in self.proposals(order[0]):',
         """        packed = self.original.families.get('parallel', 0)
        if packed and self.borrow:
            evaluate(packed | self.borrow)
            limit += len(extra)
        for mask in self.proposals(order[0]):""")
    edit('ft_runtime.py', '        before = self.counter()', """        self.counts['calibration_windows'] += 1
        before = self.counter()""")
    # Make the per-graph selector's alternatives visible to the complete
    # task even when they lost its short-request microbenchmark.
    edit('legacy_routes.py', '    if not calls:\n        return None',
         "    report['qualified'] = list(calls)\n    if not calls:\n        return None")
    for name, code in src.items():
        tree = ast.parse(code, name)
        compile(tree, name, 'exec')
        for node in ast.walk(tree):
            imports = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                       [node.module or ''] if isinstance(node, ast.ImportFrom) else [])
            if any(x.split('.')[0] in {'agent_ops','agent_kernels','flag_gems_agent','flag_gems'} for x in imports):
                raise ValueError('Forbidden operator provider in '+name)
    return src
