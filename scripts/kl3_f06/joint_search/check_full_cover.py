"""Deterministic conflict, dependency, safety and release tests. No device needed."""
import random
import sys
from itertools import combinations
from pathlib import Path

from f06_full_cover import Value, Region, partition, whole
from f06_full_release import overlay
from f06_ir_plan import Rates


def saving(plan, costs):
    ids = [k for group in plan for k in group.nodes]
    assert len(ids) == len(set(ids))
    return sum(costs[k] for k in ids) - sum(group.time for group in plan)


def check_conflicts():
    # Greedy would take the middle edge, losing both outside edges.
    regions = [Region("a", (0, 1), 12), Region("b", (1, 2), 8), Region("c", (2, 3), 12)]
    winners, parts = partition([10]*4, regions)
    assert [w.kind for w in winners] == ["a", "c"] and parts[0]["gain_us"] == 16
    rng = random.Random(5806)
    for n in range(3, 11):
        base = [rng.randint(5, 40) for _ in range(n)]
        offers = [Region(str(i), tuple(rng.sample(range(n), rng.randint(1, 3))), rng.randrange(35))
                  for i in range(9)]
        actual, _ = partition(base, offers)
        subsets = (list(p) for i in range(len(offers)+1) for p in combinations(offers, i))
        oracle = max(saving(p, base) for p in subsets
                     if sum(len(t.nodes) for t in p) == len({k for t in p for k in t.nodes}))
        assert saving(actual, base) == oracle
    edges = [Region(str(i), (i, i+1), 1) for i in range(44)]
    plan, parts = partition([1]*45, edges)
    assert parts[0]["method"] == "beam64" and saving(plan, [1]*45) > 0
    assert plan == partition([1]*45, edges)[0]


def check_guards():
    def graph(w, rows=512, live=False, early=False):
        def v(i, kind, deps=(), attrs=()):
            n = w*rows
            return Value(i, f"arg{i}", kind, deps, "float32", (str(rows), str(w)),
                         4*n, 8*n, 12*n, attrs)
        nodes = [v(0, 'input'), v(1, 'input'), v(2, 'add', (0, 1), (True,))]
        if early:
            nodes.append(v(3, 'aten', (2,)))
        nodes.append(v(len(nodes), 'norm', (2,), (w, rows)))
        ends = [len(nodes)-1] + ([2] if live else [])
        return whole(nodes, ends, Rates(), True)[1]

    for width in (0, 63, 1056, 1152):
        assert set(graph(width)["offered"]) == {"native_norm"}
    assert set(graph(1024, rows=32769)["offered"]) == {"native_norm"}
    assert set(graph(768, early=True)["offered"]) == {"native_norm"}
    live = graph(1024, live=True)
    assert live["lifetime_end"][2] == 4 and live["selected"]["packed_pair"] == 1
    assert live['offered']['pipeline_pair'] == 1 and 'cluster_pair' not in live['offered']
    assert graph(1024)["selected"]["packed"] == 1
    bad = Value(0, "bad", "input", (1,), "", (), 1, 0, 0)
    try:
        whole([bad], [0], Rates())
    except ValueError:
        pass
    else:
        raise AssertionError("Accepted invalid graph")


def check_package(folder):
    files = {f.name: f.read_text() for f in folder.glob("*.py")}
    original = dict(files)
    new = overlay(files)
    assert files == original and new == overlay(dict(reversed(list(files.items()))))
    assert new["f06_total_route.py"].count('race("control-entry", proposal)') == 1
    assert "f06_entry_race.py" in new and "f06_edge_replay.py" in new
    changed = {n for n in files if files[n] != new[n]}
    assert changed == {"f06_ir_route.py", "f06_total_route.py", "shape_routes.py", "reunion.py"}
    for source in (new, dict(files, **{"shape_routes.py": ""})):
        try:
            overlay(source)
        except ValueError:
            pass
        else:
            raise AssertionError("Accepted an already modified package")


if __name__ == "__main__":
    check_conflicts()
    check_guards()
    if len(sys.argv) > 1:
        check_package(Path(sys.argv[1]))
    print("PASS optimal small covers, beam, red zones, lifetimes and pinned package edits")
