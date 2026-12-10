from pathlib import Path
import subprocess,concurrent.futures,os,shlex
p=Path(__file__).parent;bd=Path('/tmp/flagtree-review-PmG2IE7a/build-official/build');conda=Path('/home/f/Documents/FlagTree/work/2026-11-05/build/conda');env={**os.environ,'PATH':str(conda/'bin')+':'+os.environ['PATH']};orig=bd.parent/'source'; spec=(bd/'build.ninja').read_text()
def command(target):return subprocess.check_output([conda/'bin/ninja','-C',bd,'-t','commands',target],text=True).splitlines()[-1]
def compile(f):
 n=f.relative_to(p/'src');obj=next(l.split(': ')[0][6:] for l in spec.splitlines() if l.startswith('build ') and f' {orig/n} ' in l and '.o:' in l);o=p/(f.name+'.o')
 if not o.exists() or o.stat().st_mtime<f.stat().st_mtime:
  line=command(obj).replace(str(orig/n),str(f)).replace(' -o '+obj+' ',' -iquote '+str((orig/n).parent)+' -o '+str(o)+' ').replace(' -MF '+obj+'.d',' -MF '+str(o)+'.d');assert str(o) in line
  with (p/(f.name+'.log')).open('w') as log:subprocess.run(line,shell=True,executable='/bin/bash',cwd=bd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
 return obj,o
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:pairs=list(ex.map(compile,[*p.glob('src/**/*.cc'),*p.glob('src/**/*.cpp')]))
line=command('libtriton.so')
for obj,new in pairs:
 assert line.count(' '+obj+' ')==1;line=line.replace(' '+obj+' ',' '+str(new)+' ')
line=line.replace(' -o libtriton.so ',' -o '+str(p/'libtriton.so')+' ')
with (p/'link.log').open('w') as log:subprocess.run(line,shell=True,executable='/bin/bash',cwd=bd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
