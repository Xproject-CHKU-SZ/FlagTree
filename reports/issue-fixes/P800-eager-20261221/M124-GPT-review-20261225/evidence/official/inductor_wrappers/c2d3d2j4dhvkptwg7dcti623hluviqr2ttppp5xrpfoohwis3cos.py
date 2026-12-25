# AOT ID: ['3_inference']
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


# kernel path: /data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798202628486270822/torchinductor_cache_dir/zx/czxu4s6vkmw6pjdkhgyhuhss2tuoci7oa2pjraxxbi4x7m43wxwg.py
# Topologically Sorted Source Nodes: [inputs_embeds, buffered_token_type_ids, token_type_embeddings, embeddings, embeddings_1], Original ATen: [aten.embedding, aten.slice, aten.add, aten.native_layer_norm]
# Source node to ATen node mapping:
#   buffered_token_type_ids => slice_1
#   embeddings => add
#   embeddings_1 => add_1, add_2, mul_1, mul_2, rsqrt, sub_1, var_mean
#   inputs_embeds => embedding
#   token_type_embeddings => embedding_1
# Graph fragment:
#   %arg0_1 : Tensor "i64[1, 12][12, 1]cuda:0" = PlaceHolder[target=arg0_1]
#   %arg3_1 : Tensor "f32[61056, 384][384, 1]cuda:0" = PlaceHolder[target=arg3_1]
#   %arg2_1 : Tensor "i64[1, 8192][8192, 1]cuda:0" = PlaceHolder[target=arg2_1]
#   %arg4_1 : Tensor "f32[2, 384][384, 1]cuda:0" = PlaceHolder[target=arg4_1]
#   %getitem_1 : Tensor "f32[1, 12, 1][12, 1, 12]cuda:0" = PlaceHolder[target=getitem_1]
#   %buf1 : Tensor "f32[1, 12, 1][12, 1, 12]cuda:0" = PlaceHolder[target=buf1]
#   %arg5_1 : Tensor "f32[384][1]cuda:0" = PlaceHolder[target=arg5_1]
#   %arg6_1 : Tensor "f32[384][1]cuda:0" = PlaceHolder[target=arg6_1]
#   %embedding : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.embedding.default](args = (%arg3_1, %arg0_1, 0), kwargs = {})
#   %slice_1 : Tensor "i64[1, 12][8192, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.slice.Tensor](args = (%arg2_1, 1, 0, 12), kwargs = {})
#   %embedding_1 : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.embedding.default](args = (%arg4_1, %expand), kwargs = {})
#   %add : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=2] = call_function[target=torch.ops.aten.add.Tensor](args = (%embedding, %embedding_1), kwargs = {})
#   %var_mean : [num_users=2] = call_function[target=torch.ops.aten.var_mean.correction](args = (%add, [2]), kwargs = {correction: 0, keepdim: True})
#   %sub_1 : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.sub.Tensor](args = (%add, %getitem_1), kwargs = {})
#   %add_1 : Tensor "f32[1, 12, 1][12, 1, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.add.Tensor](args = (%getitem, 1e-12), kwargs = {})
#   %rsqrt : Tensor "f32[1, 12, 1][12, 1, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.rsqrt.default](args = (%add_1,), kwargs = {})
#   %mul_1 : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.mul.Tensor](args = (%sub_1, %rsqrt), kwargs = {})
#   %mul_2 : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.mul.Tensor](args = (%mul_1, %arg5_1), kwargs = {})
#   %add_2 : Tensor "f32[1, 12, 384][4608, 384, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.add.Tensor](args = (%mul_2, %arg6_1), kwargs = {})
#   return %getitem_1,%buf1,%add_2
triton_red__0 = async_compile.triton('triton_red__0', '''
import triton
import triton.language as tl

from torch._inductor.runtime import triton_helpers, triton_heuristics
from torch._inductor.runtime.triton_helpers import libdevice, math as tl_math
from torch._inductor.runtime.hints import AutotuneHint, ReductionHint, TileHint, DeviceProperties
triton_helpers.set_driver_to_gpu()

@triton_heuristics.reduction(
    size_hints={'x': 16, 'r0_': 512},
    reduction_hint=ReductionHint.DEFAULT,
    filename=__file__,
    triton_meta={'signature': {'in_ptr0': '*i64', 'in_ptr1': '*fp32', 'in_ptr2': '*i64', 'in_ptr3': '*fp32', 'in_ptr4': '*fp32', 'in_ptr5': '*fp32', 'out_ptr2': '*fp32', 'xnumel': 'i32', 'r0_numel': 'i32', 'XBLOCK': 'constexpr', 'R0_BLOCK': 'constexpr'}, 'device': DeviceProperties(type='cuda', index=0, multi_processor_count=8, cc=86, major=8, regs_per_multiprocessor=65536, max_threads_per_multi_processor=2048, warp_size=32), 'constants': {}, 'configs': [{(0,): [['tt.divisibility', 16]], (1,): [['tt.divisibility', 16]], (2,): [['tt.divisibility', 16]], (3,): [['tt.divisibility', 16]], (4,): [['tt.divisibility', 16]], (5,): [['tt.divisibility', 16]], (6,): [['tt.divisibility', 16]], (8,): [['tt.divisibility', 16]]}]},
    inductor_meta={'grid_type': 'Grid1D', 'autotune_hints': set(), 'kernel_name': 'triton_red__0', 'mutated_arg_names': [], 'optimize_mem': True, 'no_x_dim': False, 'num_load': 4, 'num_reduction': 2, 'backend_hash': 'F44747CB7A825AF679A682FAC87DFCF1EE44D1F516C210ADF65A0DB8315F1CE2', 'are_deterministic_algorithms_enabled': False, 'assert_indirect_indexing': True, 'autotune_local_cache': True, 'autotune_pointwise': True, 'autotune_remote_cache': None, 'force_disable_caches': False, 'dynamic_scale_rblock': True, 'max_autotune': False, 'max_autotune_pointwise': False, 'min_split_scan_rblock': 256, 'spill_threshold': 16, 'store_cubin': False}
)
@triton.jit
def triton_red__0(in_ptr0, in_ptr1, in_ptr2, in_ptr3, in_ptr4, in_ptr5, out_ptr2, xnumel, r0_numel, XBLOCK : tl.constexpr, R0_BLOCK : tl.constexpr):
    xnumel = 12
    r0_numel = 384
    rnumel = r0_numel
    RBLOCK: tl.constexpr = R0_BLOCK
    xoffset = tl.program_id(0) * XBLOCK
    xindex = xoffset + tl.arange(0, XBLOCK)[:, None]
    xmask = xindex < xnumel
    r0_base = tl.arange(0, R0_BLOCK)[None, :]
    rbase = r0_base
    x0 = xindex
    tmp0 = tl.load(in_ptr0 + (x0), xmask, eviction_policy='evict_last')
    tmp7 = tl.load(in_ptr2 + (x0), xmask, eviction_policy='evict_last')
    tmp16_mean = tl.zeros([XBLOCK, R0_BLOCK], tl.float32)
    tmp16_m2 = tl.zeros([XBLOCK, R0_BLOCK], tl.float32)
    tmp16_weight = tl.zeros([XBLOCK, R0_BLOCK], tl.float32)
    for r0_offset in range(0, r0_numel, R0_BLOCK):
        r0_index = r0_offset + r0_base
        r0_mask = r0_index < r0_numel
        roffset = r0_offset
        rindex = r0_index
        r0_1 = r0_index
        tmp1 = tl.full([XBLOCK, R0_BLOCK], 61056, tl.int32)
        tmp2 = tmp0 + tmp1
        tmp3 = tmp0 < 0
        tmp4 = tl.where(tmp3, tmp2, tmp0)
        tl.device_assert(((0 <= tmp4) & (tmp4 < 61056)) | ~(xmask), "index out of bounds: 0 <= tmp4 < 61056")
        tmp6 = tl.load(in_ptr1 + (r0_1 + 384*tmp4), r0_mask & xmask, eviction_policy='evict_last', other=0.0)
        tmp8 = tl.full([XBLOCK, R0_BLOCK], 2, tl.int32)
        tmp9 = tmp7 + tmp8
        tmp10 = tmp7 < 0
        tmp11 = tl.where(tmp10, tmp9, tmp7)
        tl.device_assert(((0 <= tmp11) & (tmp11 < 2)) | ~(xmask), "index out of bounds: 0 <= tmp11 < 2")
        tmp13 = tl.load(in_ptr3 + (r0_1 + 384*tmp11), r0_mask & xmask, eviction_policy='evict_last', other=0.0)
        tmp14 = tmp6 + tmp13
        tmp15 = tl.broadcast_to(tmp14, [XBLOCK, R0_BLOCK])
        tmp16_mean_next, tmp16_m2_next, tmp16_weight_next = triton_helpers.welford_reduce(
            tmp15, tmp16_mean, tmp16_m2, tmp16_weight, roffset == 0
        )
        tmp16_mean = tl.where(r0_mask & xmask, tmp16_mean_next, tmp16_mean)
        tmp16_m2 = tl.where(r0_mask & xmask, tmp16_m2_next, tmp16_m2)
        tmp16_weight = tl.where(r0_mask & xmask, tmp16_weight_next, tmp16_weight)
    tmp17, tmp18, tmp19 = triton_helpers.welford(tmp16_mean, tmp16_m2, tmp16_weight, 1)
    tmp16 = tmp17[:, None]
    tmp20 = tmp18[:, None]
    tmp21 = tmp19[:, None]
    for r0_offset in range(0, r0_numel, R0_BLOCK):
        r0_index = r0_offset + r0_base
        r0_mask = r0_index < r0_numel
        roffset = r0_offset
        rindex = r0_index
        r0_1 = r0_index
        tmp42 = tl.load(in_ptr4 + (r0_1), r0_mask, eviction_policy='evict_last', other=0.0)
        tmp44 = tl.load(in_ptr5 + (r0_1), r0_mask, eviction_policy='evict_last', other=0.0)
        tmp22 = tl.full([XBLOCK, R0_BLOCK], 61056, tl.int32)
        tmp23 = tmp0 + tmp22
        tmp24 = tmp0 < 0
        tmp25 = tl.where(tmp24, tmp23, tmp0)
        tl.device_assert(((0 <= tmp25) & (tmp25 < 61056)) | ~(xmask), "index out of bounds: 0 <= tmp25 < 61056")
        tmp27 = tl.load(in_ptr1 + (r0_1 + 384*tmp25), r0_mask & xmask, eviction_policy='evict_first', other=0.0)
        tmp28 = tl.full([XBLOCK, R0_BLOCK], 2, tl.int32)
        tmp29 = tmp7 + tmp28
        tmp30 = tmp7 < 0
        tmp31 = tl.where(tmp30, tmp29, tmp7)
        tl.device_assert(((0 <= tmp31) & (tmp31 < 2)) | ~(xmask), "index out of bounds: 0 <= tmp31 < 2")
        tmp33 = tl.load(in_ptr3 + (r0_1 + 384*tmp31), r0_mask & xmask, eviction_policy='evict_first', other=0.0)
        tmp34 = tmp27 + tmp33
        tmp35 = tmp34 - tmp16
        tmp36 = 384.0
        tmp37 = (tmp20 / tmp36)
        tmp38 = 1e-12
        tmp39 = tmp37 + tmp38
        tmp40 = libdevice.rsqrt(tmp39)
        tmp41 = tmp35 * tmp40
        tmp43 = tmp41 * tmp42
        tmp45 = tmp43 + tmp44
        tl.store(out_ptr2 + (r0_1 + 384*x0), tmp45, r0_mask & xmask)
''', device_str='cuda')


# kernel path: /data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798202628486270822/torchinductor_cache_dir/6i/c6ixbmioww4p455xtaom2lohh4wixmdbpgnoqskunzu25ujbni4k.py
# Topologically Sorted Source Nodes: [extended_attention_mask, extended_attention_mask_1, sub, extended_attention_mask_2], Original ATen: [aten.unsqueeze, aten._to_copy, aten.rsub, aten.mul]
# Source node to ATen node mapping:
#   extended_attention_mask => unsqueeze, unsqueeze_1
#   extended_attention_mask_1 => convert_element_type
#   extended_attention_mask_2 => mul
#   sub => sub
# Graph fragment:
#   %arg1_1 : Tensor "i64[1, 12][12, 1]cuda:0" = PlaceHolder[target=arg1_1]
#   %unsqueeze : Tensor "i64[1, 1, 12][12, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.unsqueeze.default](args = (%arg1_1, 1), kwargs = {})
#   %unsqueeze_1 : Tensor "i64[1, 1, 1, 12][12, 12, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.unsqueeze.default](args = (%unsqueeze, 2), kwargs = {})
#   %convert_element_type : Tensor "f32[1, 1, 1, 12][12, 12, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.prims.convert_element_type.default](args = (%unsqueeze_1, torch.float32), kwargs = {})
#   %sub : Tensor "f32[1, 1, 1, 12][12, 12, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.sub.Tensor](args = (1.0, %convert_element_type), kwargs = {})
#   %mul : Tensor "f32[1, 1, 1, 12][12, 12, 12, 1]cuda:0"[num_users=1] = call_function[target=torch.ops.aten.mul.Tensor](args = (%sub, -3.4028234663852886e+38), kwargs = {})
#   return %mul
triton_poi__1 = async_compile.triton('triton_poi__1', '''
import triton
import triton.language as tl

from torch._inductor.runtime import triton_helpers, triton_heuristics
from torch._inductor.runtime.triton_helpers import libdevice, math as tl_math
from torch._inductor.runtime.hints import AutotuneHint, ReductionHint, TileHint, DeviceProperties
triton_helpers.set_driver_to_gpu()

@triton_heuristics.pointwise(
    size_hints={'x': 16}, 
    filename=__file__,
    triton_meta={'signature': {'in_ptr0': '*i64', 'out_ptr0': '*fp32', 'xnumel': 'i32', 'XBLOCK': 'constexpr'}, 'device': DeviceProperties(type='cuda', index=0, multi_processor_count=8, cc=86, major=8, regs_per_multiprocessor=65536, max_threads_per_multi_processor=2048, warp_size=32), 'constants': {}, 'configs': [{(0,): [['tt.divisibility', 16]], (1,): [['tt.divisibility', 16]]}]},
    inductor_meta={'grid_type': 'Grid1D', 'autotune_hints': set(), 'kernel_name': 'triton_poi__1', 'mutated_arg_names': [], 'optimize_mem': True, 'no_x_dim': False, 'num_load': 1, 'num_reduction': 0, 'backend_hash': 'F44747CB7A825AF679A682FAC87DFCF1EE44D1F516C210ADF65A0DB8315F1CE2', 'are_deterministic_algorithms_enabled': False, 'assert_indirect_indexing': True, 'autotune_local_cache': True, 'autotune_pointwise': True, 'autotune_remote_cache': None, 'force_disable_caches': False, 'dynamic_scale_rblock': True, 'max_autotune': False, 'max_autotune_pointwise': False, 'min_split_scan_rblock': 256, 'spill_threshold': 16, 'store_cubin': False, 'tiling_scores': {'x': 192}},
    min_elem_per_thread=0
)
@triton.jit
def triton_poi__1(in_ptr0, out_ptr0, xnumel, XBLOCK : tl.constexpr):
    xnumel = 12
    xoffset = tl.program_id(0) * XBLOCK
    xindex = xoffset + tl.arange(0, XBLOCK)[:]
    xmask = xindex < xnumel
    x0 = xindex
    tmp0 = tl.load(in_ptr0 + (x0), xmask)
    tmp1 = tmp0.to(tl.float32)
    tmp2 = 1.0
    tmp3 = tmp2 - tmp1
    tmp4 = -3.4028234663852886e+38
    tmp5 = tmp3 * tmp4
    tl.store(out_ptr0 + (x0), tmp5, xmask)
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
        arg0_1, arg1_1, arg2_1, arg3_1, arg4_1, arg5_1, arg6_1 = args
        args.clear()
        assert_size_stride(arg0_1, (1, 12), (12, 1))
        assert_size_stride(arg1_1, (1, 12), (12, 1))
        assert_size_stride(arg2_1, (1, 8192), (8192, 1))
        assert_size_stride(arg3_1, (61056, 384), (384, 1))
        assert_size_stride(arg4_1, (2, 384), (384, 1))
        assert_size_stride(arg5_1, (384, ), (1, ))
        assert_size_stride(arg6_1, (384, ), (1, ))
        with torch.cuda._DeviceGuard(0):
            torch.cuda.set_device(0)
            buf3 = empty_strided_cuda((1, 12, 384), (4608, 384, 1), torch.float32)
            # Topologically Sorted Source Nodes: [inputs_embeds, buffered_token_type_ids, token_type_embeddings, embeddings, embeddings_1], Original ATen: [aten.embedding, aten.slice, aten.add, aten.native_layer_norm]
            stream0 = get_raw_stream(0)
            triton_red__0.run(arg0_1, arg3_1, arg2_1, arg4_1, arg5_1, arg6_1, buf3, 12, 384, stream=stream0)
            del arg0_1
            del arg2_1
            del arg3_1
            del arg4_1
            del arg5_1
            del arg6_1
            buf4 = empty_strided_cuda((1, 1, 1, 12), (12, 12, 12, 1), torch.float32)
            # Topologically Sorted Source Nodes: [extended_attention_mask, extended_attention_mask_1, sub, extended_attention_mask_2], Original ATen: [aten.unsqueeze, aten._to_copy, aten.rsub, aten.mul]
            stream0 = get_raw_stream(0)
            triton_poi__1.run(arg1_1, buf4, 12, stream=stream0)
            del arg1_1
        return (buf3, buf4, )

runner = Runner(partitions=[])
call = runner.call
recursively_apply_fns = runner.recursively_apply_fns


def benchmark_compiled_module(times=10, repeat=10):
    from torch._dynamo.testing import rand_strided
    from torch._inductor.utils import print_performance
    arg0_1 = rand_strided((1, 12), (12, 1), device='cuda:0', dtype=torch.int64)
    arg1_1 = rand_strided((1, 12), (12, 1), device='cuda:0', dtype=torch.int64)
    arg2_1 = rand_strided((1, 8192), (8192, 1), device='cuda:0', dtype=torch.int64)
    arg3_1 = rand_strided((61056, 384), (384, 1), device='cuda:0', dtype=torch.float32)
    arg4_1 = rand_strided((2, 384), (384, 1), device='cuda:0', dtype=torch.float32)
    arg5_1 = rand_strided((384, ), (1, ), device='cuda:0', dtype=torch.float32)
    arg6_1 = rand_strided((384, ), (1, ), device='cuda:0', dtype=torch.float32)
    fn = lambda: call([arg0_1, arg1_1, arg2_1, arg3_1, arg4_1, arg5_1, arg6_1])
    return print_performance(fn, times=times, repeat=repeat)


if __name__ == "__main__":
    from torch._inductor.wrapper_benchmark import compiled_module_main
    compiled_module_main('None', benchmark_compiled_module)
