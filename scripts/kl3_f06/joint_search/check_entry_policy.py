"""Check entry nomination inside the actual paired runner with synthetic clock values.

Pass a complete staged directory with bucket_policy.py and paired_paths.py.
"""
import os
import sys
from types import SimpleNamespace
from unittest.mock import patch


def run():
    from f06_total_route import choose
    from f06_total_plan import ALTERNATE as b
    a = "symbolic/f06_ir"
    trace = [dict(entry=k, count=1, group=k, shape=(1,), digest=k) for k in "xy"]
    finalists = {r: dict.fromkeys("xy", r) for r in (a, b)}
    screen = dict(plans={**finalists, "eager": dict.fromkeys("xy", "eager")})
    cache = SimpleNamespace()
    clock = {"control-0": (10, 90), "control-1": (70, 40), "control-entry": (20, 30)}

    def reject(exc):
        if not isinstance(exc, ValueError):
            raise exc

    class Task:
        m = {"a100": 1.0}
        total_reference = dict(metric="m", datasets=["d"])

        def __init__(self):
            self.trace, self.out, self.history = trace, {}, []
            self.write = self.out.__setitem__
            self.fail = None

        def measure(self, name, policy):
            self.history.append(name)
            assert name.endswith("-reverse") == self.reverse_pairs
            times = clock[name.removesuffix("-reverse")]
            rows = []
            for row, elapsed in zip(trace, times):
                route = policy[row["group"]]
                rows.append(dict(row, ns=elapsed, vendor_ns=100, route=route, instrumented=False,
                                 graph_count=1, calls=1, tuning=0, builds=0, inside=0,
                                 schedule=route, applied=route))
            if name == "control-entry-reverse":
                if self.fail == "timer":
                    rows[0]["ns"] = 180
                if self.fail == "digest":
                    rows[-1]["digest"] = "other"
                if self.fail == "device":
                    raise RuntimeError("lost")
            bad = self.fail == "score" and name.startswith("control-entry")
            return dict(self.total_reference, public=True, routes=policy, rows=rows, complete=True,
                        errors=0, expected=len(rows), baseline=1.0, score=1.05 if bad else 1.0)

    with patch.dict(sys.modules, length_runner=SimpleNamespace(reject_or_raise=reject)), \
            patch("f06_total_route.calibrate", return_value=(finalists, screen)), \
            patch.dict(os.environ, F06_ENTRY_RACE="1"):
        for fault in (None, "digest", "score", "timer", "device"):
            task = Task()
            task.fail = fault
            try:
                routes, label, block, _ = choose(task, {}, lambda: None, cache)
            except RuntimeError as exc:
                assert fault == "device" and str(exc) == "lost" and not task.reverse_pairs
                continue
            assert task.history == [n + s for n in clock for s in ("", "-reverse")]
            assert label == ("control-0" if fault else "control-entry")
            assert cache.verify_pair(block, routes, 1.0)
            if not fault:
                assert routes == {"x": a, "y": b}
                assert task.out["control-entry-pairs.json"]["candidate_ns"] == [50, 50]
                block["rows"][0]["ns"] += 1
                assert not cache.verify_pair(block, routes, 1.0)
        os.environ["F06_ENTRY_RACE"] = "0"
        task = Task()
        assert choose(task, {}, lambda: None, cache)[1] == "control-0"
        assert len(task.history) == 4
    print("PASS two fresh orders, disabled mode, changed timings, score, digest, device and publication")


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    run()
