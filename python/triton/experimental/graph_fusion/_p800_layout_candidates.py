"""Layout proposals at private product boundaries that survive ordinary Inductor fusion."""
import copy

from . import _p800_consumer_layout as layout
from . import _p800_product_projection as joint
from ._p800_attention_route import probe_products


CONSUMER = 'inductor_p800_consumer_layout'
JOINT = 'inductor_p800_joint_projection'
ROUTES = (CONSUMER, JOINT)


def discover(gm, examples, routes=ROUTES, attention_routes=None):
    """Probe on the unmodified graph. A missing observation cannot establish a safe cut."""
    sites = {}
    if CONSUMER in routes:
        # An otherwise-visible output (or view) remains on the baseline implementation.
        sites = {name: site for name, site in layout.discover(gm.graph).items()
                 if not site.restore_original}
    groups = joint.discover(gm.graph) if JOINT in routes else {}
    products = set(sites) | set(groups)
    known = {row['product']: (row.get('target') if row['decision'] == 'original_fused' else None,
                              row.get('producer', ''))
             for row in (attention_routes or {}).values() if 'product' in row}
    unknown = products - known.keys()
    error = None
    if unknown:
        try:
            known.update(probe_products(gm, examples, unknown))
        except Exception as exc:
            error = repr(exc)[:512]
    exclusions = {}
    for name in sorted(products):
        if name not in known or known[name][0]:
            exclusions[name] = known[name][0] if name in known else error or 'unobserved AOT producer'
            sites.pop(name, None)
            groups.pop(name, None)
    proposals = {name: values for name, values in ((CONSUMER, sites), (JOINT, groups)) if values}
    return proposals, exclusions


def compile_plans(gm, examples, args, opportunities, compile_tuned, tolerance, audit, *, primary_only=False):
    """Local trials propose candidates. The enclosing selector times complete compiled calls."""
    alternatives = {}
    for route, sites in opportunities.items():
        trials = audit.setdefault('layout_trials', {}).setdefault(route, [])
        try:
            def compile_region(region, operands):
                return compile_tuned(region, operands, [])

            if route == CONSUMER:
                all_sites, winners, orders = layout.choose(gm, sites, args, tolerance, trials, compile_region)
                choices = [(route, all_sites), (route + '_measured', winners)]
                choices.extend((route + '_' + key, plan) for key, plan in orders.items())
                apply = layout.apply
            else:
                all_sites, winners = joint.choose(gm, sites, args, tolerance, trials, compile_region)
                choices = [(route, all_sites), (route + '_measured', winners)]
                apply = joint.apply
            if primary_only:
                choices = choices[:1]
            seen = []
            for name, plan in choices:
                if not plan or plan in seen:
                    continue
                seen.append(plan)
                bindings = {id(x): x for x in (*gm.parameters(), *gm.buffers())}
                candidate = copy.deepcopy(gm, bindings)
                try:
                    regions = apply(candidate, plan)
                    if len(regions) != len(plan):
                        raise ValueError('layout demands changed after discovery')
                    log = []
                    alternatives[name] = compile_tuned(candidate, examples, log)
                    audit.setdefault('layout_candidate_audits', {})[name] = log
                    audit['candidate_regions'][name] = regions
                except Exception as exc:
                    audit['rejected'].append(dict(route=name, reason='layout compile', error=str(exc)))
        except Exception as exc:
            audit['rejected'].append(dict(route=route, reason='layout measurement', error=str(exc)))
    return alternatives
