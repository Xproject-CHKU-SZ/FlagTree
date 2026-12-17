from trace17 import *
# Capture only new host lowered paths, reuse previous simulations only for identical host IR.
def new():
 rows=rd(A/'traces.json')
 cache={r['host_sha']:{k:v for k,v in r.items()if k in ('numerator_bad','count_bad','even_bad','odd_bad','output_guard','mask_tail_reads','output_write_count_error','mask_read_offsets')}for r in rows}
 for rp in sorted((A/'contrast/pool-complete').glob('*/results.json')):
  rc=rd(rp.parent/'receipt.json')
  for r in rd(rp):
   assert r['passed']
   if r['block']!=128:continue
   p=rp.parent/('{width}-{block}-{m}-{dtype}'.format(m=int(r['mask']),**r))/'kernel.ll'
   assert digest(p)==r['files']['kernel.ll']
   d=replay(p);sig=digest(d/'host.ll')
   if sig not in cache:
    args=[d/'sim',r['width'],128,{'fp32':0,'fp16':1,'bf16':2}[r['dtype']]]
    cache[sig]=json.loads(run(args))
   rows.append(dict(label=rp.parent.name,tree=rc['tree'],case=p.parent.name,ir=str(p),binary=r['binary'],host_ir=str(d/'host.ll'),host_sha=sig,**cache[sig]))
 for k in ('base','poolAddress','M124','M197','rowPairChecked','M128','denseOnly','poolTest','u12PoolTest'):
  rr=[r for r in rows if r['label']==k]
  print(k,len(rr),Counter((r['count_bad'],r['mask_tail_reads'],r['output_guard']) for r in rr))
 save(A/'traces-all.json',rows)
if __name__=='__main__':new()
