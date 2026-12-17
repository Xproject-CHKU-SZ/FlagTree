"""Host check of saved KL3 scalar assembly, limited to these two kernels.
One program/core at a time. Copies are synchronous. No native runtime, scheduling, JIT or timing.
Raises on unsupported operations, uninitialized local data and unspecified args.
"""
from loc17 import *
import struct,functools
S=16384;X=65536;Y0=262144;M=(1<<32)-1
def bits(v,ty):
 return {'fp32':lambda:struct.pack('<f',v),'fp16':lambda:struct.pack('<e',v),'bf16':lambda:struct.pack('<f',v)[2:]}[ty]()
def val(n,ty):
 if ty=='fp16':return struct.unpack('<e',(n&65535).to_bytes(2,'little'))[0]
 return struct.unpack('<f',((n if ty=='fp32' else n<<16)&M).to_bytes(4,'little'))[0]
def cast(v,ty):return int.from_bytes(bits(v,ty),'little')
def sig(x):return x-(1<<32)if x>>31 else x
def reg(a):
 if a in ('zero','sp'):return 0 if a=='zero' else 32
 if a.startswith('r['):
  b,c=map(int,a[2:-1].split(':'));assert b+1==c;return b+40
 if a.startswith('r'):return int(a[1:])
 if a.startswith('.'):return a
 if '('in a:
  n,t=a[:-1].split('(');return int(n),reg(t)
 return (int(a),)
@functools.lru_cache(None)
def parse(p):
 text=(p/'target.s').read_text()
 inst=[];labels={}
 for s in text.splitlines():
  s=s.split('#')[0].strip()
  if not s:continue
  if s.endswith(':'):labels[s[:-1]]=len(inst);continue
  if s.startswith('.'):continue
  op,*tail=s.split(None,1)
  if op=='mfence':continue
  inst.append((op,*(reg(a.strip())for a in tail[0].split(',')) )if tail else(op,))
  if op=='exit':break
 assert inst[-1]==('exit',)
 return inst,labels
def execute(prog,pid,core,grid,params,mem,reads,writes):
 inst,labels=prog
 regs=[None]*33;regs[0]=0;regs[32]=S+128 if grid==1 else S+64
 lm=bytearray(S+256);valid=bytearray(len(lm))
 def get(r):
  if isinstance(r,tuple):return (r[0] if len(r)==1 else r[0]+get(r[1]))
  if r>=40:return regs[r-40]|(regs[r-39]<<32)
  assert regs[r]!=None,r
  return regs[r]
 def put(r,x):
  assert r>0
  if r>=40:regs[r-40]=x&M;regs[r-39]=(x>>32)&M
  else:regs[r]=x&M
 def store(a,b):
  assert 0<=a<=len(lm)-len(b)
  lm[a:a+len(b)]=b;valid[a:a+len(b)]=b'\1'*len(b)
 def load(a,n):
  assert 0<=a<=len(lm)-n and all(valid[a:a+n]),(a,n,pc)
  return lm[a:a+n]
 store(S,params)
 pc=0
 for _ in range(15000):
  op,*args=inst[pc];pc+=1
  if op=='exit':return
  a=args[0]
  if op=='j':pc=labels[a];continue
  if op=='core_id':put(a,core);continue
  if op=='load_param_i':put(a,[pid,grid,64][get(args[1])]);continue
  if op in ('ble.s','blt.s','bneq','beq'):
   x,y=get(a),get(args[1])
   if {'ble.s':sig(x)<=sig(y),'blt.s':sig(x)<sig(y),'beq':x==y,'bneq':x!=y}[op]:pc=labels[args[2]]
   continue
  x=get(args[1])
  if op in ('load.d','load.hu','loadli.w'):
   put(a,int.from_bytes(load(x,{'load.d':8,'load.hu':2,'loadli.w':4}[op]),'little'));continue
  if op in ('store.d','store.h','storeli.w'):
   n={'store.d':8,'store.h':2,'storeli.w':4}[op];store(x,get(a).to_bytes(8,'little')[:n]);continue
  if op=='lui':put(a,x<<12);continue
  if op in ('zext_int2long','sext_int2long'):put(a,x if op.startswith('z')else sig(x));continue
  if op in ('hfloat2float.rn','bfloat2float.rn'):put(a,cast(val(x,'fp16'if op.startswith('h')else'bf16'),'fp32'));continue
  y=get(args[2])
  if op in ('s_lm2gm','l_gm2lm'):
   n=get(a)&0xffffff;assert get(a)>>24==240 and 0<n<=512
   if op=='s_lm2gm':
    assert Y0<=y<=len(mem)-n;mem[y:y+n]=load(x,n)
    for k in range(y,y+n):writes[k]+=1
   else:
    assert X<=y<=Y0-n;store(x,mem[y:y+n])
    for k in range(y,y+n):reads[k]+=1
   continue
  if op in ('add.s','addli','add.ul'):v=x+y
  elif op in ('mul.s','mul.sl'):v=x*y
  elif op in ('and','andi'):v=x&y
  elif op=='or':v=x|y
  elif op in ('sll.d','slli'):v=x<<y
  elif op=='min.u':v=min(x,y)
  elif op=='div.s':v=x//y
  elif op=='seteq':v=int(x==y)
  elif op=='setle.s':v=int(sig(x)<=sig(y))
  elif op in ('setlti','setlt.s'):v=int(sig(x)<sig(y))
  elif op in ('add.f.rn','add.bf.rn','add.hf.rn'):
   ty={'add.f.rn':'fp32','add.bf.rn':'bf16','add.hf.rn':'fp16'}[op]
   v=cast(val(x,ty)+val(y,ty),ty) # exactly representable small integral operands only
  else:raise ValueError(op)
  put(a,v)
 raise ValueError('instruction bound')
def trial(k,t,c,scalar,n):
 u=k=='U26bfix';g='U26b' if u else'D03'
 p=T/'inspect'/k/g/f'{t}-{c}-{scalar}'
 r=rd(p/'receipt.json');assert r['ok']and r['base']==rev and r['artifacts']['xpubin']==digest(p/'target.xpubin')
 a=parse(p)
 if u:
  grid=1;count=8192;guard=128;dst='fp32'
  inputs=[i%17+1 for i in range(count)]
  ref=[v if i%128<n and (c<1 or i%128%3!=1) and (c!=2 or i//128%2==0)else -7 for i,v in enumerate(inputs)]
 else:
  grid=4;count=4*c;guard=1024;dst=t
  inputs=[i%37 for i in range(count)];ref=[v+1 for v in inputs]
 st=2 if t!='fp32'else 4;sz=2 if dst!='fp32'else 4
 start=X+guard*st;buf=Y0+guard*sz
 mem=bytearray(Y0+(count+2*guard)*sz)
 source=b''.join(bits(v,t)for v in [17]*guard+inputs+[17]*guard)
 mem[X:X+len(source)]=source
 sentinel=bits(-137 if u else -73,dst);mem[Y0:]=sentinel*(count+2*guard)
 params=struct.pack('<QiiqqQiiqqiiii',start,64,128,128,1,buf,64,128,128,1,n,1,1,1)if u else struct.pack('<QQiii',start,buf,grid,1,1)
 reads=bytearray(len(mem));writes=bytearray(len(mem))
 for pid in range(grid):
  for core in range(64):execute(a,pid,core,grid,params,mem,reads,writes)
 assert mem[X:X+len(source)]==source
 err=sum(mem[buf+i*sz:buf+(i+1)*sz]!=bits(v,dst) for i,v in enumerate(ref))
 tail=sum(mem[buf+(count+i)*sz:buf+(count+i+1)*sz]!=sentinel for i in range(guard))
 assert mem[Y0:buf]==sentinel*guard and err==0,(p,n,err)
 coverage=[writes[buf+i*sz]for i in range(count)]
 extra=(sum(writes)-sum(writes[buf:buf+count*sz]))//sz
 overread=(sum(reads)-sum(reads[start:start+count*st]))//st
 assert tail==(64-c if k=='D03' and c<64 else 0),(p,tail)
 if not tail:assert set(coverage)=={1}and not extra and not overread
 return dict(build=k,tree=r['tree'],library=r['lib'],dtype=t,mode_or_width=c,scalar=scalar,valid=n,values=count,wrong=err,dirty_prefix=0,dirty_tail=tail,extra_reads=overread,extra_writes=extra,multiple_or_missing=sum(v!=1 for v in coverage),input_unchanged=True,binary=r['artifacts']['xpubin'],assembly=digest(p/'target.s'),receipt=str(p/'receipt.json'),receipt_sha=digest(p/'receipt.json'))
if __name__=='__main__':
 res=[]
 for k in ('D03','D03D05','U26bfix'):
  for t in ['fp32','fp16','bf16']:
   for c in ([0,1,2]if k=='U26bfix'else[16,32,64,128]):
    for flag in ([0,1]if k=='U26bfix'else[0]):
     for n in ([0,1,37,117,127,128]if k=='U26bfix'else[None]):
      res.append(trial(k,t,c,flag,n))
  print(k,Counter((r['wrong'],r['dirty_tail'],r['multiple_or_missing'])for r in res if r['build']==k),flush=True)
 save(A/'scalar-asm.json',res)
