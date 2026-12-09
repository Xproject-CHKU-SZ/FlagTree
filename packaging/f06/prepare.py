"""Snapshot only F06 technical sources. No vendor binaries or private records."""
import hashlib
import json
from pathlib import Path
import shutil
import re

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
src=REPO/'python/triton/experimental'
dest=HERE/'src/f06/_vendor'
(dest/'graph_fusion').mkdir(parents=True,exist_ok=True)
(dest/'__init__.py').write_text('"""Bundled sources selected explicitly by f06.activate()."""\n')
for path in (src/'graph_fusion').iterdir():
    if path.suffix in ('.py','.c','.xpu'):
        shutil.copyfile(path,dest/'graph_fusion'/path.name)
shutil.copyfile(src/'fusion.py',dest/'fusion.py')
shutil.copyfile(REPO/'LICENSE',HERE/'LICENSE')
files={str(p.relative_to(HERE/'src/f06')):hashlib.sha256(p.read_bytes()).hexdigest()
       for p in sorted(dest.rglob('*')) if p.is_file() and p.suffix in ('.py', '.c', '.xpu')
       and '__pycache__' not in p.parts}
version=re.search(r"__version__ = '([^']+)'",(HERE/'src/f06/__init__.py').read_text())[1]
manifest_path = HERE/'src/f06/manifest.json'
if manifest_path.is_file():
    previous = json.loads(manifest_path.read_text())
    if previous['version'] == version:
        # Incremental releases append entries in publication order. Keep that
        # order when reproducing a released package from the same sources.
        files = {name: files[name] for name in previous['files'] if name in files} | files
record={'version':version,'source':'F06 sources with whole-graph Inductor scheduling and validated host-latency selection',
        'requirements':['P800 KL3, validated XPU-enabled Torch 2.9/Python 3.10 runtime',
                        'FlagTree XPU backend with TLE, XPU toolchain and matching runtime',
                        'FlagTree v51e with packed predicate-DMA local loads for strided FP32 reductions'],
        'files':files}
manifest_path.write_text(json.dumps(record,indent=2)+'\n')
print('Prepared',len(files),'bundled source files')
