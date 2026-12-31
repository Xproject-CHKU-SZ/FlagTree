"""Compose a separately pinned cooperative runner. Keep running releases immutable."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'dynamic'))
import build_dynamic

replace = build_dynamic.replace


def build(parent):
    files = build_dynamic.build(parent)
    # Precomputed embeddings may enter as [batch, tokens, channels].
    # Their middle axis varies in the same way as for rank-two IDs.
    files['shape_binding.py'] = replace(files['shape_binding.py'],
        'if t.ndim == 2 and t.dtype in', 'if t.ndim in (2, 3) and t.dtype in')
    for name in ('ft_runtime.py','ft_generated.py','ft_tiles.py'):
        files[name] = (HERE/name).read_text()
    files['model_search.py'] = replace(files['model_search.py'],
        '    def compile_graph(gm, examples):',
        '''    def compile_graph(gm, examples):
        from ft_runtime import delegate
        gm = delegate(gm, examples)''')
    proof = replace(files['tensor_entry.py'], '                before = self.counter()',
        '''                from ft_runtime import _current
                stats = _current.get().counts
                tuning = stats['calibration_submissions']
                before = self.counter()''')
    files['tensor_entry.py'] = replace(proof, '                delta = self.counter() - before',
        '''                measured = stats['calibration_submissions'] - tuning
                delta = self.counter() - before - measured
                assert measured >= 0 and delta >= 0
                frame['tuning'] = frame.get('tuning', 0) + measured''')
    src = replace(files['assess.py'], ' from task_compat import controls',
        ''' from task_compat import controls
 from ft_runtime import session
 from ft_generated import selection_scope
 tuning={}
 prof.pr32_count.argtypes=[]
 prof.pr32_count.restype=ctypes.c_uint64''')
    src = replace(src, '  with controls(stats):',
        '  with controls(stats), session(tuning, counter=prof.pr32_count), selection_scope():')
    src = replace(src, "  write('task-compat.json',stats)",
        """  write('flagtree-tuning.json',tuning)
  write('task-compat.json',stats)""")
    src = replace(src, "     write('shape-profile.json',dict(at=time.time(),entry=entry,boundaries=trial.boundaries))",
        """     write('flagtree-tuning.json',tuning)
     write('shape-profile.json',dict(at=time.time(),entry=entry,boundaries=trial.boundaries))""")
    src = replace(src, "  phase('full task')", """  phase('full task')
  starting_counts=dict(tuning['counters'])""")
    src = replace(src, "   write('f06-batches.json',dict(batches=proof.batches,graphs=proof.graphs,boundaries=boundaries,policy=policy))",
        """   tuning['task_counts']={k:v-starting_counts.get(k,0) for k,v in tuning['counters'].items()}
   tuning['task_submissions']=sum(v['inside'] for v in proof.batches)
   tuning['task_calibration']=sum(v.get('tuning',0) for v in proof.batches)
   write('flagtree-tuning.json',tuning)
   write('f06-batches.json',dict(batches=proof.batches,graphs=proof.graphs,boundaries=boundaries,policy=policy))""")
    files['assess.py'] = src
    for name, text in files.items():
        compile(text, name, 'exec')
    return files


def publish(parent, destination):
    files = build(parent)
    manifest = dict(files={n:hashlib.sha256(t.encode()).hexdigest() for n,t in files.items()},
                    wheel=build_dynamic.build_runner.build_search.WHEEL)
    files['runner.json'] = json.dumps(manifest, indent=2, sort_keys=True)+'\n'
    destination.mkdir(parents=True, exist_ok=True)
    for key, value in files.items():
        p = destination/key
        if p.exists():
            if p.read_text() != value:
                raise ValueError('Pinned file changed '+key)
        else:
            with p.open('x') as f:
                f.write(value)
    return manifest
