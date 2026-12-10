"""Bounded whole-graph alternatives over proven independent physical row windows."""


def row_choices(regions):
    """Return distinct nonempty masks. A bit identifies a physical window, not an FX op."""
    sites = [site for region in regions for site in region.get('sites', ())]
    if not sites:
        return {}
    count = len(sites)
    full = (1 << count) - 1
    incumbent = sum(1 << site['site'] for site in sites if site['legacy'])
    assert incumbent
    best = [(0., 0)]
    for site in sites:
        gain = site['base_us'] - site['dual_us']
        bit = 1 << site['site']
        # The remaining gains are independent of this prefix. Four prefixes
        # suffice for the four best additive predictions, including the empty one.
        best = sorted(best + [(v + gain, m | bit) for v, m in best],
                      key=lambda item: (-item[0], item[1]))[:4]
    half = (1 << (count // 2)) - 1
    alternate = sum(1 << i for i in range(0, count, 2))
    last = 1 << (count - 1)
    probes = [mask for _, mask in best] + [
        full, half, full ^ half, alternate, full ^ alternate,
        1, last, full ^ 1, full ^ last,
    ]
    masks = dict.fromkeys([incumbent, *probes])
    baseline = sum(r['estimated_graph_us']['off'] for r in regions if r.get('sites'))
    def plan(mode, mask):
        total = baseline + sum(s[mode + '_us'] - s['base_us'] for s in sites
                               if mask & (1 << s['site']))
        return dict(mode=mode, mask=mask, estimated_us=total)
    choices = {'rows-single': plan('single', incumbent), 'rows-dual': plan('dual', incumbent)}
    for mask in masks:
        if mask and mask != incumbent:
            choices['rows-dual-' + format(mask, 'x')] = plan('dual', mask)
    return choices
