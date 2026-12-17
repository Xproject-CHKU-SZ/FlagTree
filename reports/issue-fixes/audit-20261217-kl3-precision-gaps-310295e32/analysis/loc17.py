from scripts.log_archive import LogPath as Path
import csv,json,os,hashlib,re
from collections import Counter,defaultdict
D=Path('work/2026-12-16/issue-pr-summary/concise/grouped/official-final')
Z=D/'precision-final';T=Z/'follow-up';H=T/'recheck-115'
A=Path('work/2026-12-17/issue-pr-summary/precision-all')
R=Path('reports/issue-fixes');O=R/'submission-20261216-kl3-precision-310295e32';Y=R/'submission-20261216-kl3-followup-pending-310295e32';Q=R/'submission-20261216-kl3-ready-310295e32'
rev='310295e328731443f3d56b6ee30ee1def30ec34b'
def rd(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 b=s if isinstance(s,bytes)else s.encode()
 if p.exists()and p.read_bytes()==b:return
 tmp=p.with_name(p.name+'.part-'+str(os.getpid()));tmp.write_bytes(b);tmp.replace(p)
def save(p,obj):write(p,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def tab(n,root=O):
 with (root/(n+'.csv')).open(encoding='utf-8-sig') as fd:return list(csv.DictReader(fd))
def export(p,rows):
 import io
 b=io.StringIO();w=csv.DictWriter(b,fieldnames=rows[0]);w.writeheader();w.writerows(rows);write(p,b.getvalue().encode('utf-8-sig'))
issues=tab('issue-links')
pr={r['组']:r for r in tab('pr-patches')}
prec={r['组']:r for r in tab('evidence/precision')}
docs=tab('review')
pars=tab('evidence/parameters')
runs=tab('results')
