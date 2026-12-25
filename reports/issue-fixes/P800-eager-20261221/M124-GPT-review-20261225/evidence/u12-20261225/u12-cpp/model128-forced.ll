; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_per__0(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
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

17:                                               ; preds = %.lr.ph, %283
  %18 = phi i32 [ %9, %.lr.ph ], [ %284, %283 ]
  %19 = sdiv i32 %18, %7
  %20 = sdiv i32 %19, %6
  %21 = alloca [32 x float], align 4, !dbg !8
  %22 = getelementptr inbounds i8, ptr %21, i32 64, !dbg !8
  %23 = alloca [16 x float], align 4, !dbg !9
  %24 = alloca [32 x float], align 4, !dbg !10
  %25 = getelementptr inbounds i8, ptr %24, i32 64, !dbg !10
  %26 = shl i32 %20, 7, !dbg !11
  %27 = add i32 %26, %15, !dbg !12
  %28 = add i32 %26, %16, !dbg !12
  %29 = icmp slt i32 %27, 144, !dbg !13
  %30 = icmp slt i32 %28, 144, !dbg !13
  br i1 %29, label %.preheader, label %283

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
  %44 = getelementptr float, ptr %23, i32 %43, !dbg !9
  store float 0.000000e+00, ptr %44, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %45 = add nuw nsw i32 %43, 1, !dbg !9
  %exitcond39.not = icmp eq i32 %45, 16, !dbg !9
  br i1 %exitcond39.not, label %46, label %42, !dbg !9

46:                                               ; preds = %42
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %1, i32 0, i32 48), !dbg !9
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
  %77 = load float, ptr %23, align 4, !dbg !9
  %78 = getelementptr inbounds i8, ptr %23, i32 4, !dbg !9
  %79 = load float, ptr %78, align 4, !dbg !9
  %80 = fadd float %73, %77, !dbg !23
  %81 = fadd float %74, %79, !dbg !23
  %82 = fadd float %75, %77, !dbg !23
  %83 = fadd float %76, %79, !dbg !23
  %84 = load float, ptr %21, align 4, !dbg !8
  %85 = getelementptr inbounds i8, ptr %21, i32 4, !dbg !8
  %86 = load float, ptr %85, align 4, !dbg !8
  %87 = load float, ptr %22, align 4, !dbg !8
  %88 = getelementptr inbounds i8, ptr %21, i32 68, !dbg !8
  %89 = load float, ptr %88, align 4, !dbg !8
  %90 = fadd float %80, %84, !dbg !24
  %91 = fadd float %81, %86, !dbg !24
  %92 = fadd float %82, %87, !dbg !24
  %93 = fadd float %83, %89, !dbg !24
  %94 = select i1 %30, float %92, float 0xFFF0000000000000, !dbg !25
  %95 = select i1 %30, float %93, float 0xFFF0000000000000, !dbg !25
  br label %96, !dbg !26

96:                                               ; preds = %52, %96
  %.pn827 = phi float [ %95, %52 ], [ %152, %96 ]
  %.pn1026 = phi float [ %94, %52 ], [ %151, %96 ]
  %.pn1225 = phi float [ %91, %52 ], [ %150, %96 ]
  %.pn1424 = phi float [ %90, %52 ], [ %149, %96 ]
  %97 = phi i32 [ 1, %52 ], [ %153, %96 ]
  %98 = shl nuw nsw i32 %97, 1, !dbg !7
  %99 = icmp ult i32 %97, 6, !dbg !29
  %100 = and i1 %30, %99, !dbg !30
  %101 = getelementptr float, ptr %24, i32 %98, !dbg !10
  %102 = load float, ptr %101, align 4, !dbg !10
  %103 = getelementptr i8, ptr %101, i32 4, !dbg !10
  %104 = load float, ptr %103, align 4, !dbg !10
  %105 = getelementptr i8, ptr %101, i32 64, !dbg !10
  %106 = load float, ptr %105, align 4, !dbg !10
  %107 = getelementptr i8, ptr %101, i32 68, !dbg !10
  %108 = load float, ptr %107, align 4, !dbg !10
  %109 = fmul float %102, 0x3FC6A09E60000000, !dbg !22
  %110 = fmul float %104, 0x3FC6A09E60000000, !dbg !22
  %111 = fmul float %106, 0x3FC6A09E60000000, !dbg !22
  %112 = fmul float %108, 0x3FC6A09E60000000, !dbg !22
  %113 = getelementptr float, ptr %23, i32 %98, !dbg !9
  %114 = load float, ptr %113, align 4, !dbg !9
  %115 = getelementptr i8, ptr %113, i32 4, !dbg !9
  %116 = load float, ptr %115, align 4, !dbg !9
  %117 = fadd float %109, %114, !dbg !23
  %118 = fadd float %110, %116, !dbg !23
  %119 = fadd float %111, %114, !dbg !23
  %120 = fadd float %112, %116, !dbg !23
  %121 = getelementptr float, ptr %21, i32 %98, !dbg !8
  %122 = load float, ptr %121, align 4, !dbg !8
  %123 = getelementptr i8, ptr %121, i32 4, !dbg !8
  %124 = load float, ptr %123, align 4, !dbg !8
  %125 = getelementptr i8, ptr %121, i32 64, !dbg !8
  %126 = load float, ptr %125, align 4, !dbg !8
  %127 = getelementptr i8, ptr %121, i32 68, !dbg !8
  %128 = load float, ptr %127, align 4, !dbg !8
  %129 = fadd float %117, %122, !dbg !24
  %130 = fadd float %118, %124, !dbg !24
  %131 = fadd float %119, %126, !dbg !24
  %132 = fadd float %120, %128, !dbg !24
  %133 = select i1 %99, float %129, float 0xFFF0000000000000, !dbg !25
  %134 = select i1 %99, float %130, float 0xFFF0000000000000, !dbg !25
  %135 = select i1 %100, float %131, float 0xFFF0000000000000, !dbg !25
  %136 = select i1 %100, float %132, float 0xFFF0000000000000, !dbg !25
  %137 = fcmp ogt float %.pn1424, %133, !dbg !31
  %138 = fcmp ogt float %.pn1225, %134, !dbg !31
  %139 = fcmp ogt float %.pn1026, %135, !dbg !31
  %140 = fcmp ogt float %.pn827, %136, !dbg !31
  %141 = fcmp uno float %.pn1424, 0.000000e+00, !dbg !32
  %142 = fcmp uno float %.pn1225, 0.000000e+00, !dbg !32
  %143 = fcmp uno float %.pn1026, 0.000000e+00, !dbg !32
  %144 = fcmp uno float %.pn827, 0.000000e+00, !dbg !32
  %145 = or i1 %141, %137, !dbg !33
  %146 = or i1 %142, %138, !dbg !33
  %147 = or i1 %143, %139, !dbg !33
  %148 = or i1 %144, %140, !dbg !33
  %149 = select i1 %145, float %.pn1424, float %133, !dbg !34
  %150 = select i1 %146, float %.pn1225, float %134, !dbg !34
  %151 = select i1 %147, float %.pn1026, float %135, !dbg !34
  %152 = select i1 %148, float %.pn827, float %136, !dbg !34
  %153 = add nuw nsw i32 %97, 1, !dbg !26
  %exitcond41.not = icmp eq i32 %153, 8, !dbg !26
  br i1 %exitcond41.not, label %154, label %96, !dbg !26

154:                                              ; preds = %96
  %155 = call i32 @llvm.xpu.load_param(i32 2), !dbg !26
  %156 = fcmp ogt float %149, %150, !dbg !31
  %157 = fcmp uno float %149, 0.000000e+00, !dbg !32
  %158 = or i1 %157, %156, !dbg !33
  %159 = select i1 %158, float %149, float %150, !dbg !34
  %160 = fcmp ogt float %151, %152, !dbg !31
  %161 = fcmp uno float %151, 0.000000e+00, !dbg !32
  %162 = or i1 %161, %160, !dbg !33
  %163 = select i1 %162, float %151, float %152, !dbg !34
  %164 = fsub float %90, %159, !dbg !35
  %165 = fsub float %91, %159, !dbg !35
  %166 = fsub float %92, %163, !dbg !35
  %167 = fsub float %93, %163, !dbg !35
  %168 = call float @llvm.exp2.f32(float %164), !dbg !36
  %169 = call float @llvm.exp2.f32(float %165), !dbg !36
  %170 = call float @llvm.exp2.f32(float %166), !dbg !36
  %171 = call float @llvm.exp2.f32(float %167), !dbg !36
  %172 = select i1 %30, float %170, float 0.000000e+00, !dbg !37
  %173 = select i1 %30, float %171, float 0.000000e+00, !dbg !37
  br label %174, !dbg !38

174:                                              ; preds = %154, %174
  %.pn1631 = phi float [ %173, %154 ], [ %226, %174 ]
  %.pn1830 = phi float [ %172, %154 ], [ %225, %174 ]
  %.pn2029 = phi float [ %169, %154 ], [ %224, %174 ]
  %.pn2228 = phi float [ %168, %154 ], [ %223, %174 ]
  %175 = phi i32 [ 1, %154 ], [ %227, %174 ]
  %176 = shl nuw nsw i32 %175, 1, !dbg !7
  %177 = icmp ult i32 %175, 6, !dbg !29
  %178 = and i1 %30, %177, !dbg !30
  %179 = getelementptr float, ptr %24, i32 %176, !dbg !10
  %180 = load float, ptr %179, align 4, !dbg !10
  %181 = getelementptr i8, ptr %179, i32 4, !dbg !10
  %182 = load float, ptr %181, align 4, !dbg !10
  %183 = getelementptr i8, ptr %179, i32 64, !dbg !10
  %184 = load float, ptr %183, align 4, !dbg !10
  %185 = getelementptr i8, ptr %179, i32 68, !dbg !10
  %186 = load float, ptr %185, align 4, !dbg !10
  %187 = fmul float %180, 0x3FC6A09E60000000, !dbg !22
  %188 = fmul float %182, 0x3FC6A09E60000000, !dbg !22
  %189 = fmul float %184, 0x3FC6A09E60000000, !dbg !22
  %190 = fmul float %186, 0x3FC6A09E60000000, !dbg !22
  %191 = getelementptr float, ptr %23, i32 %176, !dbg !9
  %192 = load float, ptr %191, align 4, !dbg !9
  %193 = getelementptr i8, ptr %191, i32 4, !dbg !9
  %194 = load float, ptr %193, align 4, !dbg !9
  %195 = fadd float %187, %192, !dbg !23
  %196 = fadd float %188, %194, !dbg !23
  %197 = fadd float %189, %192, !dbg !23
  %198 = fadd float %190, %194, !dbg !23
  %199 = getelementptr float, ptr %21, i32 %176, !dbg !8
  %200 = load float, ptr %199, align 4, !dbg !8
  %201 = getelementptr i8, ptr %199, i32 4, !dbg !8
  %202 = load float, ptr %201, align 4, !dbg !8
  %203 = getelementptr i8, ptr %199, i32 64, !dbg !8
  %204 = load float, ptr %203, align 4, !dbg !8
  %205 = getelementptr i8, ptr %199, i32 68, !dbg !8
  %206 = load float, ptr %205, align 4, !dbg !8
  %207 = fadd float %195, %200, !dbg !24
  %208 = fadd float %196, %202, !dbg !24
  %209 = fadd float %197, %204, !dbg !24
  %210 = fadd float %198, %206, !dbg !24
  %211 = fsub float %207, %159, !dbg !35
  %212 = fsub float %208, %159, !dbg !35
  %213 = fsub float %209, %163, !dbg !35
  %214 = fsub float %210, %163, !dbg !35
  %215 = call float @llvm.exp2.f32(float %211), !dbg !36
  %216 = call float @llvm.exp2.f32(float %212), !dbg !36
  %217 = call float @llvm.exp2.f32(float %213), !dbg !36
  %218 = call float @llvm.exp2.f32(float %214), !dbg !36
  %219 = select i1 %177, float %215, float 0.000000e+00, !dbg !37
  %220 = select i1 %177, float %216, float 0.000000e+00, !dbg !37
  %221 = select i1 %178, float %217, float 0.000000e+00, !dbg !37
  %222 = select i1 %178, float %218, float 0.000000e+00, !dbg !37
  %223 = fadd float %.pn2228, %219, !dbg !42
  %224 = fadd float %.pn2029, %220, !dbg !42
  %225 = fadd float %.pn1830, %221, !dbg !42
  %226 = fadd float %.pn1631, %222, !dbg !42
  %227 = add nuw nsw i32 %175, 1, !dbg !38
  %exitcond42.not = icmp eq i32 %227, 8, !dbg !38
  br i1 %exitcond42.not, label %228, label %174, !dbg !38

228:                                              ; preds = %174
  %229 = fadd float %223, %224, !dbg !42
  %230 = fadd float %225, %226, !dbg !42
  br label %231, !dbg !43

231:                                              ; preds = %228, %231
  %232 = phi i32 [ 0, %228 ], [ %278, %231 ]
  %233 = shl nuw nsw i32 %232, 1, !dbg !10
  %234 = getelementptr float, ptr %24, i32 %233, !dbg !10
  %235 = load float, ptr %234, align 4, !dbg !10
  %236 = getelementptr i8, ptr %234, i32 4, !dbg !10
  %237 = load float, ptr %236, align 4, !dbg !10
  %238 = getelementptr i8, ptr %234, i32 64, !dbg !10
  %239 = load float, ptr %238, align 4, !dbg !10
  %240 = getelementptr i8, ptr %234, i32 68, !dbg !10
  %241 = load float, ptr %240, align 4, !dbg !10
  %242 = fmul float %235, 0x3FC6A09E60000000, !dbg !22
  %243 = fmul float %237, 0x3FC6A09E60000000, !dbg !22
  %244 = fmul float %239, 0x3FC6A09E60000000, !dbg !22
  %245 = fmul float %241, 0x3FC6A09E60000000, !dbg !22
  %246 = getelementptr float, ptr %23, i32 %233, !dbg !9
  %247 = load float, ptr %246, align 4, !dbg !9
  %248 = getelementptr i8, ptr %246, i32 4, !dbg !9
  %249 = load float, ptr %248, align 4, !dbg !9
  %250 = fadd float %242, %247, !dbg !23
  %251 = fadd float %243, %249, !dbg !23
  %252 = fadd float %244, %247, !dbg !23
  %253 = fadd float %245, %249, !dbg !23
  %254 = getelementptr float, ptr %21, i32 %233, !dbg !8
  %255 = load float, ptr %254, align 4, !dbg !8
  %256 = getelementptr i8, ptr %254, i32 4, !dbg !8
  %257 = load float, ptr %256, align 4, !dbg !8
  %258 = getelementptr i8, ptr %254, i32 64, !dbg !8
  %259 = load float, ptr %258, align 4, !dbg !8
  %260 = getelementptr i8, ptr %254, i32 68, !dbg !8
  %261 = load float, ptr %260, align 4, !dbg !8
  %262 = fadd float %250, %255, !dbg !24
  %263 = fadd float %251, %257, !dbg !24
  %264 = fadd float %252, %259, !dbg !24
  %265 = fadd float %253, %261, !dbg !24
  %266 = fsub float %262, %159, !dbg !35
  %267 = fsub float %263, %159, !dbg !35
  %268 = fsub float %264, %163, !dbg !35
  %269 = fsub float %265, %163, !dbg !35
  %270 = call float @llvm.exp2.f32(float %266), !dbg !36
  %271 = call float @llvm.exp2.f32(float %267), !dbg !36
  %272 = call float @llvm.exp2.f32(float %268), !dbg !36
  %273 = call float @llvm.exp2.f32(float %269), !dbg !36
  %274 = fdiv float %270, %229, !dbg !44
  %275 = fdiv float %271, %229, !dbg !44
  %276 = fdiv float %272, %230, !dbg !44
  %277 = fdiv float %273, %230, !dbg !44
  store float %274, ptr %254, align 4, !dbg !43
  store float %275, ptr %256, align 4, !dbg !43
  store float %276, ptr %258, align 4, !dbg !43
  store float %277, ptr %260, align 4, !dbg !43
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !43
  %278 = add nuw nsw i32 %232, 1, !dbg !43
  %exitcond43.not = icmp eq i32 %278, 8, !dbg !43
  br i1 %exitcond43.not, label %279, label %231, !dbg !43

279:                                              ; preds = %231
  %280 = add i32 %36, 12, !dbg !45
  %281 = sext i32 %280 to i64, !dbg !15
  %282 = getelementptr float, ptr addrspace(1) %0, i64 %281, !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %39, ptr nonnull %21, i32 0, i32 48), !dbg !43
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %282, ptr nonnull %22, i32 0, i32 48), !dbg !43
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !43
  br label %283

283:                                              ; preds = %279, %17
  %284 = add i32 %18, %10
  %285 = icmp slt i32 %284, %12
  br i1 %285, label %17, label %._crit_edge

._crit_edge:                                      ; preds = %283, %8
  ret void, !dbg !46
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
!3 = !{ptr @triton_per__0, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_per__0", linkageName: "triton_per__0", scope: !1, file: !1, line: 32, type: !5, scopeLine: 32, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 41, column: 28, scope: !4)
!8 = !DILocation(line: 52, column: 61, scope: !4)
!9 = !DILocation(line: 51, column: 37, scope: !4)
!10 = !DILocation(line: 50, column: 49, scope: !4)
!11 = !DILocation(line: 38, column: 33, scope: !4)
!12 = !DILocation(line: 39, column: 23, scope: !4)
!13 = !DILocation(line: 40, column: 21, scope: !4)
!14 = !DILocation(line: 50, column: 44, scope: !4)
!15 = !DILocation(line: 50, column: 34, scope: !4)
!16 = !DILocation(line: 48, column: 19, scope: !4)
!17 = !DILocation(line: 49, column: 19, scope: !4)
!18 = !DILocation(line: 52, column: 42, scope: !4)
!19 = !DILocation(line: 52, column: 56, scope: !4)
!20 = !DILocation(line: 52, column: 47, scope: !4)
!21 = !DILocation(line: 52, column: 30, scope: !4)
!22 = !DILocation(line: 54, column: 18, scope: !4)
!23 = !DILocation(line: 55, column: 18, scope: !4)
!24 = !DILocation(line: 56, column: 18, scope: !4)
!25 = !DILocation(line: 59, column: 44, scope: !4)
!26 = !DILocation(line: 26, column: 29, scope: !27, inlinedAt: !28)
!27 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!28 = !DILocation(line: 60, column: 39, scope: !27)
!29 = !DILocation(line: 43, column: 25, scope: !4)
!30 = !DILocation(line: 50, column: 59, scope: !4)
!31 = !DILocation(line: 19, column: 15, scope: !27, inlinedAt: !26)
!32 = !DILocation(line: 21, column: 21, scope: !27, inlinedAt: !26)
!33 = !DILocation(line: 21, column: 16, scope: !27, inlinedAt: !26)
!34 = !DILocation(line: 22, column: 29, scope: !27, inlinedAt: !26)
!35 = !DILocation(line: 61, column: 19, scope: !4)
!36 = !DILocation(line: 62, column: 26, scope: !4)
!37 = !DILocation(line: 64, column: 45, scope: !4)
!38 = !DILocation(line: 296, column: 36, scope: !39, inlinedAt: !41)
!39 = distinct !DILexicalBlockFile(scope: !4, file: !40, discriminator: 0)
!40 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!41 = !DILocation(line: 65, column: 26, scope: !27)
!42 = !DILocation(line: 263, column: 15, scope: !39, inlinedAt: !38)
!43 = !DILocation(line: 69, column: 50, scope: !4)
!44 = !DILocation(line: 68, column: 21, scope: !4)
!45 = !DILocation(line: 50, column: 41, scope: !4)
!46 = !DILocation(line: 69, column: 4, scope: !4)
