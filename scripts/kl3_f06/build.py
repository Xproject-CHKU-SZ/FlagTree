"""Rebuild the F06 wheel and runner from pinned, separately supplied v25 inputs."""
import argparse
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

BASE = Path(__file__).resolve().parent
OLD = '0.3.90+v51e.audit20261215.v25'
NEW = '0.3.90+v51e.audit20261220.v26'
MODEL = '_model_inductor.py'
MODULE = 'f06/_vendor/graph_fusion/' + MODEL


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rebuild(wheel, runner, dest):
    manifest = json.loads((BASE / 'inputs.json').read_bytes())
    if sha(wheel.read_bytes()) != manifest['wheel']:
        raise ValueError('The supplied wheel is not the recorded v25 build')
    with zipfile.ZipFile(wheel) as z:
        members = {name:z.read(name) for name in z.namelist()}
    if len(members) != 156:
        raise ValueError('Incomplete F06 wheel')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for name, expected in manifest['original'].items():
            raw=members[MODULE] if name==MODEL else (runner/name).read_bytes()
            if sha(raw)!=expected:
                raise ValueError('Different source file '+name)
            (d/name).write_bytes(raw)
        subprocess.run(['patch','--batch','--fuzz=0','-p1','-d',tmp],
                       input=(BASE/'followup15.patch').read_bytes(),check=True)
        sources={name:(d/name).read_bytes() for name in manifest['original']}
        if {k:sha(v)for k,v in sources.items()}!=manifest['patched']:
            raise ValueError('Replayed source hashes differ')
        for name,raw in sources.items():
            compile(raw,name,'exec')
    members[MODULE]=sources.pop(MODEL)
    inventory=json.loads(members['f06/manifest.json'])
    inventory['version']=NEW
    inventory['files'][MODULE[4:]]=sha(members[MODULE])
    for name, expected in inventory['files'].items():
        if sha(members['f06/'+name])!=expected:
            raise ValueError('F06 integrity check failed at '+name)
    members['f06/manifest.json']=(json.dumps(inventory,indent=2,ensure_ascii=False)+'\n').encode()
    files={}
    records=io.StringIO()
    writer=csv.writer(records,lineterminator='\n')
    for key,raw in sorted(members.items()):
        if key.endswith('/RECORD'):
            continue
        if key=='f06/__init__.py' or key.endswith('/METADATA'):
            raw=raw.replace(OLD.encode(),NEW.encode())
        name=key.replace(OLD,NEW)
        files[name]=raw
        digest=base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).decode().rstrip('=')
        writer.writerow([name,'sha256='+digest,len(raw)])
    record='f06_p800-'+NEW+'.dist-info/RECORD'
    writer.writerow([record,'',''])
    files[record]=records.getvalue().encode()
    data=io.BytesIO()
    with zipfile.ZipFile(data,'w') as z:
        for name,raw in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(name,(2026,12,20,0,0,0)),raw,compress_type=zipfile.ZIP_DEFLATED)
    wheel_name='f06_p800-'+NEW+'-py3-none-any.whl'
    payload={wheel_name:data.getvalue(),**sources}
    payload['receipt.json']=(json.dumps(dict(version=NEW,wheel=wheel_name,source=manifest,
        artifacts={k:sha(v)for k,v in payload.items()},files={k:sha(v)for k,v in files.items()}),
        indent=2)+'\n').encode()
    dest.mkdir(parents=True,exist_ok=True)
    for k,v in payload.items():
        p=dest/k
        if p.exists():
            if p.read_bytes()!=v:
                raise FileExistsError(p)
        else:
            with p.open('xb') as f:
                f.write(v)
    print(NEW,sha(data.getvalue()),dest)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('wheel','runner','dest'):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    rebuild(a.wheel,a.runner,a.dest)
