"""Opt-in unbound graph planning for the external paired pipeline package."""
from hashlib import sha256
from pathlib import Path


def overlay(files):
    result = dict(files)
    for name in ("f06_full_ops.py", "f06_full_ir.py", "f06_full_cover.py", "f06_full_emit.py",
                 "f06_edge_program.py", "f06_edge_kernel.py", "f06_edge_search.py", "f06_edge_emit.py",
                 "f06_entry_race.py", "f06_edge_replay.py"):
        if name in result:
            raise ValueError("Duplicate complete IR module")
        result[name] = Path(__file__).with_name(name).read_text()

    def edit(name, old, new):
        if result[name].count(old) != 1:
            raise ValueError("Mismatched source " + name + ": " + old[:50])
        result[name] = result[name].replace(old, new)

    entry = "f06_ir_route.py"
    edit(entry, "    value = os.environ.get('F06_INDUCTOR_IR', '0')",
         """    value = os.environ.get('F06_INDUCTOR_IR', '0')
    mode = os.getenv("F06_COMPLETE_IR", "0")
    edges = os.getenv("F06_TENSOR_IR", "0")
    for knob in ("F06_ENTRY_RACE", "F06_EDGE_REPLAY", "F06_NATIVE_COPY", "F06_NATIVE_ATTENTION"):
        flag = os.getenv(knob, "0")
        if flag not in ("0", "1") or (flag == "1" and edges != "1"):
            raise ValueError("Invalid tensor search option: " + knob)
    if edges not in ("0", "1") or (edges == "1" and mode != "1"):
        raise ValueError("Tensor search requires complete IR")
    if mode not in ("0", "1") or mode == "1" and (value != "1" or
            any(os.getenv(k) != "1" for k in ("F06_IR_TOTAL", "F06_IR_PIPELINE", "F06_IR_LOWERING"))):
        raise ValueError("Invalid complete IR configuration")""")
    edit(entry, "        from f06_ir_lowering import lowering",
         """        if os.getenv("F06_COMPLETE_IR") == "1":
            from f06_full_ir import lowering
        else:
            from f06_ir_lowering import lowering""")
    # Leave torch SDPA visible to Dynamo and AOT on both search arms.
    edit("shape_routes.py", "        if not route.startswith('fixed/'):",
         """        if not route.startswith('fixed/') and not (
                __import__('os').getenv('F06_COMPLETE_IR') == '1'
                and route in ('symbolic/f06_ir', 'symbolic/f06_ir_alternate')):""")
    edit("f06_total_route.py", 'rep.get("pipeline", {}).get(field)',
         'rep.get("full", rep.get("pipeline", {})).get(field)')
    # Install with the complete overlay so a sealed pipeline assembled before
    # this option existed gets the same race as a freshly built pipeline.
    edit("f06_total_route.py", "from time import monotonic\n", "from time import monotonic\nimport os\n")
    edit("f06_total_route.py", '        race("control-" + str(i), policy)\n    label = winner(records, VENDOR)',
         '''        race("control-" + str(i), policy)
    # A per-shape minimum need not preserve a good implementation across
    # one entry. Only nominate here. Scores and timings come from a new pair.
    if os.getenv("F06_ENTRY_RACE") == "1":
        from f06_entry_race import nominate
        proposal, evidence = nominate(task.trace, records, blocks, VENDOR)
        task.write("entry-race.json", dict(proposal=proposal, observations=evidence))
        if proposal:
            race("control-entry", proposal)
    label = winner(records, VENDOR)''')
    digest = sha256()
    for name in sorted(result):
        digest.update(name.encode() + b"\\0" + result[name].encode() + b"\\0")
    anchor = "                if __import__('os').getenv('F06_IR_PIPELINE') == '1':"
    edit("reunion.py", anchor,
         """                if __import__('os').getenv('F06_COMPLETE_IR') == '1':
                    identity['competition'] = ('paired-edges-v1-' if __import__('os').getenv('F06_TENSOR_IR') == '1' else 'paired-whole-ir-v2-') + '%s'
                    identity['edge_options'] = {k: __import__('os').getenv(k, '0') for k in ('F06_ENTRY_RACE', 'F06_EDGE_REPLAY', 'F06_NATIVE_COPY', 'F06_NATIVE_ATTENTION')}
                elif __import__('os').getenv('F06_IR_PIPELINE') == '1':""" % digest.hexdigest())
    for name in result:
        if files.get(name) != result[name]:
            compile(result[name], name, "exec")
    return result
