; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
  %9 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %10 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %9, !dbg !7
  store float 0.000000e+00, ptr addrspace(2) %10, align 4, !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %11 = getelementptr float, ptr addrspace(2) @global_smem, i32 %9, !dbg !12
  store float 0xC7EFFFFFE0000000, ptr addrspace(2) %11, align 4, !dbg !12
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %12 = tail call i32 @llvm.xpu.load_param(i32 0)
  %13 = tail call i32 @llvm.xpu.load_param(i32 1)
  %14 = mul i32 %6, %5
  %15 = mul i32 %14, %7
  %16 = srem i32 %9, 2, !dbg !14
  %17 = sdiv i32 %9, 2
  %18 = shl nsw i32 %16, 3, !dbg !14
  %19 = or disjoint i32 %18, 7, !dbg !14
  %20 = icmp slt i32 %12, %15
  br i1 %20, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %21 = sub nsw i32 12, %18
  %22 = tail call i32 @llvm.umin.i32(i32 %21, i32 8)
  %23 = shl nuw nsw i32 %22, 2
  %24 = sext i32 %18 to i64
  %25 = getelementptr i64, ptr addrspace(1) %1, i64 %24
  %26 = shl nuw nsw i32 %22, 3
  %27 = and i32 %9, 1
  %28 = and i32 %9, -2
  %29 = icmp eq i32 %27, 0
  %30 = getelementptr float, ptr addrspace(2) @global_smem, i32 %28
  %31 = getelementptr i8, ptr addrspace(2) %30, i32 4
  %32 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %28
  %33 = getelementptr i8, ptr addrspace(2) %32, i32 4
  br label %34

34:                                               ; preds = %.lr.ph, %253
  %35 = phi i32 [ %12, %.lr.ph ], [ %254, %253 ]
  %36 = sdiv i32 %35, %7
  %37 = sdiv i32 %36, %6
  %38 = alloca [16 x float], align 4, !dbg !15
  %39 = alloca [8 x i64], align 8, !dbg !16
  %40 = alloca [16 x float], align 4, !dbg !17
  %41 = shl i32 %37, 5, !dbg !18
  %42 = add i32 %41, %17, !dbg !19
  %43 = icmp slt i32 %42, 144, !dbg !20
  br i1 %43, label %.preheader, label %253

.preheader:                                       ; preds = %34, %.preheader
  %44 = phi i32 [ %47, %.preheader ], [ 0, %34 ]
  %.idx21 = shl nuw nsw i32 %44, 3, !dbg !17
  %45 = getelementptr i8, ptr %40, i32 %.idx21, !dbg !17
  store float 0.000000e+00, ptr %45, align 4, !dbg !17
  %46 = getelementptr i8, ptr %45, i32 4, !dbg !17
  store float 0.000000e+00, ptr %46, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %47 = add nuw nsw i32 %44, 1, !dbg !17
  %exitcond.not = icmp eq i32 %47, 4, !dbg !17
  br i1 %exitcond.not, label %48, label %.preheader, !dbg !17

48:                                               ; preds = %.preheader
  %49 = mul i32 %42, 12, !dbg !21
  %50 = add i32 %49, %18, !dbg !22
  %51 = sext i32 %50 to i64, !dbg !23
  %52 = getelementptr float, ptr addrspace(1) %0, i64 %51, !dbg !23
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %52, i32 0, i32 %23), !dbg !17
  br label %53, !dbg !16

53:                                               ; preds = %48, %53
  %54 = phi i32 [ 0, %48 ], [ %59, %53 ]
  %.idx20 = shl nuw nsw i32 %54, 4, !dbg !16
  %55 = getelementptr i8, ptr %39, i32 %.idx20, !dbg !16
  store i32 0, ptr %55, align 8, !dbg !16
  %56 = getelementptr inbounds i32, ptr %55, i32 1, !dbg !16
  store i32 0, ptr %56, align 8, !dbg !16
  %57 = getelementptr inbounds i32, ptr %55, i32 2, !dbg !16
  store i32 0, ptr %57, align 8, !dbg !16
  %58 = getelementptr inbounds i32, ptr %55, i32 3, !dbg !16
  store i32 0, ptr %58, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %59 = add nuw nsw i32 %54, 1, !dbg !16
  %exitcond30.not = icmp eq i32 %59, 4, !dbg !16
  br i1 %exitcond30.not, label %60, label %53, !dbg !16

60:                                               ; preds = %53
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %25, i32 0, i32 %26), !dbg !16
  br label %61, !dbg !15

61:                                               ; preds = %60, %61
  %62 = phi i32 [ 0, %60 ], [ %65, %61 ]
  %.idx = shl nuw nsw i32 %62, 3, !dbg !15
  %63 = getelementptr i8, ptr %38, i32 %.idx, !dbg !15
  store float 0.000000e+00, ptr %63, align 4, !dbg !15
  %64 = getelementptr i8, ptr %63, i32 4, !dbg !15
  store float 0.000000e+00, ptr %64, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %65 = add nuw nsw i32 %62, 1, !dbg !15
  %exitcond31.not = icmp eq i32 %65, 4, !dbg !15
  br i1 %exitcond31.not, label %66, label %61, !dbg !15

66:                                               ; preds = %61
  %67 = srem i32 %42, 12, !dbg !24
  %68 = sdiv i32 %42, 12, !dbg !25
  %69 = shl nsw i32 %67, 13, !dbg !26
  %70 = shl i32 %68, 26, !dbg !27
  %71 = add i32 %70, %69, !dbg !28
  %72 = add i32 %71, %18, !dbg !29
  %73 = sext i32 %72 to i64, !dbg !30
  %74 = getelementptr float, ptr addrspace(1) %2, i64 %73, !dbg !30
  %75 = srem i32 %72, 12, !dbg !15
  %.sext = sext i32 %75 to i64, !dbg !15
  %76 = add nsw i64 %.sext, 12, !dbg !15
  %77 = icmp slt i32 %75, 0, !dbg !15
  %78 = select i1 %77, i64 %76, i64 %.sext, !dbg !15
  %79 = sub nsw i64 12, %78, !dbg !15
  %80 = call i64 @llvm.smin.i64(i64 %79, i64 8), !dbg !15
  %81 = add nsw i64 %78, -5, !dbg !15
  %82 = icmp ult i64 %81, 7, !dbg !15
  br i1 %82, label %83, label %97, !dbg !15

83:                                               ; preds = %66
  %84 = add nsw i32 %19, %69, !dbg !28
  %85 = add i32 %84, %70, !dbg !29
  %86 = sext i32 %85 to i64, !dbg !30
  %.tr22 = trunc nsw i64 %80 to i32, !dbg !15
  %87 = shl nsw i32 %.tr22, 2, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %74, i32 0, i32 %87), !dbg !15
  %88 = srem i32 %85, 12, !dbg !15
  %.sext39 = sext i32 %88 to i64, !dbg !15
  %89 = add nsw i64 %.sext39, 12, !dbg !15
  %90 = icmp slt i32 %88, 0, !dbg !15
  %91 = select i1 %90, i64 %89, i64 %.sext39, !dbg !15
  %92 = sub nsw i64 %86, %91, !dbg !15
  %93 = shl nsw i64 %92, 2, !dbg !15
  %94 = getelementptr i8, ptr addrspace(1) %2, i64 %93, !dbg !15
  %95 = getelementptr i8, ptr %38, i32 %87, !dbg !15
  %96 = sub nsw i32 32, %87, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr %95, ptr addrspace(1) %94, i32 0, i32 %96), !dbg !15
  br label %99, !dbg !15

97:                                               ; preds = %66
  %.tr = trunc nsw i64 %80 to i32, !dbg !15
  %98 = shl nsw i32 %.tr, 2, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %74, i32 0, i32 %98), !dbg !15
  br label %99, !dbg !15

99:                                               ; preds = %97, %83
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %100 = load float, ptr %40, align 4, !dbg !17
  %101 = getelementptr inbounds i8, ptr %40, i32 4, !dbg !17
  %102 = load float, ptr %101, align 4, !dbg !17
  %103 = fmul float %100, 0x3FC6A09E60000000, !dbg !31
  %104 = fmul float %102, 0x3FC6A09E60000000, !dbg !31
  %105 = load i64, ptr %39, align 8, !dbg !16
  %106 = getelementptr inbounds i8, ptr %39, i32 8, !dbg !16
  %107 = load i64, ptr %106, align 8, !dbg !16
  %108 = sitofp i64 %105 to float, !dbg !32
  %109 = sitofp i64 %107 to float, !dbg !32
  %110 = fsub float 1.000000e+00, %108, !dbg !33
  %111 = fsub float 1.000000e+00, %109, !dbg !33
  %112 = fmul float %110, 0x47EFFFFFE0000000, !dbg !34
  %113 = fmul float %111, 0x47EFFFFFE0000000, !dbg !34
  %114 = fsub float %103, %112, !dbg !35
  %115 = fsub float %104, %113, !dbg !35
  %116 = load float, ptr %38, align 4, !dbg !15
  %117 = getelementptr inbounds i8, ptr %38, i32 4, !dbg !15
  %118 = load float, ptr %117, align 4, !dbg !15
  %119 = fadd float %116, %114, !dbg !36
  %120 = fadd float %118, %115, !dbg !36
  br label %121, !dbg !12

121:                                              ; preds = %99, %121
  %.pn1324 = phi float [ %120, %99 ], [ %155, %121 ]
  %.pn1523 = phi float [ %119, %99 ], [ %153, %121 ]
  %122 = phi i32 [ 1, %99 ], [ %156, %121 ]
  %123 = shl nuw nsw i32 %122, 1, !dbg !14
  %124 = or disjoint i32 %123, %18, !dbg !14
  %125 = or disjoint i32 %124, 1, !dbg !14
  %126 = icmp slt i32 %124, 12, !dbg !37
  %127 = icmp slt i32 %125, 12, !dbg !37
  %128 = getelementptr float, ptr %40, i32 %123, !dbg !17
  %129 = load float, ptr %128, align 4, !dbg !17
  %130 = getelementptr i8, ptr %128, i32 4, !dbg !17
  %131 = load float, ptr %130, align 4, !dbg !17
  %132 = fmul float %129, 0x3FC6A09E60000000, !dbg !31
  %133 = fmul float %131, 0x3FC6A09E60000000, !dbg !31
  %134 = getelementptr i64, ptr %39, i32 %123, !dbg !16
  %135 = load i64, ptr %134, align 8, !dbg !16
  %136 = getelementptr i8, ptr %134, i32 8, !dbg !16
  %137 = load i64, ptr %136, align 8, !dbg !16
  %138 = sitofp i64 %135 to float, !dbg !32
  %139 = sitofp i64 %137 to float, !dbg !32
  %140 = fsub float 1.000000e+00, %138, !dbg !33
  %141 = fsub float 1.000000e+00, %139, !dbg !33
  %142 = fmul float %140, 0x47EFFFFFE0000000, !dbg !34
  %143 = fmul float %141, 0x47EFFFFFE0000000, !dbg !34
  %144 = fsub float %132, %142, !dbg !35
  %145 = fsub float %133, %143, !dbg !35
  %146 = getelementptr float, ptr %38, i32 %123, !dbg !15
  %147 = load float, ptr %146, align 4, !dbg !15
  %148 = getelementptr i8, ptr %146, i32 4, !dbg !15
  %149 = load float, ptr %148, align 4, !dbg !15
  %150 = fadd float %147, %144, !dbg !36
  %151 = fadd float %149, %145, !dbg !36
  %152 = call float @llvm.maximum.f32(float %.pn1523, float %150), !dbg !38
  %153 = select i1 %126, float %152, float %.pn1523, !dbg !39
  %154 = call float @llvm.maximum.f32(float %.pn1324, float %151), !dbg !38
  %155 = select i1 %127, float %154, float %.pn1324, !dbg !39
  %156 = add nuw nsw i32 %122, 1, !dbg !12
  %exitcond32.not = icmp eq i32 %156, 4, !dbg !12
  br i1 %exitcond32.not, label %157, label %121, !dbg !12

157:                                              ; preds = %121
  %158 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %159 = call float @llvm.maximum.f32(float %153, float %155), !dbg !38
  store float %159, ptr addrspace(2) %11, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %29, label %160, label %164, !dbg !12

160:                                              ; preds = %157
  %161 = load float, ptr addrspace(2) %30, align 8, !dbg !12
  %162 = load float, ptr addrspace(2) %31, align 4, !dbg !12
  %163 = call float @llvm.maximum.f32(float %161, float %162), !dbg !38
  store float %163, ptr addrspace(2) %30, align 8, !dbg !12
  br label %164, !dbg !12

164:                                              ; preds = %160, %157
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %165 = load float, ptr addrspace(2) %30, align 8, !dbg !12
  %166 = fsub float %119, %165, !dbg !40
  %167 = fsub float %120, %165, !dbg !40
  %168 = call float @llvm.exp2.f32(float %166), !dbg !41
  %169 = call float @llvm.exp2.f32(float %167), !dbg !41
  br label %170, !dbg !7

170:                                              ; preds = %164, %170
  %.pn1726 = phi float [ %169, %164 ], [ %208, %170 ]
  %.pn1925 = phi float [ %168, %164 ], [ %207, %170 ]
  %171 = phi i32 [ 1, %164 ], [ %209, %170 ]
  %172 = shl nuw nsw i32 %171, 1, !dbg !14
  %173 = or disjoint i32 %172, %18, !dbg !14
  %174 = or disjoint i32 %173, 1, !dbg !14
  %175 = icmp slt i32 %173, 12, !dbg !37
  %176 = icmp slt i32 %174, 12, !dbg !37
  %177 = getelementptr float, ptr %40, i32 %172, !dbg !17
  %178 = load float, ptr %177, align 4, !dbg !17
  %179 = getelementptr i8, ptr %177, i32 4, !dbg !17
  %180 = load float, ptr %179, align 4, !dbg !17
  %181 = fmul float %178, 0x3FC6A09E60000000, !dbg !31
  %182 = fmul float %180, 0x3FC6A09E60000000, !dbg !31
  %183 = getelementptr i64, ptr %39, i32 %172, !dbg !16
  %184 = load i64, ptr %183, align 8, !dbg !16
  %185 = getelementptr i8, ptr %183, i32 8, !dbg !16
  %186 = load i64, ptr %185, align 8, !dbg !16
  %187 = sitofp i64 %184 to float, !dbg !32
  %188 = sitofp i64 %186 to float, !dbg !32
  %189 = fsub float 1.000000e+00, %187, !dbg !33
  %190 = fsub float 1.000000e+00, %188, !dbg !33
  %191 = fmul float %189, 0x47EFFFFFE0000000, !dbg !34
  %192 = fmul float %190, 0x47EFFFFFE0000000, !dbg !34
  %193 = fsub float %181, %191, !dbg !35
  %194 = fsub float %182, %192, !dbg !35
  %195 = getelementptr float, ptr %38, i32 %172, !dbg !15
  %196 = load float, ptr %195, align 4, !dbg !15
  %197 = getelementptr i8, ptr %195, i32 4, !dbg !15
  %198 = load float, ptr %197, align 4, !dbg !15
  %199 = fadd float %196, %193, !dbg !36
  %200 = fadd float %198, %194, !dbg !36
  %201 = fsub float %199, %165, !dbg !40
  %202 = fsub float %200, %165, !dbg !40
  %203 = call float @llvm.exp2.f32(float %201), !dbg !41
  %204 = call float @llvm.exp2.f32(float %202), !dbg !41
  %205 = select i1 %175, float %203, float 0.000000e+00, !dbg !42
  %206 = select i1 %176, float %204, float 0.000000e+00, !dbg !42
  %207 = fadd float %.pn1925, %205, !dbg !43
  %208 = fadd float %.pn1726, %206, !dbg !43
  %209 = add nuw nsw i32 %171, 1, !dbg !7
  %exitcond33.not = icmp eq i32 %209, 4, !dbg !7
  br i1 %exitcond33.not, label %210, label %170, !dbg !7

210:                                              ; preds = %170
  %211 = fadd float %207, %208, !dbg !43
  store float %211, ptr addrspace(2) %10, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %29, label %212, label %216, !dbg !7

212:                                              ; preds = %210
  %213 = load float, ptr addrspace(2) %32, align 8, !dbg !7
  %214 = load float, ptr addrspace(2) %33, align 4, !dbg !7
  %215 = fadd float %213, %214, !dbg !43
  store float %215, ptr addrspace(2) %32, align 8, !dbg !7
  br label %216, !dbg !7

216:                                              ; preds = %212, %210
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %217 = load float, ptr addrspace(2) %32, align 8, !dbg !7
  br label %218, !dbg !44

218:                                              ; preds = %216, %218
  %219 = phi i32 [ 0, %216 ], [ %251, %218 ]
  %220 = shl nuw nsw i32 %219, 1, !dbg !17
  %221 = getelementptr float, ptr %40, i32 %220, !dbg !17
  %222 = load float, ptr %221, align 4, !dbg !17
  %223 = getelementptr i8, ptr %221, i32 4, !dbg !17
  %224 = load float, ptr %223, align 4, !dbg !17
  %225 = fmul float %222, 0x3FC6A09E60000000, !dbg !31
  %226 = fmul float %224, 0x3FC6A09E60000000, !dbg !31
  %227 = getelementptr i64, ptr %39, i32 %220, !dbg !16
  %228 = load i64, ptr %227, align 8, !dbg !16
  %229 = getelementptr i8, ptr %227, i32 8, !dbg !16
  %230 = load i64, ptr %229, align 8, !dbg !16
  %231 = sitofp i64 %228 to float, !dbg !32
  %232 = sitofp i64 %230 to float, !dbg !32
  %233 = fsub float 1.000000e+00, %231, !dbg !33
  %234 = fsub float 1.000000e+00, %232, !dbg !33
  %235 = fmul float %233, 0x47EFFFFFE0000000, !dbg !34
  %236 = fmul float %234, 0x47EFFFFFE0000000, !dbg !34
  %237 = fsub float %225, %235, !dbg !35
  %238 = fsub float %226, %236, !dbg !35
  %239 = getelementptr float, ptr %38, i32 %220, !dbg !15
  %240 = load float, ptr %239, align 4, !dbg !15
  %241 = getelementptr i8, ptr %239, i32 4, !dbg !15
  %242 = load float, ptr %241, align 4, !dbg !15
  %243 = fadd float %240, %237, !dbg !36
  %244 = fadd float %242, %238, !dbg !36
  %245 = fsub float %243, %165, !dbg !40
  %246 = fsub float %244, %165, !dbg !40
  %247 = call float @llvm.exp2.f32(float %245), !dbg !41
  %248 = call float @llvm.exp2.f32(float %246), !dbg !41
  %249 = fdiv float %247, %217, !dbg !45
  %250 = fdiv float %248, %217, !dbg !45
  store float %249, ptr %239, align 4, !dbg !44
  store float %250, ptr %241, align 4, !dbg !44
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !44
  %251 = add nuw nsw i32 %219, 1, !dbg !44
  %exitcond34.not = icmp eq i32 %251, 4, !dbg !44
  br i1 %exitcond34.not, label %252, label %218, !dbg !44

252:                                              ; preds = %218
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %52, ptr nonnull %38, i32 0, i32 %23), !dbg !44
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !44
  br label %253

253:                                              ; preds = %252, %34
  %254 = add i32 %35, %13
  %255 = icmp slt i32 %254, %15
  br i1 %255, label %34, label %._crit_edge

._crit_edge:                                      ; preds = %253, %8
  ret void, !dbg !46
}

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.core_id() #1

; Function Attrs: nounwind
declare void @llvm.xpu.mfence.v2(i32) #2

; Function Attrs: nounwind
declare void @llvm.xpu.csr_set_sync_group(i32) #2

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.load_param(i32) #1

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i64 @llvm.smin.i64(i64, i64) #4

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.maximum.f32(float, float) #4

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.exp2.f32(float) #4

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #3

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i32 @llvm.umin.i32(i32, i32) #5

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly nocapture, i8, i64, i1 immarg) #6

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #5 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #6 = { nocallback nofree nounwind willreturn memory(argmem: write) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-qhinlz6v")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @triton_unk__1, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_unk__1", linkageName: "triton_unk__1", scope: !1, file: !1, line: 72, type: !5, scopeLine: 72, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-qhinlz6v/site/triton/language")
!10 = !DILocation(line: 110, column: 26, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 26, column: 29, scope: !11, inlinedAt: !13)
!13 = !DILocation(line: 105, column: 39, scope: !11)
!14 = !DILocation(line: 81, column: 28, scope: !4)
!15 = !DILocation(line: 92, column: 62, scope: !4)
!16 = !DILocation(line: 91, column: 37, scope: !4)
!17 = !DILocation(line: 90, column: 49, scope: !4)
!18 = !DILocation(line: 78, column: 33, scope: !4)
!19 = !DILocation(line: 79, column: 23, scope: !4)
!20 = !DILocation(line: 80, column: 21, scope: !4)
!21 = !DILocation(line: 90, column: 44, scope: !4)
!22 = !DILocation(line: 90, column: 41, scope: !4)
!23 = !DILocation(line: 90, column: 34, scope: !4)
!24 = !DILocation(line: 88, column: 19, scope: !4)
!25 = !DILocation(line: 89, column: 19, scope: !4)
!26 = !DILocation(line: 92, column: 43, scope: !4)
!27 = !DILocation(line: 92, column: 57, scope: !4)
!28 = !DILocation(line: 92, column: 38, scope: !4)
!29 = !DILocation(line: 92, column: 48, scope: !4)
!30 = !DILocation(line: 92, column: 31, scope: !4)
!31 = !DILocation(line: 94, column: 18, scope: !4)
!32 = !DILocation(line: 95, column: 19, scope: !4)
!33 = !DILocation(line: 97, column: 18, scope: !4)
!34 = !DILocation(line: 99, column: 18, scope: !4)
!35 = !DILocation(line: 100, column: 18, scope: !4)
!36 = !DILocation(line: 101, column: 19, scope: !4)
!37 = !DILocation(line: 83, column: 25, scope: !4)
!38 = !DILocation(line: 22, column: 29, scope: !11, inlinedAt: !12)
!39 = !DILocation(line: 104, column: 45, scope: !4)
!40 = !DILocation(line: 106, column: 20, scope: !4)
!41 = !DILocation(line: 107, column: 26, scope: !4)
!42 = !DILocation(line: 109, column: 45, scope: !4)
!43 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!44 = !DILocation(line: 114, column: 50, scope: !4)
!45 = !DILocation(line: 113, column: 21, scope: !4)
!46 = !DILocation(line: 114, column: 4, scope: !4)
