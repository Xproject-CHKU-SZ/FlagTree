# AOT ID: ['7_inference']
from ctypes import c_void_p, c_long, c_int
import torch
import math
import random
import os
import tempfile
from math import inf, nan
from cmath import nanj
from torch._inductor.hooks import run_intermediate_hooks
from torch._inductor.utils import maybe_profile
from torch._inductor.codegen.memory_planning import _align as align
from torch import device, empty_strided
from torch._inductor.async_compile import AsyncCompile
from torch._inductor.select_algorithm import extern_kernels
import triton
import triton.language as tl
from torch._inductor.runtime.triton_heuristics import start_graph, end_graph
from torch._C import _cuda_getCurrentRawStream as get_raw_stream

aten = torch.ops.aten
inductor_ops = torch.ops.inductor
_quantized = torch.ops._quantized
assert_size_stride = torch._C._dynamo.guards.assert_size_stride
assert_alignment = torch._C._dynamo.guards.assert_alignment
empty_strided_cpu = torch._C._dynamo.guards._empty_strided_cpu
empty_strided_cpu_pinned = torch._C._dynamo.guards._empty_strided_cpu_pinned
empty_strided_cuda = torch._C._dynamo.guards._empty_strided_cuda
empty_strided_xpu = torch._C._dynamo.guards._empty_strided_xpu
empty_strided_mtia = torch._C._dynamo.guards._empty_strided_mtia
reinterpret_tensor = torch._C._dynamo.guards._reinterpret_tensor
alloc_from_pool = torch.ops.inductor._alloc_from_pool
async_compile = AsyncCompile()
empty_strided_p2p = torch._C._distributed_c10d._SymmetricMemory.empty_strided_p2p


# kernel path: /data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798202628486270822/torchinductor_cache_dir/ys/cysobgj737p3unxaz5v42i7gsmqffyzmiwzerr3l4k3ozvaqavpd.py
# Topologically Sorted Source Nodes: [attention_scores, attention_scores_1, attention_scores_2, add_1, attention_probs], Original ATen: [aten.view, aten.div, aten.add, prims.prepare_softmax_online, aten.sub, aten.exp, aten._softmax]
# Source node to ATen node mapping:
#   add_1 => add_1
#   attention_probs => div_1
#   attention_scores => view_4
#   attention_scores_1 => div
#   attention_scores_2 => add
# Graph fragment:
#   %bmm : Tensor "f32[12, 12, 12][144, 12, 1]cuda:0" = PlaceHolder[target=bmm]
#   %arg3_1 : Tensor "f32[1, 1, 1, 12][12, 12, 12, 1]cuda:0" = PlaceHolder[target=arg3_1]
#   %arg4_1 : Tensor "f32[1, 12, 12, 12][805306368, 67108864, 8192, 1]cuda:0" = PlaceHolder[target=arg4_1]
#   %getitem : Tensor "f32[1, 12, 12, 1][144, 12, 1, 144]cuda:0" = PlaceHolder[target=getitem]
#   %getitem_1 : Tensor "f32[1, 12, 12, 1][144, 12, 1, 144]cuda:0" = PlaceHolder[target=getitem_1]
#   %view_4 : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.reshape.default](args = (%bmm, [1, 12, 12, 12]), kwargs = {})
#   %div : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.div.Tensor](args = (%view_4, 5.656854249492381), kwargs = {})
#   %add : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.add.Tensor](args = (%div, %arg3_1), kwargs = {})
#   %add_1 : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=2] = call_function[target=torch.ops.aten.add.Tensor](args = (%add, %arg4_1), kwargs = {})
#   %prepare_softmax_online_default : [num_users=2] = call_function[target=torch.ops.prims.prepare_softmax_online.default](args = (%add_1, -1), kwargs = {})
#   %sub_tensor : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.sub.Tensor](args = (%add_1, %getitem), kwargs = {})
#   %exp_default : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.exp.default](args = (%sub_tensor,), kwargs = {})
#   %div_1 : Tensor "f32[1, 12, 12, 12][1728, 144, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.div.Tensor](args = (%exp_default, %getitem_1), kwargs = {})
#   return %getitem,%getitem_1,%expand_2
triton_per__0 = async_compile.triton('triton_per__0', '''
import triton
import triton.language as tl

from torch._inductor.runtime import triton_helpers, triton_heuristics
from torch._inductor.runtime.triton_helpers import libdevice, math as tl_math
from torch._inductor.runtime.hints import AutotuneHint, ReductionHint, TileHint, DeviceProperties
triton_helpers.set_driver_to_gpu()

@triton_heuristics.persistent_reduction(
    size_hints={'x': 256, 'r0_': 16},
    reduction_hint=ReductionHint.DEFAULT,
    filename=__file__,
    triton_meta={'signature': {'in_out_ptr0': '*fp32', 'in_ptr0': '*fp32', 'in_ptr1': '*fp32', 'xnumel': 'i32', 'r0_numel': 'i32', 'XBLOCK': 'constexpr'}, 'device': DeviceProperties(type='cuda', index=0, multi_processor_count=8, cc=86, major=8, regs_per_multiprocessor=65536, max_threads_per_multi_processor=2048, warp_size=32), 'constants': {}, 'configs': [{(0,): [['tt.divisibility', 16]], (1,): [['tt.divisibility', 16]], (2,): [['tt.divisibility', 16]], (3,): [['tt.divisibility', 16]]}]},
    inductor_meta={'grid_type': 'Grid1D', 'autotune_hints': set(), 'kernel_name': 'triton_per__0', 'mutated_arg_names': ['in_out_ptr0'], 'optimize_mem': True, 'no_x_dim': None, 'num_load': 3, 'num_reduction': 4, 'backend_hash': 'F44747CB7A825AF679A682FAC87DFCF1EE44D1F516C210ADF65A0DB8315F1CE2', 'are_deterministic_algorithms_enabled': False, 'assert_indirect_indexing': True, 'autotune_local_cache': True, 'autotune_pointwise': True, 'autotune_remote_cache': None, 'force_disable_caches': False, 'dynamic_scale_rblock': True, 'max_autotune': False, 'max_autotune_pointwise': False, 'min_split_scan_rblock': 256, 'spill_threshold': 16, 'store_cubin': False, 'tiling_scores': {'x': 0, 'r0_': 27696}}
)
@triton.jit
def triton_per__0(in_out_ptr0, in_ptr0, in_ptr1, xnumel, r0_numel, XBLOCK : tl.constexpr):
    xnumel = 144
    r0_numel = 12
    R0_BLOCK: tl.constexpr = 16
    rnumel = r0_numel
    RBLOCK: tl.constexpr = R0_BLOCK
    xoffset = tl.program_id(0) * XBLOCK
    xindex = xoffset + tl.arange(0, XBLOCK)[:, None]
    xmask = xindex < xnumel
    r0_index = tl.arange(0, R0_BLOCK)[None, :]
    r0_offset = 0
    r0_mask = r0_index < r0_numel
    roffset = r0_offset
    rindex = r0_index
    r0_2 = r0_index
    x3 = xindex
    x0 = (xindex % 12)
    x1 = xindex // 12
    tmp0 = tl.load(in_out_ptr0 + (r0_2 + 12*x3), r0_mask & xmask, other=0.0)
    tmp3 = tl.load(in_ptr0 + (r0_2), r0_mask, eviction_policy='evict_last', other=0.0)
    tmp5 = tl.load(in_ptr1 + (r0_2 + 8192*x0 + 67108864*x1), r0_mask & xmask, other=0.0)
    tmp1 = 0.17677669529663687
    tmp2 = tmp0 * tmp1
    tmp4 = tmp2 + tmp3
    tmp6 = tmp4 + tmp5
    tmp7 = tl.broadcast_to(tmp6, [XBLOCK, R0_BLOCK])
    tmp9 = tl.broadcast_to(tmp7, [XBLOCK, R0_BLOCK])
    tmp11 = tl.where(r0_mask & xmask, tmp9, float("-inf"))
    tmp12 = triton_helpers.max2(tmp11, 1)[:, None].to(tl.float32)
    tmp13 = tmp7 - tmp12
    tmp14 = libdevice.exp(tmp13)
    tmp15 = tl.broadcast_to(tmp14, [XBLOCK, R0_BLOCK])
    tmp17 = tl.where(r0_mask & xmask, tmp15, 0)
    tmp18 = tl.sum(tmp17, 1)[:, None].to(tl.float32)
    tmp19 = tmp6 - tmp12
    tmp20 = libdevice.exp(tmp19)
    tmp21 = (tmp20 / tmp18)
    tl.store(in_out_ptr0 + (r0_2 + 12*x3), tmp21, r0_mask & xmask)
''', device_str='cuda')


# kernel path: /data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798202628486270822/torchinductor_cache_dir/hf/chfkagemsloyu7ihdnsmk34gcz3mfookoq7zy5kjjr3mukoox4xy.py
# Topologically Sorted Source Nodes: [context_layer, permute_2, context_layer_1], Original ATen: [aten.view, aten.permute, aten.clone]
# Source node to ATen node mapping:
#   context_layer => view_7
#   context_layer_1 => clone_1
#   permute_2 => permute_3
# Graph fragment:
#   %bmm_1 : Tensor "f32[12, 12, 32][384, 32, 1]cuda:0" = PlaceHolder[target=bmm_1]
#   %view_7 : Tensor "f32[1, 12, 12, 32][4608, 384, 32, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.reshape.default](args = (%bmm_1, [1, 12, 12, 32]), kwargs = {})
#   %permute_3 : Tensor "f32[1, 12, 12, 32][4608, 32, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.permute.default](args = (%view_7, [0, 2, 1, 3]), kwargs = {})
#   %clone_1 : Tensor "f32[1, 12, 12, 32][4608, 384, 32, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.clone.default](args = (%permute_3,), kwargs = {memory_format: torch.contiguous_format})
#   return %clone_1
triton_poi__1 = async_compile.triton('triton_poi__1', '''
import triton
import triton.language as tl

from torch._inductor.runtime import triton_helpers, triton_heuristics
from torch._inductor.runtime.triton_helpers import libdevice, math as tl_math
from torch._inductor.runtime.hints import AutotuneHint, ReductionHint, TileHint, DeviceProperties
triton_helpers.set_driver_to_gpu()

@triton_heuristics.pointwise(
    size_hints={'x': 8192}, 
    filename=__file__,
    triton_meta={'signature': {'in_ptr0': '*fp32', 'out_ptr0': '*fp32', 'xnumel': 'i32', 'XBLOCK': 'constexpr'}, 'device': DeviceProperties(type='cuda', index=0, multi_processor_count=8, cc=86, major=8, regs_per_multiprocessor=65536, max_threads_per_multi_processor=2048, warp_size=32), 'constants': {}, 'configs': [{(0,): [['tt.divisibility', 16]], (1,): [['tt.divisibility', 16]], (2,): [['tt.divisibility', 16]]}]},
    inductor_meta={'grid_type': 'Grid1D', 'autotune_hints': set(), 'kernel_name': 'triton_poi__1', 'mutated_arg_names': [], 'optimize_mem': True, 'no_x_dim': False, 'num_load': 1, 'num_reduction': 0, 'backend_hash': 'F44747CB7A825AF679A682FAC87DFCF1EE44D1F516C210ADF65A0DB8315F1CE2', 'are_deterministic_algorithms_enabled': False, 'assert_indirect_indexing': True, 'autotune_local_cache': True, 'autotune_pointwise': True, 'autotune_remote_cache': None, 'force_disable_caches': False, 'dynamic_scale_rblock': True, 'max_autotune': False, 'max_autotune_pointwise': False, 'min_split_scan_rblock': 256, 'spill_threshold': 16, 'store_cubin': False, 'tiling_scores': {'x': 55296}},
    min_elem_per_thread=0
)
@triton.jit
def triton_poi__1(in_ptr0, out_ptr0, xnumel, XBLOCK : tl.constexpr):
    xnumel = 4608
    xoffset = tl.program_id(0) * XBLOCK
    xindex = xoffset + tl.arange(0, XBLOCK)[:]
    xmask = xindex < xnumel
    x0 = (xindex % 32)
    x1 = ((xindex // 32) % 12)
    x2 = xindex // 384
    x3 = xindex
    tmp0 = tl.load(in_ptr0 + (x0 + 32*x2 + 384*x1), xmask)
    tl.store(out_ptr0 + (x3), tmp0, xmask)
''', device_str='cuda')


async_compile.wait(globals())
del async_compile

class Runner:
    def __init__(self, partitions):
        self.partitions = partitions

    def recursively_apply_fns(self, fns):
        new_callables = []
        for fn, c in zip(fns, self.partitions):
            new_callables.append(fn(c))
        self.partitions = new_callables

    def call(self, args):
        arg0_1, arg1_1, arg2_1, arg3_1, arg4_1 = args
        args.clear()
        assert_size_stride(arg0_1, (1, 12, 384), (4608, 384, 1))
        assert_size_stride(arg1_1, (1, 12, 384), (4608, 384, 1))
        assert_size_stride(arg2_1, (1, 12, 12, 32), (4608, 32, 384, 1))
        assert_size_stride(arg3_1, (1, 1, 1, 12), (12, 12, 12, 1))
        assert_size_stride(arg4_1, (1, 12, 12, 12), (805306368, 67108864, 8192, 1))
        with torch.cuda._DeviceGuard(0):
            torch.cuda.set_device(0)
            buf0 = empty_strided_cuda((12, 12, 12), (144, 12, 1), torch.float32)
            # Topologically Sorted Source Nodes: [x_1, query_layer, attention_scores, transpose], Original ATen: [aten.view, aten.permute, aten.transpose, aten.bmm]
            extern_kernels.bmm(reinterpret_tensor(arg1_1, (12, 12, 32), (32, 384, 1), 0), reinterpret_tensor(arg2_1, (12, 32, 12), (32, 1, 384), 0), out=buf0)
            del arg1_1
            del arg2_1
            buf3 = reinterpret_tensor(buf0, (1, 12, 12, 12), (1728, 144, 12, 1), 0); del buf0  # reuse
            # Topologically Sorted Source Nodes: [attention_scores, attention_scores_1, attention_scores_2, add_1, attention_probs], Original ATen: [aten.view, aten.div, aten.add, prims.prepare_softmax_online, aten.sub, aten.exp, aten._softmax]
            stream0 = get_raw_stream(0)
            triton_per__0.run(buf3, arg3_1, arg4_1, 144, 12, stream=stream0)
            del arg3_1
            del arg4_1
            buf4 = empty_strided_cuda((12, 12, 32), (384, 32, 1), torch.float32)
            # Topologically Sorted Source Nodes: [attention_scores, attention_scores_1, attention_scores_2, add_1, attention_probs, context_layer, x, value_layer], Original ATen: [aten.view, aten.div, aten.add, aten.sub, aten.exp, aten._softmax, aten.permute, aten.bmm]
            extern_kernels.bmm(reinterpret_tensor(buf3, (12, 12, 12), (144, 12, 1), 0), reinterpret_tensor(arg0_1, (12, 12, 32), (32, 384, 1), 0), out=buf4)
            del arg0_1
            del buf3
            buf5 = empty_strided_cuda((1, 12, 12, 32), (4608, 384, 32, 1), torch.float32)
            # Topologically Sorted Source Nodes: [context_layer, permute_2, context_layer_1], Original ATen: [aten.view, aten.permute, aten.clone]
            stream0 = get_raw_stream(0)
            triton_poi__1.run(buf4, buf5, 4608, stream=stream0)
            del buf4
        return (reinterpret_tensor(buf5, (1, 12, 384), (4608, 384, 1), 0), )

runner = Runner(partitions=[])
call = runner.call
recursively_apply_fns = runner.recursively_apply_fns


def benchmark_compiled_module(times=10, repeat=10):
    from torch._dynamo.testing import rand_strided
    from torch._inductor.utils import print_performance
    arg0_1 = rand_strided((1, 12, 384), (4608, 384, 1), device='cuda:0', dtype=torch.float32)
    arg1_1 = rand_strided((1, 12, 384), (4608, 384, 1), device='cuda:0', dtype=torch.float32)
    arg2_1 = rand_strided((1, 12, 12, 32), (4608, 32, 384, 1), device='cuda:0', dtype=torch.float32)
    arg3_1 = rand_strided((1, 1, 1, 12), (12, 12, 12, 1), device='cuda:0', dtype=torch.float32)
    arg4_1 = rand_strided((1, 12, 12, 12), (805306368, 67108864, 8192, 1), device='cuda:0', dtype=torch.float32)
    fn = lambda: call([arg0_1, arg1_1, arg2_1, arg3_1, arg4_1])
    return print_performance(fn, times=times, repeat=repeat)


if __name__ == "__main__":
    from torch._inductor.wrapper_benchmark import compiled_module_main
    compiled_module_main('None', benchmark_compiled_module)
