"""Search every captured tensor entry and compare the winning programs on the original task."""
from collections import Counter
import json,time
from length_runner import (Task, workload, digest, controls, session, selection_scope, guards, Recipes, VENDOR,
                           verified, measured_choice, confirm, valid, reject_or_raise)
from joint_ft import JointSession
from whole_controls import comparisons
from joint_searcher import inventory, search, decode, WholeBank, check_layout, recipe


class Policies(Recipes):
    def __init__(self,folder,identity,baseline,groups,offers=None):
        self.offers=offers or {}
        namespace=(['joint-extent-v1'] if identity.get('dynamic_rows') else
                   ['joint-v3',digest(self.offers)] if offers is not None else ['joint-v2'])
        super().__init__(folder,identity,namespace,baseline)
        self.groups=groups

    def is_sealed(self,folder):
        from model_policy import sealed
        return sealed(folder,require_binary=False)

    def admit(self,*policies):
        for policy in policies:
            if policy.keys()!=self.groups.keys():
                raise ValueError('Incomplete route table')
            for group,name in policy.items():
                if name==VENDOR:
                    continue
                if self.offers.get(name,{}).get(group)==name:
                    self.catalog.add(name)
                    continue
                sig,mask=decode(name)
                p=self.groups[group]
                if p.signature!=sig or not p.space.legal(mask):
                    raise ValueError('Incompatible graph recipe')
                self.catalog.add(name)

    def load(self):
        if not self.file.is_file():
            return None
        try:
            raw=json.loads(self.file.read_bytes())
            joint=raw['joint']
            self.admit(joint['common'],joint['specialized'],raw['routes'])
            if joint['required']:
                self.admit(joint['required'])
            if not isinstance(joint['kernels'],dict):
                raise ValueError('Invalid FlagTree choices')
            return super().load()
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            self.state='incompatible'
            return None


def layout_pair(groups,ledgers):
    """Match two already validated plans that differ only in slice materialization."""
    dense,views={},{}
    for ledger in ledgers.values():
        keys=ledger['groups']
        program=groups[keys[0]]
        borrow=getattr(program.space,'borrow',0)
        packed=program.space.families.get('parallel',0)
        if not packed or not borrow:
            return {}
        left=recipe(program.signature,packed)
        right=recipe(program.signature,packed|borrow)
        if not all(ledger['trials'].get(n,{}).get('weighted_ns')for n in (left,right)):
            return {}
        dense.update(dict.fromkeys(keys,left))
        views.update(dict.fromkeys(keys,right))
    if dense.keys()!=groups.keys() or dense==views:
        return {}
    return {'dense':dense,'views':views}


def preflight(task,plans):
    """Warm each actual extent once. Record wall cost separately from steady-state timings."""
    from bucket_policy import group
    from shape_routes import VENDOR
    calls=[]
    for entry,shape,(_,values) in task.warm_inputs:
        key=group(entry,shape)
        if shape in task.bank.hot.get(entry,()):
            key+='/exact-'+'x'.join(map(str,shape))
        baseline,_=task.bank.run(entry,values)
        for name in sorted({p[key]for p in plans}-{VENDOR}):
            y,event=task.bank.run(entry,values,name)
            if (not valid(y,baseline) or event['shape']!=shape or event['group']!=key
                    or event['applied']!=name or event['calls']!=1):
                raise ValueError('Unsupported live extent '+key+' '+name)
            if name.startswith('joint/'):
                check_layout(task.bank,entry,values,name,y)
            calls.append(event)
    task.write('joint-extents.json',calls)


def execute(m,job,env,data,prof,folder,config,rec,write,phase,check,vendor,tol,tp,params,*,schedules=False):
    start=time.monotonic()
    if schedules:
        import schedule_competition as sc
    bank=(sc.ScheduleBank if schedules else WholeBank)(data,vendor,tol,prof)
    task=Task(m,data,bank,config,folder,write,phase)
    task.warm_inputs=[]
    tuning,changes={},{}
    try:
        with controls(changes),session(tuning,counter=prof.pr32_count,factory=JointSession) as kernel,selection_scope(),guards():
            baseline=task.profile()
            check()
            phase('capture whole tensor graphs')
            groups=inventory(task)
            identity=workload(m,job,data['state'],env,data['native_public_output'],tol)
            identity.update(stream=digest(task.trace),datasets=baseline['datasets'],parameters=tp,
                            graphs={k:p.signature for k,p in groups.items()})
            probe_start=time.monotonic()
            if schedules and sc.USE_DYNAMIC_ROWS:
                # Admit shape-family choices only from a sealed, identical run.
                identity['dynamic_rows']=1
                declared={n:dict.fromkeys(groups,n)for n in sc.ROW_ROUTES}
                seed=Policies(folder,identity,m['a100'],groups,declared).load()
                if seed:
                    kernel.seeds=seed['joint']['kernels']
            offers=sc.compete(task,m['dtype'],check) if schedules else None
            cache=Policies(folder,identity,m['a100'],groups,offers)
            prev=cache.load()
            rec.update(lookup=cache.state,key=cache.key,origin=prev and prev['origin'],hit=False)
            write('cache-identity.json',dict(key=cache.key,parts={k:digest(v) for k,v in identity.items()},
                 lookup=cache.state,graphs=identity['graphs']))
            then=probe_start if schedules else time.monotonic()
            if prev:
                try:
                    kernel.seeds=prev['joint']['kernels']
                    replay={k:v if v.startswith('joint/') else VENDOR for k,v in prev['routes'].items()}
                    common,local,control=search(task,groups,dict(prev['joint'],choices=replay))
                    preflight(task,[common,local,prev['routes']]+([control] if control else []))
                    rec['hit']=True
                except Exception as exc:
                    reject_or_raise(exc)
                    rec['lookup']='failed_revalidation'
                    kernel.seeds={}
                    kernel.cache.clear()
                    kernel.exported.clear()
                    write('joint-cache-rejection.json',dict(reason=str(exc)[:480]))
            reference={}
            layout={}
            if not rec['hit']:
                common,local,control=search(task,groups)
                reference={key:ledger['original_winner'] for ledger in bank.report['search'].values()
                           if ledger.get('original_winner') for key in ledger['groups']}
                if reference:
                    cache.admit(reference)
                    layout=layout_pair(groups,bank.report['search'])
                    cache.admit(*layout.values())
                preflight(task,[common,local]+([control] if control else [])+
                          ([reference]if reference and reference!=common else [])+list(layout.values()))
            rec.update(prepare_s=time.monotonic()-then,total_prepare_s=time.monotonic()-start)
            cache.admit(common,local)
            extra=sc.controls(offers,common) if schedules else {}
            cache.admit(*extra.values())
            # A control that has a complete paired trial can also win on a
            # length group. Never discard a recovered winner before re-timing it.
            records,labels=comparisons(task.measure,common,local,previous=reference,control=control,
                                       layout={**layout,**extra},restored=prev['routes'] if rec['hit'] else None)
            forced=records['forced']
            tests=list(records.values())
            rec['measured_controls']=labels
            rec['emission_control']=labels.get('emitting')
            if schedules:
                rec['schedule_controls']={name:labels[name]for name in extra}
            if reference:
                rec['previous_scope']=labels['prior']
            if layout:
                rec['layout_control']={name:labels[name]for name in layout}
            choice,costs=measured_choice(tests,m['a100'])
            write('length-choice.json',dict(routes=choice,relative_to_eager=costs))
            if rec['hit']:
                saved=prev['routes']
                rec['choices_reused']=sum(saved[k]==choice[k] for k in choice)
                rec['choices_total']=len(choice)
            for attempt in range(len(choice)+1):
                label='trial-'+str(attempt)
                selected=task.measure(label,choice)
                if verified(selected,choice,m['a100']):
                    break
                pruned=confirm(selected['rows'],choice)
                if pruned==choice or not selected['score_check']['passed']:
                    pruned=dict.fromkeys(choice,VENDOR)
                choice=pruned
            if not verified(selected,choice,m['a100']):
                raise ValueError('No validated production policy')
            write('length-result.json',selected)
            for dest,name in [('eval',label),('public',label+'-public')]:
                write(dest+'.json',json.loads((folder/(name+'.json')).read_bytes()))
            check()
            if tp!=params(data['adapter']) or tp!=params(vendor):
                raise AssertionError('Parameter precision changed')
            rec.update(selected=choice, policy='joint', status='Success', task_calls=len(task.trace),
                score=selected['score'], xbench=selected['score_check'], vendor_score=baseline['main_score'],
                covered_batches=selected['compiled'], task_triton_launches=sum(t['inside']for t in selected['rows']),
                dispatched=selected['compiled']==len(task.trace), public_contract=selected['public'],verified_attempt=label)
            if rec['hit']:
                rec['final_reused']=sum(prev['routes'][k]==choice[k] for k in choice)
                rec['reused_batches']=sum(prev['routes'][t['group']]==t['route']for t in selected['rows'])
            rec['graph_batches']=selected['graph_batches']
            qualified=all(t['score_check']['passed'] and t['public'] and
                          t['graph_batches']==sum(r['route']!=VENDOR for r in t['rows']) and
                          not any(row['builds'] or row['tuning'] for row in t['rows']) for t in tests)
            if qualified:
                rec['length_cache']=cache.publish(folder,choice,selected,forced,
                  joint=dict(common=common,specialized=local,required=control,kernels=kernel.exported))
            else:
                rec['cache_blocked']='Incomplete joint-control score, coverage or stability'
    finally:
        write('joint-search.json',bank.report)
        write('flagtree-tuning.json',tuning)
        write('shape-profile.json',bank.stats)
        write('task-compat.json',changes)
