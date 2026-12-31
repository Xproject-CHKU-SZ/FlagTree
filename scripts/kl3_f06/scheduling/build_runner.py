"""Extend the immutable search release without changing prior queue hashes."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'search'))
import build_search


def build(parent):
    result = build_search.build(parent)
    replace = build_search.replace
    search = replace(result['model_search.py'], "    specs = list(candidate_specs(model['dtype'], plans, ind))",
                     """    from task_compat import policies
    specs = policies(list(candidate_specs(model['dtype'], plans, ind)))""")
    result['model_search.py'] = search
    source = result['assess.py']
    # Scope covers actual calibration, timed calls and evaluation. Only
    # operators demonstrated to require a boundary use the opt-in mode.
    start = source.index(' initial=dict(rec)')
    end = source.index(" print(json.dumps(dict(case=m['case']", start)
    import textwrap
    section = """ from task_compat import controls
 stats={}
 rec['retest']=stats
 try:
  with controls(stats):
""" + textwrap.indent(source[start:end], '  ') + """ finally:
  write('task-compat.json',stats)
"""
    source = source[:start] + section + source[end:]
    source = replace(source, "    if counters['batches']%8==1:", """    if entry!='public':
     proof.batches[-1]['completed_at']=time.time()
     proof.batches[-1]['graphs_compiled']=len(proof.graphs)
    if counters['batches']%8==1:""")
    result['assess.py'] = source
    result['task_compat.py'] = (HERE / 'task_compat.py').read_text()
    for name, src in result.items():
        compile(src, name, 'exec')
    return result


def publish(parent, destination):
    files = build(parent)
    manifest = {name: hashlib.sha256(src.encode()).hexdigest() for name, src in files.items()}
    files['runner.json'] = json.dumps(dict(files=manifest, wheel=build_search.WHEEL), indent=2, sort_keys=True) + '\n'
    destination.mkdir(parents=True, exist_ok=True)
    for name, src in files.items():
        output = destination / name
        if output.exists():
            if output.read_bytes() != src.encode():
                raise ValueError('Runner collision: ' + name)
        else:
            with output.open('x') as handle:
                handle.write(src)
    return manifest


if __name__ == '__main__':
    print(publish(Path(sys.argv[1]), Path(sys.argv[2])))
