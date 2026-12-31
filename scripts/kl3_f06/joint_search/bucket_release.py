"""Rebuild the archived masked-sequence F06 payload and pair it with vendor eager."""
import base64
import hashlib
import json
import shutil
import subprocess
import zipfile
from scripts.log_archive import LogPath as Path

HERE = Path(__file__).resolve().parent
BASE = 'a48db299051a5c5b1af81dabfad7685bc05eea08be9355215a7d7fbc9740212e'
SOURCE = 'eab11af7d12f9f80421bade07bccf3515953f52f394dafd48e23cead29f3b80a'
NATIVE = '41b3428667a08ee0d8ed69c2e6057d0629e9da5d0f50def1d4c00a6032b7c489'
VERSION = '0.3.90+v51e.bucket20261214.dawn'


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def read(f):
    return json.loads(f.read_bytes())


def write(f, data):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data, sort_keys=True, indent=2)+'\n')


def replace(text, a, b):
    if text.count(a) != 1:
        raise ValueError(a)
    return text.replace(a, b)


def observe_compilation(dest, measure):
    """Use the benchmark's M34 observer only outside timed regions."""
    stream = dest/'stream.py'
    src = stream.read_text()
    src = replace(src, 'from score_policy import score_result', '''from score_policy import score_result
from contextlib import contextmanager


@contextmanager
def compile_observer(receipt, phase, interval=90):
    from loader_compat import start_python_stack_monitor
    record = receipt.setdefault('compile_diagnostics', {}).setdefault(phase, {})
    stop = start_python_stack_monitor(record, interval_seconds=interval)
    try:
        yield
    finally:
        stop()
    if not record['stopped']:
        raise RuntimeError('Stack observer is still active before timing')
''')
    # Only the first evaluation can compile cold buckets. Stop before the paired pass.
    call, = [line for line in src.splitlines() if line.startswith('        result=evaluate(')]
    stream.write_text(replace(src, call, "        with compile_observer(receipt, 'score'):\n    " + call))
    begin = measure.index('    import faulthandler')
    end = measure.index('    sync()\n    receipt["wall_first_select_seconds"]', begin)
    measure = measure[:begin] + """    from stream import compile_observer
    with compile_observer(receipt, 'select'):
        cold_start=time.perf_counter()
        fn,name=select(adapter,entries,inputs,validate,tolerance,state,sync,**kwargs)
""" + measure[end:]
    # Drop the separate daemon that sampled model frames across timed calls.
    daemon, = [line for line in measure.splitlines() if line.startswith('        exec(') and 'scoring-samples.jsonl' in line]
    measure = replace(measure, daemon+'\n', '')
    begin = measure.index('            import faulthandler')
    end = measure.index('        torch.cuda.synchronize()', begin)
    call, = [line for line in measure[begin:end].splitlines() if 'result=paired_task.measure(' in line]
    return measure[:begin] + '            ' + call.strip() + '\n' + measure[end:]


def manifest(p):
    return {str(f.relative_to(p)):digest(f) for f in sorted(p.rglob('*')) if f.is_file()}


def wheel(site, version):
    metadata, = site.glob('*.dist-info')
    info = site / ('f06_p800-'+VERSION+'.dist-info')
    metadata.rename(info)
    for f in (site/'f06/__init__.py', info/'METADATA'):
        f.write_text(f.read_text().replace(version, VERSION))
    data = read(site/'f06/manifest.json')
    data.update(version=VERSION, source='archived F06 '+SOURCE,
                files={'_vendor/'+k:v for k,v in manifest(site/'f06/_vendor').items()})
    write(site/'f06/manifest.json', data)
    contents = []
    for f in sorted(site.rglob('*')):
        if f.is_file() and f != info/'RECORD':
            h = base64.urlsafe_b64encode(bytes.fromhex(digest(f))).decode().rstrip('=')
            contents.append(f"{f.relative_to(site)},sha256={h},{f.stat().st_size}")
    contents.append(f"{info.name}/RECORD,,")
    (info/'RECORD').write_text('\n'.join(contents)+'\n')
    pkg = site.parent/'packages'/('f06_p800-'+VERSION+'-py3-none-any.whl')
    pkg.parent.mkdir()
    with zipfile.ZipFile(pkg, 'w') as z:
        for name in manifest(site):
            z.writestr(zipfile.ZipInfo(name), (site/name).read_bytes(), zipfile.ZIP_DEFLATED)
    return digest(pkg), len(data['files'])


def build(base, archive, native, dest):
    assert digest(base/'stock.json') == BASE and digest(archive/'manifest.json') == SOURCE
    old = read(base/'stock.json')
    assert all(digest(base/k)==h for k,h in old['files'].items())
    hashes = read(archive/'manifest.json')
    assert len(hashes)==236 and all(digest(archive/'tree/python'/k)==h for k,h in hashes.items())
    assert native['_C/libtriton.so']==NATIVE
    dest.mkdir(parents=True)
    for k in old['files']:
        if k.startswith(('vendor_', 'packages/', 'overlay.py', 'cluster.bc')):
            continue
        target = dest/k
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(base/k, target)
    payload = dest/'site/f06/_vendor'
    subprocess.run(['patch','--batch','--fuzz=0','-p1','-d',str(payload)],
                   input=(HERE/'bucket14.patch').read_bytes(),check=True)
    expected = {k.removeprefix('triton/experimental/'):v
                for k,v in hashes.items() if k.startswith('triton/experimental/')}
    assert len(expected) == 140
    assert manifest(payload) == dict(expected, **{'__init__.py':old['files']['site/f06/_vendor/__init__.py']})
    sha, count = wheel(dest/'site', old['version'])
    for k in ('bucket_entry.py', 'bucket_trace.py'):
        shutil.copyfile(HERE/k, dest/k)
    write(dest/'native-files.json',native)
    p=dest/'assess.py'
    s=p.read_text()
    s=s[:s.index('    # The packaged')] + "    env['TRITON_BACKENDS_IN_TREE'] = '1'\n\n\n" + s[s.index('class Guard:'):]
    s=s.replace("'vendor_only'", "'f06_bucket14'").replace("stock.get('generated_kernels') is False", "stock.get('generated_kernels') is True")
    s=s[:s.index('    # Keep the private overlay')] + s[s.index("    root, = find_spec"):]
    s=s[:s.index('    # The archived observer')] + s[s.index("    runpy.run_path(str(stage/'observe.py')"):]
    s=s[:s.index('    from vendor_audit')] + """    proof = json.loads((out/'bucket-launches.json').read_bytes())['summary']
    if not (proof == receipt['score_launches'] and proof['batches_called']==receipt['stream']['batches']
            and proof['batches_issued']==proof['batches_called']):
        raise RuntimeError('Missing scored calls')
    summary = dict(bucket14=proof,phase='done',status='Success',policy=receipt['selection']['route'],
                   score=task['score'],passed=task['passed_5pct'],provider='f06_bucket14',
""" + s[s.index("                   wheel=case['wheel']"):]
    p.write_text(s)
    p=dest/'observe.py'
    s=p.read_text()
    s=s[:s.index('from triton.backends.xpu.dma_pipeline')] + """import triton
root=Path(triton.__file__).resolve().parent
assert root==stage/'runtime/triton'
verified={k:hashlib.sha256((root/k).read_bytes()).hexdigest() for k in json.loads((stage/'native-files.json').read_bytes())}
assert verified==json.loads((stage/'native-files.json').read_bytes())
(out/'backend-fingerprint.json').write_text(json.dumps(dict(files=verified,native=actual)))
""" + s[s.index('frozen=json.loads'):]
    p.write_text(s)
    p=dest/'measure.py'
    s=p.read_text()
    s=s[:s.index('from vendor_only')] + """from bucket_entry import BucketComparison
vendor = BucketComparison(case['input_shapes'])
""" + s[s.index('select = vendor.select'):]
    s=replace(s, "paired_task.record('forward',runtime['call'])","paired_task.record('forward',vendor.task(model_adapter))")
    s=s[:s.index('        issued=set()')] + """        from bucket_trace import save_proof
        receipt['score_launches']=save_proof(dest, paired_task, vendor)
""" + s[s.index("        ref=case['a100']"):]
    s = observe_compilation(dest, s)
    p.write_text(s.replace('vendor_only','f06_bucket14').replace('vendor_policy','bucket_policy'))
    p=dest/'model_probe.py'
    p.write_text(replace(p.read_text(), "'vendor_only'", "'f06_bucket14'"))
    frozen=dest/'runner-files.json'
    write(frozen,{k:digest(dest/k) for k in read(frozen)})
    pins=dict(old['pins'],wheel=sha,native_sha256=NATIVE,runner_sha256=digest(frozen),
              cluster_libdevice=native['backends/xpu/xpu3/lib/libdevice-xpu3.bc'])
    pins.pop('dma_tool_sha256')
    env=dict(old['environment'],F06_OPERATOR_PROVIDER='f06_bucket14',F06_EXPECTED_NATIVE_SHA256=NATIVE,
             TRITON_BACKENDS_IN_TREE='1')
    record=dict(experiment='masked_sequence_buckets',environment=env,pins=pins,version=VERSION,
                generated_kernels=True,source=SOURCE,base=BASE,manifest_files=count,entry='assess.py',
                provider='f06_bucket14',delegate=False,flag_gems=False,files=manifest(dest))
    write(dest/'stock.json',record)
    return record
