"""Compile a bounded batch of candidates through the installed FlagTree XPU IR.
No driver, cache injection, image installation or device launch.
"""
import sys, os, re, json, time, hashlib, tempfile
from pathlib import Path
from collections import Counter

def digest(data):
    return hashlib.sha256(data).hexdigest()

def describe(snapshot, ops, groups, cores, sdnn):
    transfers = [l for l in snapshot.splitlines()
                 if re.search(r'"triton_xpu\.(?:gm2lm|lm2gm)[^"]*"', l)]
    offsets = [int(s.group(1)) if (s:=re.search(r'\boffsetState = (-?\d+)',l)) else -1 for l in transfers]
    layout = re.findall(r'sizePerCore = \[1, (\d+)\], coresPerGroup = \[1, (\d+)\], groupsPerCluster = \[(\d+), 1\]', snapshot)
    return dict(sha=digest(snapshot.encode()),sdnn=sdnn,cores=cores,groups=groups,
                layouts=sorted(set(tuple(map(int,x)) for x in layout)),
                dma=len(offsets), unknown=offsets.count(-1), continuous=offsets.count(1),
                loads=ops['triton_xpu.load'],stores=ops['triton_xpu.store'],
                loops=ops['scf.for'],reductions=ops['triton_xpu.reduce'],
                fences=ops['llvm_xpu.mfence'],arithmetic=sum(v for k,v in ops.items() if k.startswith('triton_xpu.v')),
                op_count=sum(ops.values()),ops=dict(sorted(ops.items())))

def inspect_ir(req):
    from triton._C.libtriton import ir
    from triton.compiler import ASTSource
    from triton.compiler.compiler import make_backend
    from triton.backends.compiler import GPUTarget
    from f06_edge_program import build, decode
    p=decode(req['program'])
    st,spec=req['variant']
    n,k,eps=req['width'],req['k'],req['eps']
    dot=p.root=='dot'
    constants={}
    names=(['A','B','Bias'] if dot else [])+['X'+str(i) for i in range(int(dot),p.count)]
    if p.root=='row':
        names+=['W','Shift']
    names+=['Y']+(['R'] if p.dual else [])
    signature={k:'*fp16' if p.dtype=='float16' else '*fp32' for k in names}
    attrs={(i,):[('tt.divisibility',16)] for i in range(len(names))}
    signature['M']='i32'
    if dot:
        bm,bn,bk,nw=spec
        signature['N']='i32'
        if p.unroll:constants['K']=k
        else:signature['K']='i32'
        constants.update(BM=bm,BN=bn,BK=bk)
        grid=((req['rows']+bm-1)//bm,n//bn,1)
        opts=dict(num_warps=nw,num_stages=st,grid=grid)
        fn=build(p,st)[0]
    else:
        rows,groups,whole=spec
        constants.update(WIDTH=n,BLOCK=1<<(n-1).bit_length(),EPS=eps,TILE_ROWS=rows)
        opts=dict(num_warps=4,num_stages=1,grid=(1,1,1))
        if groups!=1:opts['groups_per_cluster']=groups
        fn=build(p,st,whole,rows)[0]
    src=ASTSource(fn,signature=signature,constexprs=constants,attrs=attrs)
    target=GPUTarget('cuda',3,1)
    backend=make_backend(target)
    options=backend.parse_options(opts)
    ctx=ir.context()
    ir.load_dialects(ctx)
    backend.load_dialects(ctx)
    meta=dict(hash='0'*64,target=target,**vars(options))
    mod=src.make_ir(target,options,backend.get_codegen_implementation(options),backend.get_module_map(),ctx)
    stages={}
    backend.add_stages(stages,options,src.language)
    mod=stages['ttir'](mod,meta)
    mod=stages['ttxir'](mod,meta)
    ops=Counter()
    mod.walk(lambda op: ops.update([op.get_name()]))
    with tempfile.TemporaryDirectory(prefix='joint-ir-') as folder:
        path=Path(folder)/'plan.mlir'
        mod.create_location_snapshot(str(path))
        snap=path.read_text()
    if not snap or not ops:raise ValueError('missing XPU IR')
    metrics=describe(snap,ops,mod.get_int_attr('ttg.num-warps'),mod.get_int_attr('ttg.threads-per-warp'),bool(meta['is_sdnn']))
    import ft_physical
    metrics['physical']=ft_physical.describe(snap,metrics,options)
    metrics.update(source=digest(fn.src.encode()),constants=constants,options=opts)
    if not dot and metrics['dma'] and not metrics['unknown']:
        # Estimate only survivors. The verified LLVM19 pass runs on the same
        # representation as make_elf. Stop before object emission or loading.
        from triton.backends.xpu import compiler
        tc=compiler.llvm19_toolchain
        ll=stages['llir'](mod,meta)
        txt=tc.downgrade_ir(ll._ir_for_lowering(),'xpu')
        flags=tc.llc_flags(compiler._LLC_EXTRA,meta)
        asm=tc.llir_to_asm(txt,'xpu','xpu3-baidu-none-gnu','xpu3',extra_args=flags)
        if isinstance(asm,bytes):asm=asm.decode()
        metrics.update(spill=asm.count('Folded Spill'),reload=asm.count('Folded Reload'),
                       sync=asm.count('sync_group'),gm_reads=asm.count('l_gm2lm'),gm_writes=asm.count('s_lm2gm'))
    return metrics,snap

def main(root, output):
    # Same signed lib and backend as the target. Use a private compiler context.
    sys.path.insert(1,root)
    from triton._C import libtriton
    from triton.backends.xpu import compiler
    request=json.load(sys.stdin)
    for f,name in ((libtriton.__file__,'lib'),(compiler.__file__,'compiler')):
        path=Path(f).resolve()
        expected=Path(root)/('triton/_C/libtriton.so' if name=='lib' else 'triton/backends/xpu/compiler.py')
        if not path.samefile(expected) or digest(path.read_bytes())!=request[name]:
            raise RuntimeError('Unexpected FlagTree '+name)
    import p0_kl3
    lib=p0_kl3.IMAGE_LIB if 'BENCH_DEVICE_NODE' in os.environ else os.environ.get('XTK','')+'/lib'
    p0_kl3.install('all',Path(output).parent,lib)
    import ft_dma_local
    ft_dma_local.install()
    results={}
    for key,spec in request['jobs'].items():
        start=time.perf_counter_ns()
        try:
            info,snapshot=inspect_ir(spec)
            if os.getenv('F06_JOINT_ARCHIVE')=='1':
                (Path(output).parent/('joint-'+key+'.mlir')).write_text(snapshot)
            results[key]=dict(ir=info)
        except Exception as exc:
            results[key]=dict(error=type(exc).__name__+' '+str(exc)[:300])
        results[key]['ns']=time.perf_counter_ns()-start
    Path(output).write_text(json.dumps(results))

if __name__=='__main__':main(*sys.argv[1:])

