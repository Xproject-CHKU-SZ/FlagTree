"""Produce an independent scheduler experiment from sealed build13 cold sources."""
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADD = ('f06_ir_plan.py', 'f06_ir_scheduler.py', 'f06_ir_route.py')
EDIT = ('reunion.py', 'schedule_competition.py')


def build(files):
    """Return complete sources. Do not write into the original run or generator."""
    if any(name in files for name in (*ADD, 'tier_search.py')):
        raise ValueError('Use an unmodified pre-tier build13 cold payload')
    result = dict(files)
    for name in ADD:
        result[name] = (HERE / name).read_text()
    release = sha256(Path(__file__).read_bytes())
    for name in (*ADD, *EDIT):
        release.update(name.encode() + b'\0' + sha256(result[name].encode()).digest())

    def edit(name, old, new):
        if result[name].count(old) != 1:
            raise ValueError('Unsupported build13 runner in ' + name + ' at ' + old[:56])
        result[name] = result[name].replace(old, new)

    driver, schedules = EDIT
    edit(driver, "    start = time.monotonic()\n    bank = Bank(data, vendor, tol, prof)",
         """    from f06_ir_route import configured, identity as ir_identity
    ir_route = configured()
    start = time.monotonic()
    bank = Bank(data, vendor, tol, prof)""")
    edit(driver, "            phase('capture shared FX programs')",
         "            phase('prepare Inductor IR' if ir_route else 'capture shared FX programs')")
    edit(driver, "                for key, examples in samples.items():",
         "                for key, examples in (() if ir_route else samples.items()):")
    edit(driver, "            cache = Cache(folder,identity,",
         """            if ir_route:
                identity['ir'] = ir_identity(ir_route, %r)
                rec['ir'] = identity['ir']
            cache = Cache(folder,identity,""" % release.hexdigest())
    edit(driver, "            rec['search_origin'] = 'cold-fx'",
         "            rec['search_origin'] = 'cold-inductor-ir' if ir_route else 'cold-fx'")
    edit(driver, "                    ranked = covers(task, groups)",
         "                    ranked = {} if ir_route else covers(task, groups)")
    edit(driver, "                    plans = plans_for(task,check,groups,parent,ranked)",
         """                    if ir_route:
                        from f06_ir_route import offers
                        began_ir = time.monotonic()
                        proposals = offers(task, check, ir_route)
                        plans = {'schedule-'+n.replace('/','-'):p for n,p in proposals.items()}
                        rec['ir_prepare_s'] = time.monotonic() - began_ir
                        rec['ir_qualified_groups'] = bank.report['inductor_ir']['qualified_groups']
                    else:
                        plans = plans_for(task,check,groups,parent,ranked)""")
    edit(driver, "            rec.update(selected=choice, policy='reunion',",
         """            if ir_route:
                rec['ir_selected_calls'] = sum(t['route'] == ir_route for t in selected['rows'])
            rec.update(selected=choice, policy='reunion',""")
    edit(driver, 'bucket_winners=bank.masked.winners()',
         'bucket_winners={} if ir_route else bank.masked.winners()')
    edit(schedules, "            if route.startswith('symbolic/') and not symbols:",
         """            from f06_ir_route import PLANNED, CONTROL, compile_entry
            ir_mode = route in (PLANNED, CONTROL)
            if route.startswith('symbolic/') and not symbols and not ir_mode:""")
    edit(schedules, """            if route in ROW_ROUTES:
                from row_fusion import fuse""",
         """            if ir_mode:
                core = lower('inductor_native', self.state, self.tol, stats['audit'], stats['notes'])
                return compile_entry(route, stats, core, gm, examples)
            if route in ROW_ROUTES:
                from row_fusion import fuse""")
    for name in (*ADD, *EDIT):
        compile(result[name], name, 'exec')
    return result
