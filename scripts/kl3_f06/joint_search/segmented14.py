"""Use the original adapter call for search and scoring. Run inside a fresh leased worker."""
import base64
import collections
import copy
import ctypes
import hashlib
import io
import os
from pathlib import Path
import sys
import time
from contextlib import contextmanager
from zipfile import ZipFile


def check_providers():
    disallowed = {'agent_ops','agent_kernels','flag_gems_agent','model_search','joint_runner',
                  'joint_ft','reunion','tensor_entry','masked14','ft_runtime','legacy_runner'}
    for name in tuple(sys.modules):
        if name.partition('.')[0] in disallowed:
            raise RuntimeError('Unexpected external operator or search provider '+name)


def install(folder, archive, expected):
    if hashlib.sha256(archive).hexdigest() != expected:
        raise ValueError('F06 wheel mismatch')
    site = folder/'site-n16n14'
    site.mkdir()
    with ZipFile(io.BytesIO(archive)) as wheel:
        wheel.extractall(site)
    return site


def activate(out, transport, job):
    import wheel14
    check_providers()
    if not __debug__ or any(n.split('.')[0] in ('f06','segmented_execution')
            or n.startswith('triton.experimental.graph_fusion') for n in sys.modules):
        raise RuntimeError('Expected an isolated F06 process')
    if os.environ.get('F06_EXPECTED_NATIVE_SHA256') != job['lib']:
        raise ValueError('Compiler identity mismatch')
    route = Path(os.environ['F06_ROUTE_CACHE_DIR'])
    if not route.is_dir() or any(route.iterdir()):
        raise RuntimeError('This profile requires an empty private route cache')
    site = install(out, base64.b64decode(wheel14.ARCHIVE, validate=True), wheel14.SHA256)
    sys.path[:0] = [str(site), str(out)]
    # Inductor may use fresh interpreters. The worker transport can contain another F06.
    os.environ['PYTHONPATH'] = os.pathsep.join(filter(None,[str(site), str(out), os.environ.get('PYTHONPATH')]))
    os.environ.update(BENCH_F06=str(site), F06_MODEL_EXECUTION='inductor', F06_DYNAMO_DYNAMIC='false',
                      F06_ACCEPTANCE_POLICY='a100_task_score', F06_SEARCH_PRUNING='calibrated',
                      FLAGTREE_P800_TILE_FUSION='auto', FLAGTREE_P800_ENGINE_SCHEDULE='auto')
    import f06
    if (f06.__version__ != wheel14.VERSION or f06.verify() != 141
            or site not in Path(f06.__file__).resolve().parents):
        raise ValueError('Unexpected F06 package')
    return dict(transport, wheel=wheel14.SHA256, version=wheel14.VERSION, site=str(site))


def prepare_probe(probe):
    # The legacy trace.so exported f06_phase. The task profiler has pr32_begin/end
    # instead. Remove just the post-validation machine-code dump, never selection.
    source = probe.read_text()
    start = "    phase('machine_code')\n"
    finish = "    state.update(state='forward_completed_task_pending'"
    if source.count(start) != 1 or source.count(finish) != 1:
        raise ValueError('Unexpected model probe')
    return compile(source[:source.index(start)] + source[source.index(finish):], str(probe), 'exec')


@contextmanager
def observe(write):
    # Same observation point as the original measure.py. Never replace a policy or graph.
    import segmented_execution as seg
    original = seg._select_segmented_path
    paths = {}
    def capture(adapter, entries, inputs, validate, tolerance, state, *args, **kw):
        try:
            return original(adapter, entries, inputs, validate, tolerance, state, *args, **kw)
        finally:
            paths[kw.get('policy') or 'default'] = dict(
                graphs=state.get('audit'), execution=state.get('segmented_execution'))
            write('all-path-audits.json', paths)
    seg._select_segmented_path = capture
    try:
        yield
    finally:
        seg._select_segmented_path = original


def bind(data, ind, seg, backend):
    """Mirror the task bindings of measure.py, including separate original towers."""
    state = data['state']
    record = state['segmented_execution']
    if (state['execution_mode'] != 'inductor' or record['fullgraph'] is not False
            or record['dynamic'] is not False or not state['f06_admitted']
            or not callable(data['selected'])):
        raise ValueError('No admitted original segmented path')
    policy = (record.get('public_selection') or {}).get('route')
    calls = {'forward': data['selected']}
    audits = {}
    for entry in ('encode_images','encode_texts'):
        fn = getattr(data['adapter'], entry, None)
        if callable(fn):
            audit = audits[entry] = []
            tol = {k: state['numerical_validation'][k] for k in ('atol','rtol')}
            lower = backend(seg, ind, state, {'selection': {'route': policy}},
                            tol, audit, data['a'].key+'-'+entry)
            calls[entry] = seg._compile_forward(fn, backend=lower, fullgraph=False, dynamic=False)
    return calls, policy, audits


def measure(fn, values, sync, profiler=None):
    counters = (ctypes.c_uint64*4)()
    sample = ctypes.create_string_buffer(160)
    sync()
    if profiler is not None:
        profiler.pr32_begin()
    try:
        start = time.perf_counter_ns()
        result = fn(values)
        sync()
        ns = time.perf_counter_ns() - start
    finally:
        if profiler is not None:
            profiler.pr32_end(counters, sample)
    if counters[3]:
        raise RuntimeError('Device launch error in segmented evaluation')
    return result, ns, list(counters)


def task_plan(config, calls):
    from score14 import batch_plan
    if config['tasks'] != ['Vidore3ComputerScienceRetrieval.v2']:
        return batch_plan(config, calls)
    # The pinned split has 215 queries and 1360 pages. A native evaluator
    # bypassing the adapter must not count as a completed F06 run.
    variant = config.get('variant')
    if variant == 'vidore' and config['batch_size'] == 8:
        counts = {'encode_texts':27, 'encode_images':170}
    elif variant == 'vidore_rerank' and config['batch_size'] == 4 and config.get('top_k') == 20:
        counts = {'forward':1075}
    else:
        return {}
    return counts if counts.keys() <= calls.keys() else {}


def batch_digest(entry, values):
    from score14 import digest, fingerprint
    if entry == 'forward' and len(values) and isinstance(values[0], (tuple,list)) and len(values[0]) == 3:
        # Cross-encoder triples contain the actual page, not a stable filename.
        return digest([[query, text, None if page is None else fingerprint('encode_images',[page])]
                       for query, text, page in values])
    return fingerprint(entry, values)


def evaluate_stream(label, adapter, calls, counts, sync, evaluate, profiler=None):
    rows = []
    instance = copy.copy(adapter)
    for name in counts:
        def invoke(values, entry=name):
            key = batch_digest(entry, values)
            result, ns, counters = measure(calls[entry], values, sync, profiler)
            row = dict(entry=entry, size=len(values), input_sha256=key, ns=ns)
            if profiler is not None:
                row['submits'] = counters
            rows.append(row)
            return result
        setattr(instance, name, invoke)
    result = evaluate(label, instance)
    sync()
    if collections.Counter(r['entry'] for r in rows) != counts:
        raise ValueError('Incomplete task stream '+label)
    return rows, result


def paired_stream(vendor, adapter, calls, counts, sync, evaluate, profiler, write):
    """Run both complete orders. Exclude cold compilation and the profiler from times."""
    series, scores, elapsed = None, {}, collections.defaultdict(list)
    for label in ('warm-eager','warm-f06','a-eager','a-f06','b-f06','b-eager','coverage-f06'):
        variant = label.split('-')[1]
        target = vendor if variant == 'eager' else adapter
        bound = {k:getattr(vendor,k) for k in counts} if variant == 'eager' else calls
        observed = label.startswith('coverage')
        rows, result = evaluate_stream(label, target, bound, counts, sync, evaluate,
                                       profiler if observed else None)
        write(label+'-batches.json', rows)
        fingerprint = [(r['entry'], r['size'], r['input_sha256']) for r in rows]
        if series is None:
            series = fingerprint, result['datasets']
        if (fingerprint, result['datasets']) != series:
            raise ValueError('Changed task inputs or dataset '+label)
        score = result['main_score']
        if scores.setdefault(variant,score) != score:
            raise ValueError('Nonrepeatable score '+label)
        if label.startswith(('a-','b-')):
            elapsed[variant].append(sum(r['ns'] for r in rows)/1e9)
        if observed:
            covered = sum(r['submits'][1] > 0 for r in rows)
            launches = sum(r['submits'][1] for r in rows)
    totals = {k:sum(v)/len(v) for k,v in elapsed.items()}
    return dict(seconds=totals, rounds=dict(elapsed), speedup=totals['eager']/totals['f06'],
                scores=scores, batches=len(rows), covered_batches=covered,
                task_triton_launches=launches, datasets=series[1])


def run(m, data, prof, folder, config, rec, write, phase, check):
    import torch
    import segmented_execution as seg
    from task_paths import selected_task_backend
    from score14 import digest, official_score
    from scoring_features import verified_sparse_features
    from x_benchmark.eval.runner import run_eval, load_eval_config
    from triton.experimental.graph_fusion import _model_inductor as ind
    s = data['state']
    if (s['checkpoint']['revision'] != m['revision'] or s['model'] != m['model']
            or s['dtype'] != m['dtype'] or digest(s['input_manifest']) != m['input_sha256']):
        raise ValueError('Input/checkpoint mismatch')
    if s['complete_output_validation'].get('contract_passed') is not True:
        raise ValueError('Missing complete public output contract')
    calls, policy, audits = bind(data, ind, seg, selected_task_backend)
    counts = task_plan(m['config'], calls)
    if not counts:
        raise ValueError('Unknown evaluation task contract')
    rec.update(policy=policy, profile='segmented14-n16n14', input_sha256=m['input_sha256'],
               entries=list(counts), public=s['complete_output_validation'], cold=s['cold_seconds'])
    write('path-audits.json', s['audit'])
    write('selection14.json', s['segmented_execution'])
    vendor = copy.copy(data['native_fp32_adapter'])
    if m['dtype'] == 'float16':
        vendor = copy.deepcopy(data['native_fp32_adapter'])
        if vendor.apply_fp16(True) != 'OK':
            raise ValueError('Vendor precision unavailable')
    def params(a):
        return collections.Counter(str(t.dtype) for t in a.model.parameters() if t.is_floating_point())
    if (vendor.model is data['adapter'].model or params(vendor) != params(data['adapter'])
            or set(params(vendor)) != {'torch.'+m['dtype']}):
        raise ValueError('Different vendor model precision')
    recall = {}
    def evaluate(label, instance):
        check()
        phase(label)
        with verified_sparse_features():
            result = run_eval(instance,load_eval_config(config),folder/(label+'.json'),'cuda:0')
        if (result['status'] != 'Success' or result.get('main_score') is None
                or result['main_metric'] != m['config']['main_metric']
                or set(result['tasks']) != set(m['config']['tasks']) or not result['datasets']
                or (result.get('backend') == 'mteb' and result['mteb'] != m['mteb'])):
            raise RuntimeError('Incomplete task '+label+' '+str(result.get('error',''))[-520:])
        if m['config'].get('variant') == 'vidore_rerank':
            path = Path(result['recall_predictions_path']) / (result['tasks'][0]+'_predictions.json')
            h = hashlib.sha256(path.read_bytes()).hexdigest()
            if result['top_k'] != m['config']['top_k'] or recall.setdefault('sha256',h) != h:
                raise ValueError('Changed recall candidates')
            rec['recall'] = dict(path=str(path), sha256=h, top_k=result['top_k'])
        return result
    try:
        result = paired_stream(vendor, data['adapter'], calls, counts, torch.cuda.synchronize,
                               evaluate, prof, write)
    finally:
        write('task-audits.json', dict(policy=policy, towers=audits, forward=s['audit']))
    rec.update(**result, status='Success', matches_archived_input=True, score=result['scores']['f06'],
               official=official_score(result['scores']['f06'],m['a100']),
               vendor_official=official_score(result['scores']['eager'],m['a100']))
