"""Create a separate runner from the pinned build5 v26 inputs."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scheduling'))
import build_runner

replace = build_runner.build_search.replace
span = build_runner.build_search.span


def build(parent):
    files = build_runner.build(parent)
    files['shape_binding.py'] = (HERE / 'shape_binding.py').read_text()
    files['tensor_entry.py'] = span(files['tensor_entry.py'], 'def graph_limit(',
                                    '    if not any(type(m).__module__', '''
def bind(adapter, entry, backend, record):
    from shape_binding import make_binding
    invoke, module = make_binding(adapter, entry, backend, record, tensor_root)
''')
    # Preserve the native attention operation without a graph break and a
    # static Dynamo resume frame for each distinct target length.
    prefix, found, tail = files['tensor_entry.py'].partition('    # The installed composite SDPA')
    assert found and tail.strip().endswith('return run')
    prefix, found, _ = prefix.partition('    if not any(type(m).__module__')
    assert found
    files['tensor_entry.py'] = prefix + '''    from vendor_sdpa import bind_attention
    return bind_attention(invoke, record[entry])
'''
    files['vendor_sdpa.py'] = (HERE / 'vendor_sdpa.py').read_text()
    search = files['model_search.py']
    search = replace(search, 'from tensor_entry import Evidence, bind, graph_limit',
                     'from tensor_entry import Evidence, bind')
    search = span(search, '            # Account for one calibration', '    def invoke(self, entry,',
                  '''            self.bindings[entry] = bind(adapter, entry, graph, self.boundaries)

''')
    search = replace(search, '    torch._dynamo.reset_code_caches()\n', '')
    search = replace(search, 'tolerance, plan_count):', 'tolerance):')
    search = replace(search, 'expected, tolerance, len(specs))', 'expected, tolerance)')
    search = replace(search, "        trial.samples = {k: x[2] for k, x in ctx.items()}",
                     """        audit.setdefault('binding_stats', {})[spec['id']] = trial.boundaries
        trial.samples = {k: x[2] for k, x in ctx.items()}""")
    files['model_search.py'] = search
    # Never start an exact-geometry GEMM search for a variable-size task.
    # Retain both compiled implementations for every source precision plan.
    compat = files['task_compat.py']
    compat = replace(compat, "    if mode() != 'bounded_tuning':\n        return specifications\n", '')
    compat = replace(compat, "        if name == 'bounded_tuning':", "        if name in ('bounded_tuning', 'standard', 'attention'):")
    files['task_compat.py'] = compat
    files['model_policy.py'] = replace(files['model_policy.py'],
        "    if not isinstance(exc, (ValueError, AssertionError, BackendCompilerFailed, Unsupported)):",
        """    # Only after walking the cause chain for device errors. This is
    # a candidate's subgraph oracle, not failure of a selected task.
    if type(exc) is RuntimeError and str(exc).startswith('No whole-graph candidate passed FP32 validation:'):
        return
    if not isinstance(exc, (ValueError, AssertionError, BackendCompilerFailed, Unsupported)):""")
    # Retain current counters even on a hard trial timeout. The original
    # execution and device proof are still produced by the unchanged guard.
    files['assess.py'] = replace(files['assess.py'], "    if counters['batches']%8==1:",
        """    if counters['batches']%8==1:
     write('shape-profile.json',dict(at=time.time(),entry=entry,boundaries=trial.boundaries))""")
    for name, src in files.items():
        compile(src, name, 'exec')
    return files


def publish(parent, dest):
    files = build(parent)
    manifest = dict(files={k: hashlib.sha256(v.encode()).hexdigest() for k, v in files.items()},
                    wheel=build_runner.build_search.WHEEL)
    files['runner.json'] = json.dumps(manifest, sort_keys=True, indent=2) + '\n'
    dest.mkdir(exist_ok=True, parents=True)
    for k, text in files.items():
        if (dest / k).exists():
            if (dest / k).read_text() != text:
                raise ValueError("Release collision " + k)
        else:
            with (dest / k).open('x') as fd:
                fd.write(text)
    return manifest
