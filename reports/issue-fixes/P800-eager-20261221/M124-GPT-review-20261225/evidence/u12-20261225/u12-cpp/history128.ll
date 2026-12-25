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

18:                                               ; preds = %.lr.ph, %237
  %19 = phi i32 [ %9, %.lr.ph ], [ %238, %237 ]
  %20 = sdiv i32 %19, %7
  %21 = sdiv i32 %20, %6
  %22 = alloca [32 x float], align 4, !dbg !13
  %23 = getelementptr inbounds i8, ptr %22, i32 64, !dbg !13
  %24 = alloca [16 x i64], align 8, !dbg !14
  %25 = alloca [32 x float], align 4, !dbg !15
  %26 = getelementptr inbounds i8, ptr %25, i32 64, !dbg !15
  %27 = shl i32 %21, 7, !dbg !16
  %28 = add i32 %27, %15, !dbg !17
  %29 = add i32 %27, %16, !dbg !17
  %30 = icmp slt i32 %28, 144, !dbg !18
  %31 = icmp slt i32 %29, 144, !dbg !18
  br i1 %30, label %.preheader, label %237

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
  %70 = load i64, ptr %24, align 8, !dbg !14
  %71 = getelementptr inbounds i8, ptr %24, i32 8, !dbg !14
  %72 = load i64, ptr %71, align 8, !dbg !14
  %73 = getelementptr inbounds i8, ptr %24, i32 16, !dbg !14
  %74 = load i64, ptr %73, align 8, !dbg !14
  %75 = getelementptr inbounds i8, ptr %24, i32 24, !dbg !14
  %76 = load i64, ptr %75, align 8, !dbg !14
  %77 = getelementptr inbounds i8, ptr %24, i32 32, !dbg !14
  %78 = load i64, ptr %77, align 8, !dbg !14
  %79 = getelementptr inbounds i8, ptr %24, i32 40, !dbg !14
  %80 = load i64, ptr %79, align 8, !dbg !14
  %81 = getelementptr inbounds i8, ptr %24, i32 48, !dbg !14
  %82 = load i64, ptr %81, align 8, !dbg !14
  %83 = getelementptr inbounds i8, ptr %24, i32 56, !dbg !14
  %84 = load i64, ptr %83, align 8, !dbg !14
  %85 = getelementptr inbounds i8, ptr %24, i32 64, !dbg !14
  %86 = load i64, ptr %85, align 8, !dbg !14
  %87 = getelementptr inbounds i8, ptr %24, i32 72, !dbg !14
  %88 = load i64, ptr %87, align 8, !dbg !14
  %89 = getelementptr inbounds i8, ptr %24, i32 80, !dbg !14
  %90 = load i64, ptr %89, align 8, !dbg !14
  %91 = getelementptr inbounds i8, ptr %24, i32 88, !dbg !14
  %92 = load i64, ptr %91, align 8, !dbg !14
  %93 = getelementptr inbounds i8, ptr %24, i32 96, !dbg !14
  %94 = load i64, ptr %93, align 8, !dbg !14
  %95 = getelementptr inbounds i8, ptr %24, i32 104, !dbg !14
  %96 = load i64, ptr %95, align 8, !dbg !14
  %97 = getelementptr inbounds i8, ptr %24, i32 112, !dbg !14
  %98 = load i64, ptr %97, align 8, !dbg !14
  %99 = getelementptr inbounds i8, ptr %24, i32 120, !dbg !14
  %100 = load i64, ptr %99, align 8, !dbg !14
  %101 = load <16 x float>, ptr %22, align 64, !dbg !13
  %102 = load <16 x float>, ptr %23, align 64, !dbg !13
  %103 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %68) #3, !dbg !27
  %104 = call <16 x float> asm "vmul.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float 0x3FC6A09E60000000, <16 x float> %69) #3, !dbg !27
  %105 = sitofp i64 %70 to float, !dbg !28
  %106 = sitofp i64 %72 to float, !dbg !28
  %107 = sitofp i64 %74 to float, !dbg !28
  %108 = sitofp i64 %76 to float, !dbg !28
  %109 = sitofp i64 %78 to float, !dbg !28
  %110 = sitofp i64 %80 to float, !dbg !28
  %111 = sitofp i64 %82 to float, !dbg !28
  %112 = sitofp i64 %84 to float, !dbg !28
  %113 = sitofp i64 %86 to float, !dbg !28
  %114 = sitofp i64 %88 to float, !dbg !28
  %115 = sitofp i64 %90 to float, !dbg !28
  %116 = sitofp i64 %92 to float, !dbg !28
  %117 = sitofp i64 %94 to float, !dbg !28
  %118 = sitofp i64 %96 to float, !dbg !28
  %119 = sitofp i64 %98 to float, !dbg !28
  %120 = sitofp i64 %100 to float, !dbg !28
  %121 = fsub float 1.000000e+00, %105, !dbg !29
  %122 = fsub float 1.000000e+00, %106, !dbg !29
  %123 = fsub float 1.000000e+00, %107, !dbg !29
  %124 = fsub float 1.000000e+00, %108, !dbg !29
  %125 = fsub float 1.000000e+00, %109, !dbg !29
  %126 = fsub float 1.000000e+00, %110, !dbg !29
  %127 = fsub float 1.000000e+00, %111, !dbg !29
  %128 = fsub float 1.000000e+00, %112, !dbg !29
  %129 = fsub float 1.000000e+00, %113, !dbg !29
  %130 = fsub float 1.000000e+00, %114, !dbg !29
  %131 = fsub float 1.000000e+00, %115, !dbg !29
  %132 = fsub float 1.000000e+00, %116, !dbg !29
  %133 = fsub float 1.000000e+00, %117, !dbg !29
  %134 = fsub float 1.000000e+00, %118, !dbg !29
  %135 = fsub float 1.000000e+00, %119, !dbg !29
  %136 = fsub float 1.000000e+00, %120, !dbg !29
  %137 = fmul float %121, 0xC7EFFFFFE0000000, !dbg !30
  %138 = fmul float %122, 0xC7EFFFFFE0000000, !dbg !30
  %139 = fmul float %123, 0xC7EFFFFFE0000000, !dbg !30
  %140 = fmul float %124, 0xC7EFFFFFE0000000, !dbg !30
  %141 = fmul float %125, 0xC7EFFFFFE0000000, !dbg !30
  %142 = fmul float %126, 0xC7EFFFFFE0000000, !dbg !30
  %143 = fmul float %127, 0xC7EFFFFFE0000000, !dbg !30
  %144 = fmul float %128, 0xC7EFFFFFE0000000, !dbg !30
  %145 = fmul float %129, 0xC7EFFFFFE0000000, !dbg !30
  %146 = fmul float %130, 0xC7EFFFFFE0000000, !dbg !30
  %147 = fmul float %131, 0xC7EFFFFFE0000000, !dbg !30
  %148 = fmul float %132, 0xC7EFFFFFE0000000, !dbg !30
  %149 = fmul float %133, 0xC7EFFFFFE0000000, !dbg !30
  %150 = fmul float %134, 0xC7EFFFFFE0000000, !dbg !30
  %151 = fmul float %135, 0xC7EFFFFFE0000000, !dbg !30
  %152 = fmul float %136, 0xC7EFFFFFE0000000, !dbg !30
  %153 = insertelement <16 x float> <float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float poison, float undef, float undef, float undef, float undef, float undef, float undef>, float %137, i64 0, !dbg !31
  %154 = insertelement <16 x float> %153, float %138, i64 1, !dbg !31
  %155 = insertelement <16 x float> %154, float %139, i64 2, !dbg !31
  %156 = insertelement <16 x float> %155, float %140, i64 3, !dbg !31
  %157 = insertelement <16 x float> %156, float %141, i64 4, !dbg !31
  %158 = insertelement <16 x float> %157, float %142, i64 5, !dbg !31
  %159 = insertelement <16 x float> %158, float %143, i64 6, !dbg !31
  %160 = insertelement <16 x float> %159, float %144, i64 7, !dbg !31
  %161 = insertelement <16 x float> %160, float %145, i64 8, !dbg !31
  %162 = insertelement <16 x float> %161, float %146, i64 9, !dbg !31
  %163 = insertelement <16 x float> %162, float %147, i64 10, !dbg !31
  %164 = insertelement <16 x float> %163, float %148, i64 11, !dbg !31
  %165 = insertelement <16 x float> %164, float %149, i64 12, !dbg !31
  %166 = insertelement <16 x float> %165, float %150, i64 13, !dbg !31
  %167 = insertelement <16 x float> %166, float %151, i64 14, !dbg !31
  %168 = insertelement <16 x float> %167, float %152, i64 15, !dbg !31
  %169 = fadd <16 x float> %103, %168, !dbg !31
  %170 = fadd <16 x float> %104, %168, !dbg !31
  %171 = fadd <16 x float> %101, %169, !dbg !32
  %172 = fadd <16 x float> %102, %170, !dbg !32
  %173 = call <16 x float> asm "vxor.s.mz $0{mr1}, $0, $0", "=v"() #3, !dbg !33
  %174 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %173, <16 x float> %171, <16 x float> splat (float 0xFFF0000000000000)), !dbg !33
  %175 = select i1 %31, i32 4095, i32 0, !dbg !33
  %176 = bitcast i32 %175 to <32 x i1>, !dbg !33
  %177 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %176, <16 x float> %173, <16 x float> %172, <16 x float> splat (float 0xFFF0000000000000)), !dbg !33
  %178 = call i32 @llvm.xpu.load_param(i32 2), !dbg !34
  %179 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %174), !dbg !34
  %180 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %179, <16 x float> %174), !dbg !34
  %181 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %174, <16 x float> %180), !dbg !34
  %182 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %181), !dbg !34
  %183 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %182, <16 x float> %181), !dbg !34
  %184 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %181, <16 x float> %183), !dbg !34
  %185 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %184), !dbg !34
  %186 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %185, <16 x float> %184), !dbg !34
  %187 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %184, <16 x float> %186), !dbg !34
  %188 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %187), !dbg !34
  %189 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %188, <16 x float> %187), !dbg !34
  %190 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %187, <16 x float> %189), !dbg !34
  %191 = extractelement <16 x float> %190, i64 15, !dbg !34
  %192 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %177), !dbg !34
  %193 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %192, <16 x float> %177), !dbg !34
  %194 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %177, <16 x float> %193), !dbg !34
  %195 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %194), !dbg !34
  %196 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %195, <16 x float> %194), !dbg !34
  %197 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %194, <16 x float> %196), !dbg !34
  %198 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %197), !dbg !34
  %199 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %198, <16 x float> %197), !dbg !34
  %200 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %197, <16 x float> %199), !dbg !34
  %201 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %200), !dbg !34
  %202 = call <16 x float> @llvm.maximum.v16f32(<16 x float> %201, <16 x float> %200), !dbg !34
  %203 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> zeroinitializer, <16 x float> %200, <16 x float> %202), !dbg !34
  %204 = extractelement <16 x float> %203, i64 15, !dbg !34
  %205 = fneg float %191, !dbg !37
  %206 = fneg float %204, !dbg !37
  %207 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %205, <16 x float> %171) #3, !dbg !37
  %208 = call <16 x float> asm "vadd.f.mz.rn $0{mr1}, $1, $2", "=v,r,v"(float %206, <16 x float> %172) #3, !dbg !37
  %209 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %207), !dbg !38
  %210 = call <16 x float> @llvm.exp2.v16f32(<16 x float> %208), !dbg !38
  %211 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> <i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 true, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false, i1 false>, <16 x float> %173, <16 x float> %209, <16 x float> zeroinitializer), !dbg !39
  %212 = call <16 x float> @llvm.xpu.vvor_f_mh_rn(<32 x i1> %176, <16 x float> %173, <16 x float> %210, <16 x float> zeroinitializer), !dbg !39
  %213 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %211), !dbg !40
  %214 = fadd <16 x float> %211, %213, !dbg !40
  %215 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %214), !dbg !40
  %216 = fadd <16 x float> %215, %214, !dbg !40
  %217 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %216), !dbg !40
  %218 = fadd <16 x float> %217, %216, !dbg !40
  %219 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %218), !dbg !40
  %220 = call <16 x float> @llvm.xpu.svsllp_f(i32 32, <16 x float> %212), !dbg !40
  %221 = fadd <16 x float> %212, %220, !dbg !40
  %222 = call <16 x float> @llvm.xpu.svsllp_f(i32 64, <16 x float> %221), !dbg !40
  %223 = fadd <16 x float> %222, %221, !dbg !40
  %224 = call <16 x float> @llvm.xpu.svsllp_f(i32 128, <16 x float> %223), !dbg !40
  %225 = fadd <16 x float> %224, %223, !dbg !40
  %226 = call <16 x float> @llvm.xpu.svsllp_f(i32 256, <16 x float> %225), !dbg !40
  br i1 %17, label %227, label %237, !dbg !44

227:                                              ; preds = %53
  %228 = add i32 %37, 12, !dbg !45
  %229 = sext i32 %228 to i64, !dbg !20
  %230 = getelementptr float, ptr addrspace(1) %0, i64 %229, !dbg !20
  %231 = fadd <16 x float> %226, %225, !dbg !40
  %232 = shufflevector <16 x float> %231, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !46
  %233 = fdiv <16 x float> %210, %232, !dbg !46
  %234 = fadd <16 x float> %219, %218, !dbg !40
  %235 = shufflevector <16 x float> %234, <16 x float> poison, <16 x i32> <i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15, i32 15>, !dbg !46
  %236 = fdiv <16 x float> %209, %235, !dbg !46
  store <16 x float> %236, ptr %22, align 64, !dbg !44
  store <16 x float> %233, ptr %23, align 64, !dbg !44
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !44
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %40, ptr nonnull %22, i32 0, i32 48), !dbg !44
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %230, ptr nonnull %23, i32 0, i32 48), !dbg !44
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !44
  br label %237, !dbg !44

237:                                              ; preds = %227, %53, %18
  %238 = add i32 %19, %10
  %239 = icmp slt i32 %238, %12
  br i1 %239, label %18, label %._crit_edge

._crit_edge:                                      ; preds = %237, %8
  ret void, !dbg !47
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
  br i1 %cmp.not, label %while.end, label %for.cond.preheader, !llvm.loop !48

for.body:                                         ; preds = %for.cond.preheader, %for.body
  %i.04 = phi i32 [ 0, %for.cond.preheader ], [ %inc, %for.body ]
  tail call void asm sideeffect "nop", ""() #7, !srcloc !50
  %inc = add nuw nsw i32 %i.04, 1
  %exitcond.not = icmp eq i32 %inc, %nop_time.06
  br i1 %exitcond.not, label %for.cond.cleanup, label %for.body, !llvm.loop !51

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
!20 = !DILocation(line: 90, column: 34, scope: !11)
!21 = !DILocation(line: 88, column: 19, scope: !11)
!22 = !DILocation(line: 89, column: 19, scope: !11)
!23 = !DILocation(line: 92, column: 43, scope: !11)
!24 = !DILocation(line: 92, column: 57, scope: !11)
!25 = !DILocation(line: 92, column: 48, scope: !11)
!26 = !DILocation(line: 92, column: 31, scope: !11)
!27 = !DILocation(line: 94, column: 18, scope: !11)
!28 = !DILocation(line: 95, column: 19, scope: !11)
!29 = !DILocation(line: 97, column: 18, scope: !11)
!30 = !DILocation(line: 99, column: 18, scope: !11)
!31 = !DILocation(line: 100, column: 18, scope: !11)
!32 = !DILocation(line: 101, column: 19, scope: !11)
!33 = !DILocation(line: 104, column: 45, scope: !11)
!34 = !DILocation(line: 26, column: 29, scope: !35, inlinedAt: !36)
!35 = distinct !DILexicalBlockFile(scope: !11, file: !1, discriminator: 0)
!36 = !DILocation(line: 105, column: 39, scope: !35)
!37 = !DILocation(line: 106, column: 20, scope: !11)
!38 = !DILocation(line: 107, column: 26, scope: !11)
!39 = !DILocation(line: 109, column: 45, scope: !11)
!40 = !DILocation(line: 296, column: 36, scope: !41, inlinedAt: !43)
!41 = distinct !DILexicalBlockFile(scope: !11, file: !42, discriminator: 0)
!42 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!43 = !DILocation(line: 110, column: 26, scope: !35)
!44 = !DILocation(line: 114, column: 50, scope: !11)
!45 = !DILocation(line: 90, column: 41, scope: !11)
!46 = !DILocation(line: 113, column: 21, scope: !11)
!47 = !DILocation(line: 114, column: 4, scope: !11)
!48 = distinct !{!48, !49}
!49 = !{!"llvm.loop.mustprogress"}
!50 = !{i64 72950}
!51 = distinct !{!51, !49}
