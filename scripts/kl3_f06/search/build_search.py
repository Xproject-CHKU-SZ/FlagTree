"""Generate an independent accuracy-first runner from the byte-pinned v26 files."""
import argparse
import hashlib
import json
from pathlib import Path
import textwrap

BASE = Path(__file__).resolve().parent
WHEEL = '5e86ca59d3a374645f8c33b9b50d0b6d834b6e27cbd5fe4342f16a5ee6669b80'
SUPPORT = ('model_policy.py', 'source_plans.py', 'precision_gate.py', 'model_search.py')


def replace(src, old, new):
    if src.count(old) != 1:
        raise ValueError('Source drift at ' + old[:60])
    return src.replace(old, new)


def span(src, left, right, new):
    first = src.index(left)
    last = src.index(right, first)
    return src[:first] + new + src[last:]


def probe(src):
    # Keep the reference, native template, original processor and loader.
    # Selection is deferred until the actual instrumented task is bindable.
    src = replace(src, 'import native_inductor_default, observe_entries, select_segmented',
                  'import native_inductor_default, observe_entries')
    src = span(src, "        except ValueError:\n            state['failure_kind']='fp32_reference_unsupported'",
               "    phase('a100_public_protocol')",
               """        except ValueError as exc:
            from model_policy import reject_or_raise
            reject_or_raise(exc)
            state['candidate_search_reference']=dict(kind='unverified', reason=str(exc)[:300])
    else:
        state['candidate_search_reference']=dict(kind='unverified')
""")
    src = span(src, '    if segmented:\n        routes = {}', 'except BaseException:\n    raise',
               """    if execution_mode != 'inductor':
        raise ValueError('F06 Inductor required')
    state['candidate_selection_policy'] = 'xbench_95pct_task_binding'
    save()
""")
    src = span(src, '    local_source_options={}', '    from sdpa_layout_compat import (install_p800_flash_fake_layout', '')
    return src


def assess(src):
    src = replace(src, 'import os,sys,json,', 'import functools,shutil,os,sys,json,')
    src = replace(src, " s=data['state'];a=data['adapter'];inputs=data['inputs'];roots=data['roots']",
                  """ s=data['state'];inputs=data['inputs']
 import model_search
 from model_policy import eligible, official_score
 prof=ctypes.CDLL(None)
 prof.pr32_begin.argtypes=[];prof.pr32_begin.restype=None
 prof.pr32_end.argtypes=[ctypes.POINTER(ctypes.c_uint64),ctypes.c_char_p];prof.pr32_end.restype=None
 def evaluate(trial):
 a=trial.adapter
 roots=trial.roots
 data.update(selected=trial.call,selected_route='inductor')
 rec.update(precision_plan=trial.plan,calibration=trial.notes)
 s['actual_parameter_dtypes']=dict(collections.Counter(str(p.dtype) for r in roots for p in r.parameters()))
 data['save']()""")
    src = span(src, ' prof=ctypes.CDLL(None)\n prof.pr32_begin.argtypes=[];prof.pr32_begin.restype=None\n prof.pr32_end.argtypes=[ctypes.POINTER(ctypes.c_uint64),ctypes.c_char_p];prof.pr32_end.restype=None\n from tensor_entry',
               ' calls={}', ' proof=trial.proof\n')
    src = replace(src, " with torch.no_grad():y=measured('public',chosen)(inputs)",
                  " trial.checking=True\n with torch.no_grad():y=measured('public',chosen)(inputs)")
    src = span(src, " data['validate_model'](name,y", " rec['public_contract']",
               """ diag=trial.verify(y)
 if not eligible(diag):raise ValueError('Selected forward output contract changed')
""")
    src = span(src, ' import segmented_execution as seg\n from task_paths import selected_task_backend',
               ' rec.update(calls=calls,task_entries=', """ adapter=copy.copy(a)
 towers=trial.towers
 boundaries=trial.boundaries
 bound={entry:functools.partial(trial.invoke,entry) for entry in trial.bindings}
 rec['capture_boundary']='reuse of the validated and timed task binding'
 write('capture-boundary.json',dict(model=m['model'],boundary=rec['capture_boundary']))
 for entry,fn in bound.items():
  setattr(adapter,entry,measured(entry,fn))
""")
    src = span(src, " data['validate_model']('task_'+name", " rec['bound_contract']",
               """ bound_diag=trial.verify(bound_y)
 if not eligible(bound_diag):raise ValueError('Bound output contract changed')
 trial.checking=False
 trial.task=True
""")
    src = replace(src, " phase('done')", """ if res.get('backend')=='mteb' and res.get('mteb')!=m['mteb']:
  raise ValueError('Wrong task harness revision')
 rec['score']['scope']='legacy absolute-distance diagnostic'
 if any(row['failed'] for row in proof.batches):
  raise RuntimeError('Failed P800 submissions during scoring')
 return res""")
    start = src.index(' def evaluate(trial):')
    end = src.index(" print(json.dumps(dict(case=m['case']")
    body = src[src.index(' a=trial.adapter', start):end]
    # A measured winner can still miss the independent A100 threshold or lose
    # launch coverage later. Keep its results, exclude it, and search again.
    src = src[:start] + ' def evaluate(trial):\n' + textwrap.indent(body, ' ') + """
 initial=dict(rec)
 excluded=[]
 prior_order=None
 while True:
  rec.clear()
  rec.update(initial)
  phase('rank executable bindings')
  with torch.no_grad():
   trial,cache,expected=model_search.pick(data,m,job,env,prof,out,write,excluded,prior_order)
  prior_order=s['segmented_execution']['public_selection'].get('order')
  try:
   result=evaluate(trial)
  except Exception:
   cache.invalidate()
   raise
  rec['xbench']=official_score(result.get('main_score'),m['a100'])
  rec['xbench']['criterion']='same-batch x-bench A100 score_flag_gems_off * 0.95 inclusive'
  decision=model_search.decision(cache,trial,expected,rec,result,out)
  if decision:
   rec['model_policy']=decision
   rec['cache_status']='pending independent P800 post-check and release'
   phase('done')
   cache.save(decision)
   break
  cache.invalidate()
  if rec['xbench']['passed'] is None or not rec['matches_archived_input'] or not expected:
   rec['cache_status']='incomplete evidence'
   phase('done')
   break
  if rec['xbench']['passed'] and rec['dispatched']:
   rec['cache_status']='unverified dataset or task shape'
   phase('done')
   break
  # Save rejected task evidence without altering any old job or its cache.
  phase('rejected task')
  excluded.append(trial.plan['id'])
  for filename in ('execution','precision-search','selection','public','public-comparison',
                   'bound-public','dispatch','eval','f06-batches','capture-boundary'):
   shutil.copyfile(out/(filename+'.json'),out/('rejected-%02d-%s.json'%(len(excluded),filename)))
  del trial
""" + src[end:]
    return src


def build(parent):
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    previous = json.loads((BASE.parent / 'inputs.json').read_bytes())['patched']
    files = {}
    for name, expected in previous.items():
        if name == '_model_inductor.py':
            continue
        raw = (parent / name).read_bytes()
        if sha(raw) != expected:
            raise ValueError('Wrong pinned runner: ' + name)
        files[name] = raw.decode()
    for name in SUPPORT:
        files[name] = (BASE / name).read_text()
    files['rope_alias.py'] = (BASE.parent / 'verified20/rope_alias.py').read_text()
    files['model_probe.py'] = probe(files['model_probe.py'])
    files['assess.py'] = assess(files['assess.py'])
    # Do not install old per-model selection overrides in this runner.
    files['segmented_execution.py'] = files['segmented_execution.py'].split('\ndef select_segmented(')[0]
    files['tensor_entry.py'] = span(files['tensor_entry.py'], 'def begin_task(', 'def graph_limit(', '')
    for name, src in files.items():
        compile(src, name, 'exec')
    return files


def materialize(parent, dest):
    files = build(parent)
    dest.mkdir(exist_ok=True, parents=True)
    hashes = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in files.items()}
    manifest = dict(wheel=WHEEL, files=hashes)
    files['runner.json'] = json.dumps(manifest, indent=2, sort_keys=True) + '\n'
    for name, text in files.items():
        path = dest / name
        if path.exists():
            if path.read_text() != text:
                raise ValueError('Conflicting artifact ' + name)
        else:
            with path.open('x') as f:
                f.write(text)
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('parent', type=Path)
    parser.add_argument('dest', type=Path)
    options = parser.parse_args()
    print(json.dumps(materialize(options.parent, options.dest), indent=2))
