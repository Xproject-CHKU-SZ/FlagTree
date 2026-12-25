; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@_ZN3xpu14XTransSpinLockE = weak hidden addrspace(1) global i32 0, align 4
@llvm.compiler.used = appending global [2 x ptr] [ptr @_ZN3xpu10xtransLockEv, ptr @_ZN3xpu12xtransUnlockEv], section "llvm.metadata"

; Function Attrs: nofree nosync nounwind memory(none)
declare !dbg !8 <16 x float> @llvm.xpu.svsllp_f(i32, <16 x float>) #0

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_per__0(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #1 !dbg !11 {
  %9 = tail call i32 @llvm.xpu.load_param(i32 0)
  %10 = tail call i32 @llvm.xpu.load_param(i32 1)
  %11 = mul i32 %6, %5
  %12 = mul i32 %11, %7
  %13 = tail call i32 @llvm.xpu.core_id(), !dbg !12
  %14 = icmp slt i32 %9, %12
  br i1 %14, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %15 = shl i32 %13, 1
  %16 = or disjoint i32 %15, 1
  %17 = icmp slt i32 %13, 64
  br label %18

18:                                               ; preds = %.lr.ph, %183
  %19 = phi i32 [ %9, %.lr.ph ], [ %184, %183 ]
  %20 = sdiv i32 %19, %7
  %21 = sdiv i32 %20, %6
  %22 = alloca [32 x float], align 4, !dbg !13
  %23 = getelementptr inbounds i8, ptr %22, i32 64, !dbg !13
  %24 = alloca [16 x float], align 4, !dbg !14
  %25 = alloca [32 x float], align 4, !dbg !15
  %26 = getelementptr inbounds i8, ptr %25, i32 64, !dbg !15
  %27 = shl i32 %21, 7, !dbg !16
  %28 = add i32 %27, %15, !dbg !17
  %29 = add i32 %16, %27, !dbg !17
  %30 = icmp slt i32 %28, 144, !dbg !18
  %31 = icmp slt i32 %29, 144, !dbg !18
  br i1 %30, label %.preheader, label %183

.preheader:                                       ; preds = %18, %.preheader
  %32 = phi i32 [ %35, %.preheader ], [ 0, %18 ]
  %.idx5 = shl nuw nsw i32 %32, 3, !dbg !15
  %33 = getelementptr i8, ptr %25, i32 %.idx5, !dbg !15
  store float 0.000000e+00, ptr %33, align 4, !dbg !15
  %34 = getelementptr i8, ptr %33, i32 4, !dbg !15
  store float 0.000000e+00, ptr %34, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %35 = add nuw nsw i32 %32, 1, !dbg !15
  %exitcond.not = icmp eq i32 %35, 16, !dbg !15
  br i1 %exitcond.not, label %36, label %.preheader, !dbg !15

36:                                               ; preds = %.preheader
  %37 = mul i32 %28, 12, !dbg !19
  %38 = add i32 %37, 12, !dbg !20
  %39 = sext i32 %37 to i64, !dbg !21
  %40 = getelementptr float, ptr addrspace(1) %0, i64 %39, !dbg !21
  %41 = sext i32 %38 to i64, !dbg !21
  %42 = getelementptr float, ptr addrspace(1) %0, i64 %41, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %25, ptr addrspace(1) %40, i32 0, i32 48), !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %26, ptr addrspace(1) %42, i32 0, i32 48), !dbg !15
  br label %43, !dbg !14

43:                                               ; preds = %36, %43
  %44 = phi i32 [ 0, %36 ], [ %46, %43 ]
  %45 = getelementptr float, ptr %24, i32 %44, !dbg !14
  store float 0.000000e+00, ptr %45, align 4, !dbg !14
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !14
  %46 = add nuw nsw i32 %44, 1, !dbg !14
  %exitcond6.not = icmp eq i32 %46, 16, !dbg !14
  br i1 %exitcond6.not, label %47, label %43, !dbg !14

47:                                               ; preds = %43
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %24, ptr addrspace(1) %1, i32 0, i32 48), !dbg !14
  br label %48, !dbg !13

48:                                               ; preds = %47, %48
  %49 = phi i32 [ 0, %47 ], [ %52, %48 ]
  %.idx = shl nuw nsw i32 %49, 3, !dbg !13
  %50 = getelementptr i8, ptr %22, i32 %.idx, !dbg !13
  store float 0.000000e+00, ptr %50, align 4, !dbg !13
  %51 = getelementptr i8, ptr %50, i32 4, !dbg !13
  store float 0.000000e+00, ptr %51, align 4, !dbg !13
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !13
  %52 = add nuw nsw i32 %49, 1, !dbg !13
  %exitcond7.not = icmp eq i32 %52, 16, !dbg !13
  br i1 %exitcond7.not, label %53, label %48, !dbg !13

53:                                               ; preds = %48
  %54 = srem i32 %28, 12, !dbg !22
  %55 = sdiv i32 %28, 12, !dbg !23
  %56 = shl nsw i32 %54, 13, !dbg !24
  %57 = or disjoint i32 %56, 12, !dbg !25
  %58 = shl i32 %55, 26, !dbg !26
  %59 = add i32 %56, %58, !dbg !27
  %60 = add i32 %57, %58, !dbg !27
  %61 = sext i32 %59 to i64, !dbg !28
  %62 = getelementptr float, ptr addrspace(1) %2, i64 %61, !dbg !28
  %63 = sext i32 %60 to i64, !dbg !28
  %64 = getelementptr float, ptr addrspace(1) %2, i64 %63, !dbg !28
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %22, ptr addrspace(1) %62, i32 0, i32 48), !dbg !13
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %64, i32 0, i32 48), !dbg !13
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %65 = load <16 x float>, ptr %25, align 64, !dbg !15
  %66 = load <16 x float>, ptr %26, align 64, !dbg !15
  %67 = load float, ptr %24, align 4, !dbg !14
  %68 = getelementptr inbounds i8, ptr %24, i32 4, !dbg !14
  %69 = load float, ptr %68, align 4, !dbg !14
  %70 = getelementptr inbounds i8, ptr %24, i32 8, !dbg !14
  %71 = load float, ptr %70, align 4, !dbg !14
  %72 = getelementptr inbounds i8, ptr %24, i32 12, !dbg !14
  %73 = load float, ptr %72, align 4, !dbg !14
  %74 = getelementptr inbounds i8, ptr %24, i32 16, !dbg !14
  %75 = load float, ptr %74, align 4, !dbg !14
  %76 = getelementptr inbounds i8, ptr %24, i32 20, !dbg !14
  %77 = load float, ptr %76, align 4, !dbg !14
  %78 = getelementptr inbounds i8, ptr %24, i32 24, !dbg !14
  %79 = load float, ptr %78, align 4, !dbg !14
  %80 = getelementptr inbounds i8, ptr %24, i32 28, !dbg !14
  %81 = load float, ptr %80, align 4, !dbg !14
  %82 = getelementptr inbounds i8, ptr %24, i32 32, !dbg !14
  %83 = load float, ptr %82, align 4, !dbg !14
  %84 = getelementptr inbounds i8, ptr %24, i32 36, !dbg !14
  %85 = load float, ptr %84, align 4, !dbg !14
  %86 = getelementptr inbounds i8, ptr %24, i32 40, !dbg !14
  %87 = load float, ptr %86, align 4, !dbg !14
  %88 = getelementptr inbounds i8, ptr %24, i32 44, !dbg !14
  %89 = load float, ptr %88, align 4, !dbg !14
  %90 = getelementptr inbounds i8, ptr %24, i32 48, !dbg !14
  %91 = load float, ptr %90, align 4, !dbg !14
  %92 = getelementptr inbounds i8, ptr %24, i32 52, !dbg !14
  %93 = load float, ptr %92, align 4, !dbg !14
  %94 = getelementptr inbounds i8, ptr %24, i32 56, !dbg !14
  %95 = load float, ptr %94, align 4, !dbg !14
  %96 = getelementptr inbounds i8, ptr %24, i32 60, !dbg !14
  %97 = load float, ptr %96, align 4, !dbg !14
  %98 = insertelement <16 x float> <float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float undef, float undef, float undef, float undef, float undef, float undef>, float %67, i64 0, !dbg !29
  %99 = insertelement <16 x float> %98, float %69, i64 1, !dbg !29
  %100 = insertelement <16 x float> %99, float %71, i64 2, !dbg !29
  %101 = insertelement <16 x float> %100, float %73, i64 3, !dbg !29
  %102 = insertelement <16 x float> %101, float %75, i64 4, !dbg !29
  %103 = insertelement <16 x float> %102, float %77, i64 5, !dbg !29
  %104 = insertelement <16 x float> %103, float %79, i64 6, !dbg !29
  %105 = insertelement <16 x float> %104, float %81, i64 7, !dbg !29
  %106 = insertelement <16 x float> %105, float %83, i64 8, !dbg !29
  %107 = insertelement <16 x float> %106, float %85, i64 9, !dbg !29
  %108 = insertelement <16 x float> %107, float %87, i64 10, !dbg !29
  %109 = insertelement <16 x float> %108, float %89, i64 11, !dbg !29
  %110 = insertelement <16 x float> %109, float %91, i64 12, !dbg !29
  %111 = insertelement <16 x float> %110, float %93, i64 13, !dbg !29
  %112 = insertelement <16 x float> %111, float %95, i64 14, !dbg !29
  %113 = insertelement <16 x float> %112, float %97, i64 15, !dbg !29
  %114 = load <16 x float>, ptr %22, align 64, !dbg !13
  %115 = load <16 x float>, ptr %23, align 64, !dbg !13
  %116 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %65) #3, !dbg !30
  %117 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %66) #3, !dbg !30
  %118 = fadd <16 x float> %113, %116, !dbg !29
  %119 = fadd <16 x float> %113, %117, !dbg !29
  %120 = fadd <16 x float> %114, %118, !dbg !31
  %121 = fadd <16 x float> %115, %119, !dbg !31
  %122 = call <16 x float> asm "vxor.s.mz $0{mr1}, $0, $0", "=v"() #3, !dbg !32
  %123 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %122, <16 x float> %120, <16 x float> splat (float 0xFFF0000000000000)), !dbg !32
  %124 = select i1 %31, i32 4095, i32 0, !dbg !32
  %125 = bitcast i32 %124 to <32 x i1>, !dbg !32
  %126 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %125, <16 x float> %122, <16 x float> %121, <16 x float> splat (float 0xFFF0000000000000)), !dbg !32
  %127 = call i32 @llvm.xpu.load_param(i32 2), !dbg !33
  %128 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %123), !dbg !33
  %129 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %128, <16 x float> %123), !dbg !33
  %130 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %123, <16 x float> %129), !dbg !33
  %131 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %130), !dbg !33
  %132 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %131, <16 x float> %130), !dbg !33
  %133 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %130, <16 x float> %132), !dbg !33
  %134 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %133), !dbg !33
  %135 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %134, <16 x float> %133), !dbg !33
  %136 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %133, <16 x float> %135), !dbg !33
  %137 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %136), !dbg !33
  %138 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %137, <16 x float> %136), !dbg !33
  %139 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %136, <16 x float> %138), !dbg !33
  %140 = extractelement <16 x float> %139, i64 15, !dbg !33
  %141 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %126), !dbg !33
  %142 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %141, <16 x float> %126), !dbg !33
  %143 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %126, <16 x float> %142), !dbg !33
  %144 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %143), !dbg !33
  %145 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %144, <16 x float> %143), !dbg !33
  %146 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %143, <16 x float> %145), !dbg !33
  %147 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %146), !dbg !33
  %148 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %147, <16 x float> %146), !dbg !33
  %149 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %146, <16 x float> %148), !dbg !33
  %150 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %149), !dbg !33
  %151 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %150, <16 x float> %149), !dbg !33
  %152 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %149, <16 x float> %151), !dbg !33
  %153 = extractelement <16 x float> %152, i64 15, !dbg !33
  %154 = fneg float %140, !dbg !36
  %155 = fneg float %153, !dbg !36
  %156 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %154, <16 x float> %120) #3, !dbg !36
  %157 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %155, <16 x float> %121) #3, !dbg !36
  %158 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %156), !dbg !37
  %159 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %157), !dbg !37
  %160 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %122, <16 x float> %158, <16 x float> zeroinitializer), !dbg !38
  %161 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %125, <16 x float> %122, <16 x float> %159, <16 x float> zeroinitializer), !dbg !38
  %162 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %160), !dbg !39
  %163 = fadd <16 x float> %160, %162, !dbg !39
  %164 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %163), !dbg !39
  %165 = fadd <16 x float> %164, %163, !dbg !39
  %166 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %165), !dbg !39
  %167 = fadd <16 x float> %166, %165, !dbg !39
  %168 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %167), !dbg !39
  %169 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %161), !dbg !39
  %170 = fadd <16 x float> %161, %169, !dbg !39
  %171 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %170), !dbg !39
  %172 = fadd <16 x float> %171, %170, !dbg !39
  %173 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %172), !dbg !39
  %174 = fadd <16 x float> %173, %172, !dbg !39
  %175 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %174), !dbg !39
  br i1 %17, label %176, label %183, !dbg !43

176:                                              ; preds = %53
  %177 = fadd <16 x float> %175, %174, !dbg !39
  %178 = shufflevector <16 x float> %177, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !44
  %179 = fdiv <16 x float> %159, %178, !dbg !44
  %180 = fadd <16 x float> %168, %167, !dbg !39
  %181 = shufflevector <16 x float> %180, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !44
  %182 = fdiv <16 x float> %158, %181, !dbg !44
  store <16 x float> %182, ptr %22, align 64, !dbg !43
  store <16 x float> %179, ptr %23, align 64, !dbg !43
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !43
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %40, ptr nonnull %22, i32 0, i32 48), !dbg !43
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %42, ptr nonnull %23, i32 0, i32 48), !dbg !43
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !43
  br label %183, !dbg !43

183:                                              ; preds = %176, %53, %18
  %184 = add i32 %19, %10
  %185 = icmp slt i32 %184, %12
  br i1 %185, label %18, label %._crit_edge

._crit_edge:                                      ; preds = %183, %8
  ret void, !dbg !45
}

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.load_param(i32) #0

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.core_id() #0

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #2

; Function Attrs: nounwind
declare void @llvm.xpu.mfence.v2(i32) #3

; Function Attrs: nofree nosync nounwind memory(none)
declare <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1>, <16 x float>, <16 x float>, <16 x float>) #0

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare <16 x float> @llvm.maximum.v16f32(<16 x float>, <16 x float>) #4

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare <16 x float> @llvm.exp2.v16f32(<16 x float>) #4

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #2

; Function Attrs: convergent mustprogress nounwind
define internal void @_ZN3xpu10xtransLockEv() #5 {
entry:
  %0 = tail call i32 @llvm.xpu.amoadd(i32 1, ptr addrspace(1) @_ZN3xpu14XTransSpinLockE)
  %cmp.not5 = icmp eq i32 %0, 0
  br i1 %cmp.not5, label %while.end, label %for.cond.preheader

for.cond.preheader:                               ; preds = %entry, %for.cond.cleanup
  %nop_time.06 = phi i32 [ %add, %for.cond.cleanup ], [ 5, %entry ]
  br label %for.body

for.cond.cleanup:                                 ; preds = %for.body
  %add = add nuw nsw i32 %nop_time.06, 5
  %1 = tail call i32 @llvm.xpu.amoadd(i32 1, ptr addrspace(1) @_ZN3xpu14XTransSpinLockE)
  %cmp.not = icmp eq i32 %1, 0
  br i1 %cmp.not, label %while.end, label %for.cond.preheader, !llvm.loop !46

for.body:                                         ; preds = %for.cond.preheader, %for.body
  %i.04 = phi i32 [ 0, %for.cond.preheader ], [ %inc, %for.body ]
  tail call void asm sideeffect "nop", ""() #7, !srcloc !48
  %inc = add nuw nsw i32 %i.04, 1
  %exitcond.not = icmp eq i32 %inc, %nop_time.06
  br i1 %exitcond.not, label %for.cond.cleanup, label %for.body, !llvm.loop !49

while.end:                                        ; preds = %for.cond.cleanup, %entry
  ret void
}

; Function Attrs: alwaysinline mustprogress nounwind memory(readwrite, argmem: none, inaccessiblemem: none)
define internal void @_ZN3xpu12xtransUnlockEv() #6 {
entry:
  %0 = tail call i32 @llvm.xpu.amoswap(i32 0, ptr addrspace(1) @_ZN3xpu14XTransSpinLockE)
  ret void
}

; Function Attrs: nounwind memory(argmem: readwrite)
declare i32 @llvm.xpu.amoswap(i32, ptr addrspace(1)) #2

; Function Attrs: nounwind memory(argmem: readwrite)
declare i32 @llvm.xpu.amoadd(i32, ptr addrspace(1)) #2

attributes #0 = { nofree nosync nounwind memory(none) }
attributes #1 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #2 = { nounwind memory(argmem: readwrite) }
attributes #3 = { nounwind }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #5 = { convergent mustprogress nounwind "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" }
attributes #6 = { alwaysinline mustprogress nounwind memory(readwrite, argmem: none, inaccessiblemem: none) "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" }
attributes #7 = { convergent nounwind }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2, !3, !4}
!xpu.host.triple = !{!5}
!llvm.ident = !{!6}
!xpu.annotations = !{!7}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-qhinlz6v")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{i32 1, !"wchar_size", i32 4}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"x86_64-baidu-linux-gnu"}
!6 = !{!"KUNLUNXIN XPU C/C++ Compiler Version 4.0.0, based on clang version 19.1.7 (bdb544dfaf36eaf72cf23af662770754ad34f181)"}
!7 = !{ptr @triton_per__0, !"kernel", i32 1}
!8 = !DISubprogram(name: "llvm.xpu.svsllp_f", linkageName: "llvm.xpu.svsllp_f", scope: !1, file: !1, line: 26, type: !9, scopeLine: 26, spFlags: DISPFlagOptimized)
!9 = !DISubroutineType(cc: DW_CC_normal, types: !10)
!10 = !{}
!11 = distinct !DISubprogram(name: "triton_per__0", linkageName: "triton_per__0", scope: !1, file: !1, line: 32, type: !9, scopeLine: 32, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!12 = !DILocation(line: 41, column: 28, scope: !11)
!13 = !DILocation(line: 52, column: 61, scope: !11)
!14 = !DILocation(line: 51, column: 37, scope: !11)
!15 = !DILocation(line: 50, column: 49, scope: !11)
!16 = !DILocation(line: 38, column: 33, scope: !11)
!17 = !DILocation(line: 39, column: 23, scope: !11)
!18 = !DILocation(line: 40, column: 21, scope: !11)
!19 = !DILocation(line: 50, column: 44, scope: !11)
!20 = !DILocation(line: 50, column: 41, scope: !11)
!21 = !DILocation(line: 50, column: 34, scope: !11)
!22 = !DILocation(line: 48, column: 19, scope: !11)
!23 = !DILocation(line: 49, column: 19, scope: !11)
!24 = !DILocation(line: 52, column: 42, scope: !11)
!25 = !DILocation(line: 52, column: 37, scope: !11)
!26 = !DILocation(line: 52, column: 56, scope: !11)
!27 = !DILocation(line: 52, column: 47, scope: !11)
!28 = !DILocation(line: 52, column: 30, scope: !11)
!29 = !DILocation(line: 55, column: 18, scope: !11)
!30 = !DILocation(line: 54, column: 18, scope: !11)
!31 = !DILocation(line: 56, column: 18, scope: !11)
!32 = !DILocation(line: 59, column: 44, scope: !11)
!33 = !DILocation(line: 26, column: 29, scope: !34, inlinedAt: !35)
!34 = distinct !DILexicalBlockFile(scope: !11, file: !1, discriminator: 0)
!35 = !DILocation(line: 60, column: 39, scope: !34)
!36 = !DILocation(line: 61, column: 19, scope: !11)
!37 = !DILocation(line: 62, column: 26, scope: !11)
!38 = !DILocation(line: 64, column: 45, scope: !11)
!39 = !DILocation(line: 296, column: 36, scope: !40, inlinedAt: !42)
!40 = distinct !DILexicalBlockFile(scope: !11, file: !41, discriminator: 0)
!41 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-qhinlz6v/site/triton/language")
!42 = !DILocation(line: 65, column: 26, scope: !34)
!43 = !DILocation(line: 69, column: 50, scope: !11)
!44 = !DILocation(line: 68, column: 21, scope: !11)
!45 = !DILocation(line: 69, column: 4, scope: !11)
!46 = distinct !{!46, !47}
!47 = !{!"llvm.loop.mustprogress"}
!48 = !{i64 72950}
!49 = distinct !{!49, !47}
