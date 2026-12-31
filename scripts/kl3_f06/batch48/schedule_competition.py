"""Let guarded compiler schedules compete with FX covers on the original workload."""
import time

from bucket_policy import group
from joint_searcher import WholeBank
from length_runner import check_public, reject_or_raise, valid
from shape_routes import Bank, catalog, lower, projection_scope

def ir_runtime(route):
    from f06_ir_tiles import enabled
    from f06_ir_route import PLANNED
    from f06_total_plan import ALTERNATE, enabled as total
    return (route == PLANNED or (route == ALTERNATE and total())) and enabled()


USE_DYNAMIC_ROWS=True
ROW_ROUTES=('symbolic/row_inductor','symbolic/row_direct')


def plans(dtype):
    if USE_DYNAMIC_ROWS:
        yield from ROW_ROUTES
        return
    for fixed in catalog(dtype):
        if not fixed.startswith('fixed/'):
            continue
        # Only the direct FP32 lowering accepts a symbolic tensor ABI. The
        # layout search and FP16 engine compare concrete buffer schedules.
        if fixed=='fixed/inductor_p800_tuned':
            yield 'symbolic/'+fixed.split('/')[1]
        yield fixed


def key_for(entry,shape,hot):
    key=group(entry,shape)
    if shape in hot.get(entry,()):
        key+='/exact-'+'x'.join(map(str,shape))
    return key


class ScheduleBank(WholeBank):
    def prepare(self,entry,route):
        if not route.startswith(('fixed/','symbolic/')):
            return super().prepare(entry,route)
        if (entry,route) in self.routines:
            return self.routines[entry,route]
        name=route.replace('symbolic/','fixed/',1)
        # Do not silently turn a symbolic variant into a compiler per length.
        builds=[]
        def once(gm,examples):
            import torch
            if builds:
                raise ValueError('Compiler schedule needs another specialization')
            symbols=sum(isinstance(x,torch.SymInt)for x in examples)
            from f06_ir_route import PLANNED, CONTROL, compile_entry
            from f06_total_plan import ALTERNATE, enabled as total
            ir_mode = route in (PLANNED, CONTROL) or (route == ALTERNATE and total())
            if route.startswith('symbolic/') and not symbols and not ir_mode:
                raise ValueError('No symbolic dimensions at the graph boundary')
            builds.append(dict(symbols=symbols,nodes=len(list(gm.graph.nodes))))
            stats=self.stats[entry+'|'+route]
            if ir_mode:
                core = lower('inductor_native', self.state, self.tol, stats['audit'], stats['notes'])
                return compile_entry(route, stats, core, gm, examples)
            if route in ROW_ROUTES:
                from row_fusion import fuse
                compiled=route==ROW_ROUTES[0]
                gm,sites=fuse(gm,inductor=compiled)
                if not (sites['rows'] or sites['projections']):
                    raise ValueError('No dynamic row patterns in this entry')
                stats['live_sites']=sites
                if not compiled:
                    stats['audit'].append(dict(route=route))
                    return gm.forward
                selected='inductor_native' if self.state['dtype']=='float16' else 'fixed/inductor_p800_tuned'
                return lower(selected,self.state,self.tol,stats['audit'],stats['notes'])(gm,examples)
            backend=lower(name,self.state,self.tol,stats['audit'],stats['notes'])
            return backend(gm,examples)
        fn=Bank.prepare(self,entry,route,compiler=once,fullgraph=True)
        self.stats[entry+'|'+route]['schedule_builds']=builds
        if route in ROW_ROUTES or ir_runtime(route):
            from live_extent import Runtime,active
            if ir_runtime(route):
                from f06_ir_writeback import InductorRuntime as Runtime
            # Both compiled and direct programs use the same validated
            # choices. Neither can seed the original, independent controls.
            if not hasattr(self,'runtime'):
                self.runtime=Runtime(self.report.setdefault('extent_runtime',{}))
        if route.startswith('symbolic/'):
            def scoped(f):
                def run(*args,**kwargs):
                    if route in ROW_ROUTES or ir_runtime(route):
                        obj=self.runtime
                        token=obj.bind()
                        try:
                            with projection_scope():
                                return f(*args,**kwargs)
                        finally:
                            active.reset(token)
                    with projection_scope():
                        return f(*args,**kwargs)
                return run
            fn=({k:scoped(v)for k,v in fn[0].items()},fn[1],fn[2])
            self.routines[entry,route]=fn
        return fn

    def run(self,entry,inputs,routes=None,*,observe=False,public=False):
        prev=self.runtime.counts.copy() if hasattr(self,'runtime') and isinstance(routes,(str,dict)) and (
            isinstance(routes,dict) or routes in ROW_ROUTES or ir_runtime(routes)) else {}
        out,event=super().run(entry,inputs,routes,observe=observe,public=public)
        if not public:
            self.record_schedule(event)
            if ir_runtime(event['route']):
                event['live']={k:v-prev.get(k,0)for k,v in self.runtime.counts.items()if v!=prev.get(k,0)}
            if event['route'] in ROW_ROUTES:
                event['live']=delta={k:v-prev.get(k,0)for k,v in self.runtime.counts.items()if v!=prev.get(k,0)}
                stat=self.stats[entry+'|'+event['route']]['live_sites']
                if (delta.get('single',0)+delta.get('dual',0)!=len(stat['rows'])
                        or sum(delta.get(k,0)for k in ('sdk_bias','sdk_gelu','tile_bias','native_fallback','layout_fallback'))
                        !=len(stat['projections'])):
                    raise ValueError('Live kernel calls differ from the recorded FX sites')
        return out,event

    def record_schedule(self,event):
        route=event['route']
        if not route.startswith(('fixed/','symbolic/')):
            return
        stat=self.stats[event['entry']+'|'+route]
        if event['calls']!=1 or len(stat['schedule_builds'])!=1 or not stat['audit']:
            raise ValueError('No single compiled schedule executed')
        event.update(graph_count=1,applied=route,schedule=route)


def trial(task,entry,route,items,check):
    """Recheck one real sample of every applicable extent before scoring."""
    bank=task.bank
    symbolic=route.startswith('symbolic/')
    eligible=[(key_for(entry,shape,bank.hot),shape,values) for shape,values in items
              if symbolic or shape in bank.hot.get(entry,())]
    if not eligible or (symbolic and len({shape for _,shape,_ in eligible})<2):
        return None
    # Try widely separated sizes first so a static specialization is rejected early.
    eligible.sort(key=lambda v:v[1])
    if len(eligible)>2:
        eligible.insert(1,eligible.pop())
    record=dict(samples=[],route=route,entry=entry,eligible=len(eligible),passed=False)
    started=time.monotonic()
    try:
        for key,shape,values in eligible:
            native,_=bank.run(entry,values)
            reference=getattr(task.data['native_fp32_adapter'],entry)(values)
            out,event=bank.run(entry,values,route)
            diag=check_public(out,reference,native,bank.tol)
            record['samples'].append(dict(group=key,shape=shape,comparison=diag,event=event))
            if (event.get('applied')!=route or event['shape']!=shape or event['group']!=key
                    or event['calls']!=1 or not valid(out,native) or not diag['contract_passed']
                    or not diag['numerical_passed']):
                raise ValueError('Schedule failed its same-input preflight at '+key)
            _,warm=bank.run(entry,values,route)
            if warm.get('applied')!=route or warm['calls']!=1 or warm['builds'] or warm['tuning']:
                raise ValueError('Unstable compiler schedule')
        record['passed']=True
    except Exception as exc:
        reject_or_raise(exc)
        record['rejected']=str(exc)[-900:]
    finally:
        record['prepare_s']=time.monotonic()-started
    check()
    return record


def compete(task,dtype,check):
    report=task.bank.report['schedules']={}
    offers={}
    for entry in task.counts:
        items=[(shape,values)for e,shape,(_,values)in task.warm_inputs if e==entry]
        for route in plans(dtype):
            task.phase('compiler schedule '+entry+' '+route)
            rec=trial(task,entry,route,items,check)
            if rec is None:
                continue
            report[entry+'|'+route]=rec
            task.write('joint-search.json',task.bank.report)
            if rec['passed']:
                for event in rec['samples']:
                    offers.setdefault(route,{})[event['group']]=route
    return offers


def controls(offers,base):
    # Fill the other groups with an already verified dynamic cover and
    # compare the entire original stream. Never pad, truncate or reorder it.
    return {'schedule-'+name.replace('/','-'):{**base,**routes}for name,routes in offers.items()}


def execute(*args):
    from joint_runner import execute as run
    return run(*args,schedules=True)
