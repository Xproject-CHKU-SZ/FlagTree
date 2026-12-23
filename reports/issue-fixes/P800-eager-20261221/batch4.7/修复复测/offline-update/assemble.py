"""Add one deterministic layer to the approved private batch2 archive."""
from pathlib import Path
import time,tarfile,hashlib,json,io,sys,os,gzip,traceback
parent=json.loads(Path(sys.argv[1]).read_bytes())
old=Path(parent['archive'])
tag=sys.argv[2]
layer=json.loads(Path(sys.argv[3]).read_bytes())
file=Path(layer['stage'])/layer['gz']
folder=Path(layer['stage'])
def data(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def hashfile(f):
 h=hashlib.sha256()
 for ch in iter(lambda:f.read(8<<20),b''):h.update(ch)
 return h.hexdigest()
def status(**kw):
 p=folder/'assemble.tmp';p.write_bytes(data(dict(at=time.time(),**kw)));p.replace(folder/'assemble.json')
dest=folder/('flagtree-p800-'+tag.split(':')[1]+'.tar')
def build():
 assert not dest.exists()
 if Path(str(dest)+'.part').exists():
  part=Path(str(dest)+'.part')
  assert not part.is_symlink() and part.is_file() and part.parent==folder
  part.replace(folder/('incomplete-'+str(time.time_ns())+'.tar.part'))
 status(phase='verify')
 assert old.stat().st_size==parent['archive_bytes'] and dest.resolve()!=old.resolve()
 assert sha(file.read_bytes())==layer['sha']
 with gzip.open(file,'rb')as f:assert hashfile(f)==layer['diff_id']
 tmp=Path(str(dest)+'.part')
 status(phase='compose')
 def blobpath(d):return 'blobs/sha256/'+d['digest'].split(':')[-1]
 with tarfile.open(str(old),'r:')as tf,tarfile.open(str(tmp),'w:',format=tarfile.PAX_FORMAT,copybufsize=4<<20)as out:
  def get(n):return tf.extractfile(n).read()
  def decode(d):
   b=get(blobpath(d))
   assert d['digest']=='sha256:'+sha(b)
   return json.loads(b)
  def addpath(path,raw):
   h=tarfile.TarInfo(path);h.size=len(raw);h.mode=0o644;h.mtime=1797826800
   out.addfile(h,io.BytesIO(raw))
  def blob(raw,kind):
   desc=dict(digest='sha256:'+sha(raw),size=len(raw),mediaType='application/vnd.oci.image.'+kind)
   addpath(blobpath(desc),raw)
   return desc
  index=json.loads(get('index.json'))
  oldmf,=index['manifests']
  assert oldmf['digest']==parent['manifest_digest']
  m=decode(oldmf)
  cfg=decode(m['config'])
  for j,desc in enumerate(m['layers']):
   status(phase='compose',parent_layer=j+1)
   src=tf.getmember(blobpath(desc))
   assert src.size==desc['size']and src.isfile()
   class Checked:
    def __init__(self):self.f=tf.extractfile(src);self.h=hashlib.sha256()
    def read(self,n):
     b=self.f.read(n);self.h.update(b);return b
   f=Checked();out.addfile(src,f)
   assert 'sha256:'+f.h.hexdigest()==desc['digest']
  m['layers'].append(blob(file.read_bytes(),'layer.v1.tar+gzip'))
  cfg['rootfs']['diff_ids'].append('sha256:'+layer['diff_id'])
  cfg['created']='2026-12-21T11:24:22Z'
  cfg['history'].append({'created':cfg['created'],'created_by':'Enable scoped Jina device MM and pinned WeMM publisher dependencies'})
  cfg['config']['Labels']['org.opencontainers.image.version']=tag.split(':')[1]
  m['config']=blob(data(cfg),'config.v1+json')
  mf=blob(data(m),'manifest.v1+json')
  mf['annotations']={'io.containerd.image.name':'docker.io/library/'+tag,'org.opencontainers.image.ref.name':tag.split(':')[1]}
  index['manifests']=[mf]
  addpath('index.json',data(index));addpath('oci-layout',get('oci-layout'))
  addpath('manifest.json',data([dict(Config=blobpath(m['config']),RepoTags=[tag],Layers=[blobpath(d)for d in m['layers']])]))
 status(phase='hash')
 with tmp.open('rb')as f:ds=hashfile(f)
 result=dict(image=tag,manifest_digest=mf['digest'],config_digest=m['config']['digest'],archive=str(dest),archive_bytes=tmp.stat().st_size,archive_sha256=ds,base=parent['manifest_digest'],patch=layer['sha'],native=parent['native'],libraries=parent['libraries'])
 assert not dest.exists()
 tmp.rename(dest)
 Path(str(dest)+'.sha256').write_text(ds+'  '+dest.name+'\n')
 Path(str(dest)+'.json').write_bytes(data(result))
 status(phase='done',release=result)
# The build can be dispatched from another fleet member if SSH reconnects.
import fcntl
gate=(folder/'build.lock').open('a+')
fcntl.flock(gate,fcntl.LOCK_EX)
if (folder/'assemble.json').is_file():
 st=json.loads((folder/'assemble.json').read_bytes())
 if st.get('phase')=='done'and st['release']['image']==tag and dest.is_file():sys.exit(0)
try:build()
except BaseException:
 status(phase='error',reason=traceback.format_exc()[-580:]);raise
