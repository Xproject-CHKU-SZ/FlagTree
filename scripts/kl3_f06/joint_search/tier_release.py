"""Build a tiered challenger from an immutable paired-search bundle.

The returned mapping is used for the challenger only. In the paired experiment
the reference job is the original, byte for byte, with no new runtime options.
"""
import hashlib
from pathlib import Path
from textwrap import indent

HERE = Path(__file__).resolve().parent
ADD = ('tier_cost.py', 'tier_weights.py', 'tier_search.py')


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Incompatible search runner at ' + old[:70])
    return text.replace(old, new)


def build(files):
    from ft_cost_release import overlay
    result = overlay(files)
    for name in ADD:
        if name in result:
            raise ValueError('Tiering already installed')
        result[name] = (HERE / name).read_text()
    js = result['joint_searcher.py']
    a = js.index("            order,layers=explore(")
    b = js.index("            shared=recipe(sig,order[0])", a)
    old = js[a:b]
    if 'space.refine(' not in old or 'if previous:' not in js[:a]:
        raise ValueError('Missing legacy fallback or cache branch')
    js = replace(js, old, """            from tier_search import admit
            trial = admit(task, groups, keys, ledger, measure)
            if trial is None:
""" + indent(old,'    ') + """            else:
                order, layers = trial
                ledger['layers'] = layers
                if not order:
                    raise ValueError('No tiered cover passed for '+entry)
""")
    result['joint_searcher.py'] = js
    code = result['reunion.py']
    # Separate compiler/operator, graph fit and pruning policy revisions in
    # any future persistent lookup, in addition to the existing task identity.
    fingerprint = hashlib.sha256()
    for name in sorted(result):
        if name not in files or result[name] != files[name]:
            fingerprint.update(name.encode()+b'\0'+hashlib.sha256(result[name].encode()).digest())
    fingerprint.update(Path(__file__).read_bytes())
    code = replace(code, '            cache = Cache(', """            import tier_search
            if tier_search.enabled():
                identity['tiered'] = dict(tier_search.identity(), runtime=%r)
                rec['tiered'] = identity['tiered']
            cache = Cache(""" % fingerprint.hexdigest())
    code = replace(code, '                    ranked = covers(task, groups)\n',
                   """                    ranked = covers(task, groups)
                    if tier_search.enabled():
                        ranked, admission = tier_search.finalists(ranked, bank.report['search'])
                        bank.report['tiered'] = admission
                        write('tiered.json', dict(admission, policy=rec['tiered']))
""")
    result['reunion.py'] = code
    for name, value in result.items():
        if name.endswith('.py') and value != files.get(name):
            compile(value, name, 'exec')
    return result
