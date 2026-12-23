"""Create and verify the offline P800 OCI update using the existing parent tar."""
import subprocess,tempfile,os,sys,hashlib,json,shutil,tarfile
from pathlib import Path
home=Path(__file__).resolve().parent
def info(p):return json.loads(p.read_bytes())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as inp:
        for buf in iter(lambda:inp.read(8<<20),b''):h.update(buf)
    return h.hexdigest()
bundle=info(home/'update.json')
assert bundle['image']=='flagtree-p800:eager-20261208-batch4.7'
for filename,value in bundle['files'].items():
    assert Path(filename).name==filename and sha(home/filename)==value
parent=info(home/'parent.json')
archive=Path(sys.argv[1]).resolve()if len(sys.argv)>1 else Path(parent['archive'])
assert len(sys.argv)<=2 and archive.is_file()
if archive.stat().st_size==bundle['archive_bytes'] and sha(archive)==bundle['archive_sha256']:
    print('Already current',archive,bundle['manifest_digest']);sys.exit(0)
assert archive.stat().st_size==parent['archive_bytes']
assert sha(archive)==parent['archive_sha256'],'Parent image archive checksum mismatch'
parent['archive']=str(archive)
stage=home/'built';stage.mkdir(exist_ok=True)
target=stage/'flagtree-p800-eager-20261208-batch4.7.tar'
assert target.resolve()!=archive.resolve()
if not target.exists():
    assert shutil.disk_usage(stage).free>archive.stat().st_size+500000000,'Insufficient workspace'
    spec=info(home/'delta.json')
    patch=home/'restored.tar.gz'
    spec.update(stage=str(stage),gz=str(patch))
    for name,data in [('local-parent.json',parent),('local-delta.json',spec)]:
        (home/name).write_text(json.dumps(data))
    subprocess.run([sys.executable,str(home/'assemble.py'),str(home/'local-parent.json'),bundle['image'],str(home/'local-delta.json')],check=True)
result=info(Path(str(target)+'.json'))
assert result['base']==parent['manifest_digest'] and result['patch']==bundle['files']['restored.tar.gz']
assert result['image']==bundle['image'] and sha(target)==result['archive_sha256']
assert result['manifest_digest']==bundle['manifest_digest'] and result['archive_sha256']==bundle['archive_sha256']
print(str(target),result['manifest_digest'])
