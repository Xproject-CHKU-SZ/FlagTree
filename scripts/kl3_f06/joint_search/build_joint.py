"""Build the joint search runner. Keep previous isolated releases reproducible."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'length_search'))
import build_length

def build_graph(parent):
    files=build_length.build(parent)
    extend_tuner(files)
    # Keep the original binary check for all compiler-verification tasks.
    replace=build_length.build_cost.replace
    files['model_policy.py']=replace(files['model_policy.py'],
        'def sealed(folder):','def sealed(folder, *, require_binary=True):')
    files['model_policy.py']=replace(files['model_policy.py'],
        "or done['binary_count'] < 1","or done['binary_count'] < int(require_binary)")
    for name in ('vendor_projections','joint_graph','joint_ft','joint_searcher','joint_runner','whole_controls'):
        files[name+'.py']=(HERE/(name+'.py')).read_text()
    files['assess.py']=build_length.build_cost.replace(files['assess.py'],
        ' run(m,job,env,data,prof,out,config,rec,write,phase,check)',
        ' from joint_runner import execute\n run(m,job,env,data,prof,out,config,rec,write,phase,check,strategy=execute)')
    for name,text in files.items():
        compile(text,name,'exec')
    return files


def build_diagnostic(parent):
    files=build_graph(parent)
    files['joint_call_cost.py']=(HERE/'joint_call_cost.py').read_text()
    files['assess.py']=build_length.build_cost.replace(files['assess.py'],
        ' from joint_runner import execute',' from joint_call_cost import execute')
    for name,src in files.items():
        compile(src,name,'exec')
    return files


def build_cuts(parent):
    files=build_graph(parent)
    files['joint_cuts.py']=(HERE/'joint_cuts.py').read_text()
    files['joint_searcher.py']=build_length.build_cost.replace(files['joint_searcher.py'],
        '    program_type=Program\n','    from joint_cuts import CutProgram as program_type\n')
    for name,text in files.items():
        compile(text,name,'exec')
    return files


def build_recovery(parent):
    files=build_cuts(parent)
    files['schedule_competition.py']=(HERE/'schedule_competition.py').read_text()
    files['assess.py']=build_length.build_cost.replace(files['assess.py'],
        ' from joint_runner import execute',' from schedule_competition import execute')
    for name,text in files.items():
        compile(text,name,'exec')
    return files


def build_dynamic_experiment(parent):
    files=build_recovery(parent)
    replace=build_length.build_cost.replace
    for name in ('live_extent','row_fusion'):
        files[name+'.py']=(HERE/(name+'.py')).read_text()
    files['schedule_competition.py']=replace(files['schedule_competition.py'],
        'USE_DYNAMIC_ROWS=False','USE_DYNAMIC_ROWS=True')
    # Keep this typed writeback separate from the published product ABI.
    src=files['ft_tiles.py']
    src=replace(src,'WITH_BIAS: tl.constexpr,','WITH_BIAS: tl.constexpr, ROUND_MM: tl.constexpr,')
    src=replace(src,'    if WITH_BIAS:', '''    if ROUND_MM:
        acc = acc.to(tl.float16).to(tl.float32)
    if WITH_BIAS:''')
    src=replace(src,'*, family_grid=False):','*, family_grid=False, round_mm=False):')
    src=replace(src,'WITH_BIAS=bias is not None, **config)','WITH_BIAS=bias is not None, ROUND_MM=round_mm, **config)')
    files['ft_tiles.py']=src
    files['ft_runtime.py']=replace(files['ft_runtime.py'],
        '    configs = [triton.Config(dict(ORIGINAL=True)), *menu]',
        '''    configs = menu if getattr(request,'fusion_only',False) else [triton.Config(dict(ORIGINAL=True)), *menu]
    if len(configs)==1:
        config=configs[0].all_kwargs()
        times=timed(lambda:request.apply(config),(.5,.2,.8))
        if not math.isfinite(times[0]):
            raise ValueError("FlagTree returned no usable kernel timing")
        report.update(winner=config,tried=1)
        return config,request.out.clone()''')
    for name,text in files.items():
        compile(text,name,'exec')
    return files


def build_hybrid_experiment(parent):
    files=build_dynamic_experiment(parent)
    replace=build_length.build_cost.replace
    for name in ('legacy_routes','legacy_runner'):
        files[name+'.py']=(HERE/(name+'.py')).read_text()
    files['assess.py']=replace(files['assess.py'],
        ' from schedule_competition import execute',' from legacy_runner import execute')
    # The legacy backend may return several real device subgraphs. Preserve the
    # actual per-graph counters before the batch profiler clears its frame.
    files['shape_routes.py']=replace(files['shape_routes.py'],
        "                event['calls'] += sum(proof.batch['graphs'].values())",
        """                event['calls'] += sum(proof.batch['graphs'].values())
                if route.startswith('fixed/'):
                    event['subgraphs'] = sorted((i, n) for i, n in proof.batch['graphs'].items())""")
    files['bucket_policy.py']=replace(files['bucket_policy.py'],
        "    if 'schedule' in row:",
        """    if 'legacy' in row:
        from legacy_routes import observed
        return observed(row)
    if 'schedule' in row:""")
    files['length_runner.py']=replace(files['length_runner.py'],
        "sum(x.get('graph_count',0)==1 for x in rows)",
        "sum(x.get('graph_count',0)>0 for x in rows)")
    for name,text in files.items():
        compile(text,name,'exec')
    return files


def build(parent=None):
    """Default to the complete Dec 14 profile. Explicit v26 parents are legacy jobs."""
    if parent is None:
        from segmented14_release import sources
        return sources()
    return build_reunion(parent)


def build_reunion(parent):
    # Signed build9/11/13 queue imports still pass their original v26 parent.
    from reunion_release import build as reunion
    return reunion(parent)


def build_vendor(parent):
    from vendor_release import sources
    return sources(parent)


def build_stock(parent):
    # Do not wrap the stock runner in the delegated kernel session, even when
    # called by a consumer that still passes the v26 reference directory.
    from stock_release import sources
    return sources(parent)


def build_rows(parent):
    return build_vendor(parent)


def build_comparison(parent):
    files=build_cuts(parent)
    files['fixed_comparison.py']=(HERE/'fixed_comparison.py').read_text()
    files['assess.py']=build_length.build_cost.replace(files['assess.py'],
        ' from joint_runner import execute',' from fixed_comparison import execute')
    for name,text in files.items():
        compile(text,name,'exec')
    return files


def extend_tuner(files):
    # Preserve source hashes of the active full-model service. Add session
    # hooks only to this independently staged release. Each anchor is unique.
    change=build_length.build_cost.replace
    source=files['ft_runtime.py']
    source=change(source,
        'class Session:\n',
        'class Session:\n    request = Product\n\n    def tune(self, req, menu, log):\n        return select(req, menu, self.bench, log, self)\n\n')
    source=change(source,
        '        req = Product(kind, x, w, bias)\n',
        '        req = self.request(kind, x, w, bias)\n')
    source=change(source,
        '            menu, total = ft_tiles.proposals(x, req.b, req.m, req.n, req.k, req.transposed, kind)\n',
        "            menu, total = ft_tiles.proposals(x, req.b, req.m, req.n, req.k, req.transposed,\n                                             getattr(req, 'proposal_kind', kind))\n            if hasattr(req, 'extend_menu'):\n                menu = req.extend_menu(menu)\n")
    source=change(source,
        '                cfg, out = select(req, menu, self.bench, log, self)\n',
        '                cfg, out = self.tune(req, menu, log)\n')
    source=change(source,
        "                self.counts['ft_searches'] += 1\n",
        "                if not log.get('restored'):\n                    self.counts['ft_searches'] += 1\n")
    source=change(source,
        'def session(report, **kwargs):\n    item = Session(report, **kwargs)\n',
        'def session(report, *, factory=Session, **kwargs):\n    item = factory(report, **kwargs)\n')
    files['ft_runtime.py']=source
    source=files['ft_tiles.py']
    # The XPU JIT includes the grid in its cache key. Keep one grid per
    # row family, but skip whole inactive programs before any memory access.
    # Masks still protect partial tiles. This also applies to packed planes.
    source=change(source,'    plane = tl.program_id(2)\n',
        '    if tl.program_id(0) * BLOCK_M >= M:\n'
        '        return\n'
        '    plane = tl.program_id(2)\n')
    source=change(source,
        'def launch(a, b, out, bias, m, n, k, planes, transposed, config):\n',
        'def launch(a, b, out, bias, m, n, k, planes, transposed, config, *, family_grid=False):\n')
    source=change(source,
        '    grid = (triton.cdiv(m, bm), n//bn, planes)\n',
        '    grid = (triton.cdiv(row_class(m) if family_grid else m, bm), n//bn, planes)\n')
    files['ft_tiles.py']=source


if __name__ == '__main__':
    import argparse
    from segmented14_release import publish, verify
    parser = argparse.ArgumentParser(description='Build or verify the segmented F06 task payload')
    parser.add_argument('folder')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    result = (verify if args.verify else publish)(args.folder)
    print(result['profile'], result['version'], result['wheel'], len(result['files']))
