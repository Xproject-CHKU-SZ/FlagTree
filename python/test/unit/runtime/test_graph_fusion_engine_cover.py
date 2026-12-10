from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import ModuleType

MODULES = Path(__file__).resolve().parents[3]/'triton/experimental/graph_fusion'
with patch.object(sys,'path',[str(MODULES),*sys.path]):
    package=ModuleType("test_tile_package")
    package.__path__=[str(MODULES)]
    with patch.dict(sys.modules,{"test_tile_package":package}):
        from test_tile_package._fork_anchors import branch_anchors
        from test_tile_package._engine_cover import Pair, cover, transform
    from _fork_search import search


def wrapper(lines):
    triton = """@triton_heuristics.pointwise()
def arbitrary(in_ptr0, out_ptr0, n, XBLOCK: tl.constexpr):
    lane = tl.arange(0, XBLOCK)
    val = tl.load(in_ptr0 + lane)
    tl.store(out_ptr0 + lane, val * 3)
"""
    return ("vec = async_compile.triton('arbitrary',"+repr(triton)+")\n"
            "class Runner:\n    def call(self,args):\n"
            "        x,w,y = args\n        with torch.cuda._DeviceGuard(0):\n"
            +''.join('            '+s+'\n' for s in lines))


project = 'v = torch.ops.flagtree_p800.precision_linear.default(x,w,None)'
fresh = 'out = empty_strided_cuda((64,), (1,), torch.float32)'
point = 'vec.run(y,out,64,stream=stream0)'


class EngineCoverTests(unittest.TestCase):
    def test_top_level_boxed_wrapper(self):
        import textwrap
        src=wrapper([project,fresh,point])
        prefix,box=src.split('class Runner:\n')
        src=prefix+textwrap.dedent(box).replace('def call(self,args)','def call(args)')
        self.assertEqual(len(transform(src)[1]),1)
        for bad in (src.replace('def call(args)','def call(tensors)'),
                    src.replace('def call(args)','async def call(args)'),
                    src+'\nclass Runner:\n    def call(self,args):\n        pass\n',
                    src.replace('torch.cuda._DeviceGuard(0)','torch.cuda._DeviceGuard(x)'),
                    src.replace('    with torch.cuda','    while flag:\n        break\n    with torch.cuda')):
            self.assertEqual(transform(bad)[0],bad)

    def test_external_out_both_orders_and_physical_aliases(self):
        modules=patch.dict(sys.modules,{"test_tile_package":package})
        modules.start()
        self.addCleanup(modules.stop)
        dims = ['assert_size_stride(x,(8,8),(8,1))','assert_size_stride(w,(8,8),(8,1))']
        setup = ['backing = empty_strided_cuda((80,), (1,), torch.float32)',
                 'dst = reinterpret_tensor(backing,(8,8),(8,1),8)']
        mm = 'extern_kernels.mm(reinterpret_tensor(x,(8,8),(8,1),0),w,out=dst)'
        for statements in ([mm,fresh,point], [fresh,point,mm]):
            src=wrapper([*dims,*setup,*statements])
            generated,sites,_=transform(src)
            self.assertEqual(len(sites),1)
            self.assertEqual(generated.count(mm),2)
        for statements in ([mm,fresh,point.replace('(y,','(backing,')],
                           [fresh,point.replace('(y,','(dst,'),mm],
                           [mm.replace('out=dst','out=w'),fresh,point],
                           [mm.replace('out=dst','out=backing'),fresh,point],
                           [mm.replace(',w,out', ',dst,out'),fresh,point],
                           [mm.replace('0),w','0),unknown(w)'),fresh,point],
                           ['escaped = (dst,)', 'maybe = escaped[0]',mm,fresh,point.replace('(y,','(maybe,')],
                           ['unknown.resize_(dst)',mm,fresh,point]):
            src=wrapper([*dims,*setup,*statements])
            self.assertFalse(transform(src)[1])

    def test_fresh_output_both_submission_orders(self):
        for ops in ([project,fresh,point],[fresh,point,project]):
            src = wrapper(ops)
            generated,sites,_=transform(src)
            self.assertEqual(len(sites),1)
            self.assertIn('with _ft_fork(0)',generated)
            self.assertIn('stream=get_raw_stream(0)',generated)
            self.assertEqual(generated.count(project),2)

    def test_data_dependency_alias_and_overwrite(self):
        for statements in ([project,'view = reinterpret_tensor(v,(64,),(1,),0)',fresh,point.replace('(y','(view')],
                           [project,'out = y',point],
                           [fresh,point,'view = out',project.replace('(x','(view')],
                           [project,fresh,'torch.ops.aten.copy_.default(y,x)',point],
                           [project,fresh,'alias = out',point]):
            source=wrapper(statements)
            self.assertEqual(transform(source)[:2],(source,[]))

    def test_other_launch_writing_an_alias_blocks_earlier_fork(self):
        # The allocations are old enough, but the side input's value is only
        # written after the matrix. Its view hides that producer from SSA names.
        statements = ['tmp = empty_strided_cuda((64,), (1,), torch.float32)',
                      'view = reinterpret_tensor(tmp,(64,),(1,),0)',project,
                      point.replace('out','tmp'),fresh,point.replace('(y','(view')]
        for alias in ('view = reinterpret_tensor(tmp,(64,),(1,),0)', 'view = tmp[0]'):
            statements[1] = alias
            src = wrapper(statements)
            _,sites,_ = transform(src)
            self.assertFalse(any(s['cluster_line'] == len(src.splitlines()) for s in sites))

    def test_reuse_after_last_reader_only(self):
        init = fresh.replace('out =','prior =')
        alias = 'out = reinterpret_tensor(prior,(64,),(1,),0); del prior'
        good = wrapper([init, project, alias, point])
        code, pairs, _ = transform(good)
        self.assertEqual(pairs[0]['reused_outputs'], ['out'])
        self.assertEqual(code.count('del prior'), 2)  # once in each branch
        bad = wrapper([init, project.replace('(x,','(prior,'), alias, point])
        self.assertFalse(transform(bad)[1])
        bad = wrapper([init, 'other = prior', project.replace('(x,','(other,'), alias, point])
        self.assertFalse(transform(bad)[1])

    def test_join_follows_independent_reader(self):
        pure = {'backend.make_table'}
        for arg, should_extend in [('out',True),('v',False)]:
            code, pairs, _ = transform(wrapper([project,fresh,point,'table = backend.make_table('+arg+')']),
                                       pure,site_offset=4)
            self.assertEqual(bool(pairs[0]['join_extension']),should_extend)
            self.assertIn('_ft_parallel(4)',code)
            self.assertIn('_ft_matrix_first(4)',code)

    def test_each_fork_selects_its_own_stream_and_order(self):
        best = ('single','cluster-first','matrix-first')
        def cost(k):
            return 1+sum(m!=opt for m,opt in zip(k[1],best))
        receipt={}
        winner=search({'fused':3},lambda _:True,cost,receipt)
        self.assertEqual(winner,('fused',best))
        self.assertEqual(len(receipt['screen_ms']),27)
        unsafe = lambda k: k[1]!=best
        self.assertNotEqual(search({'fused':3},unsafe,cost,{})[1],best)
        self.assertEqual(search({'fused':6},lambda _:True,lambda k:cost((k[0],k[1][:3])),{})[1][:3],best)

    def test_backtrace_from_join_across_functional_tiles(self):
        join='result = backend.combine(v,out)'
        gap='a = backend.copy(y)'
        source=wrapper([project,gap,fresh,point,join])
        pure={'backend.combine','backend.copy'}
        self.assertFalse(transform(source,pure)[1])
        generated,sites,_=transform(source,pure,placement='from-join')
        self.assertEqual(len(sites),1)
        self.assertEqual(sites[0]['consumer_line'],len(source.splitlines()))
        self.assertIn('with _ft_fork(0)',generated)
        for ops in ([project,gap,fresh,point],
                    [project,'opaque.mutate(y)',fresh,point,join],
                    [project,gap,fresh,point.replace('(y','(v'),join]):
            self.assertFalse(transform(wrapper(ops),pure,placement='from-join')[1])

    def test_join_extension_waits_for_postponed_alias_writer(self):
        lines=[fresh.replace('out =','tmp ='),'alias = tmp',project,
               point.replace('out,64','tmp,64'),fresh,point.replace(',64,',',256,'),
               'reader = backend.consume(alias)','result = backend.join(v,out)']
        for placement in ('local','from-join'):
            _,pairs,_=transform(wrapper(lines),{'backend.consume','backend.join'},placement=placement)
            large,=[p for p in pairs if p['weight']==256]
            self.assertEqual(large['join_extension'],[])

    def test_reverse_motion_preserves_old_view_last_read(self):
        init=fresh.replace('out =','old =')
        reuse='out = reinterpret_tensor(old,(64,),(1,),0); del old'
        pure={'backend.consume','backend.join'}
        code=wrapper([init,'alias = old',project,'last = backend.consume(alias)',reuse,point,
                      'result = backend.join(v,out)'])
        self.assertFalse(transform(code,pure,placement='from-join')[1])
        safe=code.replace('last = backend.consume(alias)','last = backend.consume(y)')
        self.assertEqual(len(transform(safe,pure,placement='from-join')[1]),1)

    def test_shared_producers_are_excluded_from_both_branches(self):
        # 0 -> 1 -> 2 and 0 -> 3 meet at 4.
        self.assertEqual(branch_anchors([set(),{0},{1},{0},{2,3}], [0,1,2], [3]),{3:{1:4,2:4}})

    def test_global_cover_compares_overlapping_windows(self):
        pairs=[Pair(0,4,0,4,(),7),Pair(0,2,0,2,(),4),Pair(3,4,3,4,(),5)]
        self.assertEqual(cover(pairs),pairs[1:])



class ProjectionForkTests(unittest.TestCase):
    def apply(self, lines):
        with patch.dict(sys.modules, {"test_tile_package": package}):
            from test_tile_package._projection_forks import transform as projection_forks
            return projection_forks(wrapper(lines), offset=5)

    def test_private_siblings_share_site_and_keep_original_serial_branch(self):
        lines = ['assert_size_stride(x,(4,8),(8,1))','assert_size_stride(w,(8,6),(6,1))',
                 'assert_size_stride(y,(6,),(1,))']
        call = 'extern_kernels.p800_native_row_bias_mm(y,x,w,out={})'
        alloc = '{} = empty_strided_cuda((4,6), (6,1), torch.float16)'
        for prefix in ('first', 'next'):
            for label in ('left', 'right', 'last'):
                buf = prefix+label
                lines.extend((alloc.format(buf),call.format(buf)))
            lines.append('read_siblings('+prefix+'left,'+prefix+'right,'+prefix+'last)')
        # The opaque reader terminates a scheduling group. Separate private
        # outputs with the same shapes can use the same calibrated site.
        out, sites, _ = self.apply(lines)
        self.assertEqual([(s['site'],s['occurrences']) for s in sites], [(5,2)])
        self.assertEqual(out.count('if _ft_parallel(5)'), 2)
        self.assertEqual(out.count('extern_kernels.p800_native_row_bias_mm('), 6)
        self.assertEqual(out.count('torch.mm(x, w, out='), 4)

    def test_alias_resize_unknown_calls_and_dependencies_end_the_group(self):
        lines = ['assert_size_stride(x,(4,4),(4,1))','assert_size_stride(w,(4,4),(4,1))',
                 'assert_size_stride(y,(4,),(1,))','a = empty_strided_cuda((4,4),(4,1),torch.float16)',
                 'b = empty_strided_cuda((4,4),(4,1),torch.float16)']
        first = 'extern_kernels.p800_native_row_bias_mm(y,x,w,out=a)'
        last = 'extern_kernels.p800_native_row_bias_mm(y,x,w,out=b)'
        for gap, tail in ((['alias = a'],last.replace('out=b','out=alias')),
                          ([],last.replace('y,x,w','y,a,w')),
                          (['opaque(a)'],last),
                          (['tmp = empty_strided_cuda((4,4),(4,1),opaque(a))'],last),
                          (['tmp = reinterpret_tensor(opaque(a),(4,4),(4,1),0)'],last),
                          ([],last.replace('out=b','out=w'))):
            self.assertFalse(self.apply(lines + [first, *gap, tail])[1])


if __name__=='__main__':
    unittest.main()
