"""Apply the opt-in changes only to a new copy of the deployed R6 texts."""
from pathlib import Path
from hashlib import sha256

MODULES = ("f06_ir_lowering.py", "f06_ir_resources.py", "f06_ir_tiles.py", "f06_ir_writeback.py")


def overlay(files):
    result = dict(files)

    def edit(name, old, new):
        if result[name].count(old) != 1:
            raise ValueError(f"Unexpected R6 source in {name}: {old[:60]}")
        result[name] = result[name].replace(old, new)

    for name in MODULES:
        if name in result:
            raise ValueError(f"Overlay already present: {name}")
        result[name] = Path(__file__).with_name(name).read_text()
    edit("f06_ir_route.py", "    return backend(stats.setdefault", """    from f06_ir_tiles import enabled
    if enabled() and route == PLANNED:
        from f06_ir_lowering import lowering
        cost = rates()
        with lowering(stats.setdefault('lowering', []), cost):
            return backend(stats.setdefault('ir', []), lower, cost)(gm, examples)
    return backend(stats.setdefault""")
    edit("f06_ir_route.py", "            approved[key] = route", """            from f06_ir_tiles import enabled
            if enabled() and not all(sample['comparison'].get('numerical_passed') is True
                                     and sample['comparison'].get('prestore_verified') is True
                                     for sample in row['samples']):
                row['rejected'] = 'FP32 elementwise probe failed or pre-store precision unverified'
            else:
                approved[key] = route""")
    edit("f06_ir_route.py", "            row['qualified'] = True", "                row['qualified'] = True")
    edit("f06_ir_route.py", "    record['qualified_groups'] = len(approved)", """    from f06_ir_tiles import enabled
    if enabled() and route == PLANNED:
        from ft_runtime import _current
        _current.get()._f06_frozen = True
        record['lowering'] = {k:v['lowering'] for k,v in bank.stats.items() if 'lowering' in v}
        record['extent'] = bank.report.get('extent_runtime', {})
    record['qualified_groups'] = len(approved)""")
    edit("schedule_competition.py", "USE_DYNAMIC_ROWS=True", """def ir_runtime(route):
    from f06_ir_tiles import enabled
    from f06_ir_route import PLANNED
    return route == PLANNED and enabled()


USE_DYNAMIC_ROWS=True""")
    for token in ("\n            from live_extent import Runtime,active", "\n                        obj=self.runtime"):
        edit("schedule_competition.py", "if route in ROW_ROUTES:" + token,
             "if route in ROW_ROUTES or ir_runtime(route):" + token)
    edit("schedule_competition.py", "            from live_extent import Runtime,active", """            from live_extent import Runtime,active
            if ir_runtime(route):
                from f06_ir_writeback import InductorRuntime as Runtime""")
    edit("schedule_competition.py", "or routes in ROW_ROUTES) else {}",
         "or routes in ROW_ROUTES or ir_runtime(routes)) else {}")
    edit("schedule_competition.py", "            if event['route'] in ROW_ROUTES:", """            if ir_runtime(event['route']):
                event['live']={k:v-prev.get(k,0)for k,v in self.runtime.counts.items()if v!=prev.get(k,0)}
            if event['route'] in ROW_ROUTES:""")
    edit("ft_generated.py", "    original = CachingAutotuner", """    from f06_ir_tiles import enabled, schedules, select_by_size
    original = CachingAutotuner""")
    edit("ft_generated.py", "            return choose(source, args, kwargs, session.report)", """            if enabled():
                return select_by_size(source, args, kwargs, session, choose)
            return choose(source, args, kwargs, session.report)""")
    edit("ft_generated.py", "    with patch.object(CachingAutotuner,", "    with schedules(), patch.object(CachingAutotuner,")
    edit("f06_ir_scheduler.py", "    candidates, edges, measurements = [], [], []", """    from f06_ir_tiles import enabled
    from f06_ir_resources import adjustment
    resource = enabled()
    candidates, edges, measurements, costs = [], [], [], []""")
    edit("f06_ir_scheduler.py", "        candidates.append((a, b))", """        if resource:
            estimate = adjustment(a, b, x, y, private, rates)
            costs.append(estimate)
            delta += estimate['adjustment_us']
        candidates.append((a, b))""")
    edit("f06_ir_scheduler.py", "    ids, components = select(edges, rates.min_gain_us)", """    ids, components = select(edges, rates.min_gain_us)
    if resource:
        detail['proposed_resources'] = {key:sum(costs[i][key] for i in ids)
                                        for key in (costs[0] if costs else {})}
        detail['evaluated_resources'] = costs[:8]
        detail['resource_pairs'] = len(costs)""")
    # Install a branch in the isolated release only. The SDK, validated
    # FlagTree path and unsupported-layout fallback keep their original guards.
    edit("live_extent.py", "        cfg=self.resolved[key]\n        if cfg is None:", """        cfg=self.resolved[key]
        if cfg and cfg.get('ATEN_OUT'):
            self.counts['addmm_out']+=1
            return self.addmm_out(x,w,b,out)
        if cfg is None:""")
    digest = sha256()
    for name in sorted(result):
        if result[name] != files.get(name):
            digest.update(name.encode() + b"\0" + result[name].encode() + b"\0")
    edit("f06_ir_route.py", "    from dataclasses import asdict", """    from f06_ir_tiles import enabled
    if enabled():
        from f06_ir_resources import unit
        release = (release, '%s', unit())
    from dataclasses import asdict""" % digest.hexdigest())
    for name in ("row_fusion.py", "ft_tiles.py", "ft_runtime.py", "reunion.py"):
        if result[name] != files[name]:
            raise ValueError(f"Unexpected legacy edit: {name}")
    return result
