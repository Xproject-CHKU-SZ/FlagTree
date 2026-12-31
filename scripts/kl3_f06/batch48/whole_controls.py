"""One complete timing stream for each distinct plan, including previously cached choices."""
def comparisons(measure,common,local,*,previous=None,control=None,layout=None,restored=None):
    records={}
    by_policy={}
    labels={}
    for name,plan in [('forced',common),('prior',previous),('specialized',local),('emitting',control),
                      *(layout or {}).items(),('restored',restored)]:
        if not plan:
            continue
        if plan.keys()!=common.keys():
            raise ValueError('Incomplete whole-task comparison')
        key=tuple(sorted(plan.items()))
        if key not in by_policy:
            result=measure(name,plan)
            if result['routes']!=plan:
                raise ValueError('Runner changed a measured plan')
            records[name]=result
            by_policy[key]=name
        labels[name]=by_policy[key]
    return records,labels
