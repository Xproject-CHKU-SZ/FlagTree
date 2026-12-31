"""Independent pipeline overlay. Input is an already assembled total-route build."""
from hashlib import sha256
from pathlib import Path


def overlay(files):
    result = dict(files)
    for name in ('f06_pipe_ir.py', 'f06_pipe_rows.py'):
        if name in files:
            raise ValueError('Duplicate IR pipeline overlay')
        result[name] = Path(__file__).with_name(name).read_text()

    def edit(name, old, new):
        if result[name].count(old) != 1:
            raise ValueError('Mismatched source ' + name + ': ' + old[:48])
        result[name] = result[name].replace(old, new)

    lower = "f06_ir_lowering.py"
    # Preserve ATen decomposition for sites that were already left fusible.
    # A pre-existing external proposal now carries semantics, not a vendor call.
    edit(lower, '            node.target = torch.ops.flagtree_p800.vendor_layernorm.default', '''            if "pipeline" in report:
                from f06_pipe_ir import norm_marker
                node.target = norm_marker
            else:
                node.target = torch.ops.flagtree_p800.vendor_layernorm.default''')
    edit(lower, '            node.target = torch.ops.kl3_f06.extent_linear.default', '''            if "pipeline" in report:
                from f06_pipe_ir import project_marker
                node.target = project_marker
            else:
                node.target = torch.ops.kl3_f06.extent_linear.default''')
    edit(lower, '    with preserve_fp32_attention(report), patch.object(ind, "expose_linear", boundary), config.patch(',
         '''    from contextlib import nullcontext
    from f06_total_plan import alternative
    import os
    scope = nullcontext()
    if os.environ.get("F06_IR_PIPELINE", "0") != "0":
        from f06_pipe_ir import enabled, planning
        if enabled():
            scope = planning(report, rates, alternative.get())
    with scope, preserve_fp32_attention(report), patch.object(ind, "expose_linear", boundary), config.patch(''')
    route = "f06_total_route.py"
    edit(route, "    if contested:", '''    def piped(name, field):
        return {entry for entry in record["graphs"]
                if any(rep.get("pipeline", {}).get(field)
                       for rep in bank.stats.get(entry + "|" + name, {}).get("lowering", []))}

    scheduled = piped(route, "proposed")
    contested |= scheduled
    if contested:''')
    edit(route, '            entries, _ = geometry(task.trace)', '''            applied |= piped(ALTERNATE, "applied")
            entries, _ = geometry(task.trace)''')
    # Keep both intact implementations if the pipeline was qualified. A noisy
    # shape estimate can nominate a mixed plan, never certify a winner.
    plan = "f06_total_plan.py"
    edit(plan, '        finalists[intact] = plans[intact]', '''        finalists[intact] = plans[intact]
        if os.getenv("F06_IR_PIPELINE") == "1":
            for label in uniform:
                if plans[label] != base:
                    finalists[label] = plans[label]''')
    edit(plan, 'plans[fastest] != plans[intact]:', 'plans[fastest] not in finalists.values():')
    digest = sha256()
    for k, v in sorted(result.items()):
        if v != files.get(k):
            digest.update(k.encode() + b"\\0" + v.encode() + b"\\0")
    anchor = "                identity['competition'] = 'paired-total-v1-"
    edit("reunion.py", anchor, '''                if __import__('os').getenv('F06_IR_PIPELINE') == '1':
                    identity['competition'] = 'paired-ir-pipe-v1-''' + digest.hexdigest() + """'
                else:
    """ + anchor)
    for name in result:
        if result[name] != files.get(name):
            compile(result[name], name, 'exec')
    return result

