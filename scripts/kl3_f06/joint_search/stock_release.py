"""Reassemble the archived pre-delegation release without importing any tuning runtime."""
import argparse
import hashlib
import json
import os
from pathlib import PurePosixPath
import tempfile
import zipfile

from scripts.log_archive import LogPath as Path

HERE = Path(__file__).resolve().parent
BASE = Path('work/2026-12-14/f06-retest-749-sept-align')
NATIVE = Path('work/2026-12-10/reuse5-general-coverage')
DMA = Path('work/2026-12-10/bge-general-reuse2')
AUDIT = 'b1c7847fe3b003ecb1c7af3f2425b5c636d91c14fe6cb50bbbb2653d1f7f03bd'
VERSION = '0.3.90+v51e.retest20261214.n16n14'
PINS = {
    'wheel': 'a111a40f5f28c612b64624a55035053ff7585c58980f8e3f93fbeb1e55dfcb94',
    'native_sha256': 'c9b00af6229c7a832efcfac559aae19351025f6f73af8db4541b71e1b6b2b2f5',
    'dma_tool_sha256': '5dc7a43ef992d9a59311021f9a8a6036e42e2ff4388068394aa0c573b79c2908',
    'cluster_libdevice': '2442ec6dfbbf4019d28671afa601339807c0fced5d15a6af2f375284f5b454c5',
    'runner_sha256': 'b1773481d4d9f9e1e4454e54fa8d7144ed2b5895442c6d09787b242bdfb8b7f7',
    'xdnn_sha256': '34b3d4d921fbcea111f8e7abbb226aa9ecd1ad16fdd0bab98604a6ffc4626977',
}
MEASURE = '35cc6aa897759b1503ca8b579ef54161aa2045d9e5a378ccdff0abcf2e2a1cba'
TRACE = '49ea6969013746f88125857bff88bf9f3040c2394ffd0917165a8899f7675846'
NATIVE_WHEEL = '48495eaf9f98f8a45bd4617c7e25af0d9fcd4a4a59a0bab10880c5f0f63e19d5'
DMA_WHEEL = '353de321fb32dac7c4c8c28630d584cb09cc85740a055c793635086e7966761b'
PUBLISHED = '4338740461a0950b9ca416478da5d013d8dcc2a8885d9839a53da89210acf61e'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, expected):
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError('Archived file mismatch: ' + str(path))
    return data


def captured(base, name, digest):
    # The executable measurement includes the original observer's monitoring
    # hooks. The template at the campaign root is a different file.
    for p in sorted((base / 'cases').glob('*/'+name)):
        data = p.read_bytes()
        if sha(data) == digest:
            return data
    raise FileNotFoundError('No archived copy matching ' + name + ' ' + digest)


def sources(parent=None):
    # The old API passes a later trial directory. Only the frozen campaign
    # is an admissible source for computation and timing in this release.
    base = Path(parent) if parent and (Path(parent)/'input-audit.json').is_file() else BASE
    pins = json.loads(checked(base/'input-audit.json', AUDIT))['frozen']
    def read(name):
        return checked(base/name, pins[name])
    manifest = json.loads(read('runner-files.json'))
    files = {name: checked(base/name, expect).decode() for name, expect in manifest.items()}
    for name in ('observe.py', 'trace_engine.py', 'scoring_features.py', 'failure_evidence.py',
                 'timing_guard.py', 'overlay.py', 'collect_evidence.py', 'runner-files.json'):
        files[name] = read(name).decode()
    files['published_replay.py'] = checked(Path('work/2026-12-04/p800-config-retest/published_replay.py'),
                                           PUBLISHED).decode()
    files['measure.py'] = captured(base, 'measure.py', MEASURE).decode()
    files['assess.py'] = (HERE/'stock_entry.py').read_text()
    if sha(files['segmented_execution.py'].encode()) != PINS['runner_sha256']:
        raise ValueError('Incorrect subgraph selector')
    for name, code in files.items():
        if name.endswith('.py'):
            compile(code, name, 'exec')
    return files


def packages():
    base = BASE.parent/'f06-retest-749'
    wheels = ((base/('f06_p800-'+VERSION+'-py3-none-any.whl'), PINS['wheel']),
              (NATIVE/'flagtree_p800_native-0.1+periodic.c9b00af6229c-cp310-cp310-linux_x86_64.whl', NATIVE_WHEEL),
              (DMA/'flagtree_p800_dma-0.1+dma.5dc7a43ef992-py3-none-linux_x86_64.whl', DMA_WHEEL))
    return wheels


def verify(folder, *, provider=None):
    folder = Path(folder)
    meta = json.loads((folder/'stock.json').read_bytes())
    if provider is None and meta.get('provider') is not None:
        raise ValueError('Wrong release profile')
    if provider is not None:
        provider.verify_policy(meta)
    runner = (sources if provider is None else provider.sources)()
    if meta['pins'] != PINS or meta['version'] != VERSION:
        raise ValueError('Unexpected runtime')
    expected = set(meta['files']) | {'stock.json'}
    actual = {str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file() or p.is_symlink()}
    if actual != expected:
        raise ValueError('Unexpected release files ' + str(actual ^ expected))
    for name, h in meta['files'].items():
        if (folder/name).is_symlink():
            raise ValueError('Unpinned symlink')
        checked(folder/name, h)
    for name, text in runner.items():
        checked(folder/name, sha(text.encode()))
    for path, h in packages():
        checked(folder/'packages'/path.name, h)
    checked(folder/'trace.so', TRACE)
    checked(folder/'cluster.bc', PINS['cluster_libdevice'])
    with zipfile.ZipFile(folder/'packages'/packages()[0][0].name) as wheel:
        members = [k for k in wheel.namelist() if not k.endswith('/')]
        for k in members:
            checked(folder/'site'/k, sha(wheel.read(k)))
        if set(meta['files']) != (set(runner) | {'site/'+k for k in members}
                                  | {'packages/'+p.name for p,_ in packages()} | {'trace.so','cluster.bc'}):
            raise ValueError('Unexpected source in stock release')
    files = json.loads((folder/'site/f06/manifest.json').read_bytes())['files']
    if len(files) != 141:
        raise ValueError('Historical F06 inventory changed')
    for k, h in files.items():
        checked(folder/'site/f06'/k, h)
    for (pkg,_), member, key in zip(packages()[1:],
        ('triton/_C/libtriton.so','triton/backends/xpu/bin/xpu-dma-opt'), ('native_sha256','dma_tool_sha256')):
        with zipfile.ZipFile(folder/'packages'/pkg.name) as wheel:
            with wheel.open(member) as stream:
                d = hashlib.sha256()
                for chunk in iter(lambda:stream.read(1<<20),b''):
                    d.update(chunk)
                if d.hexdigest() != PINS[key]:
                    raise ValueError('Native code mismatch: '+member)
    return meta


def publish(folder, *, provider=None):
    folder = Path(folder)
    if folder.exists():
        return verify(folder, provider=provider)
    folder.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        root = Path(temp)/'stock'
        inventory = {}
        def add(name, data):
            p = PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or name in inventory:
                raise ValueError('Invalid package entry')
            dst = root/name
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(data)
            inventory[name] = sha(data)
        runner = (sources if provider is None else provider.sources)()
        for name, text in runner.items():
            add(name, text.encode())
        for wheel, h in packages():
            add('packages/'+wheel.name, checked(wheel,h))
        with zipfile.ZipFile(root/'packages'/packages()[0][0].name) as whl:
            for name in whl.namelist():
                if not name.endswith('/'):
                    add('site/'+name,whl.read(name))
        add('cluster.bc',checked(BASE/'cluster.bc',PINS['cluster_libdevice']))
        add('trace.so',captured(BASE,'trace.so',TRACE))
        record = dict(version=VERSION,pins=PINS,files=inventory,entry='assess.py',execution='observe.py',
                      campaign=BASE.name,manifest_files=141,flag_gems=False,delegate=False,
                      environment=dict(F06_DYNAMO_DYNAMIC='false', F06_MODEL_EXECUTION='inductor',
                                       F06_ACCEPTANCE_POLICY='a100_task_score',
                                       F06_EXPECTED_NATIVE_SHA256=PINS['native_sha256'],
                                       BENCH_CLEAN_TIMING='1', XMLIR_LAYER_NORM_ALIGN_GPU='1'))
        if provider is not None:
            provider.configure(record)
        (root/'stock.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
        verify(root, provider=provider)
        os.rename(root,folder)
    return record


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result = (verify if args.check else publish)(args.output)
    print(result['version'],len(result['files']),result['pins']['native_sha256'])
