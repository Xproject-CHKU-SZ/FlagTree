"""Offline tests with the exact sealed runner supplied as the first argument."""
from copy import deepcopy
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from ir_lowering_release import overlay as lowering
from total_route_release import overlay


def rejects(func, error=ValueError):
    try:
        func()
    except error:
        return
    raise AssertionError("Expected hard rejection")


def staged(source, stage):
    frozen = lowering({p.name: p.read_text() for p in Path(source).glob("*.py")})
    original = dict(frozen)
    files = overlay(frozen)
    assert frozen == original
    rejects(lambda: overlay(files))
    rejects(lambda: overlay({**frozen, "reunion.py": ""}))
    for name in ("ft_generated.py", "ft_tiles.py", "live_extent.py", "ft_runtime.py", "legacy_routes.py",
                 "paired_paths.py", "model_policy.py", "f06_ir_resources.py", "f06_ir_lowering.py", "f06_ir_tiles.py"):
        assert files[name] == original[name]
    for name, code in files.items():
        compile(code, name, "exec")
        (Path(stage) / name).write_text(code)
    sys.path.insert(0, stage)


def test_costs():
    from f06_ir_plan import Edge, Rates
    from f06_total_plan import ALTERNATE, alternative, enabled, fusion_choices, propose, representatives, winner
    from f06_total_route import compile_mode, fallback_delta

    edges = [Edge(0, 1, 7), Edge(1, 2, 13), Edge(2, 3, 7), Edge(4, 5, 6)]
    with patch.dict(os.environ, F06_IR_TOTAL="0"):
        stats = {}
        assert not enabled() and fusion_choices(edges, Rates(), stats)[0] == [0, 2, 3] and not stats
    with patch.dict(os.environ, F06_IR_LOWERING="0"):
        rejects(enabled)
    with compile_mode(ALTERNATE):
        stats = {}
        assert fusion_choices(edges, Rates(), stats)[0] == [1, 3] and stats["contested"]["applied"]
    assert not alternative.get()
    assert fusion_choices(edges, Rates(), {})[0] == [0, 2, 3]
    trace = [dict(group=k, entry="run", shape=(i,)) for i, k in enumerate("abc") for _ in range([12, 1, 2][i])]
    data = {"a": {"ir": [(100, 93)]}, "b": {"ir": [(100, 140)]}}
    offers, screen = propose(trace, data, "vendor")
    assert list(offers) == ["uniform-0", "weighted"]
    assert screen["estimated_delta_ns"]["entry"] == -44 and offers["weighted"]["c"] == "vendor"
    assert representatives(trace, data, limit=1) == ["a"]
    rejects(lambda: propose(trace, {"a": {"ir": [(0, 20)]}}, "vendor"))
    rejects(lambda: propose(trace, {"other": {"ir": [(1, 1)]}}, "vendor"))
    assert propose(trace, {}, "vendor")[0] == {}
    race = dict(routes={"a": "ir"}, candidate_ns=[110, 80], vendor_ns=[100, 100], label="x")
    assert fallback_delta(dict(race, votes={"a": dict(ns=190, vendor_ns=200)}), {"a": "eager"}) == 10
    assert fallback_delta(race, {"a": "other"}) is None
    assert winner([race], "vendor") == "x"
    assert winner([race, dict(race, candidate_ns=[92, 92], label="y")], "vendor") == "y"
    assert winner([dict(race, candidate_ns=[110, 90])], "vendor") is None
    rejects(lambda: winner([dict(race, candidate_ns=[110])], "vendor"))


def test_policy(tmp):
    from bucket_policy import Recipes, VENDOR, verified
    from f06_ir_route import PLANNED, offers
    from f06_total_route import choose, check_public
    from paired_paths import ballot

    valid = dict(contract_passed=True, numerical_passed=True, prestore_verified=True,
                 complete_outputs=[dict(passed=True)])
    rejected = dict(valid, prestore_verified=False)
    rejects(lambda: check_public({"x": dict(probe=dict(route=VENDOR, chunks=[dict(route=PLANNED)]),
                                           comparison=rejected)}))

    class Bank:
        hot = {}
        stats = {}

        def __init__(self):
            self.report = {}
            self.refused = "c"

        def run(self, entry, values, route=None):
            key = values[0]
            event = dict(ns=100, instrumented=False, inside=0, calls=0, tuning=0, builds=0, route=VENDOR,
                         entry=entry, count=1, group=key, shape=(key,), digest=key)
            if route:
                event.update(ns=80, route=route, calls=1, graph_count=1, applied=route, schedule=route)
            return key, event

    class Task:
        m = {"a100": 1.0}
        total_reference = dict(metric="m", datasets=["d"])
        data = {"native_fp32_adapter": SimpleNamespace(run=lambda v: v[0])}
        phase = staticmethod(lambda x: None)
        warm_inputs = [("run", (k,), ("run", [k])) for k in "abc"]
        trace = [dict(entry="run", count=1, group=k, shape=(k,), digest=k) for k in "aaaabc"]

        def __init__(self):
            self.bank = Bank()
            self.out = {}
            self.fault = None
            self.write = self.out.__setitem__

        def measure(self, name, policy):
            rows = []
            for row in self.trace:
                k = row["group"]
                _, event = self.bank.run("run", [k], None if policy[k] == VENDOR else policy[k])
                if policy[k] != VENDOR:
                    if self.fault == "device":
                        raise RuntimeError("device lost")
                    if self.fault == "build":
                        event["builds"] = 1
                    if k == "b":
                        event["ns"] = 130
                event["vendor_ns"] = 100
                rows.append(event)
            bad = self.fault == "score" and PLANNED in policy.values()
            return dict(public=True, routes=policy, rows=rows, complete=True, errors=0, expected=len(rows),
                        baseline=1.0, score=1.05 if bad else 1.0, metric="m", datasets=["d"])

    def reject(exc):
        if not isinstance(exc, ValueError):
            raise exc

    session = SimpleNamespace()
    mocks = dict(legacy_routes=SimpleNamespace(warm=lambda e, r: None, validate=lambda b, y, *x:
                                              rejected if y == b.refused else valid),
                 reunion_routes=SimpleNamespace(probe_symbolic=lambda run, e, v, r, s: run(e, v, r)),
                 schedule_competition=SimpleNamespace(key_for=lambda e, shape, hot: shape[0]),
                 ft_runtime=SimpleNamespace(_current=SimpleNamespace(get=lambda: session)),
                 length_runner=SimpleNamespace(reject_or_raise=reject, fingerprint=lambda e, v: v[0]))
    with patch.dict(sys.modules, mocks):
        task = Task()
        def check():
            pass

        plans = offers(task, check, PLANNED)
        assert plans == {PLANNED: {"a": PLANNED, "b": PLANNED}} and session._f06_frozen
        cache = Recipes(Path(tmp), {}, [PLANNED, VENDOR], 1.0)
        cache.file = Path(tmp) / "output.json"
        routes, label, primary, _ = choose(task, plans, check, cache)
        assert label == "control-0" and routes == {"a": PLANNED, "b": PLANNED, "c": VENDOR}
        assert not verified(primary, routes, 1.0)
        assert cache.verify_pair(primary, routes, 1.0)
        assert cache.publish(Path(tmp), routes, primary, primary)["routes"] == routes
        rejects(lambda: cache.publish(Path(tmp), routes, deepcopy(primary), primary))
        for field, changed in (("instrumented", True), ("tuning", 1), ("ns", 0), ("route", VENDOR),
                               ("digest", "other"), ("calls", 0)):
            wrong = deepcopy(primary)
            wrong["rows"][0][field] = changed
            rejects(lambda: ballot(primary, wrong, 1.0))
        for fault in ("build", "score"):
            task.fault = fault
            assert choose(task, plans, check, cache)[1] == "vendor-control"
        task.fault = "device"
        rejects(lambda: choose(task, plans, check, cache), RuntimeError)
        rejects(lambda: choose(task, {"bad": {"c": PLANNED}}, check, cache))


if __name__ == "__main__":
    with TemporaryDirectory() as folder, patch.dict(os.environ, F06_INDUCTOR_IR="1", F06_IR_LOWERING="1",
                                                   F06_IR_TOTAL="1"):
        staged(sys.argv[1], folder)
        test_costs()
        test_policy(folder)
        print("Passed frozen overlay, alternative matching, frequency, paired ranking, safety and publication")
