from extend17 import *
def observe():
 assert row==(A/'source/test_rows.py').read_text()
 def duplicate(fn):
  return fn.replace('softmax(x,','pre(x, before,').replace('    tl.store(x + offsets','    tl.store(before + offsets')
 # The public path stays untouched. Compare a separate observation run fed the same tensor.
 s=row.replace('@pytest.mark.parametrize("dtype"',duplicate(row0)+'\n\n'+duplicate(row1)+'\n\n@pytest.mark.parametrize("dtype"')
 s=s[:s.index('        assert torch.equal(raw,ref.to(dtype))')]+'''        observe = _row_pre if masked else _full_pre
        values=source.cuda()
        tmp=torch.full_like(values,-73.,dtype=torch.float32)
        observe[(triton.cdiv(rows,128),)](values[guard:-guard],tmp[guard:-guard],rows,width,128,cols,
                 is_sdnn=False,num_warps=8,num_stages=1,buffer_size_limit=512,isCloseVectorization=scalar)
        assert torch.equal(values.cpu(),source)
        x=tmp.cpu()
        assert (x[:guard]==-73).all() and (x[-guard:]==-73).all()
        pre=x[guard:-guard].view(rows,width)
        # Keep both diagnostics. Convert the observed value with the host reference rounding.
        rounded=pre.to(dtype)
        error=(pre-ref).abs()
        print("writeback",dtype,width,scalar,"peak",float(error.max()),
              "vs rounded eager",int((raw!=ref.to(dtype)).sum()),
              "vs rounded pre",int((raw!=rounded).sum()))
        assert torch.isfinite(pre).all()
        tol=0.003 if dtype==torch.float16 else 0.0003
        assert (error<=tol+tol*ref.abs()).all()
        assert torch.equal(raw.view(torch.int16),rounded.view(torch.int16))
        assert (raw.float()-ref).abs().max()<=tol*(1+ref.abs()).max()+(rounded.float()-pre).abs().max()
'''
 return s
def check():
 s=observe()
 write(A/'source/test_rows_observed.py',s)
 prog=compile_src.replace("('fp32','fp16','bf16')","('fp16','bf16')").replace("    if scalar and c!=w:continue # already captured under the exact tree\n","").replace('from test_rows import _row_softmax,_full_softmax','from test_rows_observed import _row_pre,_full_pre').replace('_row_softmax if c!=w else _full_softmax','_row_pre if c!=w else _full_pre').replace("signature={'x':'*'+ty}","signature={'x':'*'+ty,'before':'*fp32'}").replace("attrs={(0,):[('tt.divisibility',16)]}","attrs={(i,):[('tt.divisibility',16)]for i in [0,1]}")
 cpu=s.replace('    assert triton.runtime.driver.active.get_current_target().arch == 3','    torch.set_num_threads(1)').replace('source.cuda()','source.clone()').replace('cols,\n                 is_sdnn=False,num_warps=8,num_stages=1,buffer_size_limit=512,isCloseVectorization=scalar)','cols)')
 assert 'is_sdnn'not in cpu
 cpu=cpu.replace('parametrize("scalar", [False,True])','parametrize("scalar", [True])').replace('[torch.float32,torch.float16,torch.bfloat16]','[torch.float16,torch.bfloat16]')
 sem_run.ctx.update(T=A,buildroot=broot)
 f='test_rows_observed.py';k='rowPairChecked'
 with ThreadPoolExecutor(3)as ex:
  jobs=[ex.submit(local,k,'observed-collect',{f:s},['-m','pytest','-q','--collect-only']),
        ex.submit(local,k,'observed-offline',{f:s,'compile.py':prog},['compile.py',k]),
        ex.submit(sem_run.ctx['local'],k,'observed-host',{f:cpu},['-m','pytest','-qs','--junitxml=suite.xml','--tb=short'])]
  assert not sum(j.result()['rc']for j in jobs)
if __name__=='__main__':check()
