"""Layout proposals at private product boundaries that survive ordinary Inductor fusion."""
import copy

from . import _p800_consumer_layout as layout
from . import _p800_product_projection as joint
from ._p800_attention_route import probe_products
from ._layout_plan_search import RegionChoice, compose_plans
from ._resource_benchmark import raise_if_device_fault


CONSUMER = 'inductor_p800_consumer_layout'
JOINT = 'inductor_p800_joint_projection'
COMPOSE = 'inductor_p800_subgraph_layout'
ROUTES = (CONSUMER, JOINT, COMPOSE)


def discover(gm, examples, routes=ROUTES, attention_routes=None):
    """Probe on the unmodified graph. A missing observation cannot establish a safe cut."""
    sites = {}
    if CONSUMER in routes or COMPOSE in routes:
        # An otherwise-visible output (or view) remains on the baseline implementation.
        sites = {name: site for name, site in layout.discover(gm.graph).items()
                 if not site.restore_original}
    groups = joint.discover(gm.graph) if JOINT in routes or COMPOSE in routes else {}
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
            raise_if_device_fault(exc)
            error = repr(exc)[:512]
    exclusions = {}
    for name in sorted(products):
        if name not in known or known[name][0]:
            exclusions[name] = known[name][0] if name in known else error or 'unobserved AOT producer'
            sites.pop(name, None)
            groups.pop(name, None)
    proposals = {name: values for name, values in ((CONSUMER, sites), (JOINT, groups)) if name in routes and values}
    if COMPOSE in routes and (sites or groups):
        # Local trials execute the graph to capture actual operands. Replaying a graph
        # which writes its inputs or captured state would alter subsequent trials.
        from ._model_inductor import _calibration_writes
        writes, state = _calibration_writes(gm.graph, recognize_functional_allocations=True)
        if not writes and not state:
            proposals[COMPOSE] = {name: (sites.get(name), groups.get(name)) for name in sorted(set(sites) | set(groups))}
    return proposals, exclusions


def _choices_by_site(gm, sites, measurements):
    nodes = {node.name: node for node in gm.graph.nodes}
    options = {name: [] for name in sites}
    for family, trials in measurements.items():
        for index, row in enumerate(trials):
            times = row.get('median_us', {})
            if 'original' not in times:
                continue
            if family == CONSUMER:
                parameters = row['orders']
                parents = row['sites']
            else:
                # Only combine full tile pairs numerically validated on this geometry.
                parameters = {f'{bm}x{bn}': (bm, bn) for bm, bn in
                              (plan['tile'] for plan in row['plans'] if plan.get('validated'))}
                parents = [members[0] for members in row['sites']]
            for name in parents:
                site, group = sites[name]
                if family == CONSUMER:
                    # A direct store replaces the original product, permutations and copies.
                    members = {name, *(d.name for d in site.demands),
                               *(nodes[d.name].args[0].name for d in site.demands)}
                else:
                    members = set(group.nodes)
                for key, parameter in parameters.items():
                    if key in times:
                        options[name].append(RegionChoice(family, tuple(parameter), times['original'] - times[key],
                                                          frozenset(members), index))
    return options


def _apply_composition(gm, plan):
    records = []
    for family, transform in ((CONSUMER, layout), (JOINT, joint)):
        selection = {site: data for site, (route, data) in plan.items() if route == family}
        if selection:
            records.extend(transform.apply(gm, selection))
    return records


def compile_plans(gm, examples, args, opportunities, compile_tuned, tolerance, audit, *, primary_only=False,
                  compile_candidate=None, max_compositions=None):
    """Measure real private regions, then emit bounded plans for complete-call validation and timing."""
    alternatives, measured = {}, {}

    def compile_region(region, operands):
        return compile_tuned(region, operands, [])

    def measure(family, sites):
        # Composite and historical routes share their measurements within this capture.
        key = (family, tuple(sorted(sites)))
        if key not in measured:
            trials = audit.setdefault('layout_trials', {}).setdefault(family, [])
            before = len(trials)
            if family == CONSUMER:
                choices = layout.choose(gm, sites, args, tolerance, trials, compile_region)
            else:
                choices = joint.choose(gm, sites, args, tolerance, trials, compile_region)
            measured[key] = choices, trials[before:]
        return measured[key]

    for route, sites in opportunities.items():
        try:
            if route == COMPOSE:
                rows = {}
                for i, family in enumerate((CONSUMER, JOINT)):
                    matched = {name: pair[i] for name, pair in sites.items() if pair[i] is not None}
                    if matched:
                        try:
                            _, rows[family] = measure(family, matched)
                        except Exception as exc:
                            audit['rejected'].append(dict(route=route, family=family, reason='region measurement',
                                                          error=str(exc)))
                            raise_if_device_fault(exc)
                proposals = compose_plans(_choices_by_site(gm, sites, rows))
                if max_compositions is not None:
                    proposals = proposals[:max_compositions]
                choices = []
                estimates = audit.setdefault('layout_plan_estimates', {})
                for i, (gain, selection) in enumerate(proposals):
                    name = route if i == 0 else f'{route}_alt{i}'
                    plan = {site: (c.family, (sites[site][0 if c.family == CONSUMER else 1], c.parameter))
                            for site, c in selection.items()}
                    estimates[name] = dict(predicted_region_saving_us=gain,
                        sites={site: dict(family=c.family, parameter=c.parameter, estimated_saving_us=c.gain_us)
                               for site, c in selection.items()})
                    choices.append((name, plan))
                apply = _apply_composition
            elif route == CONSUMER:
                (all_sites, winners, orders), _ = measure(route, sites)
                choices = [(route, all_sites), (route + '_measured', winners)]
                choices.extend((route + '_' + key, plan) for key, plan in orders.items())
                apply = layout.apply
            else:
                (all_sites, winners), _ = measure(route, sites)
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
                    alternatives[name] = (compile_candidate or compile_tuned)(candidate, examples, log)
                    audit.setdefault('layout_candidate_audits', {})[name] = log
                    audit['candidate_regions'][name] = regions
                except Exception as exc:
                    audit['rejected'].append(dict(route=name, reason='layout compile', error=str(exc)))
                    raise_if_device_fault(exc)
        except Exception as exc:
            audit['rejected'].append(dict(route=route, reason='layout measurement', error=str(exc)))
            raise_if_device_fault(exc)
    return alternatives
