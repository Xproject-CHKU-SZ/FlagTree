from pathlib import Path
import ast,os,sys,subprocess,json,tempfile,shutil
from zipfile import ZipFile
from types import SimpleNamespace
if len(sys.argv) != 3:
 raise SystemExit('usage: python check_upstream_manifest.py OFFICIAL_TREE PATCHED_TREE')
official, candidate = [Path(value).resolve() for value in sys.argv[1:]]
def read_fn(path,fn,scope):
 n=next(n for n in ast.parse(path.read_text()).body if getattr(n,'name','')==fn);exec(compile(ast.Module([n],[]),str(path),'exec'),scope);return scope[fn]
helpers=official/'python/setup_tools/setup_helper.py'
enum=read_fn(helpers,'get_backend_packages',{'os':os,'flagtree_backend':'xpu'})
results={}
for status, src in [('official',official),('candidate',candidate)]:
 collect=read_fn(src/'python/setup_tools/utils/xpu.py','collect_xpu_backend_package_data',{'Path':Path})
 for stage_early in [True,False]:
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);prev=Path.cwd();os.chdir(root)
   try:
    backend=Path('third_party/xpu/backend');backend.mkdir(parents=True)
    (backend/'__init__.py').touch();(backend/'driver.c').write_text('control')
    member=backend/'llvm19/bin/llvm-link'
    def stage():
     member.parent.mkdir(parents=True,exist_ok=True);member.write_bytes(b'staged linker fixture\n')
    if stage_early:stage()
    b=SimpleNamespace(name='xpu',backend_dir=str(backend));mapping=dict(enum(b))
    stage(); data=collect(b);(root/'MANIFEST.in').write_bytes((official/'MANIFEST.in').read_bytes())
    build=f"from setuptools import setup\nsetup(name='flagtree-fixture',version='0.0',packages={list(mapping)!r},package_dir={mapping!r},include_package_data=True,package_data={{'triton.backends.xpu': {data!r}}})\n"
    (root/'setup.py').write_text(build)
    r=subprocess.run([sys.executable,'setup.py','bdist_wheel'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
    with ZipFile(next((root/'dist').glob('*.whl'))) as z:
     files=z.namelist(); q='triton/backends/xpu/llvm19/bin/llvm-link'
     assert 'triton/backends/xpu/driver.c' in files
     results[f'{status}-'+('early' if stage_early else 'late')]={'enumerated':list(mapping),'in_collector':'llvm19/bin/llvm-link' in data,'in_wheel':q in files}
   finally:os.chdir(prev)
assert all(row['in_wheel'] for row in results.values())
print(json.dumps(results, indent=2))
