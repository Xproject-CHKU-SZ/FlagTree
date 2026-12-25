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

17:                                               ; preds = %.lr.ph, %305
  %18 = phi i32 [ %9, %.lr.ph ], [ %306, %305 ]
  %19 = sdiv i32 %18, %7
  %20 = sdiv i32 %19, %6
  %21 = alloca [32 x float], align 4, !dbg !8
  %22 = getelementptr inbounds i8, ptr %21, i32 64, !dbg !8
  %23 = alloca [16 x i64], align 8, !dbg !9
  %24 = alloca [32 x float], align 4, !dbg !10
  %25 = getelementptr inbounds i8, ptr %24, i32 64, !dbg !10
  %26 = shl i32 %20, 7, !dbg !11
  %27 = add i32 %26, %15, !dbg !12
  %28 = add i32 %16, %26, !dbg !12
  %29 = icmp slt i32 %27, 144, !dbg !13
  %30 = icmp slt i32 %28, 144, !dbg !13
  br i1 %29, label %.preheader, label %305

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
  %37 = add i32 %36, 12, !dbg !15
  %38 = sext i32 %36 to i64, !dbg !16
  %39 = getelementptr float, ptr addrspace(1) %0, i64 %38, !dbg !16
  %40 = sext i32 %37 to i64, !dbg !16
  %41 = getelementptr float, ptr addrspace(1) %0, i64 %40, !dbg !16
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
  %53 = srem i32 %27, 12, !dbg !17
  %54 = sdiv i32 %27, 12, !dbg !18
  %55 = shl nsw i32 %53, 13, !dbg !19
  %56 = or disjoint i32 %55, 12, !dbg !20
  %57 = shl i32 %54, 26, !dbg !21
  %58 = add i32 %55, %57, !dbg !22
  %59 = add i32 %56, %57, !dbg !22
  %60 = sext i32 %58 to i64, !dbg !23
  %61 = getelementptr float, ptr addrspace(1) %2, i64 %60, !dbg !23
  %62 = sext i32 %59 to i64, !dbg !23
  %63 = getelementptr float, ptr addrspace(1) %2, i64 %62, !dbg !23
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %21, ptr addrspace(1) %61, i32 0, i32 48), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %22, ptr addrspace(1) %63, i32 0, i32 48), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %64 = load float, ptr %24, align 4, !dbg !10
  %65 = getelementptr inbounds i8, ptr %24, i32 4, !dbg !10
  %66 = load float, ptr %65, align 4, !dbg !10
  %67 = load float, ptr %25, align 4, !dbg !10
  %68 = getelementptr inbounds i8, ptr %24, i32 68, !dbg !10
  %69 = load float, ptr %68, align 4, !dbg !10
  %70 = fmul float %64, 0x3FC6A09E60000000, !dbg !24
  %71 = fmul float %66, 0x3FC6A09E60000000, !dbg !24
  %72 = fmul float %67, 0x3FC6A09E60000000, !dbg !24
  %73 = fmul float %69, 0x3FC6A09E60000000, !dbg !24
  %74 = load i64, ptr %23, align 8, !dbg !9
  %75 = getelementptr inbounds i8, ptr %23, i32 8, !dbg !9
  %76 = load i64, ptr %75, align 8, !dbg !9
  %77 = sitofp i64 %74 to float, !dbg !25
  %78 = sitofp i64 %76 to float, !dbg !25
  %79 = fsub float 1.000000e+00, %77, !dbg !26
  %80 = fsub float 1.000000e+00, %78, !dbg !26
  %81 = fmul float %79, 0xC7EFFFFFE0000000, !dbg !27
  %82 = fmul float %80, 0xC7EFFFFFE0000000, !dbg !27
  %83 = fadd float %70, %81, !dbg !28
  %84 = fadd float %71, %82, !dbg !28
  %85 = fadd float %72, %81, !dbg !28
  %86 = fadd float %73, %82, !dbg !28
  %87 = load float, ptr %21, align 4, !dbg !8
  %88 = getelementptr inbounds i8, ptr %21, i32 4, !dbg !8
  %89 = load float, ptr %88, align 4, !dbg !8
  %90 = load float, ptr %22, align 4, !dbg !8
  %91 = getelementptr inbounds i8, ptr %21, i32 68, !dbg !8
  %92 = load float, ptr %91, align 4, !dbg !8
  %93 = fadd float %87, %83, !dbg !29
  %94 = fadd float %89, %84, !dbg !29
  %95 = fadd float %85, %90, !dbg !29
  %96 = fadd float %86, %92, !dbg !29
  %97 = select i1 %30, float %95, float 0xFFF0000000000000, !dbg !30
  %98 = select i1 %30, float %96, float 0xFFF0000000000000, !dbg !30
  br label %99, !dbg !31

99:                                               ; preds = %52, %99
  %.pn827 = phi float [ %98, %52 ], [ %161, %99 ]
  %.pn1026 = phi float [ %97, %52 ], [ %160, %99 ]
  %.pn1225 = phi float [ %94, %52 ], [ %159, %99 ]
  %.pn1424 = phi float [ %93, %52 ], [ %158, %99 ]
  %100 = phi i32 [ 1, %52 ], [ %162, %99 ]
  %101 = shl nuw nsw i32 %100, 1, !dbg !7
  %102 = icmp ult i32 %100, 6, !dbg !34
  %103 = and i1 %30, %102, !dbg !35
  %104 = getelementptr float, ptr %24, i32 %101, !dbg !10
  %105 = load float, ptr %104, align 4, !dbg !10
  %106 = getelementptr i8, ptr %104, i32 4, !dbg !10
  %107 = load float, ptr %106, align 4, !dbg !10
  %108 = getelementptr i8, ptr %104, i32 64, !dbg !10
  %109 = load float, ptr %108, align 4, !dbg !10
  %110 = getelementptr i8, ptr %104, i32 68, !dbg !10
  %111 = load float, ptr %110, align 4, !dbg !10
  %112 = fmul float %105, 0x3FC6A09E60000000, !dbg !24
  %113 = fmul float %107, 0x3FC6A09E60000000, !dbg !24
  %114 = fmul float %109, 0x3FC6A09E60000000, !dbg !24
  %115 = fmul float %111, 0x3FC6A09E60000000, !dbg !24
  %116 = getelementptr i64, ptr %23, i32 %101, !dbg !9
  %117 = load i64, ptr %116, align 8, !dbg !9
  %118 = getelementptr i8, ptr %116, i32 8, !dbg !9
  %119 = load i64, ptr %118, align 8, !dbg !9
  %120 = sitofp i64 %117 to float, !dbg !25
  %121 = sitofp i64 %119 to float, !dbg !25
  %122 = fsub float 1.000000e+00, %120, !dbg !26
  %123 = fsub float 1.000000e+00, %121, !dbg !26
  %124 = fmul float %122, 0xC7EFFFFFE0000000, !dbg !27
  %125 = fmul float %123, 0xC7EFFFFFE0000000, !dbg !27
  %126 = fadd float %112, %124, !dbg !28
  %127 = fadd float %113, %125, !dbg !28
  %128 = fadd float %114, %124, !dbg !28
  %129 = fadd float %115, %125, !dbg !28
  %130 = getelementptr float, ptr %21, i32 %101, !dbg !8
  %131 = load float, ptr %130, align 4, !dbg !8
  %132 = getelementptr i8, ptr %130, i32 4, !dbg !8
  %133 = load float, ptr %132, align 4, !dbg !8
  %134 = getelementptr i8, ptr %130, i32 64, !dbg !8
  %135 = load float, ptr %134, align 4, !dbg !8
  %136 = getelementptr i8, ptr %130, i32 68, !dbg !8
  %137 = load float, ptr %136, align 4, !dbg !8
  %138 = fadd float %131, %126, !dbg !29
  %139 = fadd float %133, %127, !dbg !29
  %140 = fadd float %128, %135, !dbg !29
  %141 = fadd float %129, %137, !dbg !29
  %142 = select i1 %102, float %138, float 0xFFF0000000000000, !dbg !30
  %143 = select i1 %102, float %139, float 0xFFF0000000000000, !dbg !30
  %144 = select i1 %103, float %140, float 0xFFF0000000000000, !dbg !30
  %145 = select i1 %103, float %141, float 0xFFF0000000000000, !dbg !30
  %146 = fcmp ogt float %.pn1424, %142, !dbg !36
  %147 = fcmp ogt float %.pn1225, %143, !dbg !36
  %148 = fcmp ogt float %.pn1026, %144, !dbg !36
  %149 = fcmp ogt float %.pn827, %145, !dbg !36
  %150 = fcmp uno float %.pn1424, 0.000000e+00, !dbg !37
  %151 = fcmp uno float %.pn1225, 0.000000e+00, !dbg !37
  %152 = fcmp uno float %.pn1026, 0.000000e+00, !dbg !37
  %153 = fcmp uno float %.pn827, 0.000000e+00, !dbg !37
  %154 = or i1 %150, %146, !dbg !38
  %155 = or i1 %151, %147, !dbg !38
  %156 = or i1 %152, %148, !dbg !38
  %157 = or i1 %153, %149, !dbg !38
  %158 = select i1 %154, float %.pn1424, float %142, !dbg !39
  %159 = select i1 %155, float %.pn1225, float %143, !dbg !39
  %160 = select i1 %156, float %.pn1026, float %144, !dbg !39
  %161 = select i1 %157, float %.pn827, float %145, !dbg !39
  %162 = add nuw nsw i32 %100, 1, !dbg !31
  %exitcond41.not = icmp eq i32 %162, 8, !dbg !31
  br i1 %exitcond41.not, label %163, label %99, !dbg !31

163:                                              ; preds = %99
  %164 = call i32 @llvm.xpu.load_param(i32 2), !dbg !31
  %165 = fcmp ogt float %158, %159, !dbg !36
  %166 = fcmp uno float %158, 0.000000e+00, !dbg !37
  %167 = or i1 %166, %165, !dbg !38
  %168 = select i1 %167, float %158, float %159, !dbg !39
  %169 = fcmp ogt float %160, %161, !dbg !36
  %170 = fcmp uno float %160, 0.000000e+00, !dbg !37
  %171 = or i1 %170, %169, !dbg !38
  %172 = select i1 %171, float %160, float %161, !dbg !39
  %173 = fsub float %93, %168, !dbg !40
  %174 = fsub float %94, %168, !dbg !40
  %175 = fsub float %95, %172, !dbg !40
  %176 = fsub float %96, %172, !dbg !40
  %177 = call float @llvm.exp2.f32(float %173), !dbg !41
  %178 = call float @llvm.exp2.f32(float %174), !dbg !41
  %179 = call float @llvm.exp2.f32(float %175), !dbg !41
  %180 = call float @llvm.exp2.f32(float %176), !dbg !41
  %181 = select i1 %30, float %179, float 0.000000e+00, !dbg !42
  %182 = select i1 %30, float %180, float 0.000000e+00, !dbg !42
  br label %183, !dbg !43

183:                                              ; preds = %163, %183
  %.pn1631 = phi float [ %182, %163 ], [ %241, %183 ]
  %.pn1830 = phi float [ %181, %163 ], [ %240, %183 ]
  %.pn2029 = phi float [ %178, %163 ], [ %239, %183 ]
  %.pn2228 = phi float [ %177, %163 ], [ %238, %183 ]
  %184 = phi i32 [ 1, %163 ], [ %242, %183 ]
  %185 = shl nuw nsw i32 %184, 1, !dbg !7
  %186 = icmp ult i32 %184, 6, !dbg !34
  %187 = and i1 %30, %186, !dbg !35
  %188 = getelementptr float, ptr %24, i32 %185, !dbg !10
  %189 = load float, ptr %188, align 4, !dbg !10
  %190 = getelementptr i8, ptr %188, i32 4, !dbg !10
  %191 = load float, ptr %190, align 4, !dbg !10
  %192 = getelementptr i8, ptr %188, i32 64, !dbg !10
  %193 = load float, ptr %192, align 4, !dbg !10
  %194 = getelementptr i8, ptr %188, i32 68, !dbg !10
  %195 = load float, ptr %194, align 4, !dbg !10
  %196 = fmul float %189, 0x3FC6A09E60000000, !dbg !24
  %197 = fmul float %191, 0x3FC6A09E60000000, !dbg !24
  %198 = fmul float %193, 0x3FC6A09E60000000, !dbg !24
  %199 = fmul float %195, 0x3FC6A09E60000000, !dbg !24
  %200 = getelementptr i64, ptr %23, i32 %185, !dbg !9
  %201 = load i64, ptr %200, align 8, !dbg !9
  %202 = getelementptr i8, ptr %200, i32 8, !dbg !9
  %203 = load i64, ptr %202, align 8, !dbg !9
  %204 = sitofp i64 %201 to float, !dbg !25
  %205 = sitofp i64 %203 to float, !dbg !25
  %206 = fsub float 1.000000e+00, %204, !dbg !26
  %207 = fsub float 1.000000e+00, %205, !dbg !26
  %208 = fmul float %206, 0xC7EFFFFFE0000000, !dbg !27
  %209 = fmul float %207, 0xC7EFFFFFE0000000, !dbg !27
  %210 = fadd float %196, %208, !dbg !28
  %211 = fadd float %197, %209, !dbg !28
  %212 = fadd float %198, %208, !dbg !28
  %213 = fadd float %199, %209, !dbg !28
  %214 = getelementptr float, ptr %21, i32 %185, !dbg !8
  %215 = load float, ptr %214, align 4, !dbg !8
  %216 = getelementptr i8, ptr %214, i32 4, !dbg !8
  %217 = load float, ptr %216, align 4, !dbg !8
  %218 = getelementptr i8, ptr %214, i32 64, !dbg !8
  %219 = load float, ptr %218, align 4, !dbg !8
  %220 = getelementptr i8, ptr %214, i32 68, !dbg !8
  %221 = load float, ptr %220, align 4, !dbg !8
  %222 = fadd float %215, %210, !dbg !29
  %223 = fadd float %217, %211, !dbg !29
  %224 = fadd float %212, %219, !dbg !29
  %225 = fadd float %213, %221, !dbg !29
  %226 = fsub float %222, %168, !dbg !40
  %227 = fsub float %223, %168, !dbg !40
  %228 = fsub float %224, %172, !dbg !40
  %229 = fsub float %225, %172, !dbg !40
  %230 = call float @llvm.exp2.f32(float %226), !dbg !41
  %231 = call float @llvm.exp2.f32(float %227), !dbg !41
  %232 = call float @llvm.exp2.f32(float %228), !dbg !41
  %233 = call float @llvm.exp2.f32(float %229), !dbg !41
  %234 = select i1 %186, float %230, float 0.000000e+00, !dbg !42
  %235 = select i1 %186, float %231, float 0.000000e+00, !dbg !42
  %236 = select i1 %187, float %232, float 0.000000e+00, !dbg !42
  %237 = select i1 %187, float %233, float 0.000000e+00, !dbg !42
  %238 = fadd float %.pn2228, %234, !dbg !47
  %239 = fadd float %.pn2029, %235, !dbg !47
  %240 = fadd float %.pn1830, %236, !dbg !47
  %241 = fadd float %.pn1631, %237, !dbg !47
  %242 = add nuw nsw i32 %184, 1, !dbg !43
  %exitcond42.not = icmp eq i32 %242, 8, !dbg !43
  br i1 %exitcond42.not, label %243, label %183, !dbg !43

243:                                              ; preds = %183
  %244 = fadd float %238, %239, !dbg !47
  %245 = fadd float %240, %241, !dbg !47
  br label %246, !dbg !48

246:                                              ; preds = %243, %246
  %247 = phi i32 [ 0, %243 ], [ %303, %246 ]
  %248 = shl nuw nsw i32 %247, 1, !dbg !10
  %249 = getelementptr float, ptr %24, i32 %248, !dbg !10
  %250 = load float, ptr %249, align 4, !dbg !10
  %251 = getelementptr i8, ptr %249, i32 4, !dbg !10
  %252 = load float, ptr %251, align 4, !dbg !10
  %253 = getelementptr i8, ptr %249, i32 64, !dbg !10
  %254 = load float, ptr %253, align 4, !dbg !10
  %255 = getelementptr i8, ptr %249, i32 68, !dbg !10
  %256 = load float, ptr %255, align 4, !dbg !10
  %257 = fmul float %250, 0x3FC6A09E60000000, !dbg !24
  %258 = fmul float %252, 0x3FC6A09E60000000, !dbg !24
  %259 = fmul float %254, 0x3FC6A09E60000000, !dbg !24
  %260 = fmul float %256, 0x3FC6A09E60000000, !dbg !24
  %261 = getelementptr i64, ptr %23, i32 %248, !dbg !9
  %262 = load i64, ptr %261, align 8, !dbg !9
  %263 = getelementptr i8, ptr %261, i32 8, !dbg !9
  %264 = load i64, ptr %263, align 8, !dbg !9
  %265 = sitofp i64 %262 to float, !dbg !25
  %266 = sitofp i64 %264 to float, !dbg !25
  %267 = fsub float 1.000000e+00, %265, !dbg !26
  %268 = fsub float 1.000000e+00, %266, !dbg !26
  %269 = fmul float %267, 0xC7EFFFFFE0000000, !dbg !27
  %270 = fmul float %268, 0xC7EFFFFFE0000000, !dbg !27
  %271 = fadd float %257, %269, !dbg !28
  %272 = fadd float %258, %270, !dbg !28
  %273 = fadd float %259, %269, !dbg !28
  %274 = fadd float %260, %270, !dbg !28
  %275 = getelementptr float, ptr %21, i32 %248, !dbg !8
  %276 = load float, ptr %275, align 4, !dbg !8
  %277 = getelementptr i8, ptr %275, i32 4, !dbg !8
  %278 = load float, ptr %277, align 4, !dbg !8
  %279 = getelementptr i8, ptr %275, i32 64, !dbg !8
  %280 = load float, ptr %279, align 4, !dbg !8
  %281 = getelementptr i8, ptr %275, i32 68, !dbg !8
  %282 = load float, ptr %281, align 4, !dbg !8
  %283 = fadd float %276, %271, !dbg !29
  %284 = fadd float %278, %272, !dbg !29
  %285 = fadd float %273, %280, !dbg !29
  %286 = fadd float %274, %282, !dbg !29
  %287 = fsub float %283, %168, !dbg !40
  %288 = fsub float %284, %168, !dbg !40
  %289 = fsub float %285, %172, !dbg !40
  %290 = fsub float %286, %172, !dbg !40
  %291 = call float @llvm.exp2.f32(float %287), !dbg !41
  %292 = call float @llvm.exp2.f32(float %288), !dbg !41
  %293 = call float @llvm.exp2.f32(float %289), !dbg !41
  %294 = call float @llvm.exp2.f32(float %290), !dbg !41
  %295 = fdiv float %291, %244, !dbg !49
  %296 = fdiv float %292, %244, !dbg !49
  %297 = fdiv float %293, %245, !dbg !49
  %298 = fdiv float %294, %245, !dbg !49
  %299 = getelementptr float, ptr %21, i32 %247, !dbg !48
  store float %295, ptr %299, align 4, !dbg !48
  %300 = getelementptr i8, ptr %299, i32 64, !dbg !48
  store float %296, ptr %300, align 4, !dbg !48
  %301 = getelementptr i8, ptr %299, i32 128, !dbg !48
  store float %297, ptr %301, align 4, !dbg !48
  %302 = getelementptr i8, ptr %299, i32 192, !dbg !48
  store float %298, ptr %302, align 4, !dbg !48
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !48
  %303 = add nuw nsw i32 %247, 1, !dbg !48
  %exitcond43.not = icmp eq i32 %303, 8, !dbg !48
  br i1 %exitcond43.not, label %304, label %246, !dbg !48

304:                                              ; preds = %246
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %39, ptr nonnull %21, i32 0, i32 48), !dbg !48
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %41, ptr nonnull %22, i32 0, i32 48), !dbg !48
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !48
  br label %305

305:                                              ; preds = %304, %17
  %306 = add i32 %18, %10
  %307 = icmp slt i32 %306, %12
  br i1 %307, label %17, label %._crit_edge

._crit_edge:                                      ; preds = %305, %8
  ret void, !dbg !50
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
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-qhinlz6v")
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
!15 = !DILocation(line: 90, column: 41, scope: !4)
!16 = !DILocation(line: 90, column: 34, scope: !4)
!17 = !DILocation(line: 88, column: 19, scope: !4)
!18 = !DILocation(line: 89, column: 19, scope: !4)
!19 = !DILocation(line: 92, column: 43, scope: !4)
!20 = !DILocation(line: 92, column: 38, scope: !4)
!21 = !DILocation(line: 92, column: 57, scope: !4)
!22 = !DILocation(line: 92, column: 48, scope: !4)
!23 = !DILocation(line: 92, column: 31, scope: !4)
!24 = !DILocation(line: 94, column: 18, scope: !4)
!25 = !DILocation(line: 95, column: 19, scope: !4)
!26 = !DILocation(line: 97, column: 18, scope: !4)
!27 = !DILocation(line: 99, column: 18, scope: !4)
!28 = !DILocation(line: 100, column: 18, scope: !4)
!29 = !DILocation(line: 101, column: 19, scope: !4)
!30 = !DILocation(line: 104, column: 45, scope: !4)
!31 = !DILocation(line: 26, column: 29, scope: !32, inlinedAt: !33)
!32 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!33 = !DILocation(line: 105, column: 39, scope: !32)
!34 = !DILocation(line: 83, column: 25, scope: !4)
!35 = !DILocation(line: 90, column: 59, scope: !4)
!36 = !DILocation(line: 19, column: 15, scope: !32, inlinedAt: !31)
!37 = !DILocation(line: 21, column: 21, scope: !32, inlinedAt: !31)
!38 = !DILocation(line: 21, column: 16, scope: !32, inlinedAt: !31)
!39 = !DILocation(line: 22, column: 29, scope: !32, inlinedAt: !31)
!40 = !DILocation(line: 106, column: 20, scope: !4)
!41 = !DILocation(line: 107, column: 26, scope: !4)
!42 = !DILocation(line: 109, column: 45, scope: !4)
!43 = !DILocation(line: 296, column: 36, scope: !44, inlinedAt: !46)
!44 = distinct !DILexicalBlockFile(scope: !4, file: !45, discriminator: 0)
!45 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-qhinlz6v/site/triton/language")
!46 = !DILocation(line: 110, column: 26, scope: !32)
!47 = !DILocation(line: 263, column: 15, scope: !44, inlinedAt: !43)
!48 = !DILocation(line: 114, column: 50, scope: !4)
!49 = !DILocation(line: 113, column: 21, scope: !4)
!50 = !DILocation(line: 114, column: 4, scope: !4)
