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

18:                                               ; preds = %.lr.ph, %189
  %19 = phi i32 [ %9, %.lr.ph ], [ %190, %189 ]
  %20 = sdiv i32 %19, %7
  %21 = sdiv i32 %20, %6
  %22 = alloca [32 x float], align 4, !dbg !13
  %23 = getelementptr inbounds i8, ptr %22, i32 64, !dbg !13
  %24 = alloca [16 x float], align 4, !dbg !14
  %25 = alloca [32 x float], align 4, !dbg !15
  %26 = getelementptr inbounds i8, ptr %25, i32 64, !dbg !15
  %27 = shl i32 %21, 7, !dbg !16
  %28 = add i32 %27, %15, !dbg !17
  %29 = add i32 %27, %16, !dbg !17
  %30 = icmp slt i32 %28, 144, !dbg !18
  %31 = icmp slt i32 %29, 144, !dbg !18
  br i1 %30, label %.preheader, label %189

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
  %38 = mul i32 %29, 12, !dbg !19
  %39 = sext i32 %37 to i64, !dbg !20
  %40 = getelementptr float, ptr addrspace(1) %0, i64 %39, !dbg !20
  %41 = sext i32 %38 to i64, !dbg !20
  %42 = getelementptr float, ptr addrspace(1) %0, i64 %41, !dbg !20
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
  %54 = srem i32 %28, 12, !dbg !21
  %55 = srem i32 %29, 12, !dbg !21
  %56 = sdiv i32 %28, 12, !dbg !22
  %57 = sdiv i32 %29, 12, !dbg !22
  %58 = shl nsw i32 %54, 13, !dbg !23
  %59 = shl nsw i32 %55, 13, !dbg !23
  %60 = shl i32 %56, 26, !dbg !24
  %61 = shl i32 %57, 26, !dbg !24
  %62 = add i32 %58, %60, !dbg !25
  %63 = add i32 %59, %61, !dbg !25
  %64 = sext i32 %62 to i64, !dbg !26
  %65 = getelementptr float, ptr addrspace(1) %2, i64 %64, !dbg !26
  %66 = sext i32 %63 to i64, !dbg !26
  %67 = getelementptr float, ptr addrspace(1) %2, i64 %66, !dbg !26
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %22, ptr addrspace(1) %65, i32 0, i32 48), !dbg !13
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %67, i32 0, i32 48), !dbg !13
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %68 = load <16 x float>, ptr %25, align 64, !dbg !15
  %69 = load <16 x float>, ptr %26, align 64, !dbg !15
  %70 = load float, ptr %24, align 4, !dbg !14
  %71 = getelementptr inbounds i8, ptr %24, i32 4, !dbg !14
  %72 = load float, ptr %71, align 4, !dbg !14
  %73 = getelementptr inbounds i8, ptr %24, i32 8, !dbg !14
  %74 = load float, ptr %73, align 4, !dbg !14
  %75 = getelementptr inbounds i8, ptr %24, i32 12, !dbg !14
  %76 = load float, ptr %75, align 4, !dbg !14
  %77 = getelementptr inbounds i8, ptr %24, i32 16, !dbg !14
  %78 = load float, ptr %77, align 4, !dbg !14
  %79 = getelementptr inbounds i8, ptr %24, i32 20, !dbg !14
  %80 = load float, ptr %79, align 4, !dbg !14
  %81 = getelementptr inbounds i8, ptr %24, i32 24, !dbg !14
  %82 = load float, ptr %81, align 4, !dbg !14
  %83 = getelementptr inbounds i8, ptr %24, i32 28, !dbg !14
  %84 = load float, ptr %83, align 4, !dbg !14
  %85 = getelementptr inbounds i8, ptr %24, i32 32, !dbg !14
  %86 = load float, ptr %85, align 4, !dbg !14
  %87 = getelementptr inbounds i8, ptr %24, i32 36, !dbg !14
  %88 = load float, ptr %87, align 4, !dbg !14
  %89 = getelementptr inbounds i8, ptr %24, i32 40, !dbg !14
  %90 = load float, ptr %89, align 4, !dbg !14
  %91 = getelementptr inbounds i8, ptr %24, i32 44, !dbg !14
  %92 = load float, ptr %91, align 4, !dbg !14
  %93 = getelementptr inbounds i8, ptr %24, i32 48, !dbg !14
  %94 = load float, ptr %93, align 4, !dbg !14
  %95 = getelementptr inbounds i8, ptr %24, i32 52, !dbg !14
  %96 = load float, ptr %95, align 4, !dbg !14
  %97 = getelementptr inbounds i8, ptr %24, i32 56, !dbg !14
  %98 = load float, ptr %97, align 4, !dbg !14
  %99 = getelementptr inbounds i8, ptr %24, i32 60, !dbg !14
  %100 = load float, ptr %99, align 4, !dbg !14
  %101 = insertelement <16 x float> <float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float undef, float undef, float undef, float undef, float undef, float undef>, float %70, i64 0, !dbg !27
  %102 = insertelement <16 x float> %101, float %72, i64 1, !dbg !27
  %103 = insertelement <16 x float> %102, float %74, i64 2, !dbg !27
  %104 = insertelement <16 x float> %103, float %76, i64 3, !dbg !27
  %105 = insertelement <16 x float> %104, float %78, i64 4, !dbg !27
  %106 = insertelement <16 x float> %105, float %80, i64 5, !dbg !27
  %107 = insertelement <16 x float> %106, float %82, i64 6, !dbg !27
  %108 = insertelement <16 x float> %107, float %84, i64 7, !dbg !27
  %109 = insertelement <16 x float> %108, float %86, i64 8, !dbg !27
  %110 = insertelement <16 x float> %109, float %88, i64 9, !dbg !27
  %111 = insertelement <16 x float> %110, float %90, i64 10, !dbg !27
  %112 = insertelement <16 x float> %111, float %92, i64 11, !dbg !27
  %113 = insertelement <16 x float> %112, float %94, i64 12, !dbg !27
  %114 = insertelement <16 x float> %113, float %96, i64 13, !dbg !27
  %115 = insertelement <16 x float> %114, float %98, i64 14, !dbg !27
  %116 = insertelement <16 x float> %115, float %100, i64 15, !dbg !27
  %117 = load <16 x float>, ptr %22, align 64, !dbg !13
  %118 = load <16 x float>, ptr %23, align 64, !dbg !13
  %119 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %68) #3, !dbg !28
  %120 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %69) #3, !dbg !28
  %121 = fadd <16 x float> %116, %119, !dbg !27
  %122 = fadd <16 x float> %116, %120, !dbg !27
  %123 = fadd <16 x float> %117, %121, !dbg !29
  %124 = fadd <16 x float> %118, %122, !dbg !29
  %125 = call <16 x float> asm "vxor.s.mz $0{mr1}, $0, $0", "=v"() #3, !dbg !30
  %126 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %125, <16 x float> %123, <16 x float> splat (float 0xFFF0000000000000)), !dbg !30
  %127 = select i1 %31, i32 4095, i32 0, !dbg !30
  %128 = bitcast i32 %127 to <32 x i1>, !dbg !30
  %129 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %128, <16 x float> %125, <16 x float> %124, <16 x float> splat (float 0xFFF0000000000000)), !dbg !30
  %130 = call i32 @llvm.xpu.load_param(i32 2), !dbg !31
  %131 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %126), !dbg !31
  %132 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %131, <16 x float> %126), !dbg !31
  %133 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %126, <16 x float> %132), !dbg !31
  %134 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %133), !dbg !31
  %135 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %134, <16 x float> %133), !dbg !31
  %136 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %133, <16 x float> %135), !dbg !31
  %137 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %136), !dbg !31
  %138 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %137, <16 x float> %136), !dbg !31
  %139 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %136, <16 x float> %138), !dbg !31
  %140 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %139), !dbg !31
  %141 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %140, <16 x float> %139), !dbg !31
  %142 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %139, <16 x float> %141), !dbg !31
  %143 = extractelement <16 x float> %142, i64 15, !dbg !31
  %144 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %129), !dbg !31
  %145 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %144, <16 x float> %129), !dbg !31
  %146 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %129, <16 x float> %145), !dbg !31
  %147 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %146), !dbg !31
  %148 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %147, <16 x float> %146), !dbg !31
  %149 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %146, <16 x float> %148), !dbg !31
  %150 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %149), !dbg !31
  %151 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %150, <16 x float> %149), !dbg !31
  %152 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %149, <16 x float> %151), !dbg !31
  %153 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %152), !dbg !31
  %154 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %153, <16 x float> %152), !dbg !31
  %155 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %152, <16 x float> %154), !dbg !31
  %156 = extractelement <16 x float> %155, i64 15, !dbg !31
  %157 = fneg float %143, !dbg !34
  %158 = fneg float %156, !dbg !34
  %159 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %157, <16 x float> %123) #3, !dbg !34
  %160 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %158, <16 x float> %124) #3, !dbg !34
  %161 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %159), !dbg !35
  %162 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %160), !dbg !35
  %163 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %125, <16 x float> %161, <16 x float> zeroinitializer), !dbg !36
  %164 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %128, <16 x float> %125, <16 x float> %162, <16 x float> zeroinitializer), !dbg !36
  %165 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %163), !dbg !37
  %166 = fadd <16 x float> %163, %165, !dbg !37
  %167 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %166), !dbg !37
  %168 = fadd <16 x float> %167, %166, !dbg !37
  %169 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %168), !dbg !37
  %170 = fadd <16 x float> %169, %168, !dbg !37
  %171 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %170), !dbg !37
  %172 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %164), !dbg !37
  %173 = fadd <16 x float> %164, %172, !dbg !37
  %174 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %173), !dbg !37
  %175 = fadd <16 x float> %174, %173, !dbg !37
  %176 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %175), !dbg !37
  %177 = fadd <16 x float> %176, %175, !dbg !37
  %178 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %177), !dbg !37
  br i1 %17, label %179, label %189, !dbg !41

179:                                              ; preds = %53
  %180 = add i32 %37, 12, !dbg !42
  %181 = sext i32 %180 to i64, !dbg !20
  %182 = getelementptr float, ptr addrspace(1) %0, i64 %181, !dbg !20
  %183 = fadd <16 x float> %178, %177, !dbg !37
  %184 = shufflevector <16 x float> %183, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !43
  %185 = fdiv <16 x float> %162, %184, !dbg !43
  %186 = fadd <16 x float> %171, %170, !dbg !37
  %187 = shufflevector <16 x float> %186, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !43
  %188 = fdiv <16 x float> %161, %187, !dbg !43
  store <16 x float> %188, ptr %22, align 64, !dbg !41
  store <16 x float> %185, ptr %23, align 64, !dbg !41
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !41
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %40, ptr nonnull %22, i32 0, i32 48), !dbg !41
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %182, ptr nonnull %23, i32 0, i32 48), !dbg !41
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !41
  br label %189, !dbg !41

189:                                              ; preds = %179, %53, %18
  %190 = add i32 %19, %10
  %191 = icmp slt i32 %190, %12
  br i1 %191, label %18, label %._crit_edge

._crit_edge:                                      ; preds = %189, %8
  ret void, !dbg !44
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
  br i1 %cmp.not, label %while.end, label %for.cond.preheader, !llvm.loop !45

for.body:                                         ; preds = %for.cond.preheader, %for.body
  %i.04 = phi i32 [ 0, %for.cond.preheader ], [ %inc, %for.body ]
  tail call void asm sideeffect "nop", ""() #7, !srcloc !47
  %inc = add nuw nsw i32 %i.04, 1
  %exitcond.not = icmp eq i32 %inc, %nop_time.06
  br i1 %exitcond.not, label %for.cond.cleanup, label %for.body, !llvm.loop !48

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
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-yqy_0r82")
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
!20 = !DILocation(line: 50, column: 34, scope: !11)
!21 = !DILocation(line: 48, column: 19, scope: !11)
!22 = !DILocation(line: 49, column: 19, scope: !11)
!23 = !DILocation(line: 52, column: 42, scope: !11)
!24 = !DILocation(line: 52, column: 56, scope: !11)
!25 = !DILocation(line: 52, column: 47, scope: !11)
!26 = !DILocation(line: 52, column: 30, scope: !11)
!27 = !DILocation(line: 55, column: 18, scope: !11)
!28 = !DILocation(line: 54, column: 18, scope: !11)
!29 = !DILocation(line: 56, column: 18, scope: !11)
!30 = !DILocation(line: 59, column: 44, scope: !11)
!31 = !DILocation(line: 26, column: 29, scope: !32, inlinedAt: !33)
!32 = distinct !DILexicalBlockFile(scope: !11, file: !1, discriminator: 0)
!33 = !DILocation(line: 60, column: 39, scope: !32)
!34 = !DILocation(line: 61, column: 19, scope: !11)
!35 = !DILocation(line: 62, column: 26, scope: !11)
!36 = !DILocation(line: 64, column: 45, scope: !11)
!37 = !DILocation(line: 296, column: 36, scope: !38, inlinedAt: !40)
!38 = distinct !DILexicalBlockFile(scope: !11, file: !39, discriminator: 0)
!39 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!40 = !DILocation(line: 65, column: 26, scope: !32)
!41 = !DILocation(line: 69, column: 50, scope: !11)
!42 = !DILocation(line: 50, column: 41, scope: !11)
!43 = !DILocation(line: 68, column: 21, scope: !11)
!44 = !DILocation(line: 69, column: 4, scope: !11)
!45 = distinct !{!45, !46}
!46 = !{!"llvm.loop.mustprogress"}
!47 = !{i64 72950}
!48 = distinct !{!48, !46}
