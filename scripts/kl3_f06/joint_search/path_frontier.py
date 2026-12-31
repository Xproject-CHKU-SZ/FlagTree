"""Entry-aware competition. A prior route can only nominate, never authorize, a schedule."""
import json
from collections import Counter

from bucket_policy import VENDOR
from joint_searcher import recipe
from length_runner import reject_or_raise
from model_policy import digest
from paired_paths import select, stream


def projection_cover(groups, parent):
    result = {}
    for key, coarse in parent.items():
        program = groups.get(coarse)
        if program is None:
            continue
        space = program.space
        mask = getattr(space, 'original', space).families.get('parallel', 0)
        if mask and space.legal(mask):
            result[key] = recipe(program.signature, mask)
    return result


def proposals(task, check, groups, parent, identity, coarse, build_plans, preflight):
    # The stream and graph tests below deliberately precede any lowering.
    # A nomination contains no binaries, kernel choices, scores or tensor data.
    note = task.folder/'path-nomination.json'
    if not note.exists():
        return {}
    rejected = {}
    offers = {}
    try:
        hint = json.loads(note.read_bytes())
        if (hint['stream'] != digest(stream(task.trace)) or hint['coarse'] != digest(stream(coarse))
                or hint['graphs'] != identity['graphs'] or hint['datasets'] != identity['datasets']
                or any(task.m[k] != v for k, v in hint['source'].items())
                or set(hint['routes']) != set(parent)):
            raise ValueError('Prior workload, graph or geometry changed')
        # The second cover shares already materialized schedules and rechecks
        # just the FX programs. A new scheduling() would reset the bucket bank.
        wanted = hint['routes']
        portable = projection_cover(groups, parent)
        for row in task.trace:
            if row['group'] not in portable:
                portable[row['group']] = wanted[row['group']]
        for tag, plan in [('nominee', wanted), ('parallel', portable)]:
            if plan in offers.values():
                continue
            check()
            try:
                if tag == 'nominee':
                    live = build_plans(task, check, groups, parent, {}, plan)['saved']
                else:
                    if not offers:
                        break
                    live = dict(plan)
                    preflight(task, {tag: live}, groups, parent, strict=True)
                if live != plan:
                    raise ValueError('Schedule was substituted')
                offers[tag] = live
            except Exception as exc:
                reject_or_raise(exc)
                rejected[tag] = str(exc)[-600:]
    except (KeyError, ValueError, TypeError) as exc:
        reject_or_raise(ValueError(str(exc)))
        rejected['identity'] = str(exc)[-600:]
    task.write('proposal-audit.json', dict(offers=offers, rejected=rejected))
    return offers


def choose(task, plans, check):
    routes, label, block, races = select(task, plans, check)
    report = {r['label']: dict(assigned=Counter(r['routes'].values()), score=r['score'],
              candidate_ns=r['candidate_ns'], vendor_ns=r['vendor_ns']) for r in races}
    task.write('whole-trials.json', report)
    task.write('length-choice.json', dict(routes=routes, label=label, criterion='paired intact and mixed'))
    return routes, label, block, report
