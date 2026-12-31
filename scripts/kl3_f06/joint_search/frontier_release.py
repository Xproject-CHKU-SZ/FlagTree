"""Build an isolated F06 runner, preserving the queue's frozen task manifests."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def replace(source, original, replacement):
    if source.count(original) != 1:
        raise ValueError('Expected a single staging site: ' + original[:84])
    return source.replace(original, replacement)


def build(files, *, diagnostic=False):
    out = dict(files)
    for n in ('path_frontier', 'paired_paths', 'path_operators'):
        out[n+'.py'] = (HERE/(n+'.py')).read_text()
    code = out['reunion.py']
    code = replace(code, '            cache = Cache(',
                   "            identity['competition'] = 'intact-paired-v3'\n            cache = Cache(")
    old = "            for cold in ([False, True] if rec['hit'] else [True]):"
    code = replace(code, old, """            from path_frontier import proposals, choose
            nominated = False
            if not rec['hit'] and (folder/'path-nomination.json').exists():
                actual.set(True)
                task.trace = [dict(t) for t in coarse]
                parent = expand(task)
                plans = proposals(task, check, groups, parent, identity, coarse, plans_for, preflight)
                nominated = bool(plans)
            rec['nominated'] = nominated
            for cold in ([False, True] if rec['hit'] else [not nominated]):""")
    start = code.index('                tests, report = whole_trials(')
    end = code.index('                rec[\'reranked\']', start)
    code = replace(code, code[start:end], """                # Retain the fastest intact stream beside the mixed proposal.
                # No number from the screening stage enters the confirmation.
                if cold:
                    tests, screens_report = whole_trials(task, plans, parent, check)
                    task.write('screening.json', screens_report)
                    eligible = [x for x in tests if x['score_check']['passed'] and x['complete']
                                and x['public'] and not x['errors']]
                    mixed, _ = measured_choice(tests, m['a100'])
                    plans = {'mixed': mixed}
                    if eligible:
                        fastest = min(eligible, key=lambda x: sum(t['ns'] for t in x['rows']))
                        plans = {'intact': fastest['routes'], **plans}
                choice, label, selected, report = choose(task, plans, check)
                tests = [selected]
                if cold or nominated or choice == prev['routes']:
                    break
""")
    if diagnostic:
        code = replace(code, '            proof = replay(task,selected)', """            proof = replay(task,selected)
            task.phase('separate synchronized operator replay')
            from path_operators import diagnose
            diagnose(task, plans, choice)
            check()""")
    out['reunion.py'] = code
    for name, text in out.items():
        if name.endswith('.py'):
            compile(text, name, 'exec')
    return out


def nominate(blocks, metadata, identity, profile):
    """Return a proposal from prior complete orders. Never issue a cache hit."""
    from paired_paths import stream, check_block
    from model_policy import digest
    candidates = []
    for label, a, b in blocks:
        routes = a['routes']
        for x in (a, b):
            check_block(x, routes, metadata['a100'])
        if (stream(a['rows']) != stream(b['rows']) or a['datasets'] != b['datasets']
                or a['metric'] != b['metric'] or a['score'] != b['score']):
            raise ValueError('Incompatible historical streams')
        candidates.append((sum(t['ns'] for x in (a, b) for t in x['rows']), label, a))
    _, label, best = min(candidates, key=lambda x: (x[0], x[1]))
    source = {k: metadata[k] for k in ('model', 'case', 'revision', 'dtype', 'a100', 'batch',
              'a100_commit', 'a100_sha256', 'x_benchmark', 'eval_config_sha256', 'integration', 'lib')}
    return label, dict(routes=best['routes'], graphs=identity['graphs'], source=source,
                       stream=digest(stream(best['rows'])), coarse=digest(stream(profile['batches'])),
                       datasets=best['datasets'])
