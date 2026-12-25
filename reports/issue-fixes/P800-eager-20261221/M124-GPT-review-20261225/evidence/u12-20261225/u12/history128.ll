; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@_ZN3xpu14XTransSpinLockE = weak hidden addrspace(1) global i32 0, align 4
@llvm.compiler.used = appending global [2 x ptr] [ptr @_ZN3xpu10xtransLockEv, ptr @_ZN3xpu12xtransUnlockEv], section "llvm.metadata"

; Function Attrs: nofree nosync nounwind memory(none)
declare !dbg !8 <16 x float> @llvm.xpu.svsllp_f(i32, <16 x float>) #0

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #1 !dbg !11 {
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

18:                                               ; preds = %.lr.ph, %231
  %19 = phi i32 [ %9, %.lr.ph ], [ %232, %231 ]
  %20 = sdiv i32 %19, %7
  %21 = sdiv i32 %20, %6
  %22 = alloca [32 x float], align 4, !dbg !13
  %23 = getelementptr inbounds i8, ptr %22, i32 64, !dbg !13
  %24 = alloca [16 x i64], align 8, !dbg !14
  %25 = alloca [32 x float], align 4, !dbg !15
  %26 = getelementptr inbounds i8, ptr %25, i32 64, !dbg !15
  %27 = shl i32 %21, 7, !dbg !16
  %28 = add i32 %27, %15, !dbg !17
  %29 = add i32 %16, %27, !dbg !17
  %30 = icmp slt i32 %28, 144, !dbg !18
  %31 = icmp slt i32 %29, 144, !dbg !18
  br i1 %30, label %.preheader, label %231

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
  %45 = getelementptr i64, ptr %24, i32 %44, !dbg !14
  store i64 0, ptr %45, align 8, !dbg !14
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !14
  %46 = add nuw nsw i32 %44, 1, !dbg !14
  %exitcond6.not = icmp eq i32 %46, 16, !dbg !14
  br i1 %exitcond6.not, label %47, label %43, !dbg !14

47:                                               ; preds = %43
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %24, ptr addrspace(1) %1, i32 0, i32 96), !dbg !14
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
  %67 = load i64, ptr %24, align 8, !dbg !14
  %68 = getelementptr inbounds i8, ptr %24, i32 8, !dbg !14
  %69 = load i64, ptr %68, align 8, !dbg !14
  %70 = getelementptr inbounds i8, ptr %24, i32 16, !dbg !14
  %71 = load i64, ptr %70, align 8, !dbg !14
  %72 = getelementptr inbounds i8, ptr %24, i32 24, !dbg !14
  %73 = load i64, ptr %72, align 8, !dbg !14
  %74 = getelementptr inbounds i8, ptr %24, i32 32, !dbg !14
  %75 = load i64, ptr %74, align 8, !dbg !14
  %76 = getelementptr inbounds i8, ptr %24, i32 40, !dbg !14
  %77 = load i64, ptr %76, align 8, !dbg !14
  %78 = getelementptr inbounds i8, ptr %24, i32 48, !dbg !14
  %79 = load i64, ptr %78, align 8, !dbg !14
  %80 = getelementptr inbounds i8, ptr %24, i32 56, !dbg !14
  %81 = load i64, ptr %80, align 8, !dbg !14
  %82 = getelementptr inbounds i8, ptr %24, i32 64, !dbg !14
  %83 = load i64, ptr %82, align 8, !dbg !14
  %84 = getelementptr inbounds i8, ptr %24, i32 72, !dbg !14
  %85 = load i64, ptr %84, align 8, !dbg !14
  %86 = getelementptr inbounds i8, ptr %24, i32 80, !dbg !14
  %87 = load i64, ptr %86, align 8, !dbg !14
  %88 = getelementptr inbounds i8, ptr %24, i32 88, !dbg !14
  %89 = load i64, ptr %88, align 8, !dbg !14
  %90 = getelementptr inbounds i8, ptr %24, i32 96, !dbg !14
  %91 = load i64, ptr %90, align 8, !dbg !14
  %92 = getelementptr inbounds i8, ptr %24, i32 104, !dbg !14
  %93 = load i64, ptr %92, align 8, !dbg !14
  %94 = getelementptr inbounds i8, ptr %24, i32 112, !dbg !14
  %95 = load i64, ptr %94, align 8, !dbg !14
  %96 = getelementptr inbounds i8, ptr %24, i32 120, !dbg !14
  %97 = load i64, ptr %96, align 8, !dbg !14
  %98 = load <16 x float>, ptr %22, align 64, !dbg !13
  %99 = load <16 x float>, ptr %23, align 64, !dbg !13
  %100 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %65) #3, !dbg !29
  %101 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %66) #3, !dbg !29
  %102 = sitofp i64 %67 to float, !dbg !30
  %103 = sitofp i64 %69 to float, !dbg !30
  %104 = sitofp i64 %71 to float, !dbg !30
  %105 = sitofp i64 %73 to float, !dbg !30
  %106 = sitofp i64 %75 to float, !dbg !30
  %107 = sitofp i64 %77 to float, !dbg !30
  %108 = sitofp i64 %79 to float, !dbg !30
  %109 = sitofp i64 %81 to float, !dbg !30
  %110 = sitofp i64 %83 to float, !dbg !30
  %111 = sitofp i64 %85 to float, !dbg !30
  %112 = sitofp i64 %87 to float, !dbg !30
  %113 = sitofp i64 %89 to float, !dbg !30
  %114 = sitofp i64 %91 to float, !dbg !30
  %115 = sitofp i64 %93 to float, !dbg !30
  %116 = sitofp i64 %95 to float, !dbg !30
  %117 = sitofp i64 %97 to float, !dbg !30
  %118 = fsub float 1.000000e+00, %102, !dbg !31
  %119 = fsub float 1.000000e+00, %103, !dbg !31
  %120 = fsub float 1.000000e+00, %104, !dbg !31
  %121 = fsub float 1.000000e+00, %105, !dbg !31
  %122 = fsub float 1.000000e+00, %106, !dbg !31
  %123 = fsub float 1.000000e+00, %107, !dbg !31
  %124 = fsub float 1.000000e+00, %108, !dbg !31
  %125 = fsub float 1.000000e+00, %109, !dbg !31
  %126 = fsub float 1.000000e+00, %110, !dbg !31
  %127 = fsub float 1.000000e+00, %111, !dbg !31
  %128 = fsub float 1.000000e+00, %112, !dbg !31
  %129 = fsub float 1.000000e+00, %113, !dbg !31
  %130 = fsub float 1.000000e+00, %114, !dbg !31
  %131 = fsub float 1.000000e+00, %115, !dbg !31
  %132 = fsub float 1.000000e+00, %116, !dbg !31
  %133 = fsub float 1.000000e+00, %117, !dbg !31
  %134 = fmul float %118, 0xC7EFFFFFE0000000, !dbg !32
  %135 = fmul float %119, 0xC7EFFFFFE0000000, !dbg !32
  %136 = fmul float %120, 0xC7EFFFFFE0000000, !dbg !32
  %137 = fmul float %121, 0xC7EFFFFFE0000000, !dbg !32
  %138 = fmul float %122, 0xC7EFFFFFE0000000, !dbg !32
  %139 = fmul float %123, 0xC7EFFFFFE0000000, !dbg !32
  %140 = fmul float %124, 0xC7EFFFFFE0000000, !dbg !32
  %141 = fmul float %125, 0xC7EFFFFFE0000000, !dbg !32
  %142 = fmul float %126, 0xC7EFFFFFE0000000, !dbg !32
  %143 = fmul float %127, 0xC7EFFFFFE0000000, !dbg !32
  %144 = fmul float %128, 0xC7EFFFFFE0000000, !dbg !32
  %145 = fmul float %129, 0xC7EFFFFFE0000000, !dbg !32
  %146 = fmul float %130, 0xC7EFFFFFE0000000, !dbg !32
  %147 = fmul float %131, 0xC7EFFFFFE0000000, !dbg !32
  %148 = fmul float %132, 0xC7EFFFFFE0000000, !dbg !32
  %149 = fmul float %133, 0xC7EFFFFFE0000000, !dbg !32
  %150 = insertelement <16 x float> <float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float undef, float undef, float undef, float undef, float undef, float undef>, float %134, i64 0, !dbg !33
  %151 = insertelement <16 x float> %150, float %135, i64 1, !dbg !33
  %152 = insertelement <16 x float> %151, float %136, i64 2, !dbg !33
  %153 = insertelement <16 x float> %152, float %137, i64 3, !dbg !33
  %154 = insertelement <16 x float> %153, float %138, i64 4, !dbg !33
  %155 = insertelement <16 x float> %154, float %139, i64 5, !dbg !33
  %156 = insertelement <16 x float> %155, float %140, i64 6, !dbg !33
  %157 = insertelement <16 x float> %156, float %141, i64 7, !dbg !33
  %158 = insertelement <16 x float> %157, float %142, i64 8, !dbg !33
  %159 = insertelement <16 x float> %158, float %143, i64 9, !dbg !33
  %160 = insertelement <16 x float> %159, float %144, i64 10, !dbg !33
  %161 = insertelement <16 x float> %160, float %145, i64 11, !dbg !33
  %162 = insertelement <16 x float> %161, float %146, i64 12, !dbg !33
  %163 = insertelement <16 x float> %162, float %147, i64 13, !dbg !33
  %164 = insertelement <16 x float> %163, float %148, i64 14, !dbg !33
  %165 = insertelement <16 x float> %164, float %149, i64 15, !dbg !33
  %166 = fadd <16 x float> %100, %165, !dbg !33
  %167 = fadd <16 x float> %101, %165, !dbg !33
  %168 = fadd <16 x float> %98, %166, !dbg !34
  %169 = fadd <16 x float> %99, %167, !dbg !34
  %170 = call <16 x float> asm "vxor.s.mz $0{mr1}, $0, $0", "=v"() #3, !dbg !35
  %171 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %170, <16 x float> %168, <16 x float> splat (float 0xFFF0000000000000)), !dbg !35
  %172 = select i1 %31, i32 4095, i32 0, !dbg !35
  %173 = bitcast i32 %172 to <32 x i1>, !dbg !35
  %174 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %173, <16 x float> %170, <16 x float> %169, <16 x float> splat (float 0xFFF0000000000000)), !dbg !35
  %175 = call i32 @llvm.xpu.load_param(i32 2), !dbg !36
  %176 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %171), !dbg !36
  %177 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %176, <16 x float> %171), !dbg !36
  %178 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %171, <16 x float> %177), !dbg !36
  %179 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %178), !dbg !36
  %180 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %179, <16 x float> %178), !dbg !36
  %181 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %178, <16 x float> %180), !dbg !36
  %182 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %181), !dbg !36
  %183 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %182, <16 x float> %181), !dbg !36
  %184 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %181, <16 x float> %183), !dbg !36
  %185 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %184), !dbg !36
  %186 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %185, <16 x float> %184), !dbg !36
  %187 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %184, <16 x float> %186), !dbg !36
  %188 = extractelement <16 x float> %187, i64 15, !dbg !36
  %189 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %174), !dbg !36
  %190 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %189, <16 x float> %174), !dbg !36
  %191 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %174, <16 x float> %190), !dbg !36
  %192 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %191), !dbg !36
  %193 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %192, <16 x float> %191), !dbg !36
  %194 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %191, <16 x float> %193), !dbg !36
  %195 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %194), !dbg !36
  %196 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %195, <16 x float> %194), !dbg !36
  %197 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %194, <16 x float> %196), !dbg !36
  %198 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %197), !dbg !36
  %199 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %198, <16 x float> %197), !dbg !36
  %200 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %197, <16 x float> %199), !dbg !36
  %201 = extractelement <16 x float> %200, i64 15, !dbg !36
  %202 = fneg float %188, !dbg !39
  %203 = fneg float %201, !dbg !39
  %204 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %202, <16 x float> %168) #3, !dbg !39
  %205 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %203, <16 x float> %169) #3, !dbg !39
  %206 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %204), !dbg !40
  %207 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %205), !dbg !40
  %208 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %170, <16 x float> %206, <16 x float> zeroinitializer), !dbg !41
  %209 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %173, <16 x float> %170, <16 x float> %207, <16 x float> zeroinitializer), !dbg !41
  %210 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %208), !dbg !42
  %211 = fadd <16 x float> %208, %210, !dbg !42
  %212 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %211), !dbg !42
  %213 = fadd <16 x float> %212, %211, !dbg !42
  %214 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %213), !dbg !42
  %215 = fadd <16 x float> %214, %213, !dbg !42
  %216 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %215), !dbg !42
  %217 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %209), !dbg !42
  %218 = fadd <16 x float> %209, %217, !dbg !42
  %219 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %218), !dbg !42
  %220 = fadd <16 x float> %219, %218, !dbg !42
  %221 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %220), !dbg !42
  %222 = fadd <16 x float> %221, %220, !dbg !42
  %223 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %222), !dbg !42
  br i1 %17, label %224, label %231, !dbg !46

224:                                              ; preds = %53
  %225 = fadd <16 x float> %223, %222, !dbg !42
  %226 = shufflevector <16 x float> %225, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !47
  %227 = fdiv <16 x float> %207, %226, !dbg !47
  %228 = fadd <16 x float> %216, %215, !dbg !42
  %229 = shufflevector <16 x float> %228, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !47
  %230 = fdiv <16 x float> %206, %229, !dbg !47
  store <16 x float> %230, ptr %22, align 64, !dbg !46
  store <16 x float> %227, ptr %23, align 64, !dbg !46
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !46
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %40, ptr nonnull %22, i32 0, i32 48), !dbg !46
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %42, ptr nonnull %23, i32 0, i32 48), !dbg !46
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !46
  br label %231, !dbg !46

231:                                              ; preds = %224, %53, %18
  %232 = add i32 %19, %10
  %233 = icmp slt i32 %232, %12
  br i1 %233, label %18, label %._crit_edge

._crit_edge:                                      ; preds = %231, %8
  ret void, !dbg !48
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
  br i1 %cmp.not, label %while.end, label %for.cond.preheader, !llvm.loop !49

for.body:                                         ; preds = %for.cond.preheader, %for.body
  %i.04 = phi i32 [ 0, %for.cond.preheader ], [ %inc, %for.body ]
  tail call void asm sideeffect "nop", ""() #7, !srcloc !51
  %inc = add nuw nsw i32 %i.04, 1
  %exitcond.not = icmp eq i32 %inc, %nop_time.06
  br i1 %exitcond.not, label %for.cond.cleanup, label %for.body, !llvm.loop !52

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
!7 = !{ptr @triton_unk__1, !"kernel", i32 1}
!8 = !DISubprogram(name: "llvm.xpu.svsllp_f", linkageName: "llvm.xpu.svsllp_f", scope: !1, file: !1, line: 26, type: !9, scopeLine: 26, spFlags: DISPFlagOptimized)
!9 = !DISubroutineType(cc: DW_CC_normal, types: !10)
!10 = !{}
!11 = distinct !DISubprogram(name: "triton_unk__1", linkageName: "triton_unk__1", scope: !1, file: !1, line: 72, type: !9, scopeLine: 72, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!12 = !DILocation(line: 81, column: 28, scope: !11)
!13 = !DILocation(line: 92, column: 62, scope: !11)
!14 = !DILocation(line: 91, column: 37, scope: !11)
!15 = !DILocation(line: 90, column: 49, scope: !11)
!16 = !DILocation(line: 78, column: 33, scope: !11)
!17 = !DILocation(line: 79, column: 23, scope: !11)
!18 = !DILocation(line: 80, column: 21, scope: !11)
!19 = !DILocation(line: 90, column: 44, scope: !11)
!20 = !DILocation(line: 90, column: 41, scope: !11)
!21 = !DILocation(line: 90, column: 34, scope: !11)
!22 = !DILocation(line: 88, column: 19, scope: !11)
!23 = !DILocation(line: 89, column: 19, scope: !11)
!24 = !DILocation(line: 92, column: 43, scope: !11)
!25 = !DILocation(line: 92, column: 38, scope: !11)
!26 = !DILocation(line: 92, column: 57, scope: !11)
!27 = !DILocation(line: 92, column: 48, scope: !11)
!28 = !DILocation(line: 92, column: 31, scope: !11)
!29 = !DILocation(line: 94, column: 18, scope: !11)
!30 = !DILocation(line: 95, column: 19, scope: !11)
!31 = !DILocation(line: 97, column: 18, scope: !11)
!32 = !DILocation(line: 99, column: 18, scope: !11)
!33 = !DILocation(line: 100, column: 18, scope: !11)
!34 = !DILocation(line: 101, column: 19, scope: !11)
!35 = !DILocation(line: 104, column: 45, scope: !11)
!36 = !DILocation(line: 26, column: 29, scope: !37, inlinedAt: !38)
!37 = distinct !DILexicalBlockFile(scope: !11, file: !1, discriminator: 0)
!38 = !DILocation(line: 105, column: 39, scope: !37)
!39 = !DILocation(line: 106, column: 20, scope: !11)
!40 = !DILocation(line: 107, column: 26, scope: !11)
!41 = !DILocation(line: 109, column: 45, scope: !11)
!42 = !DILocation(line: 296, column: 36, scope: !43, inlinedAt: !45)
!43 = distinct !DILexicalBlockFile(scope: !11, file: !44, discriminator: 0)
!44 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-qhinlz6v/site/triton/language")
!45 = !DILocation(line: 110, column: 26, scope: !37)
!46 = !DILocation(line: 114, column: 50, scope: !11)
!47 = !DILocation(line: 113, column: 21, scope: !11)
!48 = !DILocation(line: 114, column: 4, scope: !11)
!49 = distinct !{!49, !50}
!50 = !{!"llvm.loop.mustprogress"}
!51 = !{i64 72950}
!52 = distinct !{!52, !50}
