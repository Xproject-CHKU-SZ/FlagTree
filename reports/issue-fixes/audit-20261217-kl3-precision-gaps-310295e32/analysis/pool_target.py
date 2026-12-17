from row_plan import *
from pool_probe import fixture
import difflib
def make():
 old=rd(A/'plan.json');s=(O/'patches/kl3-masked-loads.patch').read_bytes()
 assert digest(D/'source/patches/kl3-masked-loads.patch')==sha(s)==rd(D/'plan.json')['patches']['kl3-masked-loads.patch']
 write(P/'kl3-masked-loads.patch',s)
 t=re.split('(?=^diff --git )',s.decode(),flags=re.M)
 p=[l for l in t if l and l.splitlines()[0].endswith(('Legalize.cpp','OffsetAnalysis.cpp','PredicateDMALayout.h'))]
 assert len(p)==3
 write(P/'mask-layout-only.patch',''.join(p))
 test=fixture+'''
import pytest
import torch

@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("n", [13,16,18])
@pytest.mark.parametrize("block", [32,128])
@pytest.mark.parametrize("outmask",[True,False])
def test_masked_pool_rows(dtype,n,block,outmask):
    # Adjacent lanes within a 384-channel vector must read the same physical mask row.
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires KL3")
    ar = torch.arange(16*n*384).view(16,n,384)
    host = (ar%19+1).to(dtype)
    lengths = 1 + (torch.arange(16)*5)%(n-1)
    mask = (torch.arange(n)[None,:] < lengths[:,None]).long()
    source = torch.cat([host,torch.full_like(host[:1],-11)]).cuda()
    for sentinel in [0,7]:
        padded = torch.cat([mask,torch.full_like(mask[:1],sentinel)])
        gpu=padded.cuda()
        top = torch.full((6144+512,),-173.,device='cuda')
        bottom = top.clone()
        _pool2[(6144//block,)](source[:16],gpu[:16],top[256:-256],bottom[256:-256],
                               n,triton.next_power_of_2(n),block,outmask,
                               num_warps=8,num_stages=1,is_sdnn=False)
        assert torch.equal(gpu.cpu(),padded)
        assert torch.equal(source.cpu()[:16],host) and (source.cpu()[16]==-11).all()
        expected=(host.float()*mask[:,:,None]).sum(1)
        for buf, ref in [(top,expected),(bottom,lengths[:,None].expand_as(expected).float())]:
            got=buf.cpu()
            assert torch.equal(got[256:-256].view_as(ref),ref)
            assert (got[:256]==-173.).all() and (got[-256:]==-173.).all()
'''
 n='third_party/xpu/python/test/unit/language/test_masked_pool_rows.py'
 test=test.replace('import triton\n','import pytest\nimport torch\nimport triton\n',1).replace('\nimport pytest\nimport torch\n\n@pytest','\n@pytest')
 write(A/'source/test_masked_pool_rows.py',test)
 patch=f'diff --git a/{n} b/{n}\nnew file mode 100644\n'+''.join(difflib.unified_diff([],test.splitlines(True),'/dev/null','b/'+n))
 write(P/'pool-tests.patch',patch)
 for key,seq in [('denseOnly',['mask-layout-only.patch']),('poolTest',['kl3-masked-loads.patch','pool-tests.patch']),('u12PoolTest',['U12.patch','kl3-masked-loads.patch','pool-tests.patch'])]:
  obj=gen.plan(None,seq);old['validation'][key]=obj
  if key=='poolTest':assert obj['steps'][0]==pr['M128']['自身源码树']
  if key=='u12PoolTest':assert gen.plan(None,[*seq[1:],seq[0]])['tree']==obj['tree']
  old['checks'][key]=obj;print(key,obj['tree'])
 old['patches']={p.name:digest(p) for p in P.glob('*.patch')}
 save(A/'plan.json',old)
if __name__=='__main__':make()
