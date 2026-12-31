"""Opt-in paired whole-task optimization for a frozen IR lowering payload."""
from hashlib import sha256
from pathlib import Path

MODULES = ("f06_total_plan.py", "f06_total_route.py")


def overlay(files):
    result = dict(files)

    def edit(name, old, new):
        if result[name].count(old) != 1:
            raise ValueError(f"Unexpected lowering release in {name}: {old[:60]}")
        result[name] = result[name].replace(old, new)

    for name in MODULES:
        if name in result:
            raise ValueError(f"Already installed: {name}")
        result[name] = Path(__file__).with_name(name).read_text()
    edit("f06_ir_scheduler.py", "    ids, components = select(edges, rates.min_gain_us)", """    from f06_total_plan import fusion_choices
    ids, components = fusion_choices(edges, rates, detail)""")
    edit("f06_ir_route.py", "    if route != configured():", """    from f06_total_plan import ALTERNATE, enabled as total
    if route != configured() and not (total() and route == ALTERNATE):""")
    edit("f06_ir_route.py", "    if enabled() and route == PLANNED:\n        from f06_ir_lowering", """    if enabled() and route in (PLANNED, ALTERNATE):
        from f06_ir_lowering""")
    edit("f06_ir_route.py", "        with lowering(stats.setdefault", """        from f06_total_route import compile_mode
        with compile_mode(route), lowering(stats.setdefault""")
    edit("f06_ir_route.py", "def offers(task, check, route):", """def offers(task, check, route):
    from f06_total_plan import enabled
    if enabled():
        from f06_total_route import qualify
        return qualify(task, check, route, _collect)
    return _collect(task, check, route)


def _collect(task, check, route, entries=None):
    from f06_total_plan import enabled as total""")
    edit("f06_ir_route.py", "        key = key_for(entry, shape, bank.hot)", """        if entries is not None and entry not in entries:
            continue
        key = key_for(entry, shape, bank.hot)""")
    edit("f06_ir_route.py", "native, _ = bank.run", "native, eager = bank.run")
    edit("f06_ir_route.py", "                warm(again, route)", """                warm(again, route)
                if total():
                    from f06_total_route import timing, VENDOR
                    from model_policy import local_passed
                    if again['group'] != key or not local_passed(comparison):
                        raise ValueError('Missing qualified warm binding')
                    pair = [timing(eager, VENDOR), timing(again, route)]""")
    edit("f06_ir_route.py", "comparison=comparison, first=event))", """comparison=comparison, first=event))
                if total():
                    row['samples'][-1]['warm_pair'] = pair""")
    edit("f06_ir_route.py", "    if enabled() and route == PLANNED:\n        from ft_runtime", """    if enabled() and route == PLANNED and not total():
        from ft_runtime""")
    edit("schedule_competition.py", "    return route == PLANNED and enabled()", """    from f06_total_plan import ALTERNATE, enabled as total
    return (route == PLANNED or (route == ALTERNATE and total())) and enabled()""")
    edit("schedule_competition.py", "            ir_mode = route in (PLANNED, CONTROL)", """            from f06_total_plan import ALTERNATE, enabled as total
            ir_mode = route in (PLANNED, CONTROL) or (route == ALTERNATE and total())""")
    edit("length_runner.py", "        public = self.public(recipes, name)", """        public = self.public(recipes, name)
        from f06_total_route import check_public as check_compiled
        check_compiled(public)""")
    # Only this cold cache instance receives a validator bound to the exact
    # paired winner. Default validation and the shared recipe reader stay intact.
    edit("bucket_policy.py", "or not verified(evidence, routes, self.baseline)",
         "or not getattr(self, 'verify_pair', verified)(evidence, routes, self.baseline)")
    edit("reunion.py", "    ir_route = configured()", """    ir_route = configured()
    from f06_total_plan import enabled as total_enabled
    use_total = total_enabled()""")
    edit("reunion.py", "            baseline = task.profile()", """            baseline = task.profile()
            if use_total:
                task.total_reference = dict(metric=baseline['main_metric'], datasets=baseline['datasets'])""")
    edit("reunion.py", "                if cold:\n                    task.write('generated-policies.json',plans)", """                if use_total:
                    from f06_total_route import choose as choose_total
                    choice, label, selected, report = choose_total(task, plans, check, cache)
                elif cold:
                    task.write('generated-policies.json',plans)""")
    edit("reunion.py", "                choice, label, selected, report = choose(task, plans, check)",
         "                    choice, label, selected, report = choose(task, plans, check)")
    edit("reunion.py", "                rec['ir_selected_calls'] = sum(t['route'] == ir_route for t in selected['rows'])",
         """                from f06_total_plan import ALTERNATE
                rec['ir_selected_calls'] = sum(t['route'] in (ir_route, ALTERNATE) for t in selected['rows'])""")
    digest = sha256()
    for name in sorted(result):
        if result[name] != files.get(name):
            digest.update(name.encode() + b"\0" + result[name].encode() + b"\0")
    token = "            identity['competition'] = 'intact-paired-v3-cold'"
    edit("reunion.py", token, token + """
            if use_total:
                identity['competition'] = 'paired-total-v1-%s'""" % digest.hexdigest())
    return result
