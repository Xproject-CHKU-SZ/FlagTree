"""Whole-task ranking over independently qualified Inductor schedules."""

from collections import Counter
from contextlib import contextmanager
from time import monotonic
import os

from bucket_policy import VENDOR, executed
from f06_total_plan import ALTERNATE, alternative, enabled, geometry, propose, representatives, winner
from model_policy import digest, local_passed
from paired_paths import ballot, match, stream


@contextmanager
def compile_mode(route):
    token = alternative.set(route == ALTERNATE)
    try:
        yield
    finally:
        alternative.reset(token)


def timing(event, route):
    if (event["route"] != route or event["builds"] or event["tuning"] or event["instrumented"]
            or not executed(event)):
        raise ValueError("Unverified warm calibration")
    return event["ns"]


def qualify(task, check, route, collect):
    """A second graph is optional, shares no validation, and needs a different cover."""
    from ft_runtime import _current

    bank = task.bank
    primary = collect(task, check, route)
    record = bank.report["inductor_ir"]
    proposals = dict(primary)
    contested = {entry for entry, graphs in record["graphs"].items()
                 if any(r.get("contested") for graph in graphs for r in graph["rounds"])}
    def piped(name, field):
        return {entry for entry in record["graphs"]
                if any(rep.get("full", rep.get("pipeline", {})).get(field)
                       for rep in bank.stats.get(entry + "|" + name, {}).get("lowering", []))}

    scheduled = piped(route, "proposed")
    contested |= scheduled
    if contested:
        try:
            other = collect(task, check, ALTERNATE, contested)
            trial = bank.report["inductor_ir"]
            record["alternate"] = trial
            applied = {entry for entry, graphs in trial["graphs"].items()
                       if any(r.get("contested", {}).get("applied") for graph in graphs for r in graph["rounds"])}
            applied |= piped(ALTERNATE, "applied")
            entries, _ = geometry(task.trace)
            actual = {k: r for k, r in other.get(ALTERNATE, {}).items() if entries[k][0] in applied}
            if actual:
                proposals[ALTERNATE] = actual
        finally:
            bank.report["inductor_ir"] = record
    _current.get()._f06_frozen = True
    record["lowering"] = {k: v["lowering"] for k, v in bank.stats.items() if "lowering" in v}
    record["extent"] = bank.report.get("extent_runtime", {})
    task.write("inductor-ir.json", record)
    return proposals


def check_public(outputs):
    """Enforce the FP32 contract on every compiler-produced public output."""
    if enabled():
        for value in outputs.values():
            event = value["probe"]
            routes = [event["route"], *(part["route"] for part in event.get("chunks", []))]
            if any(r != VENDOR for r in routes) and not local_passed(value["comparison"]):
                raise ValueError("Compiled public output exceeds the FP32 or pre-store limit")


def calibrate(task, plans, check):
    from length_runner import fingerprint

    samples = {}
    record = task.bank.report["inductor_ir"]
    entries, _ = geometry(task.trace)
    for plan in plans.values():
        for key, route in plan.items():
            audit = record["alternate"] if route == ALTERNATE else record
            group = audit["groups"][key]
            if (audit["route"] != route or not group["qualified"] or not group["samples"]
                    or any(not local_passed(x["comparison"]) or tuple(x["shape"]) != entries[key][1]
                           for x in group["samples"])):
                raise ValueError("Route is missing a valid FP32 preflight")
            samples.setdefault(key, {})[route] = [x["warm_pair"] for x in group["samples"]]
    picks = representatives(task.trace, samples)
    retained = {(e, tuple(s)): inputs for e, s, (_, inputs) in task.warm_inputs}
    from f06_joint_screen import crossing
    offers, screen = crossing(task, samples, picks, VENDOR, retained, check, fingerprint, timing)
    screen["representatives"] = picks
    return offers, screen


def verified_pair(task, result, blocks, selected):
    """Seal validation to the primary block and its actual reverse, including on publication."""
    original = digest(result)
    hashes = [digest(b["rows"]) for b in blocks]
    signature = digest(stream(task.trace))

    def verify(evidence, routes, baseline):
        if (evidence is not selected or selected is not blocks[0] or digest(result) != original
                or baseline != task.m["a100"] or result["routes"] != routes
                or digest(stream(evidence["rows"])) != signature
                or any(digest(b["rows"]) != h or b["score"] != result["score"] for b, h in zip(blocks, hashes))):
            return False
        if ballot(*blocks, baseline) != result["votes"]:
            return False
        for name, field in (("candidate_ns", "ns"), ("vendor_ns", "vendor_ns")):
            if result[name] != [sum(r[field] for r in block["rows"]) for block in blocks]:
                return False
        return winner([result], VENDOR) == result["label"]

    return verify


def fallback_delta(race, policy):
    """Optimistic additional cost of reverting groups to the paired native runner."""
    changes = [key for key, route in policy.items() if route != race["routes"][key]]
    if not all(policy[k] == VENDOR for k in changes):
        return None
    return sum(race["votes"][k]["vendor_ns"] - race["votes"][k]["ns"] for k in changes)


def choose(task, plans, check, cache):
    from length_runner import reject_or_raise

    start = monotonic()
    finalists, screen = calibrate(task, plans, check)
    screen["elapsed_s"] = monotonic() - start
    task.write("generated-policies.json", screen["plans"])
    task.write("screening.json", screen)
    records, blocks = [], {}

    def race(label, policy):
        try:
            result, pair = match(task, label, policy, check)
            if any(b[k] != task.total_reference[k] for b in pair for k in ("metric", "datasets")):
                raise ValueError("Task or dataset changed across policies")
        except Exception as exc:
            reject_or_raise(exc)
            task.write(label + "-rejected.json", dict(reason=str(exc)[-800:]))
            return
        records.append(result)
        blocks[label] = pair

    primary = [(n,p) for n,p in finalists.items() if n.startswith("uniform-")]
    others = [(n,p) for n,p in finalists.items() if not n.startswith("uniform-")]
    testing_order = primary[::-1] + others
    task.write("diagnostic-order.json", dict(original=list(finalists),order=[n for n,p in testing_order]))
    for i, (name, policy) in enumerate(testing_order):
        if records:
            delta = fallback_delta(records[0], policy)
            if delta is not None and delta >= 0:
                screen["skipped"] = dict(name=name, paired_delta_ns=delta)
                task.write("screening.json", screen)
                continue
        race("control-" + str(i), policy)
    # A per-shape minimum need not preserve a good implementation across
    # one entry. Only nominate here. Scores and timings come from a new pair.
    if os.getenv("F06_ENTRY_RACE") == "1":
        from f06_entry_race import nominate
        proposal, evidence = nominate(task.trace, records, blocks, VENDOR)
        task.write("entry-race.json", dict(proposal=proposal, observations=evidence))
        if proposal:
            from f06_joint_screen import assess_mix
            use, details = assess_mix(proposal, records, blocks)
            task.write("entry-screen.json",dict(admitted=use,evidence=details))
            if use:
                race("control-entry", proposal)
    label = winner(records, VENDOR)
    if label is None:
        race("vendor-control", screen["plans"]["eager"])
        label = winner(records, VENDOR)
    if label is None:
        raise ValueError("No validated whole-task policy")
    result = next(r for r in records if r["label"] == label)
    selected, routes = blocks[label][0], result["routes"]
    verify = verified_pair(task, result, blocks[label], selected)
    if not verify(selected, routes, task.m["a100"]):
        raise ValueError("Unverified whole-task result")
    cache.verify_pair = verify
    report = {r["label"]: dict(assigned=Counter(r["routes"].values()), score=r["score"],
                               candidate_ns=r["candidate_ns"], vendor_ns=r["vendor_ns"]) for r in records}
    task.write("paired-choice.json", dict(selected=label, trials=records))
    task.write("whole-trials.json", report)
    task.write("length-choice.json", dict(routes=routes, label=label, criterion="min paired whole-task ns"))
    return routes, label, selected, report
