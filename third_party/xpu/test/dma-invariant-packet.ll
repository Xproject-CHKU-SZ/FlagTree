target datalayout = "e-p:32:32-p1:64:64"
target triple = "xpu3-baidu-none-gnu"

declare i32 @llvm.xpu.load_param(i32)
declare i32 @llvm.xpu.core_id()
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32)
declare void @llvm.xpu.mfence.v2(i32)

define amdgpu_gfx_whole_wave void @packet(ptr addrspace(1) %out, ptr addrspace(1) %bias,
                                          ptr addrspace(1) %in, i32 %grid, i32 %mask) {
entry:
  %start = call i32 @llvm.xpu.load_param(i32 0)
  %step = call i32 @llvm.xpu.load_param(i32 1)
  %core = call i32 @llvm.xpu.core_id()
  %slice = shl i32 %core, 2
  %enter = icmp slt i32 %start, %grid
  br i1 %enter, label %pre, label %exit
pre:
  %slot = getelementptr half, ptr addrspace(1) %bias, i32 %slice
  br label %loop
loop:
  %pid = phi i32 [ %start, %pre ], [ %next, %join ]
  %a = alloca [4 x half]
  %b = alloca [4 x half]
  %c = alloca [4 x half]
  %tile = shl i32 %pid, 8
  %idx = add i32 %slice, %tile
  %dst = getelementptr half, ptr addrspace(1) %out, i32 %idx
  %src = getelementptr half, ptr addrspace(1) %in, i32 %idx
  call void @llvm.xpu.gm2lm_v3(ptr %a, ptr addrspace(1) %dst, i32 0, i32 8)
  call void @llvm.xpu.mfence.v2(i32 1)
  %bits = and i32 %pid, %mask
  %valid = icmp eq i32 %bits, 0
  br i1 %valid, label %full, label %partial
full:
  call void @llvm.xpu.gm2lm_v3(ptr %b, ptr addrspace(1) %slot, i32 0, i32 8)
  br label %join
partial:
  %alternate = getelementptr half, ptr addrspace(1) %slot, i32 1
  call void @llvm.xpu.gm2lm_v3(ptr %b, ptr addrspace(1) %alternate, i32 0, i32 2)
  br label %join
join:
  call void @llvm.xpu.mfence.v2(i32 1)
  call void @llvm.xpu.gm2lm_v3(ptr %c, ptr addrspace(1) %src, i32 0, i32 8)
  call void @llvm.xpu.mfence.v2(i32 1)
  %x = load half, ptr %b
  %y = load half, ptr %c
  %sum = fadd half %x, %y
  store half %sum, ptr %a
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %dst, ptr %a, i32 0, i32 8)
  call void @llvm.xpu.mfence.v2(i32 1)
  %next = add i32 %pid, %step
  %again = icmp slt i32 %next, %grid
  br i1 %again, label %loop, label %exit
exit:
  ret void
}
