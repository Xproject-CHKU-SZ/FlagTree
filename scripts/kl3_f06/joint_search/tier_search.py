"""Prune graph work before lowering. Only actual, qualified calls may win."""
import math
import os

from tier_cost import Graph, SCHEMA
from tier_weights import PROVENANCE, WEIGHTS, SCHEMA as FIT_SCHEMA


def enabled():
    return os.environ.get('F06_THREE_STAGE', '0') == '1'


def identity():
    return {'schema': SCHEMA, 'fit': PROVENANCE, 'policy': 'coverage-1'} if enabled() else None


def scoring(record, dtype, shapes):
    graph = Graph(record, dtype, shapes)
    if not graph.supported or FIT_SCHEMA != SCHEMA or len(graph.regions) > 384:
        return None
    # Preserve full search on small spaces and unrecognised graphs.
    if sum(graph.families[k] for k in ('parallel', 'row', 'gelu')) < 5:
        return None
    return graph


def pick(space, graph, measure, ledger):
    """Use the same legal seeds, splits and refinements as the unpruned search.

    Costs only determine admission. Preserve topology controls, an uncopied
    view and a dense projection, even if the fit predicts a bad result.
    """
    old = space.original
    f = old.families
    p, r, g = (f.get(k, 0) for k in ('parallel', 'row', 'gelu'))
    log = ledger['tiered'] = dict(fit=PROVENANCE, proposals={}, stages=[], trials=[])
    scored = {}
    def rank(pool):
        for mask in sorted(set(pool)):
            if not mask or mask in scored or not space.legal(mask):
                continue
            estimate, work = graph.score(mask, WEIGHTS)
            scored[mask] = estimate
            log['proposals'][hex(mask)] = dict(delta=estimate, **work)
        return sorted(scored, key=lambda x: (scored[x], x))

    timings = {}
    seen = set()
    layers = []
    def visit(group, stage):
        run = []
        for mask in group:
            if mask in seen or mask not in scored:
                continue
            seen.add(mask)
            ns = measure(mask)
            if ns is not None and math.isfinite(ns) and ns > 0:
                timings[mask] = ns
            run.append(hex(mask))
        if run:
            log['stages'].append(stage)
            layers.append(run)
            log['trials'].extend(run)

    # Never use object names, model types, entry IDs or prior best masks.
    seeds = list(old.seeds())
    controls = [p, r, g, p|g, old.extend(0,old.limit), f.get('delegate',0)]
    if r:
        bits = [1 << i for i in range(len(old.regions)) if r >> i & 1]
        controls += [sum(bits[:len(bits)//2]), sum(bits[len(bits)//2:])]
    if p:
        controls.extend([p ^ (p & -p), p ^ (1 << (p.bit_length()-1))])
    pool = seeds + controls
    for mask in dict.fromkeys([p,r,g]):
        if mask and old.legal(mask):
            pool.extend(old.neighbours(mask))
    predicted = rank(pool)
    def distinct(order, already, limit):
        # Depth-wise leave-one-out masks often have identical features.
        # Reserve room for alternative graph families instead of replaying all.
        selected = []
        classes = set()
        for mask in list(already) + list(order):
            if mask not in scored:
                continue
            token = tuple((mask & bits).bit_count() for bits in space.families.values())
            if token not in classes and mask not in already and mask not in seen:
                selected.append(mask)
                if len(selected) == limit:
                    break
            classes.add(token)
        return selected
    visit(controls + predicted[:1] + distinct(predicted, controls, 3), 'structural')
    if not timings:
        visit(predicted, 'recover-original')
    if not timings:
        return [], layers
    # A fit cannot distinguish identical cuts at different depths. Check
    # both ends against the dense projection. If the observations disagree
    # beyond the runtime's drift band, expand the entire repeated family.
    if p and p.bit_count() >= 3:
        extremes = [p, p ^ (p & -p), p ^ (1 << (p.bit_length()-1))]
        samples = [timings[m] for m in extremes if m in timings]
        if len(samples) != len(extremes) or max(samples) > 1.05 * min(samples):
            visit([p ^ (1<<i) for i in range(len(old.regions)) if p >> i & 1], 'depth-uncertainty')
    top = sorted(timings, key=timings.get)[:3]
    ledger['original_trials'] = list(ledger['trials'])
    ledger['original_winner'] = next(n for n, v in ledger['trials'].items()
                                     if int(v['attempt'],16) == top[0])
    frontier = [p | space.borrow] if p and space.borrow else []
    for m in top:
        frontier.extend(space.proposals(m))
        frontier.extend(old.neighbours(m))
    for m in top:
        for n in top:
            frontier.extend([m&n,old.extend(m,n)])
    protected = [p | space.borrow] if p and space.borrow else []
    # Probe each individually legal matrix family without imposing a
    # global delegation policy on every other producer.
    protected.extend(b for b in space.families.values() if b & space.direct and space.legal(b))
    by_cost = rank(frontier + protected)
    # Include an operator-level alternative on a measured winner. No fixed
    # requirement to emit a custom kernel in the final execution.
    base = top[0] & ~f.get('delegate',0)
    direct = [m for m in by_cost if (m & old.limit) == base and m & space.direct]
    visit(protected + direct[:1] + distinct(by_cost, seen | set(protected + direct[:1]), 4), 'refine')
    top = sorted(timings, key=timings.get)[:4]
    choices = rank([a|b for a in top for b in top])
    visit(distinct(choices, seen, 2), 'recombine')
    log['best_static'] = hex(choices[0])
    log['proposed'] = len(scored)
    log['tested'] = len(seen)
    log['valid'] = len(timings)
    return sorted(timings,key=timings.get), layers


def admit(task, groups, keys, ledger, measure):
    if not enabled():
        return None
    program = groups[keys[0]]
    if not hasattr(program.space, 'proposals'):
        return None
    shapes = [v['shape'] for v in task.trace if v['group'] in ledger['counts']]
    model = scoring(program.record, task.m['dtype'], shapes)
    if model is None:
        return None
    return pick(program.space, model, measure, ledger)


def finalists(plans, search):
    """Preserve measured per-group and global winners, fallback and every
    independent schedule family. Compare partial covers on matching domains.
    """
    log = dict(protected=[], eligible={}, deferred=[])
    if not enabled() or not search or any(not x.get('tiered',{}).get('valid') for x in search.values()):
        log['fallback'] = 'full'
        return plans, log
    cost = {}
    for group in search.values():
        for name, trial in group['trials'].items():
            if 'weighted_ns' in trial:
                for key in group['groups']:
                    cost[key, name] = trial['weighted_ns'] / group['trials'][group['shared']]['weighted_ns']
    by_domain = {}
    keep = set()
    for label, routes in plans.items():
        if (not label.startswith('anchor-') or not routes
                or not all((k, n) in cost for k,n in routes.items())):
            keep.add(label)
            log['protected'].append(label)
            continue
        # Count a graph once, independent of how many input groups it covers.
        values = {n:cost[k,n] for k,n in routes.items()}
        score = max(values.values()), sum(values.values()) / len(values)
        log['eligible'][label] = score
        by_domain.setdefault(tuple(sorted(routes)), []).append((score,label))
    for members in by_domain.values():
        keep.update(label for _,label in sorted(members)[:2])
    # A topology anchor may win specific lengths in spite of its global mean.
    # The per-length route is separately protected and will be qualified in full.
    log['deferred'] = sorted(set(plans) - keep)
    return {k:v for k,v in plans.items() if k in keep}, log
