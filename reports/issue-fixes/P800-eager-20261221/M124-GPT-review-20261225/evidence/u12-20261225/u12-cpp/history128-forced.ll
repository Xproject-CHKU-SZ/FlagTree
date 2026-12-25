; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
  %9 = tail call i32 @llvm.xpu.load_param(i32 0)
  %10 = tail call i32 @llvm.xpu.load_param(i32 1)
  %11 = mul i32 %6, %5
  %12 = mul i32 %11, %7
  %13 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %14 = icmp slt i32 %9, %12
  br i1 %14, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %15 = shl i32 %13, 1
  %16 = or disjoint i32 %15, 1
  br label %17

17:                                               ; preds = %.lr.ph, %307
  %18 = phi i32 [ %9, %.lr.ph ], [ %308, %307 ]
  %19 = sdiv i32 %18, %7
  %20 = sdiv i32 %19, %6
  %21 = alloca [32 x float], align 4, !dbg !8
  %22 = getelementptr inbounds i8, ptr %21, i32 64, !dbg !8
  %23 = alloca [16 x i64], align 8, !dbg !9
  %24 = alloca [32 x float], align 4, !dbg !10
  %25 = getelementptr inbounds i8, ptr %24, i32 64, !dbg !10
  %26 = shl i32 %20, 7, !dbg !11
  %27 = add i32 %26, %15, !dbg !12
  %28 = add i32 %26, %16, !dbg !12
  %29 = icmp slt i32 %27, 144, !dbg !13
  %30 = icmp slt i32 %28, 144, !dbg !13
  br i1 %29, label %.preheader, label %307

.preheader:                                       ; preds = %17, %.preheader
  %31 = phi i32 [ %34, %.preheader ], [ 0, %17 ]
  %.idx23 = shl nuw nsw i32 %31, 3, !dbg !10
  %32 = getelementptr i8, ptr %24, i32 %.idx23, !dbg !10
  store float 0.000000e+00, ptr %32, align 4, !dbg !10
  %33 = getelementptr i8, ptr %32, i32 4, !dbg !10
  store float 0.000000e+00, ptr %33, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %34 = add nuw nsw i32 %31, 1, !dbg !10
  %exitcond.not = icmp eq i32 %34, 16, !dbg !10
  br i1 %exitcond.not, label %35, label %.preheader, !dbg !10

35:                                               ; preds = %.preheader
  %36 = mul i32 %27, 12, !dbg !14
  %37 = mul i32 %28, 12, !dbg !14
  %38 = sext i32 %36 to i64, !dbg !15
  %39 = getelementptr float, ptr addrspace(1) %0, i64 %38, !dbg !15
  %40 = sext i32 %37 to i64, !dbg !15
  %41 = getelementptr float, ptr addrspace(1) %0, i64 %40, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %24, ptr addrspace(1) %39, i32 0, i32 48), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %25, ptr addrspace(1) %41, i32 0, i32 48), !dbg !10
  br label %42, !dbg !9

42:                                               ; preds = %35, %42
  %43 = phi i32 [ 0, %35 ], [ %45, %42 ]
  %44 = getelementptr i64, ptr %23, i32 %43, !dbg !9
  store i64 0, ptr %44, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %45 = add nuw nsw i32 %43, 1, !dbg !9
  %exitcond39.not = icmp eq i32 %45, 16, !dbg !9
  br i1 %exitcond39.not, label %46, label %42, !dbg !9

46:                                               ; preds = %42
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %1, i32 0, i32 96), !dbg !9
  br label %47, !dbg !8

47:                                               ; preds = %46, %47
  %48 = phi i32 [ 0, %46 ], [ %51, %47 ]
  %.idx = shl nuw nsw i32 %48, 3, !dbg !8
  %49 = getelementptr i8, ptr %21, i32 %.idx, !dbg !8
  store float 0.000000e+00, ptr %49, align 4, !dbg !8
  %50 = getelementptr i8, ptr %49, i32 4, !dbg !8
  store float 0.000000e+00, ptr %50, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %51 = add nuw nsw i32 %48, 1, !dbg !8
  %exitcond40.not = icmp eq i32 %51, 16, !dbg !8
  br i1 %exitcond40.not, label %52, label %47, !dbg !8

52:                                               ; preds = %47
  %53 = srem i32 %27, 12, !dbg !16
  %54 = srem i32 %28, 12, !dbg !16
  %55 = sdiv i32 %27, 12, !dbg !17
  %56 = sdiv i32 %28, 12, !dbg !17
  %57 = shl nsw i32 %53, 13, !dbg !18
  %58 = shl nsw i32 %54, 13, !dbg !18
  %59 = shl i32 %55, 26, !dbg !19
  %60 = shl i32 %56, 26, !dbg !19
  %61 = add i32 %57, %59, !dbg !20
  %62 = add i32 %58, %60, !dbg !20
  %63 = sext i32 %61 to i64, !dbg !21
  %64 = getelementptr float, ptr addrspace(1) %2, i64 %63, !dbg !21
  %65 = sext i32 %62 to i64, !dbg !21
  %66 = getelementptr float, ptr addrspace(1) %2, i64 %65, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %21, ptr addrspace(1) %64, i32 0, i32 48), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %22, ptr addrspace(1) %66, i32 0, i32 48), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %67 = load float, ptr %24, align 4, !dbg !10
  %68 = getelementptr inbounds i8, ptr %24, i32 4, !dbg !10
  %69 = load float, ptr %68, align 4, !dbg !10
  %70 = load float, ptr %25, align 4, !dbg !10
  %71 = getelementptr inbounds i8, ptr %24, i32 68, !dbg !10
  %72 = load float, ptr %71, align 4, !dbg !10
  %73 = fmul float %67, 0x3FC6A09E60000000, !dbg !22
  %74 = fmul float %69, 0x3FC6A09E60000000, !dbg !22
  %75 = fmul float %70, 0x3FC6A09E60000000, !dbg !22
  %76 = fmul float %72, 0x3FC6A09E60000000, !dbg !22
  %77 = load i64, ptr %23, align 8, !dbg !9
  %78 = getelementptr inbounds i8, ptr %23, i32 8, !dbg !9
  %79 = load i64, ptr %78, align 8, !dbg !9
  %80 = sitofp i64 %77 to float, !dbg !23
  %81 = sitofp i64 %79 to float, !dbg !23
  %82 = fsub float 1.000000e+00, %80, !dbg !24
  %83 = fsub float 1.000000e+00, %81, !dbg !24
  %84 = fmul float %82, 0xC7EFFFFFE0000000, !dbg !25
  %85 = fmul float %83, 0xC7EFFFFFE0000000, !dbg !25
  %86 = fadd float %73, %84, !dbg !26
  %87 = fadd float %74, %85, !dbg !26
  %88 = fadd float %75, %84, !dbg !26
  %89 = fadd float %76, %85, !dbg !26
  %90 = load float, ptr %21, align 4, !dbg !8
  %91 = getelementptr inbounds i8, ptr %21, i32 4, !dbg !8
  %92 = load float, ptr %91, align 4, !dbg !8
  %93 = load float, ptr %22, align 4, !dbg !8
  %94 = getelementptr inbounds i8, ptr %21, i32 68, !dbg !8
  %95 = load float, ptr %94, align 4, !dbg !8
  %96 = fadd float %90, %86, !dbg !27
  %97 = fadd float %92, %87, !dbg !27
  %98 = fadd float %88, %93, !dbg !27
  %99 = fadd float %89, %95, !dbg !27
  %100 = select i1 %30, float %98, float 0xFFF0000000000000, !dbg !28
  %101 = select i1 %30, float %99, float 0xFFF0000000000000, !dbg !28
  br label %102, !dbg !29

102:                                              ; preds = %52, %102
  %.pn827 = phi float [ %101, %52 ], [ %164, %102 ]
  %.pn1026 = phi float [ %100, %52 ], [ %163, %102 ]
  %.pn1225 = phi float [ %97, %52 ], [ %162, %102 ]
  %.pn1424 = phi float [ %96, %52 ], [ %161, %102 ]
  %103 = phi i32 [ 1, %52 ], [ %165, %102 ]
  %104 = shl nuw nsw i32 %103, 1, !dbg !7
  %105 = icmp ult i32 %103, 6, !dbg !32
  %106 = and i1 %30, %105, !dbg !33
  %107 = getelementptr float, ptr %24, i32 %104, !dbg !10
  %108 = load float, ptr %107, align 4, !dbg !10
  %109 = getelementptr i8, ptr %107, i32 4, !dbg !10
  %110 = load float, ptr %109, align 4, !dbg !10
  %111 = getelementptr i8, ptr %107, i32 64, !dbg !10
  %112 = load float, ptr %111, align 4, !dbg !10
  %113 = getelementptr i8, ptr %107, i32 68, !dbg !10
  %114 = load float, ptr %113, align 4, !dbg !10
  %115 = fmul float %108, 0x3FC6A09E60000000, !dbg !22
  %116 = fmul float %110, 0x3FC6A09E60000000, !dbg !22
  %117 = fmul float %112, 0x3FC6A09E60000000, !dbg !22
  %118 = fmul float %114, 0x3FC6A09E60000000, !dbg !22
  %119 = getelementptr i64, ptr %23, i32 %104, !dbg !9
  %120 = load i64, ptr %119, align 8, !dbg !9
  %121 = getelementptr i8, ptr %119, i32 8, !dbg !9
  %122 = load i64, ptr %121, align 8, !dbg !9
  %123 = sitofp i64 %120 to float, !dbg !23
  %124 = sitofp i64 %122 to float, !dbg !23
  %125 = fsub float 1.000000e+00, %123, !dbg !24
  %126 = fsub float 1.000000e+00, %124, !dbg !24
  %127 = fmul float %125, 0xC7EFFFFFE0000000, !dbg !25
  %128 = fmul float %126, 0xC7EFFFFFE0000000, !dbg !25
  %129 = fadd float %115, %127, !dbg !26
  %130 = fadd float %116, %128, !dbg !26
  %131 = fadd float %117, %127, !dbg !26
  %132 = fadd float %118, %128, !dbg !26
  %133 = getelementptr float, ptr %21, i32 %104, !dbg !8
  %134 = load float, ptr %133, align 4, !dbg !8
  %135 = getelementptr i8, ptr %133, i32 4, !dbg !8
  %136 = load float, ptr %135, align 4, !dbg !8
  %137 = getelementptr i8, ptr %133, i32 64, !dbg !8
  %138 = load float, ptr %137, align 4, !dbg !8
  %139 = getelementptr i8, ptr %133, i32 68, !dbg !8
  %140 = load float, ptr %139, align 4, !dbg !8
  %141 = fadd float %134, %129, !dbg !27
  %142 = fadd float %136, %130, !dbg !27
  %143 = fadd float %131, %138, !dbg !27
  %144 = fadd float %132, %140, !dbg !27
  %145 = select i1 %105, float %141, float 0xFFF0000000000000, !dbg !28
  %146 = select i1 %105, float %142, float 0xFFF0000000000000, !dbg !28
  %147 = select i1 %106, float %143, float 0xFFF0000000000000, !dbg !28
  %148 = select i1 %106, float %144, float 0xFFF0000000000000, !dbg !28
  %149 = fcmp ogt float %.pn1424, %145, !dbg !34
  %150 = fcmp ogt float %.pn1225, %146, !dbg !34
  %151 = fcmp ogt float %.pn1026, %147, !dbg !34
  %152 = fcmp ogt float %.pn827, %148, !dbg !34
  %153 = fcmp uno float %.pn1424, 0.000000e+00, !dbg !35
  %154 = fcmp uno float %.pn1225, 0.000000e+00, !dbg !35
  %155 = fcmp uno float %.pn1026, 0.000000e+00, !dbg !35
  %156 = fcmp uno float %.pn827, 0.000000e+00, !dbg !35
  %157 = or i1 %153, %149, !dbg !36
  %158 = or i1 %154, %150, !dbg !36
  %159 = or i1 %155, %151, !dbg !36
  %160 = or i1 %156, %152, !dbg !36
  %161 = select i1 %157, float %.pn1424, float %145, !dbg !37
  %162 = select i1 %158, float %.pn1225, float %146, !dbg !37
  %163 = select i1 %159, float %.pn1026, float %147, !dbg !37
  %164 = select i1 %160, float %.pn827, float %148, !dbg !37
  %165 = add nuw nsw i32 %103, 1, !dbg !29
  %exitcond41.not = icmp eq i32 %165, 8, !dbg !29
  br i1 %exitcond41.not, label %166, label %102, !dbg !29

166:                                              ; preds = %102
  %167 = call i32 @llvm.xpu.load_param(i32 2), !dbg !29
  %168 = fcmp ogt float %161, %162, !dbg !34
  %169 = fcmp uno float %161, 0.000000e+00, !dbg !35
  %170 = or i1 %169, %168, !dbg !36
  %171 = select i1 %170, float %161, float %162, !dbg !37
  %172 = fcmp ogt float %163, %164, !dbg !34
  %173 = fcmp uno float %163, 0.000000e+00, !dbg !35
  %174 = or i1 %173, %172, !dbg !36
  %175 = select i1 %174, float %163, float %164, !dbg !37
  %176 = fsub float %96, %171, !dbg !38
  %177 = fsub float %97, %171, !dbg !38
  %178 = fsub float %98, %175, !dbg !38
  %179 = fsub float %99, %175, !dbg !38
  %180 = call float @llvm.exp2.f32(float %176), !dbg !39
  %181 = call float @llvm.exp2.f32(float %177), !dbg !39
  %182 = call float @llvm.exp2.f32(float %178), !dbg !39
  %183 = call float @llvm.exp2.f32(float %179), !dbg !39
  %184 = select i1 %30, float %182, float 0.000000e+00, !dbg !40
  %185 = select i1 %30, float %183, float 0.000000e+00, !dbg !40
  br label %186, !dbg !41

186:                                              ; preds = %166, %186
  %.pn1631 = phi float [ %185, %166 ], [ %244, %186 ]
  %.pn1830 = phi float [ %184, %166 ], [ %243, %186 ]
  %.pn2029 = phi float [ %181, %166 ], [ %242, %186 ]
  %.pn2228 = phi float [ %180, %166 ], [ %241, %186 ]
  %187 = phi i32 [ 1, %166 ], [ %245, %186 ]
  %188 = shl nuw nsw i32 %187, 1, !dbg !7
  %189 = icmp ult i32 %187, 6, !dbg !32
  %190 = and i1 %30, %189, !dbg !33
  %191 = getelementptr float, ptr %24, i32 %188, !dbg !10
  %192 = load float, ptr %191, align 4, !dbg !10
  %193 = getelementptr i8, ptr %191, i32 4, !dbg !10
  %194 = load float, ptr %193, align 4, !dbg !10
  %195 = getelementptr i8, ptr %191, i32 64, !dbg !10
  %196 = load float, ptr %195, align 4, !dbg !10
  %197 = getelementptr i8, ptr %191, i32 68, !dbg !10
  %198 = load float, ptr %197, align 4, !dbg !10
  %199 = fmul float %192, 0x3FC6A09E60000000, !dbg !22
  %200 = fmul float %194, 0x3FC6A09E60000000, !dbg !22
  %201 = fmul float %196, 0x3FC6A09E60000000, !dbg !22
  %202 = fmul float %198, 0x3FC6A09E60000000, !dbg !22
  %203 = getelementptr i64, ptr %23, i32 %188, !dbg !9
  %204 = load i64, ptr %203, align 8, !dbg !9
  %205 = getelementptr i8, ptr %203, i32 8, !dbg !9
  %206 = load i64, ptr %205, align 8, !dbg !9
  %207 = sitofp i64 %204 to float, !dbg !23
  %208 = sitofp i64 %206 to float, !dbg !23
  %209 = fsub float 1.000000e+00, %207, !dbg !24
  %210 = fsub float 1.000000e+00, %208, !dbg !24
  %211 = fmul float %209, 0xC7EFFFFFE0000000, !dbg !25
  %212 = fmul float %210, 0xC7EFFFFFE0000000, !dbg !25
  %213 = fadd float %199, %211, !dbg !26
  %214 = fadd float %200, %212, !dbg !26
  %215 = fadd float %201, %211, !dbg !26
  %216 = fadd float %202, %212, !dbg !26
  %217 = getelementptr float, ptr %21, i32 %188, !dbg !8
  %218 = load float, ptr %217, align 4, !dbg !8
  %219 = getelementptr i8, ptr %217, i32 4, !dbg !8
  %220 = load float, ptr %219, align 4, !dbg !8
  %221 = getelementptr i8, ptr %217, i32 64, !dbg !8
  %222 = load float, ptr %221, align 4, !dbg !8
  %223 = getelementptr i8, ptr %217, i32 68, !dbg !8
  %224 = load float, ptr %223, align 4, !dbg !8
  %225 = fadd float %218, %213, !dbg !27
  %226 = fadd float %220, %214, !dbg !27
  %227 = fadd float %215, %222, !dbg !27
  %228 = fadd float %216, %224, !dbg !27
  %229 = fsub float %225, %171, !dbg !38
  %230 = fsub float %226, %171, !dbg !38
  %231 = fsub float %227, %175, !dbg !38
  %232 = fsub float %228, %175, !dbg !38
  %233 = call float @llvm.exp2.f32(float %229), !dbg !39
  %234 = call float @llvm.exp2.f32(float %230), !dbg !39
  %235 = call float @llvm.exp2.f32(float %231), !dbg !39
  %236 = call float @llvm.exp2.f32(float %232), !dbg !39
  %237 = select i1 %189, float %233, float 0.000000e+00, !dbg !40
  %238 = select i1 %189, float %234, float 0.000000e+00, !dbg !40
  %239 = select i1 %190, float %235, float 0.000000e+00, !dbg !40
  %240 = select i1 %190, float %236, float 0.000000e+00, !dbg !40
  %241 = fadd float %.pn2228, %237, !dbg !45
  %242 = fadd float %.pn2029, %238, !dbg !45
  %243 = fadd float %.pn1830, %239, !dbg !45
  %244 = fadd float %.pn1631, %240, !dbg !45
  %245 = add nuw nsw i32 %187, 1, !dbg !41
  %exitcond42.not = icmp eq i32 %245, 8, !dbg !41
  br i1 %exitcond42.not, label %246, label %186, !dbg !41

246:                                              ; preds = %186
  %247 = fadd float %241, %242, !dbg !45
  %248 = fadd float %243, %244, !dbg !45
  br label %249, !dbg !46

249:                                              ; preds = %246, %249
  %250 = phi i32 [ 0, %246 ], [ %302, %249 ]
  %251 = shl nuw nsw i32 %250, 1, !dbg !10
  %252 = getelementptr float, ptr %24, i32 %251, !dbg !10
  %253 = load float, ptr %252, align 4, !dbg !10
  %254 = getelementptr i8, ptr %252, i32 4, !dbg !10
  %255 = load float, ptr %254, align 4, !dbg !10
  %256 = getelementptr i8, ptr %252, i32 64, !dbg !10
  %257 = load float, ptr %256, align 4, !dbg !10
  %258 = getelementptr i8, ptr %252, i32 68, !dbg !10
  %259 = load float, ptr %258, align 4, !dbg !10
  %260 = fmul float %253, 0x3FC6A09E60000000, !dbg !22
  %261 = fmul float %255, 0x3FC6A09E60000000, !dbg !22
  %262 = fmul float %257, 0x3FC6A09E60000000, !dbg !22
  %263 = fmul float %259, 0x3FC6A09E60000000, !dbg !22
  %264 = getelementptr i64, ptr %23, i32 %251, !dbg !9
  %265 = load i64, ptr %264, align 8, !dbg !9
  %266 = getelementptr i8, ptr %264, i32 8, !dbg !9
  %267 = load i64, ptr %266, align 8, !dbg !9
  %268 = sitofp i64 %265 to float, !dbg !23
  %269 = sitofp i64 %267 to float, !dbg !23
  %270 = fsub float 1.000000e+00, %268, !dbg !24
  %271 = fsub float 1.000000e+00, %269, !dbg !24
  %272 = fmul float %270, 0xC7EFFFFFE0000000, !dbg !25
  %273 = fmul float %271, 0xC7EFFFFFE0000000, !dbg !25
  %274 = fadd float %260, %272, !dbg !26
  %275 = fadd float %261, %273, !dbg !26
  %276 = fadd float %262, %272, !dbg !26
  %277 = fadd float %263, %273, !dbg !26
  %278 = getelementptr float, ptr %21, i32 %251, !dbg !8
  %279 = load float, ptr %278, align 4, !dbg !8
  %280 = getelementptr i8, ptr %278, i32 4, !dbg !8
  %281 = load float, ptr %280, align 4, !dbg !8
  %282 = getelementptr i8, ptr %278, i32 64, !dbg !8
  %283 = load float, ptr %282, align 4, !dbg !8
  %284 = getelementptr i8, ptr %278, i32 68, !dbg !8
  %285 = load float, ptr %284, align 4, !dbg !8
  %286 = fadd float %279, %274, !dbg !27
  %287 = fadd float %281, %275, !dbg !27
  %288 = fadd float %276, %283, !dbg !27
  %289 = fadd float %277, %285, !dbg !27
  %290 = fsub float %286, %171, !dbg !38
  %291 = fsub float %287, %171, !dbg !38
  %292 = fsub float %288, %175, !dbg !38
  %293 = fsub float %289, %175, !dbg !38
  %294 = call float @llvm.exp2.f32(float %290), !dbg !39
  %295 = call float @llvm.exp2.f32(float %291), !dbg !39
  %296 = call float @llvm.exp2.f32(float %292), !dbg !39
  %297 = call float @llvm.exp2.f32(float %293), !dbg !39
  %298 = fdiv float %294, %247, !dbg !47
  %299 = fdiv float %295, %247, !dbg !47
  %300 = fdiv float %296, %248, !dbg !47
  %301 = fdiv float %297, %248, !dbg !47
  store float %298, ptr %278, align 4, !dbg !46
  store float %299, ptr %280, align 4, !dbg !46
  store float %300, ptr %282, align 4, !dbg !46
  store float %301, ptr %284, align 4, !dbg !46
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !46
  %302 = add nuw nsw i32 %250, 1, !dbg !46
  %exitcond43.not = icmp eq i32 %302, 8, !dbg !46
  br i1 %exitcond43.not, label %303, label %249, !dbg !46

303:                                              ; preds = %249
  %304 = add i32 %36, 12, !dbg !48
  %305 = sext i32 %304 to i64, !dbg !15
  %306 = getelementptr float, ptr addrspace(1) %0, i64 %305, !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %39, ptr nonnull %21, i32 0, i32 48), !dbg !46
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %306, ptr nonnull %22, i32 0, i32 48), !dbg !46
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !46
  br label %307

307:                                              ; preds = %303, %17
  %308 = add i32 %18, %10
  %309 = icmp slt i32 %308, %12
  br i1 %309, label %17, label %._crit_edge

._crit_edge:                                      ; preds = %307, %8
  ret void, !dbg !49
}

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.load_param(i32) #1

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.core_id() #1

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #2

; Function Attrs: nounwind
declare void @llvm.xpu.mfence.v2(i32) #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.exp2.f32(float) #4

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #2

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind memory(argmem: readwrite) }
attributes #3 = { nounwind }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-yqy_0r82")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @triton_unk__1, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_unk__1", linkageName: "triton_unk__1", scope: !1, file: !1, line: 72, type: !5, scopeLine: 72, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 81, column: 28, scope: !4)
!8 = !DILocation(line: 92, column: 62, scope: !4)
!9 = !DILocation(line: 91, column: 37, scope: !4)
!10 = !DILocation(line: 90, column: 49, scope: !4)
!11 = !DILocation(line: 78, column: 33, scope: !4)
!12 = !DILocation(line: 79, column: 23, scope: !4)
!13 = !DILocation(line: 80, column: 21, scope: !4)
!14 = !DILocation(line: 90, column: 44, scope: !4)
!15 = !DILocation(line: 90, column: 34, scope: !4)
!16 = !DILocation(line: 88, column: 19, scope: !4)
!17 = !DILocation(line: 89, column: 19, scope: !4)
!18 = !DILocation(line: 92, column: 43, scope: !4)
!19 = !DILocation(line: 92, column: 57, scope: !4)
!20 = !DILocation(line: 92, column: 48, scope: !4)
!21 = !DILocation(line: 92, column: 31, scope: !4)
!22 = !DILocation(line: 94, column: 18, scope: !4)
!23 = !DILocation(line: 95, column: 19, scope: !4)
!24 = !DILocation(line: 97, column: 18, scope: !4)
!25 = !DILocation(line: 99, column: 18, scope: !4)
!26 = !DILocation(line: 100, column: 18, scope: !4)
!27 = !DILocation(line: 101, column: 19, scope: !4)
!28 = !DILocation(line: 104, column: 45, scope: !4)
!29 = !DILocation(line: 26, column: 29, scope: !30, inlinedAt: !31)
!30 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!31 = !DILocation(line: 105, column: 39, scope: !30)
!32 = !DILocation(line: 83, column: 25, scope: !4)
!33 = !DILocation(line: 90, column: 59, scope: !4)
!34 = !DILocation(line: 19, column: 15, scope: !30, inlinedAt: !29)
!35 = !DILocation(line: 21, column: 21, scope: !30, inlinedAt: !29)
!36 = !DILocation(line: 21, column: 16, scope: !30, inlinedAt: !29)
!37 = !DILocation(line: 22, column: 29, scope: !30, inlinedAt: !29)
!38 = !DILocation(line: 106, column: 20, scope: !4)
!39 = !DILocation(line: 107, column: 26, scope: !4)
!40 = !DILocation(line: 109, column: 45, scope: !4)
!41 = !DILocation(line: 296, column: 36, scope: !42, inlinedAt: !44)
!42 = distinct !DILexicalBlockFile(scope: !4, file: !43, discriminator: 0)
!43 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!44 = !DILocation(line: 110, column: 26, scope: !30)
!45 = !DILocation(line: 263, column: 15, scope: !42, inlinedAt: !41)
!46 = !DILocation(line: 114, column: 50, scope: !4)
!47 = !DILocation(line: 113, column: 21, scope: !4)
!48 = !DILocation(line: 90, column: 41, scope: !4)
!49 = !DILocation(line: 114, column: 4, scope: !4)
