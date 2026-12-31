"""Check the generated search specification, independent replay and cache gates."""
import sys
from pathlib import Path
from textwrap import dedent

from build_cost import ROUTES, build


def routes(files):
    # Run the actual generated expansion without loading the model or its backend.
    code = files["model_search.py"]
    body = code[code.index("    extra = []"):code.index("    policy = PolicyCache(")]
    inputs = [dict(id=p + name, precision=kind, policy=name)
              for p, kind in (("", "original"), ("packed_half/", "packed_half"))
              for name in ("preserve_operator", "inductor_native")]
    ns = {"specs": inputs.copy()}
    exec(dedent(body), ns)
    result = ns["specs"]
    assert len({i["id"] for i in result}) == len(result)
    return inputs, result


def check(parent):
    for delegated in (False, True):
        generated = build(parent, delegate=delegated)
        old, new = routes(generated)
        assert new[-len(old):] == old
        for precision in ("original", "packed_half"):
            actual = [r["policy"] for r in new[:-len(old)] if r["precision"] == precision]
            assert tuple(actual) == ROUTES
            for route in ROUTES + ("inductor_weighted_gates",):
                replay = build(parent, delegate=delegated, only=precision, schedule=route)
                _, choices = routes(replay)
                assert len(choices) == 1 and choices[0]["precision"] == precision
                assert choices[0]["policy"] == route
                assert generated["model_search.py"] != replay["model_search.py"]
        policy = {}
        exec(generated["model_policy.py"], policy)
        score = policy["official_score"]
        assert score(.499, .5)["passed"] and score(.524999, .5)["passed"]
        assert not score(.475, .5)["passed"] and not score(.525, .5)["passed"]
        assert score(None, .5)["passed"] is None and score(.5, 0)["passed"] is None
        assert "bind_attention(invoke" in generated["tensor_entry.py"]
        assert "wraps(invoke)" in generated["vendor_sdpa.py"]
        print("delegated", delegated, "files", len(generated), "search", len(new), "replays", 10)


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
