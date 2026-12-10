from contextlib import nullcontext
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch
import sys

MODULES = Path(__file__).resolve().parents[3]/'triton/experimental/graph_fusion'
package = ModuleType('test_row_package')
package.__path__ = [str(MODULES)]
with patch.dict(sys.modules, {'test_row_package': package}):
    from test_row_package._fork_search import search
    from test_row_package._plan_identity import executable_key, identity
    from test_row_package._row_choices import row_choices
    from test_row_package._row_pipeline import transform
    from test_row_package._row_tiles import point_contract

KERNEL = """@triton_heuristics.pointwise(inductor_meta={'grid_type':'Grid1D'})
def custom(in_ptr0,out_ptr0,xnumel,XBLOCK:tl.constexpr):
    xoffset = tl.program_id(0)*XBLOCK
    xindex = xoffset+tl.arange(0,XBLOCK)
    v = tl.load(in_ptr0+xindex,None)
    result = tl.abs(v)
    tl.store(out_ptr0+xindex,result,None)
"""
SOURCE = """kernel = async_compile.triton('custom', KERNEL)
class Runner:
    def call(self,args):
        x,w = args
        assert_size_stride(x,(8,16),(16,1))
        assert_size_stride(w,(16,16),(16,1))
        with torch.cuda._DeviceGuard(0):
            a = torch.ops.aten.mm.default(x,w)
            assert_size_stride(a,(8,16),(16,1))
            buf = empty_strided_cuda((8,16),(16,1),torch.float32)
            stream0 = get_raw_stream(0)
            kernel.run(a,buf,128,stream=stream0)
        return buf
""".replace('KERNEL',repr(KERNEL))


class RowPipelineTests(TestCase):

    def test_top_level_boxed_pitched_out_into_reused_destination(self):
        from itertools import product
        from math import erf, prod, sqrt
        src="""def call(args):
    x,w = args
    assert_size_stride(x,(8,32),(32,1))
    assert_size_stride(w,(32,32),(32,1))
    with torch.cuda._DeviceGuard(0):
        backing = empty_strided_cuda((8,32),(32,1),torch.float32)
        old = empty_strided_cuda((4,2,16),(32,16,1),torch.float32)
        extern_kernels.mm(x,w,out=backing)
        dst = old; del old
        extern_kernels.p800_selected_fp32_exact_gelu(reinterpret_tensor(backing,(4,2,16),(64,32,1),16),out=dst)
    return backing,dst
"""
        code,rec,_=transform(src,{},16)
        self.assertEqual(len(rec['sites']),1)
        self.assertIn('out=dst.narrow(0,',code)
        self.assertNotIn('torch.cat',code)
        class View:
            def __init__(self,storage,shape,strides,offset=0):
                self.storage,self.shape,self.strides,self.offset=storage,shape,strides,offset
            def narrow(self,axis,start,count):
                self_shape=list(self.shape);self_shape[axis]=count
                return View(self.storage,tuple(self_shape),self.strides,self.offset+start*self.strides[axis])
            def indices(self):
                return [self.offset+sum(i*s for i,s in zip(idx,self.strides))
                        for idx in product(*(range(size) for size in self.shape))]
            def values(self):
                return [self.storage[i] for i in self.indices()]
        def mm(x,w,*,out):
            a,b=x.values(),w.values(); m,k=x.shape; n=w.shape[1]
            for element,(row,col) in zip(out.indices(),product(range(m),range(n))):
                out.storage[element]=sum(a[row*k+i]*b[i*n+col] for i in range(k))
        def gelu(x,*,out):
            for element,value in zip(out.indices(),x.values()):
                out.storage[element]=value*(1+erf(value/sqrt(2)))/2
        cuda=SimpleNamespace(stream=lambda _:nullcontext(),_DeviceGuard=lambda _:nullcontext())
        runtime=ModuleType('triton.experimental.graph_fusion._engine_runtime')
        runtime.fork=lambda _:nullcontext(1)
        ns=dict(torch=SimpleNamespace(cuda=cuda,float32=float),extern_kernels=SimpleNamespace(
                mm=mm,p800_selected_fp32_exact_gelu=gelu),assert_size_stride=lambda *args:None,
                empty_strided_cuda=lambda shape,strides,dtype:View([-98765]*prod(shape),shape,strides),
                reinterpret_tensor=lambda t,shape,strides,offset:View(t.storage,shape,strides,t.offset+offset))
        exec(compile(code,'<pitched-gelu-out>','exec'),ns)
        x=[(i-120)/125 for i in range(8*32)]
        operands=[View(x,(8,32),(32,1)),View([int(i==j) for i,j in product(range(32),repeat=2)],(32,32),(32,1))]
        gold=[v*(1+erf(v/sqrt(2)))/2 for i,v in enumerate(x) if i%32>=16]
        with patch.dict(sys.modules,{runtime.__name__:runtime}):
            for state in [(0,False),(1,False),(1,True)]:
                runtime.row_state=lambda:state
                backing,dest=ns['call'](operands)
                self.assertEqual(backing.values(),x)
                self.assertEqual(dest.values(),gold)
        for bad in (src.replace('def call(args)','def call(args, flag=False)'),
                    src+'\nclass Runner:\n    def call(self,args):\n        pass\n',
                    src.replace('with torch.cuda._DeviceGuard(0):','if x:\n        return w\n    with torch.cuda._DeviceGuard(0):'),
                    src.replace('extern_kernels.mm(x,w,out=backing)','if x:\n            extern_kernels.mm(x,w,out=backing)'),
                    src.replace('(64,32,1),16','(64,32,1),17'),
                    src.replace('(64,32,1),16','(65,32,1),16'),
                    src.replace('dst = old; del old','dst = reinterpret_tensor(backing,(4,2,16),(32,16,1),0); del old'),
                    src.replace('dst = old; del old','fence(backing)\n        dst = old; del old')):
            self.assertEqual(transform(bad,{},16)[0],bad)

    def test_explicit_destination_reuses_the_original_storage(self):
        source = """class Runner:
    def call(self,args):
        x,w,bias=args
        assert_size_stride(x,(8,16),(16,1))
        assert_size_stride(w,(16,16),(16,1))
        assert_size_stride(bias,(16,),(1,))
        with torch.cuda._DeviceGuard(0):
            backing=empty_strided_cuda((10,16),(16,1),torch.float16)
            out=reinterpret_tensor(backing,(8,16),(16,1),16)
            extern_kernels.addmm(bias,reinterpret_tensor(x,(8,16),(16,1),0),w,alpha=2,beta=3,out=out)
            del w
            y=torch.ops.aten.abs.default(reinterpret_tensor(out,(4,2,16),(32,16,1),0))
        return backing,y
"""
        code,records,_=transform(source,{},16)
        self.assertEqual(len(records['sites']),1)
        self.assertIn('out=out.narrow',code)
        for changed in (source.replace('0),w,alpha','0),out,alpha'),
                        source.replace('out=out)', 'out=x)'),
                        source.replace('(32,16,1),0)', '(32,16,1),1)'),
                        source.replace('(32,16,1),0)', '(16,32,1),0)'),
                        source.replace('            del w','            opaque.touch(out)\n            del w')):
            self.assertEqual(transform(changed,{},16)[0],changed)

        class Tensor:
            def __init__(self,storage,shape,offset=0):
                self.storage,self.shape,self.offset=storage,shape,offset
            def narrow(self,axis,start,count):
                from math import prod
                assert axis==0
                return Tensor(self.storage,(count,*self.shape[1:]),self.offset+start*prod(self.shape[1:]))
            def values(self):
                from math import prod
                return self.storage[self.offset:self.offset+prod(self.shape)]
        def addmm(bias,left,right,*,out,alpha,beta):
            m,k=left.shape
            n=right.shape[-1]
            a,b=left.values(),right.values()
            out.storage[out.offset:out.offset+m*n]=[
                alpha*sum(a[i*k+p]*b[p*n+j] for p in range(k))+beta*bias.values()[j]
                for i in range(m) for j in range(n)]
        def cat(parts,dim):
            self.assertEqual(dim,0)
            return Tensor([v for p in parts for v in p.values()],(sum(p.shape[0] for p in parts),*parts[0].shape[1:]))
        cuda=SimpleNamespace(stream=lambda s:nullcontext(),_DeviceGuard=lambda d:nullcontext())
        absolute=SimpleNamespace(default=lambda x:Tensor([abs(v) for v in x.values()],x.shape))
        torch=SimpleNamespace(cuda=cuda,float16='half',cat=cat,ops=SimpleNamespace(aten=SimpleNamespace(abs=absolute)))
        runtime=ModuleType('triton.experimental.graph_fusion._engine_runtime')
        runtime.fork=lambda device:nullcontext(1)
        ns=dict(torch=torch,extern_kernels=SimpleNamespace(addmm=addmm),assert_size_stride=lambda *a:None,
                empty_strided_cuda=lambda shape,strides,dtype:Tensor([-999]*160,shape),
                reinterpret_tensor=lambda t,shape,strides,offset:Tensor(t.storage,shape,t.offset+offset))
        exec(compile(code,'<out-buffer-test>','exec'),ns)
        operands=(Tensor(list(range(-64,64)),(8,16)),Tensor([int(i==j) for i in range(16) for j in range(16)],(16,16)),
                  Tensor(list(range(16)),(16,)))
        expected=[2*v + 3*(i%16) for i,v in enumerate(range(-64,64))]
        with patch.dict(sys.modules,{runtime.__name__:runtime}):
            for state in [(0,False),(1,False),(1,True)]:
                runtime.row_state=lambda:state
                backing,out=ns['Runner']().call(operands)
                self.assertEqual(out.shape,(4,2,16))
                self.assertEqual(out.values(),list(map(abs,expected)))
                self.assertEqual(backing.values(),[-999]*16+expected+[-999]*16)

    def test_row_separable_access(self):
        self.assertTrue(point_contract(KERNEL,(16,16),128))
        bad = [('in_ptr0+xindex','in_ptr0+(xindex+1)'), ('tl.abs(v)','v+xindex'),
               ('Grid1D','FixedGrid'), ('xindex,result,None','xindex,result,xindex<128')]
        for a,b in bad:
            with self.subTest(a=a):
                self.assertFalse(point_contract(KERNEL.replace(a,b),(16,16),128))

    def test_declines_escape_alias_layout_and_unaligned_tail(self):
        for source in (SOURCE.replace('return buf','return a,buf'),
                       SOURCE.replace('kernel.run', 'view = reinterpret_tensor(buf,(8,16),(16,1),0)\n            kernel.run'),
                       SOURCE.replace('x,(8,16),(16,1)','x,(8,16),(1,8)'),
                       SOURCE.replace('kernel.run','unknown_mutation(a)\n            kernel.run')):
            got,record,_=transform(source,{},16)
            self.assertEqual(got,source)
        self.assertEqual(transform(SOURCE,{},4096)[0],SOURCE)

    def test_general_mm_and_absolute_value(self):
        code,record,_=transform(SOURCE,{},16)
        self.assertEqual(len(record['sites']),1)
        self.assertEqual(record['ranked'][0],'off')  # tiny work and expensive dispatch
        self.assertEqual([s['engine'] for s in record['sites'][0]['stages']],['matrix','cluster'])
        # Exercise the generated control flow, storage views and block coverage.
        class Tensor:
            def __init__(self,value): self.value=value
            def narrow(self,axis,begin,n): return Tensor(self.value[begin:begin+n])
            def record_stream(self,stream): pass
        def run(inp,out,n,stream):
            self.assertEqual(n,sum(map(len,inp.value)))
            self.assertEqual(n,sum(map(len,out.value)))
            for source,destination in zip(inp.value,out.value):
                destination[:] = map(abs,source)
        def mm(x,w):
            return Tensor([[sum(a*b for a,b in zip(row,col)) for col in zip(*w.value)] for row in x.value])
        matrices = SimpleNamespace(default=mm)
        torch = SimpleNamespace(cuda=SimpleNamespace(_DeviceGuard=lambda d:nullcontext(),stream=lambda s:nullcontext(),
                                                     current_stream=lambda d:0),float32=float,
                                ops=SimpleNamespace(aten=SimpleNamespace(mm=matrices)))
        runtime=ModuleType('triton.experimental.graph_fusion._engine_runtime')
        runtime.fork=lambda device:nullcontext(1)
        ns=dict(async_compile=SimpleNamespace(triton=lambda *a:SimpleNamespace(run=run)),torch=torch,
                get_raw_stream=lambda d:0,assert_size_stride=lambda *args:None,
                empty_strided_cuda=lambda shape,stride,dt:Tensor([[0]*shape[1] for _ in range(shape[0])]))
        exec(compile(code,'<test row graph>','exec'),ns)
        x=[[16*i+j-64 for j in range(16)] for i in range(8)]
        w=[[3*int(i==j) for j in range(16)] for i in range(16)]
        expected=[[abs(3*v) for v in row] for row in x]
        with patch.dict(sys.modules,{runtime.__name__:runtime}):
            for mode in (None,'single','dual'):
                runtime.row_state=lambda:(int(mode is not None),mode=='dual')
                self.assertEqual(ns['Runner']().call([Tensor(x),Tensor(w)]).value,expected)

        # Two independent consumers on different physical outputs. When all
        # predictions are negative, the old singleton still coexists with masks
        # that enable only the other site, both sites, or neither site.
        start=SOURCE.index('            a = ')
        end=SOURCE.index('        return buf')
        other=SOURCE[start:end].replace(' a =',' second =').replace('(a,','(second,').replace('buf','second_buf')
        multi=SOURCE[:end]+other+'        return buf,second_buf\n'
        code,region,_=transform(multi,{},16)
        self.assertEqual([s['legacy'] for s in region['sites']],[True,False])
        self.assertEqual(set(c['mask'] for c in row_choices([region]).values()),{1,2,3})
        counts=[]
        def counted_mm(x,w):
            counts.append(len(x.value))
            return mm(x,w)
        matrices.default=counted_mm
        exec(compile(code,'<independent rows>','exec'),ns)
        chunks=[s['blocks'] for s in region['sites']]
        with patch.dict(sys.modules,{runtime.__name__:runtime}):
            for mask in range(4):
                counts.clear()
                runtime.row_state=lambda:(mask,True)
                a,b=ns['Runner']().call([Tensor(x),Tensor(w)])
                self.assertEqual(a.value,expected)
                self.assertEqual(b.value,expected)
                expected_counts=[]
                for i,n in enumerate(chunks):
                    expected_counts.extend([len(x)//n]*n if mask&(1<<i) else [len(x)])
                self.assertEqual(counts,expected_counts)

    def test_alternatives_retain_legacy_and_switch_independent_sites(self):
        sites=[dict(site=i,legacy=i==0,base_us=1.,single_us=2.,dual_us=3.) for i in range(8)]
        plans=row_choices([dict(sites=sites[:4],estimated_graph_us={'off':10.}),
                           dict(sites=sites[4:],estimated_graph_us={'off':12.})])
        self.assertEqual(plans['rows-dual']['mask'],1)
        masks=[r['mask'] for r in plans.values() if r['mode']=='dual']
        self.assertEqual(len(masks),len(set(masks)))
        self.assertTrue({1,128,15,240,85,170,255} <= set(masks))
        for r in plans.values():
            self.assertEqual(r['estimated_us'],22.+r['mask'].bit_count()*(1 if r['mode']=='single' else 2))

    def test_dedup_precedes_admission(self):
        wrapper="""class Runner:
    def call(self,args):
        with torch.cuda._DeviceGuard(0):
            if _ft_parallel(0):
                if _ft_matrix_first(0):
                    a()
                    b()
                else:
                    b()
                    a()
            else:
                a()
                b()
"""
        # Match exact execution, including the surrounding binary, while ignoring
        # source positions and comments. Distinct submission orders must survive.
        tokens=identity(wrapper)
        modes=lambda mode: executable_key([tokens],(mode,))
        self.assertEqual(modes('single'),modes('matrix-first'))
        self.assertNotEqual(modes('single'),modes('cluster-first'))
        seen=set()
        decision=search({'first':1,'copy':1},lambda k:not seen.add(k),lambda k:1.,{},
                        lambda key:executable_key([tokens],key[1]))
        self.assertEqual(decision,('first',('single',)))
        self.assertEqual(seen,{('first',('single',)),('first',('cluster-first',))})

    def test_large_equivalent_covers_are_screened_once(self):
        from collections import Counter
        admissions,measurements=Counter(),Counter()
        def admit(k):
            admissions[k]+=1
            return True
        def measure(k):
            measurements[k]+=1
            return 1.
        receipt={}
        search({'a':6,'b':6},admit,measure,receipt,lambda key:'same')
        self.assertEqual(list(admissions.values()),[1])
        self.assertEqual(list(measurements.values()),[14])  # five screens and nine final samples
        self.assertEqual(receipt['deduplication']['distinct'],1)


if __name__=='__main__':
    main()
