"""Deterministic graph, cost, operand and code-generation regression without a device."""
from collections import defaultdict
from itertools import product
from random import Random
from f06_edge_search import Extension, regions
from f06_edge_program import Program, source, decode, dot_bytes, vector_ok
from f06_full_cover import Value, whole
from f06_ir_plan import Rates


def graph(steps, outputs, width=256, rows=11, dtype="float16"):
    size = (2 if dtype == "float16" else 4)*rows*width
    values, ops = [], {}
    users = defaultdict(set)
    for i, (kind,*args) in enumerate(steps):
        inputs = tuple(dict.fromkeys(x for x in args if type(x) is int))
        for k in inputs:
            users[k].add(i)
        if kind not in ("projection", "input", "norm", "opaque"):
            ops[i] = (kind, *args)
        attrs = (width, rows) if kind == "norm" else ()
        values.append(Value(i, "v"+str(i), kind, inputs, dtype, (str(rows), str(width)),
                            size, width*rows, (1+len(inputs))*size, attrs))
    for i in outputs:
        users[i].add(len(steps))
    return values, users, ops


def check():
    tree = [("input",), ("input",), ("input",), ("projection", 0, 1, 2),
            ("mul", 3, .875), ("sigmoid", 4), ("mul", 5, 3), ("neg", 6)]
    g = graph(tree, [7])
    ids = (3,4,5,6,7)
    all_regions = dict(regions(*g))
    c = all_regions[ids]
    s = g[0][3].size
    assert c.saved == 9*s and c.reads == 5*s and c.stores == 4*s
    assert c.program.count == 1 and c.writeback == -1
    assert len(dict(regions(*g, budget=1))) == 0
    for output in (3,4,6):
        assert ids not in dict(regions(*graph(tree, [7, output])))
    for width, dtype in product((63, 256, 65536), ("float16", "float32")):
        candidates = dict(regions(*graph(tree, [7], width=width, dtype=dtype)))
        assert (ids in candidates) == (width == 256 and dtype == "float16")
    for a in (1, 2):
        generated = source(c.program, a)
        compile(generated, "<test>", "exec")
        assert generated.count("tl.store") == 1 and "tl.static_range" in generated
    assert dot_bytes(c.program, 480,512,512,2) > 1605632
    assert dot_bytes(c.program, 80,64,128,1) < 1605632
    assert decode(c.program.encode()) == c.program
    ext = Extension(g[2])
    winners, primary = whole(g[0], [7], Rates(), extension=ext)
    assert winners[3].nodes == ids and winners[7].kind.startswith("expr_dot")
    _, second = whole(g[0], [7], Rates(), True, extension=ext)
    assert second["cover"] != primary["cover"]
    assert any(v["selected"] for v in ext.report(winners)["programs"])
    row = [("input",), ("input",), ("input",), ("input",), ("sub",0,1),
           ("abs",4), ("norm",5,2,3)]
    for out in ([6], [6,5]):
        q = dict(regions(*graph(row, out)))[4,5,6]
        assert q.program.dual == (len(out) == 2)
        assert q.stores == s * (3-len(out))
        assert q.writeback == (5 if q.program.dual else -1)
        for stages in (1,2):
            prog = source(q.program, stages)
            assert prog.count("tl.store") == len(out)
            assert ("num_stages=2" in prog) == (stages == 2)
            compile(prog, "<test>", "exec")
        assert not vector_ok(q.program, 1024, 32769)
    # Earlier users cannot observe a delayed result. A live external input to
    # another operator blocks the region, but leaves smaller subregions intact.
    live = row[:-1] + [("opaque", 5), row[-1]]
    assert not any(q.program.root == "row" for _, q in regions(*graph(live, [6,7])))
    for steps in [(("neg",1),), (("sub",0,float("nan")),), (("sigmoid",False),),
                  (("neg",2.),), (("arbitrary",0),), (("mul",0,"x"),)]:
        try:
            Program("map",1,"float32",steps)
            raise AssertionError("Accepted invalid program")
        except ValueError:
            pass
    rng = Random(603)
    count = 0
    for _ in range(160):
        steps = [("input",), ("input",)]
        for i in range(2, 12):
            a = rng.randrange(i)
            b = rng.choice([a, rng.randrange(i), 1.5])
            steps.append((rng.choice(["add", "sub", "mul"]),a,b))
        v,u,ops = graph(steps,[6,11])
        for nodes, plan in regions(v,u,ops):
            count += 1
            assert all(u[i] <= set(nodes) for i in nodes[:-1])
            # Execute with scalar substitutes and check ordered leaf remapping.
            def run(steps, vals):
                for op,a,b in steps:
                    l,r = [vals[t] if type(t) is int else t for t in (a,b)]
                    vals.append({"add":l+r,"sub":l-r,"mul":l*r}[op])
                return vals
            ref = run(steps[2:], [.5, .25])
            act = run(plan.program.steps, [ref[t] for t in plan.leaves])
            assert act[-1] == ref[nodes[-1]]
    assert count > 200
    print("PASS", count, "closed subgraphs, exact operand order, resources, fanout, public returns, stages")


if __name__ == "__main__":
    check()
