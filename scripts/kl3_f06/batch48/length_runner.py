"""Same-dtype whole-task selection and validation, scoped to an isolated P800 job."""
import collections
import copy
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import torch
from PIL import Image
from torch.utils._pytree import tree_flatten
from x_benchmark.eval.runner import run_eval, load_eval_config
from scoring_features import verified_sparse_features
from ft_runtime import session
from ft_generated import selection_scope
from task_compat import controls
from precision_gate import check_public
from model_search import sample_context, workload, batch_plan
from model_policy import digest, reject_or_raise, official_score
from shape_routes import Bank, catalog, guards
from bucket_policy import Recipes, group, VENDOR, summarize, winner, confirm, verified, measured_choice, executed


def fingerprint(entry, values):
    def sha(b):
        return hashlib.sha256(b).hexdigest()
    if entry != 'encode_images':
        return sha(json.dumps(list(values), ensure_ascii=False).encode())
    parts = []
    for v in values:
        if isinstance(v, Image.Image):
            p, b = (v.mode, *v.size), v.tobytes()
        elif isinstance(v, np.ndarray):
            p, b = (str(v.dtype), *v.shape), v.tobytes()
        elif isinstance(v, (bytes, bytearray)):
            p, b = ('bytes', len(v)), v
        elif isinstance(v, (str, Path)):
            p, b = ('file',), Path(v).read_bytes()
        else:
            raise ValueError("Unknown image type")
        parts.append([p, sha(b)])
    return sha(json.dumps(parts).encode())


def tensors(result):
    parts, _ = tree_flatten(result)
    return [torch.as_tensor(x) for x in parts if torch.is_tensor(x) or isinstance(x, np.ndarray)]


def valid(result, expected):
    a, b = tensors(result), tensors(expected)
    return (bool(a) and len(a) == len(b) and all(x.shape == y.shape and x.dtype == y.dtype
            and (torch.isfinite(x).all().item() if x.is_floating_point() else torch.equal(x, y))
            for x, y in zip(a, b)))


def calibration(bank, sample, plan, ref, data, measurements):
    entry, values = sample
    out, first = bank.run(entry, values, plan)
    if not first['inside']:
        raise ValueError('no measured F06 launch '+str(first))
    if not valid(out, ref):
        raise ValueError('incompatible output contract')
    if plan == 'residual_rows':
        from row_kernel import verify
        state=bank.stats[entry+'|'+plan]
        checks=state['notes'].setdefault('write_checks',{})
        for graph in state['audit']:
            for spec in graph['sites']:
                key=json.dumps(spec,sort_keys=True)
                if key not in checks:
                    dt={'torch.float32':torch.float32,'torch.float16':torch.float16}[spec['dtype']]
                    # Never admit a failed specialization on a later sample.
                    checks[key]=None
                    checks[key]=verify(spec['width'],dt,spec['eps'],spec['dual'])
                if not checks[key]:
                    raise ValueError('failed residual preflight')
    # A fixed specialization is admitted only after same-shape validation.
    # The complete scored stream is checked independently of these trials.
    if plan.startswith('fixed/'):
        master = getattr(data['native_fp32_adapter'], entry)(values)
        check = check_public(out, master, ref, bank.tol)
        if not check['contract_passed'] or not check['numerical_passed']:
            raise ValueError('fixed-shape public output outside the eager FP32 window')
    times = []
    for _ in range(3):
        _, ev = bank.run(entry, values, plan)
        if not ev['inside'] or ev['tuning'] or ev['builds']:
            raise ValueError('warm trial rebuilt or lacked pure F06 launches')
        times.append(ev['ns'])
    measurements[plan] = times


def rank(bank, samples, menu, cached, data, write, phase):
    attempts, ranking, rejected = {}, {}, {}
    unavailable = {}
    best, choice = {}, {}
    for key, group_samples in samples.items():
        v = []
        attempts[key] = v
        for idx, sample in enumerate(group_samples):
            entry, values = sample
            ref, _ = bank.run(entry, values)
            times = {VENDOR:[bank.run(entry, values)[1]['ns'] for _ in range(3)]}
            v.append(times)
            names = [cached[key]] if cached is not None else menu
            for plan in names:
                if plan == VENDOR or (plan.startswith('fixed/') and '/exact-' not in key):
                    continue
                if (key, plan) in rejected:
                    continue
                if (entry,plan) in unavailable:
                    rejected[key,plan]=unavailable[entry,plan]
                    continue
                phase('measure '+key+' '+plan)
                try:
                    calibration(bank, sample, plan, ref, data, times)
                except Exception as exc:
                    reject_or_raise(exc)
                    rejected[key, plan] = str(exc)[:700]
                    # A missing graph pattern is structural. A failed size,
                    # numeric comparison or timing never disables a different size.
                    if any(msg in str(exc) for msg in ('no repeated reduction boundary',
                                                       'no supported residual LayerNorm region')):
                        unavailable[entry,plan]='no applicable pattern in '+key
                write('ranking.json', dict(attempts=attempts, ranking=ranking,
                    rejected={'|'.join(k):e for k,e in rejected.items()}))
        ranking[key] = summarize(v)
        compiled = {k:t for k,t in ranking[key].items() if k != VENDOR}
        best[key] = winner(compiled) if compiled else VENDOR
        choice[key] = winner(ranking[key])
    write('ranking.json', dict(attempts=attempts, ranking=ranking, best=best, initial=choice,
                               rejected={'|'.join(k):e for k,e in rejected.items()}))
    return best, choice, ranking


class Task:
    def __init__(self, m, data, bank, config, folder, write, phase):
        self.m, self.data, self.bank = m, data, bank
        self.folder, self.config, self.write, self.phase = folder, config, write, phase
        self.context = sample_context(data)
        self.counts = batch_plan(m['config'], self.context)
        if not self.counts:
            raise ValueError('Unknown x-benchmark entry counts')
        self.trace = []
        self.samples = {}

    def profile(self):
        rows = []
        retained = collections.defaultdict(list)
        def observe(entry, values):
            key = fingerprint(entry, values)
            y, event = self.bank.run(entry, values, VENDOR, observe=True)
            event.update(digest=key, count=len(values))
            rows.append(event)
            # Keep only a bounded number of original inputs per geometry.
            # No embeddings, reference scores or model outputs enter the recipe.
            shape = event['shape']
            sample = retained[entry, shape]
            if len(sample) < (1 if entry == 'encode_images' else 2):
                sample.append((entry, [im.copy() if isinstance(im, Image.Image) else im for im in values]))
            return y
        result = self.evaluate('vendor-eval', observe)
        self.check(rows)
        for entry in self.counts:
            freq = collections.Counter(r['shape'] for r in rows if r['entry'] == entry)
            shape, count = freq.most_common(1)[0]
            if count >= 2:
                self.bank.hot[entry] = {shape}
        for t in rows:
            shape = t['shape']
            if shape in self.bank.hot.get(t['entry'], ()):
                t['group'] += '/exact-' + 'x'.join(map(str,shape))
        for key in sorted({t['group'] for t in rows}):
            ordered = sorted([t for t in rows if t['group'] == key], key=lambda t:t['shape'])
            out = []
            for i in (len(ordered)//3, 2*len(ordered)//3):
                row = ordered[i]
                sample = retained[row['entry'],row['shape']]
                obj = sample[min(len(sample)-1,len(out))]
                if not any(obj is s for s in out):
                    out.append(obj)
            self.samples[key] = out
        self.trace = [{k:t[k] for k in ('entry','count','shape','digest','group')} for t in rows]
        self.write('length-profile.json', dict(batches=self.trace, vendor=result['main_score'],
                       examples={k:[fingerprint(*v) for v in vs] for k,vs in self.samples.items()}))
        if hasattr(self, 'warm_inputs'):
            self.warm_inputs = [
                (entry,shape,chunk[0]) for (entry,shape),chunk in retained.items()]
        return result

    def check(self, rows):
        if collections.Counter(r['entry'] for r in rows) != self.counts:
            raise ValueError("Task input stream is incomplete")

    def evaluate(self, name, call):
        self.phase(name)
        a = copy.copy(self.bank.vendor)
        for entry in self.counts:
            def invoke(values, entry=entry):
                return call(entry, values)
            setattr(a, entry, invoke)
        path = self.folder/(name+'.json')
        with verified_sparse_features():
            result = run_eval(a, load_eval_config(self.config), path, 'cuda:0')
        if (result['status'] != 'Success' or result.get('main_score') is None
            or result['main_metric'] != self.m['config']['main_metric']
            or set(result['tasks']) != set(self.m['config']['tasks']) or not result['datasets']
            or (result.get('backend') == 'mteb' and result['mteb'] != self.m['mteb'])):
            raise RuntimeError('Incomplete evaluation '+str(result.get('error',''))[-520:])
        return result

    def public(self, recipes, label):
        outputs = {}
        for entry, (template, oracle, inputs) in self.context.items():
            # The public joint forward of a dual encoder is separate from
            # both scoring towers. Preserve and report its actual path.
            y, e = self.bank.run(entry, inputs, recipes, public=True)
            diag = check_public(y, oracle, template, self.bank.tol)
            if not diag['contract_passed'] or not valid(y, template):
                raise ValueError("Invalid published output")
            parts = [hashlib.sha256(z.detach().contiguous().cpu().reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()
                     for z in tensors(y)]
            outputs[entry] = dict(probe=e, comparison=diag, hashes=parts)
        self.write(label+'-public.json', outputs)
        return outputs

    def measure(self, name, recipes):
        rows = []
        public = self.public(recipes, name)
        from f06_total_route import check_public as check_compiled
        check_compiled(public)
        def invoke(entry, values):
            i = len(rows)
            ref = self.trace[i]
            h = fingerprint(entry, values)
            if ref['digest'] != h or ref['entry'] != entry or len(values) != ref['count']:
                raise ValueError('Scoring stream diverged from the measured task')
            # No profiling calls inside either timed model invocation.
            vendor_first = (i % 2 == 0) != getattr(self, "reverse_pairs", False)
            if vendor_first:
                base, v = self.bank.run(entry, values)
            y, e = self.bank.run(entry, values, recipes)
            if not vendor_first:
                base, v = self.bank.run(entry, values)
            if not valid(y, base) or e['shape'] != ref['shape'] or e['group'] != ref['group']:
                raise ValueError("Measured input or output contract changed")
            if not executed(e):
                raise ValueError("Missing execution evidence for the selected route")
            e.update(digest=h, count=len(values), vendor_ns=v['ns'], vendor_submits=v['submits'])
            rows.append(e)
            if len(rows) % 16 == 1:
                self.write('scoring-progress.json', dict(batches=len(rows), pass_name=name,
                           covered=sum(x['inside']>0 for x in rows)))
            return y
        result = self.evaluate(name, invoke)
        self.check(rows)
        evidence = dict(complete=True, expected=len(self.trace), rows=rows, routes=recipes, errors=0,
            public=all(x['comparison']['contract_passed'] for x in public.values()), score=result['main_score'],
            metric=result['main_metric'], datasets=result['datasets'], baseline=self.m['a100'],
            score_check=official_score(result['main_score'], self.m['a100']),
            ratio=sum(x['vendor_ns']for x in rows)/sum(x['ns']for x in rows),
            compiled=sum(x['inside']>0 for x in rows),graph_batches=sum(x.get('graph_count',0)>0 for x in rows))
        self.write('length-'+name+'.json',evidence)
        return evidence


@torch.no_grad()
def run(m, job, env, data, prof, folder, config, rec, write, phase, check, strategy=None):
    s = data['state']
    if (s['checkpoint']['revision'] != m['revision'] or s['model'] != m['model']
            or digest(s['input_manifest']) != m['input_sha256']):
        raise ValueError('Checkpoint or input mismatch')
    vendor = copy.copy(data['native_fp32_adapter'])
    if m['dtype'] == 'float16':
        vendor = copy.deepcopy(data['native_fp32_adapter'])
        if vendor.apply_fp16(True) != 'OK':
            raise ValueError("Native FP16 unavailable")
    def params(a):
        return dict(collections.Counter(str(t.dtype) for t in a.model.parameters() if t.is_floating_point()))
    tp = params(data['adapter'])
    if (vendor.model is data['adapter'].model or tp != params(vendor) or set(tp) != {'torch.'+m['dtype']}):
        raise ValueError('A matching vendor model of the same precision is required')
    rec.update(params=tp, vendor_params=params(vendor), matches_archived_input=True, input_sha256=m['input_sha256'])
    eps = .003 if m['dtype']=='float16' else .0003
    tol = dict(atol=eps, rtol=eps)
    if strategy is not None:
        return strategy(m, job, env, data, prof, folder, config, rec, write, phase, check,
                        vendor, tol, tp, params)
    bank = Bank(data, vendor, tol, prof)
    task = Task(m, data, bank, config, folder, write, phase)
    menu = catalog(m['dtype'])
    tuning, changes = {}, {}
    try:
        with controls(changes), session(tuning,counter=prof.pr32_count), selection_scope(), guards():
            baseline = task.profile()
            check()
            identity = workload(m,job,s,env,data['native_public_output'],tol)
            identity.update(stream=digest(task.trace),datasets=baseline['datasets'],parameters=tp)
            cache = Recipes(folder,identity,menu,m['a100'])
            prev = cache.load()
            rec.update(lookup=cache.state, key=cache.key, origin=prev and prev['origin'])
            write('cache-identity.json', dict(key=cache.key,catalog=menu,lookup=cache.state,
                   parts={k:digest(v)for k,v in identity.items()}))
            then=time.monotonic()
            if prev and prev['routes'].keys()==task.samples.keys():
                previous=prev['routes']
                tested, _, _=rank(bank,task.samples,menu,previous,data,write,phase)
                if tested==previous:
                    rec['hit']=True
                    best=choice=previous
                else:
                    rec['lookup']='failed_revalidation'
            if not rec.get('hit'):
                rec['hit']=False
                best,choice,ranking=rank(bank,task.samples,menu,None,data,write,phase)
            rec.update(prepare_s=time.monotonic()-then)
            write('flagtree-tuning.json',tuning)
            write('shape-profile.json',bank.stats)
            if not rec['hit']:
                forced=task.measure('forced',best)
                controls_measured=[forced]
                # Independent experiment: keep vendor GEMMs, activations and
                # attention intact and only fuse add + norm where legal.
                hybrid={k:'residual_rows' if 'residual_rows' in v else VENDOR
                        for k,v in ranking.items()}
                if 'residual_rows' in hybrid.values():
                    if hybrid == best:
                        rec['hybrid_control']='forced'
                    else:
                        controls_measured.append(task.measure('hybrid',hybrid))
                        rec['hybrid_control']='hybrid'
                # Keep the full F06 evidence independent of the production choice.
                choice, costs=measured_choice(controls_measured,m['a100'])
                write('length-choice.json',dict(routes=choice,relative_to_eager=costs))
            else:
                forced={}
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
                raise ValueError('No qualified task policy')
            write('length-result.json',selected)
            write('eval.json',json.loads((folder/(label+'.json')).read_bytes()))
            write('public.json',json.loads((folder/(label+'-public.json')).read_bytes()))
            check()
            if tp!=params(data['adapter']) or tp!=params(vendor):
                raise AssertionError("Dtype drift")
            rec.update(selected=choice, policy='length', status='Success', task_calls=len(task.trace),
                score=selected['score'], xbench=selected['score_check'], vendor_score=baseline['main_score'],
                covered_batches=selected['compiled'], task_triton_launches=sum(x['inside']for x in selected['rows']),
                dispatched=selected['compiled']==len(task.trace), public_contract=selected['public'], verified_attempt=label)
            if rec['hit'] and choice==previous:
                # A pure-eager replay has no compiler image of its own. Retain
                # the independently sealed search instead of replacing it.
                rec['reused_evidence']=prev['evidence']
            else:
                rec['length_cache']=cache.publish(folder,choice,selected,forced)
    finally:
        write('shape-profile.json',bank.stats)
        write('flagtree-tuning.json',tuning)
        write('task-compat.json',changes)
