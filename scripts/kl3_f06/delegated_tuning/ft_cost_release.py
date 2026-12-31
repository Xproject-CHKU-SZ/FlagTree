"""Overlay the proposal code onto an in-memory copy of the build13 runner."""
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULE = 'f06_kl3_tile_cost.py'


def _tiles(src):
    # Keep the original generator, legality rules, diversity and shortlist.
    def edit(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f'Unexpected ft_tiles.py anchor {old!r}')
        src = src.replace(old, new)

    edit('def proposals(a, b, m, n, k, transposed, kind):\n', '''def request_proposals(req, log):
    audit = {}
    menu, total = proposals(req.x, req.b, req.m, req.n, req.k, req.transposed,
                            getattr(req, 'proposal_kind', req.kind), planes=req.planes,
                            gelu=req.kind == 'linear_gelu', rounded=getattr(req, 'fusion_only', False),
                            audit=audit)
    # SDK eligibility and numerical validation remain with the requesting session.
    if hasattr(req, 'extend_menu'):
        menu = req.extend_menu(menu)
    log.update(generated=total, offered=len(menu))
    if audit:
        log['tile_cost'] = audit
    return menu


def proposals(a, b, m, n, k, transposed, kind, *, planes=1, gelu=False, rounded=False, audit=None):
''')
    edit('    names = {', '''    import os
    cost = None
    if os.getenv('F06_THREE_STAGE') == '1':
        from triton.runtime import autotuner
        from f06_kl3_tile_cost import tile_cost
        arch = autotuner.driver.active.get_current_target().arch
        cost = tile_cost(arch, str(a.dtype), m, n, k, planes, kind, transposed, gelu, rounded, audit)
    names = {''')
    edit('        seen.add((bm, bn, bk))', '''        if cost is not None and cost.exceeds(bm, bn, bk, cfg.num_stages):
            continue
        seen.add((bm, bn, bk))''')
    edit('    return shortlist[:3], len(candidates)', '''    menu = shortlist[:3]
    if cost is not None:
        cost.rank(menu)
    return menu, len(candidates)''')
    return src


def overlay(files):
    """Return new sources. Refuse drift in the three replaced build13 spans."""
    result = dict(files)

    def splice(name, start, end, digest, transform):
        src = files[name]
        if src.count(start) != 1 or src.count(end) != 1:
            raise ValueError(f'Unexpected proposal boundary in {name}')
        i, j = src.index(start), src.index(end)
        if sha256(src[i:j].encode()).hexdigest() != digest:
            raise ValueError(f'Changed build13 proposal code in {name}')
        result[name] = src[:i] + transform(src[i:j]) + src[j:]

    # Keep the deployed JIT body, ROUND_MM, launch ABI and family grid verbatim.
    splice('ft_tiles.py', 'def proposals(', 'def launch(',
           '374be743b50a033be483599c9480ec0133974dee7864eeb97ef975a5599a57e6', _tiles)
    splice('ft_runtime.py', '            menu, total = ft_tiles.proposals(', '            self.events.append(log)',
           '355653dacf1e93d2b0b837649baf8b5e9a85e40c2d6eb3682d385aaff169422b',
           lambda _: '''            log = dict(key=key, m=req.m, measurements=[])
            menu = ft_tiles.request_proposals(req, log)
''')
    splice('live_extent.py', '            menu,total=ft_tiles.proposals(', "            self.report['tiles'].append(log)",
           '47a88fba1b71aa517a8ed5045f408c3f9744aa633654e8259a5d0bd4384e4202',
           lambda _: '''            log=dict(key=sig,rows=req.m,n=req.n,k=req.k,measurements=[])
            menu=ft_tiles.request_proposals(req,log)
''')
    if MODULE in result:
        raise ValueError(f'{MODULE} already present')
    result[MODULE] = (HERE / MODULE).read_text()
    return result
