"""Assemble the length-aware production policy, using the existing pinned v26 model and profiler."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'cost_aware'))
import build_cost


def build(parent):
    files = build_cost.build(parent, delegate=True)
    for name in ('bucket_policy', 'length_runner', 'shape_routes', 'attention_mask',
                 'residual_rows', 'row_kernel', 'metadata_shapes'):
        files[name+'.py'] = (HERE/(name+'.py')).read_text()
    # Retain the independently measured native graph and compare it with the
    # same graph after contracting through FlagTree. Generated kernels always
    # use the FlagTree tuner, whichever whole-model route is measured.
    search = build_cost.replace(files['model_search.py'], "    protected = policy == 'inductor_row_boundary'",
        """    contracts = policy.startswith('ft/')
    if contracts:
        policy = policy[3:]
    protected = policy == 'inductor_row_boundary'""")
    search = build_cost.replace(search, '        gm = delegate(gm, examples)',
                                '        if contracts:\n            gm = delegate(gm, examples)')
    files['model_search.py'] = search
    src = files['assess.py']
    start = src.index(' def evaluate(trial):')
    end = src.index("if __name__=='__main__'")
    files['assess.py'] = src[:start] + """ from length_runner import run
 run(m,job,env,data,prof,out,config,rec,write,phase,check)
 check()
 phase('done')
""" + src[end:]
    for name, code in files.items():
        compile(code, name, 'exec')
    return files
