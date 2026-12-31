"""Publish a separate vendor-only worker with the prior full-task timing protocol."""
import argparse
import json
import sys
from scripts.log_archive import LogPath as Path
import stock_release as stock

HERE = Path(__file__).resolve().parent
PAIRED = Path('work/2026-12-19/pr32-f06-749/unified/delegated-tuning/paired/operators/auto/joint/stock-full/instrumented3')
BASE = {
    'assess.py': 'fa9c65a8eed4f918ce71c952b7a98ffc92b5b53b6422be04dc7f19e30e073498',
    'measure.py': 'd7cbd420f8b318ba0fcae2de7256da5766d1a5747397d9f3fc94a73870abe12b',
    'stream.py': 'f21aa669a095f96f9787c6fb7ee0c43a8c4a5ac579def6c392ca4a271883543b',
}
ENV = dict(F06_OPERATOR_PROVIDER='vendor_only', F06_MODEL_EXECUTION='segmented',
           F06_DYNAMO_DYNAMIC='none', F06_ACCEPTANCE_POLICY='a100_task_score',
           BENCH_CLEAN_TIMING='1', XMLIR_LAYER_NORM_ALIGN_GPU='1',
           F06_EXPECTED_NATIVE_SHA256=stock.PINS['native_sha256'])


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Changed runner anchor: ' + before)
    return source.replace(before, after)


def splice(source, left, right, body):
    start = source.index(left)
    return replace(source, source[start:source.index(right, start)], body)


def sources(parent=None):
    files = stock.sources(parent)
    for name, expected in BASE.items():
        files[name] = stock.checked(PAIRED/name, expected).decode()
    for name in ('vendor_only.py', 'vendor_projections.py', 'vendor_audit.py'):
        files[name] = (HERE/name).read_text()
    files['input_leaves.py'] = (HERE.parent/'feature_binding/input_leaves.py').read_text()
    binding = (HERE.parent/'dynamic/shape_binding.py').read_text()
    binding = replace(binding, 'if t.ndim == 2 and t.dtype in', 'if t.ndim in (2, 3) and t.dtype in')
    files['shape_binding.py'] = replace(binding, 'from torch.utils._pytree import tree_leaves',
                                       'from input_leaves import feature_leaves as tree_leaves')
    # Both public and separate tower entries go through the same selector.
    measure = splice(files['measure.py'], 'original_path = seg._select_segmented_path',
                     'receipt = dict(model=case', '''from vendor_only import VendorSelection, forbid_generated_kernels
forbid_generated_kernels()
vendor = VendorSelection()
select = vendor.select
''')
    measure = splice(measure, '                from triton.experimental.graph_fusion import _model_inductor as ind',
                     '                setattr(task_adapter,entry,', '''                tower_audit[entry]=[]
                optimized=vendor.tower(model_adapter,entry,tower_audit[entry])
''')
    measure = replace(measure, '        paired_task=TimedStream', '''        receipt['before_task']=vendor.counts()
        paired_task=TimedStream''')
    measure = replace(measure, "    receipt['phase']='done'", """    receipt['vendor_policy']=dict(route=vendor.route, graphs=vendor.graphs,
        entries=vendor.entries, after=vendor.counts(), operator_provider='vendor_only')
    receipt['phase']='done'""")
    files['measure.py'] = measure
    # Leave original inputs, model loading, FP32 oracle and validation untouched.
    probe = splice(files['model_probe.py'], '    explicit_chinese_clip = (', '    segment_entries = None',
                   '    explicit_chinese_clip = False\n')
    probe = splice(probe, "        if explicit_chinese_clip:\n            from chinese_clip_attention",
                   "        state['cold_seconds'] = state['segmented_execution']", """        selected, selected_route = select_segmented(adapter, segment_entries, inputs, validate_model,
            dict(atol=tolerance, rtol=tolerance), state, torch.cuda.synchronize, dynamic=dynamic)
        state['candidate_selection_policy'] = 'vendor_only'
""")
    files['model_probe.py'] = probe
    manifest = json.loads(files['runner-files.json'])
    manifest['model_probe.py'] = stock.sha(probe.encode())
    files['runner-files.json'] = json.dumps(manifest, sort_keys=True, indent=2) + '\n'
    entry = splice(files['assess.py'], "    require(env.get('F06_MODEL_EXECUTION'",
                   "    for key in ('F06_ROUTE_CACHE_DIR'", """    require(stock.get('provider') == 'vendor_only' and stock.get('generated_kernels') is False
            and env.get('F06_OPERATOR_PROVIDER') == 'vendor_only'
            and env.get('F06_MODEL_EXECUTION') == 'segmented' and env.get('F06_DYNAMO_DYNAMIC') == 'none',
            'Unexpected capture policy or operator provider')
""")
    entry = replace(entry, "'row_kernel','residual_rows'", """'agent_ops','agent_kernels','flag_gems_agent','vendor_sdpa',
                     'row_kernel','residual_rows'""")
    entry = replace(entry, "        require(Path(env[key]).resolve().is_relative_to(out), 'Foreign cache '+key)",
                    """        cache = Path(env[key]).resolve()
        require(cache != out and cache.is_relative_to(out) and
                (not cache.exists() or not any(cache.iterdir())), 'Foreign or populated cache '+key)""")
    entry = replace(entry, "    summary = dict(phase='done'", """    from vendor_audit import verify_execution
    proof = verify_execution(out, receipt, stock, os.environ)
    summary = dict(vendor_only=proof, phase='done'""")
    files['assess.py'] = replace(entry, "provider='F06 + vendor'", "provider='F06 scheduling + vendor operators only'")
    for name, text in files.items():
        if name.endswith('.py'):
            compile(text, name, 'exec')
    return files


def configure(record):
    record.update(provider='vendor_only', generated_kernels=False, environment=ENV.copy(),
                  paired_inputs=BASE.copy(), allowed_routes=['vendor_eager', 'vendor_grouped_linear'])


def verify_policy(record):
    expected = {}
    configure(expected)
    if (any(record.get(k) != v for k, v in expected.items()) or record.get('flag_gems') is not False
            or record.get('delegate') is not False or record.get('entry') != 'assess.py'
            or record.get('execution') != 'observe.py'):
        raise ValueError('Wrong vendor-only profile')


def verify(folder):
    return stock.verify(folder, provider=sys.modules[__name__])


def publish(folder):
    return stock.publish(folder, provider=sys.modules[__name__])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = (verify if args.check else publish)(args.output)
    print(result['provider'], len(result['files']), stock.sha((Path(args.output)/'stock.json').read_bytes()))
