"""Build the FX storage experiment separately from the signed tiered runner."""
import hashlib
from pathlib import Path

import tier_release

HERE = Path(__file__).resolve().parent


def build(files):
    result = tier_release.build(files)
    module = 'f06_fx_work.py'
    if module in result:
        raise ValueError('FX work analysis already installed')
    result[module] = (HERE / module).read_text()

    def edit(name, old, new):
        result[name] = tier_release.replace(result[name], old, new)

    cuts = 'joint_cuts.py'
    edit(cuts, '        views=0\n', '''        from tier_search import enabled
        from f06_fx_work import projection
        self.fx_work = {} if enabled() else None
        views=0
''')
    edit(cuts, '''            if reads_only([slots[name] for name in r.nodes]):
''', '''            nodes = [slots[name] for name in r.nodes]
            site = None
            if self.fx_work is not None:
                site = self.fx_work[str(i)] = projection(nodes, self.cpu, reads_only)
            if (any(site['views']) if site else reads_only(nodes)):
''')
    edit(cuts, '        self.record.update(signature=self.signature,', '''        if self.fx_work is not None:
            self.record['fx_work'] = self.fx_work
            self.signature = digest(['fx-work-v1', self.signature, self.fx_work])[:20]
        self.record.update(signature=self.signature,''')
    edit(cuts, "            lower='packed' in selected", """            if borrow and self.fx_work and self.fx_work.get(str(i)):
                borrow = self.fx_work[str(i)]['views']
            lower='packed' in selected""")
    edit(cuts, "changed['elided_clones']+=len(r.nodes)",
         "changed['elided_clones'] += sum(borrow) if isinstance(borrow, tuple) else len(r.nodes)")
    edit('vendor_projections.py', '        if self.borrow:\n', '''        if isinstance(self.borrow, tuple):
            if len(self.borrow) != len(parts):
                raise ValueError('Packed output count changed')
            return tuple(z if view else z.clone(memory_format=torch.contiguous_format)
                         for z, view in zip(parts, self.borrow))
        if self.borrow:
''')

    # Keep the original statistical model and feature names. Supply exact
    # K, sum(N) and retained copy counts where the FX pass has them.
    edit('tier_cost.py', "        self.regions = record['regions']", """        self.fx_work = record.get('fx_work', {})
        self.regions = record['regions']""")
    edit('tier_cost.py', "                # Equal square projections", """                if self.fx_work.get(str(i)):
                    result[i] = self.fx_work[str(i)]['k']
                    continue
                # Equal square projections""")
    edit('tier_cost.py', '                # Dense splits have one clone', '''                if self.fx_work.get(str(i)):
                    from f06_fx_work import cost
                    site = self.fx_work[str(i)]
                    delta = cost(site, views)
                    launches += delta['saved_calls']
                    shared += rows * site['shared_read_bytes_per_row']
                    copies += rows * (site['shared_read_bytes_per_row'] - delta['saved_bytes_per_row'])
                    macs += rows * (site['matmul_flops_per_row'] // 2)
                    continue
                # Dense splits have one clone''')

    search = 'tier_search.py'
    edit(search, '    scored = {}', '''    from f06_fx_work import weak_sites, reject
    weak = weak_sites(graph.fx_work)
    skipped = log['fx_pruned'] = {}
    scored = {}''')
    edit(search, '            seen.add(mask)\n            ns = measure(mask)', '''            if (weak and stage not in ('depth-uncertainty', 'recover-original')
                    and mask not in controls and mask != predicted[0]):
                decision = reject(mask, space, weak, timings, scored)
                if decision:
                    skipped[hex(mask)] = decision
                    continue
            skipped.pop(hex(mask), None)
            seen.add(mask)
            ns = measure(mask)''')

    # The parent fingerprint was computed before these edits. Extend it
    # with every new runtime source, including the new selection policy.
    digest = hashlib.sha256()
    for name in sorted((module, cuts, 'vendor_projections.py', 'tier_cost.py', search)):
        compile(result[name], name, 'exec')
        digest.update(name.encode() + b'\0' + result[name].encode())
    edit(search, "'policy': 'coverage-1'", "'policy': 'coverage-1', 'fx_work': " + repr(digest.hexdigest()))
    compile(result[search], search, 'exec')
    return result
