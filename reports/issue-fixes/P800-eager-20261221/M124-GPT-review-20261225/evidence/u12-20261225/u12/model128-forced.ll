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

17:                                               ; preds = %.lr.ph, %281
  %18 = phi i32 [ %9, %.lr.ph ], [ %282, %281 ]
  %19 = sdiv i32 %18, %7
  %20 = sdiv i32 %19, %6
  %21 = alloca [32 x float], align 4, !dbg !8
  %22 = getelementptr inbounds i8, ptr %21, i32 64, !dbg !8
  %23 = alloca [16 x float], align 4, !dbg !9
  %24 = alloca [32 x float], align 4, !dbg !10
  %25 = getelementptr inbounds i8, ptr %24, i32 64, !dbg !10
  %26 = shl i32 %20, 7, !dbg !11
  %27 = add i32 %26, %15, !dbg !12
  %28 = add i32 %16, %26, !dbg !12
  %29 = icmp slt i32 %27, 144, !dbg !13
  %30 = icmp slt i32 %28, 144, !dbg !13
  br i1 %29, label %.preheader, label %281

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
  %74 = load float, ptr %23, align 4, !dbg !9
  %75 = getelementptr inbounds i8, ptr %23, i32 4, !dbg !9
  %76 = load float, ptr %75, align 4, !dbg !9
  %77 = fadd float %70, %74, !dbg !25
  %78 = fadd float %71, %76, !dbg !25
  %79 = fadd float %72, %74, !dbg !25
  %80 = fadd float %73, %76, !dbg !25
  %81 = load float, ptr %21, align 4, !dbg !8
  %82 = getelementptr inbounds i8, ptr %21, i32 4, !dbg !8
  %83 = load float, ptr %82, align 4, !dbg !8
  %84 = load float, ptr %22, align 4, !dbg !8
  %85 = getelementptr inbounds i8, ptr %21, i32 68, !dbg !8
  %86 = load float, ptr %85, align 4, !dbg !8
  %87 = fadd float %77, %81, !dbg !26
  %88 = fadd float %78, %83, !dbg !26
  %89 = fadd float %79, %84, !dbg !26
  %90 = fadd float %80, %86, !dbg !26
  %91 = select i1 %30, float %89, float 0xFFF0000000000000, !dbg !27
  %92 = select i1 %30, float %90, float 0xFFF0000000000000, !dbg !27
  br label %93, !dbg !28

93:                                               ; preds = %52, %93
  %.pn827 = phi float [ %92, %52 ], [ %149, %93 ]
  %.pn1026 = phi float [ %91, %52 ], [ %148, %93 ]
  %.pn1225 = phi float [ %88, %52 ], [ %147, %93 ]
  %.pn1424 = phi float [ %87, %52 ], [ %146, %93 ]
  %94 = phi i32 [ 1, %52 ], [ %150, %93 ]
  %95 = shl nuw nsw i32 %94, 1, !dbg !7
  %96 = icmp ult i32 %94, 6, !dbg !31
  %97 = and i1 %30, %96, !dbg !32
  %98 = getelementptr float, ptr %24, i32 %95, !dbg !10
  %99 = load float, ptr %98, align 4, !dbg !10
  %100 = getelementptr i8, ptr %98, i32 4, !dbg !10
  %101 = load float, ptr %100, align 4, !dbg !10
  %102 = getelementptr i8, ptr %98, i32 64, !dbg !10
  %103 = load float, ptr %102, align 4, !dbg !10
  %104 = getelementptr i8, ptr %98, i32 68, !dbg !10
  %105 = load float, ptr %104, align 4, !dbg !10
  %106 = fmul float %99, 0x3FC6A09E60000000, !dbg !24
  %107 = fmul float %101, 0x3FC6A09E60000000, !dbg !24
  %108 = fmul float %103, 0x3FC6A09E60000000, !dbg !24
  %109 = fmul float %105, 0x3FC6A09E60000000, !dbg !24
  %110 = getelementptr float, ptr %23, i32 %95, !dbg !9
  %111 = load float, ptr %110, align 4, !dbg !9
  %112 = getelementptr i8, ptr %110, i32 4, !dbg !9
  %113 = load float, ptr %112, align 4, !dbg !9
  %114 = fadd float %106, %111, !dbg !25
  %115 = fadd float %107, %113, !dbg !25
  %116 = fadd float %108, %111, !dbg !25
  %117 = fadd float %109, %113, !dbg !25
  %118 = getelementptr float, ptr %21, i32 %95, !dbg !8
  %119 = load float, ptr %118, align 4, !dbg !8
  %120 = getelementptr i8, ptr %118, i32 4, !dbg !8
  %121 = load float, ptr %120, align 4, !dbg !8
  %122 = getelementptr i8, ptr %118, i32 64, !dbg !8
  %123 = load float, ptr %122, align 4, !dbg !8
  %124 = getelementptr i8, ptr %118, i32 68, !dbg !8
  %125 = load float, ptr %124, align 4, !dbg !8
  %126 = fadd float %114, %119, !dbg !26
  %127 = fadd float %115, %121, !dbg !26
  %128 = fadd float %116, %123, !dbg !26
  %129 = fadd float %117, %125, !dbg !26
  %130 = select i1 %96, float %126, float 0xFFF0000000000000, !dbg !27
  %131 = select i1 %96, float %127, float 0xFFF0000000000000, !dbg !27
  %132 = select i1 %97, float %128, float 0xFFF0000000000000, !dbg !27
  %133 = select i1 %97, float %129, float 0xFFF0000000000000, !dbg !27
  %134 = fcmp ogt float %.pn1424, %130, !dbg !33
  %135 = fcmp ogt float %.pn1225, %131, !dbg !33
  %136 = fcmp ogt float %.pn1026, %132, !dbg !33
  %137 = fcmp ogt float %.pn827, %133, !dbg !33
  %138 = fcmp uno float %.pn1424, 0.000000e+00, !dbg !34
  %139 = fcmp uno float %.pn1225, 0.000000e+00, !dbg !34
  %140 = fcmp uno float %.pn1026, 0.000000e+00, !dbg !34
  %141 = fcmp uno float %.pn827, 0.000000e+00, !dbg !34
  %142 = or i1 %138, %134, !dbg !35
  %143 = or i1 %139, %135, !dbg !35
  %144 = or i1 %140, %136, !dbg !35
  %145 = or i1 %141, %137, !dbg !35
  %146 = select i1 %142, float %.pn1424, float %130, !dbg !36
  %147 = select i1 %143, float %.pn1225, float %131, !dbg !36
  %148 = select i1 %144, float %.pn1026, float %132, !dbg !36
  %149 = select i1 %145, float %.pn827, float %133, !dbg !36
  %150 = add nuw nsw i32 %94, 1, !dbg !28
  %exitcond41.not = icmp eq i32 %150, 8, !dbg !28
  br i1 %exitcond41.not, label %151, label %93, !dbg !28

151:                                              ; preds = %93
  %152 = call i32 @llvm.xpu.load_param(i32 2), !dbg !28
  %153 = fcmp ogt float %146, %147, !dbg !33
  %154 = fcmp uno float %146, 0.000000e+00, !dbg !34
  %155 = or i1 %154, %153, !dbg !35
  %156 = select i1 %155, float %146, float %147, !dbg !36
  %157 = fcmp ogt float %148, %149, !dbg !33
  %158 = fcmp uno float %148, 0.000000e+00, !dbg !34
  %159 = or i1 %158, %157, !dbg !35
  %160 = select i1 %159, float %148, float %149, !dbg !36
  %161 = fsub float %87, %156, !dbg !37
  %162 = fsub float %88, %156, !dbg !37
  %163 = fsub float %89, %160, !dbg !37
  %164 = fsub float %90, %160, !dbg !37
  %165 = call float @llvm.exp2.f32(float %161), !dbg !38
  %166 = call float @llvm.exp2.f32(float %162), !dbg !38
  %167 = call float @llvm.exp2.f32(float %163), !dbg !38
  %168 = call float @llvm.exp2.f32(float %164), !dbg !38
  %169 = select i1 %30, float %167, float 0.000000e+00, !dbg !39
  %170 = select i1 %30, float %168, float 0.000000e+00, !dbg !39
  br label %171, !dbg !40

171:                                              ; preds = %151, %171
  %.pn1631 = phi float [ %170, %151 ], [ %223, %171 ]
  %.pn1830 = phi float [ %169, %151 ], [ %222, %171 ]
  %.pn2029 = phi float [ %166, %151 ], [ %221, %171 ]
  %.pn2228 = phi float [ %165, %151 ], [ %220, %171 ]
  %172 = phi i32 [ 1, %151 ], [ %224, %171 ]
  %173 = shl nuw nsw i32 %172, 1, !dbg !7
  %174 = icmp ult i32 %172, 6, !dbg !31
  %175 = and i1 %30, %174, !dbg !32
  %176 = getelementptr float, ptr %24, i32 %173, !dbg !10
  %177 = load float, ptr %176, align 4, !dbg !10
  %178 = getelementptr i8, ptr %176, i32 4, !dbg !10
  %179 = load float, ptr %178, align 4, !dbg !10
  %180 = getelementptr i8, ptr %176, i32 64, !dbg !10
  %181 = load float, ptr %180, align 4, !dbg !10
  %182 = getelementptr i8, ptr %176, i32 68, !dbg !10
  %183 = load float, ptr %182, align 4, !dbg !10
  %184 = fmul float %177, 0x3FC6A09E60000000, !dbg !24
  %185 = fmul float %179, 0x3FC6A09E60000000, !dbg !24
  %186 = fmul float %181, 0x3FC6A09E60000000, !dbg !24
  %187 = fmul float %183, 0x3FC6A09E60000000, !dbg !24
  %188 = getelementptr float, ptr %23, i32 %173, !dbg !9
  %189 = load float, ptr %188, align 4, !dbg !9
  %190 = getelementptr i8, ptr %188, i32 4, !dbg !9
  %191 = load float, ptr %190, align 4, !dbg !9
  %192 = fadd float %184, %189, !dbg !25
  %193 = fadd float %185, %191, !dbg !25
  %194 = fadd float %186, %189, !dbg !25
  %195 = fadd float %187, %191, !dbg !25
  %196 = getelementptr float, ptr %21, i32 %173, !dbg !8
  %197 = load float, ptr %196, align 4, !dbg !8
  %198 = getelementptr i8, ptr %196, i32 4, !dbg !8
  %199 = load float, ptr %198, align 4, !dbg !8
  %200 = getelementptr i8, ptr %196, i32 64, !dbg !8
  %201 = load float, ptr %200, align 4, !dbg !8
  %202 = getelementptr i8, ptr %196, i32 68, !dbg !8
  %203 = load float, ptr %202, align 4, !dbg !8
  %204 = fadd float %192, %197, !dbg !26
  %205 = fadd float %193, %199, !dbg !26
  %206 = fadd float %194, %201, !dbg !26
  %207 = fadd float %195, %203, !dbg !26
  %208 = fsub float %204, %156, !dbg !37
  %209 = fsub float %205, %156, !dbg !37
  %210 = fsub float %206, %160, !dbg !37
  %211 = fsub float %207, %160, !dbg !37
  %212 = call float @llvm.exp2.f32(float %208), !dbg !38
  %213 = call float @llvm.exp2.f32(float %209), !dbg !38
  %214 = call float @llvm.exp2.f32(float %210), !dbg !38
  %215 = call float @llvm.exp2.f32(float %211), !dbg !38
  %216 = select i1 %174, float %212, float 0.000000e+00, !dbg !39
  %217 = select i1 %174, float %213, float 0.000000e+00, !dbg !39
  %218 = select i1 %175, float %214, float 0.000000e+00, !dbg !39
  %219 = select i1 %175, float %215, float 0.000000e+00, !dbg !39
  %220 = fadd float %.pn2228, %216, !dbg !44
  %221 = fadd float %.pn2029, %217, !dbg !44
  %222 = fadd float %.pn1830, %218, !dbg !44
  %223 = fadd float %.pn1631, %219, !dbg !44
  %224 = add nuw nsw i32 %172, 1, !dbg !40
  %exitcond42.not = icmp eq i32 %224, 8, !dbg !40
  br i1 %exitcond42.not, label %225, label %171, !dbg !40

225:                                              ; preds = %171
  %226 = fadd float %220, %221, !dbg !44
  %227 = fadd float %222, %223, !dbg !44
  br label %228, !dbg !45

228:                                              ; preds = %225, %228
  %229 = phi i32 [ 0, %225 ], [ %279, %228 ]
  %230 = shl nuw nsw i32 %229, 1, !dbg !10
  %231 = getelementptr float, ptr %24, i32 %230, !dbg !10
  %232 = load float, ptr %231, align 4, !dbg !10
  %233 = getelementptr i8, ptr %231, i32 4, !dbg !10
  %234 = load float, ptr %233, align 4, !dbg !10
  %235 = getelementptr i8, ptr %231, i32 64, !dbg !10
  %236 = load float, ptr %235, align 4, !dbg !10
  %237 = getelementptr i8, ptr %231, i32 68, !dbg !10
  %238 = load float, ptr %237, align 4, !dbg !10
  %239 = fmul float %232, 0x3FC6A09E60000000, !dbg !24
  %240 = fmul float %234, 0x3FC6A09E60000000, !dbg !24
  %241 = fmul float %236, 0x3FC6A09E60000000, !dbg !24
  %242 = fmul float %238, 0x3FC6A09E60000000, !dbg !24
  %243 = getelementptr float, ptr %23, i32 %230, !dbg !9
  %244 = load float, ptr %243, align 4, !dbg !9
  %245 = getelementptr i8, ptr %243, i32 4, !dbg !9
  %246 = load float, ptr %245, align 4, !dbg !9
  %247 = fadd float %239, %244, !dbg !25
  %248 = fadd float %240, %246, !dbg !25
  %249 = fadd float %241, %244, !dbg !25
  %250 = fadd float %242, %246, !dbg !25
  %251 = getelementptr float, ptr %21, i32 %230, !dbg !8
  %252 = load float, ptr %251, align 4, !dbg !8
  %253 = getelementptr i8, ptr %251, i32 4, !dbg !8
  %254 = load float, ptr %253, align 4, !dbg !8
  %255 = getelementptr i8, ptr %251, i32 64, !dbg !8
  %256 = load float, ptr %255, align 4, !dbg !8
  %257 = getelementptr i8, ptr %251, i32 68, !dbg !8
  %258 = load float, ptr %257, align 4, !dbg !8
  %259 = fadd float %247, %252, !dbg !26
  %260 = fadd float %248, %254, !dbg !26
  %261 = fadd float %249, %256, !dbg !26
  %262 = fadd float %250, %258, !dbg !26
  %263 = fsub float %259, %156, !dbg !37
  %264 = fsub float %260, %156, !dbg !37
  %265 = fsub float %261, %160, !dbg !37
  %266 = fsub float %262, %160, !dbg !37
  %267 = call float @llvm.exp2.f32(float %263), !dbg !38
  %268 = call float @llvm.exp2.f32(float %264), !dbg !38
  %269 = call float @llvm.exp2.f32(float %265), !dbg !38
  %270 = call float @llvm.exp2.f32(float %266), !dbg !38
  %271 = fdiv float %267, %226, !dbg !46
  %272 = fdiv float %268, %226, !dbg !46
  %273 = fdiv float %269, %227, !dbg !46
  %274 = fdiv float %270, %227, !dbg !46
  %275 = getelementptr float, ptr %21, i32 %229, !dbg !45
  store float %271, ptr %275, align 4, !dbg !45
  %276 = getelementptr i8, ptr %275, i32 64, !dbg !45
  store float %272, ptr %276, align 4, !dbg !45
  %277 = getelementptr i8, ptr %275, i32 128, !dbg !45
  store float %273, ptr %277, align 4, !dbg !45
  %278 = getelementptr i8, ptr %275, i32 192, !dbg !45
  store float %274, ptr %278, align 4, !dbg !45
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !45
  %279 = add nuw nsw i32 %229, 1, !dbg !45
  %exitcond43.not = icmp eq i32 %279, 8, !dbg !45
  br i1 %exitcond43.not, label %280, label %228, !dbg !45

280:                                              ; preds = %228
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %39, ptr nonnull %21, i32 0, i32 48), !dbg !45
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %41, ptr nonnull %22, i32 0, i32 48), !dbg !45
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !45
  br label %281

281:                                              ; preds = %280, %17
  %282 = add i32 %18, %10
  %283 = icmp slt i32 %282, %12
  br i1 %283, label %17, label %._crit_edge

._crit_edge:                                      ; preds = %281, %8
  ret void, !dbg !47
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
!15 = !DILocation(line: 50, column: 41, scope: !4)
!16 = !DILocation(line: 50, column: 34, scope: !4)
!17 = !DILocation(line: 48, column: 19, scope: !4)
!18 = !DILocation(line: 49, column: 19, scope: !4)
!19 = !DILocation(line: 52, column: 42, scope: !4)
!20 = !DILocation(line: 52, column: 37, scope: !4)
!21 = !DILocation(line: 52, column: 56, scope: !4)
!22 = !DILocation(line: 52, column: 47, scope: !4)
!23 = !DILocation(line: 52, column: 30, scope: !4)
!24 = !DILocation(line: 54, column: 18, scope: !4)
!25 = !DILocation(line: 55, column: 18, scope: !4)
!26 = !DILocation(line: 56, column: 18, scope: !4)
!27 = !DILocation(line: 59, column: 44, scope: !4)
!28 = !DILocation(line: 26, column: 29, scope: !29, inlinedAt: !30)
!29 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!30 = !DILocation(line: 60, column: 39, scope: !29)
!31 = !DILocation(line: 43, column: 25, scope: !4)
!32 = !DILocation(line: 50, column: 59, scope: !4)
!33 = !DILocation(line: 19, column: 15, scope: !29, inlinedAt: !28)
!34 = !DILocation(line: 21, column: 21, scope: !29, inlinedAt: !28)
!35 = !DILocation(line: 21, column: 16, scope: !29, inlinedAt: !28)
!36 = !DILocation(line: 22, column: 29, scope: !29, inlinedAt: !28)
!37 = !DILocation(line: 61, column: 19, scope: !4)
!38 = !DILocation(line: 62, column: 26, scope: !4)
!39 = !DILocation(line: 64, column: 45, scope: !4)
!40 = !DILocation(line: 296, column: 36, scope: !41, inlinedAt: !43)
!41 = distinct !DILexicalBlockFile(scope: !4, file: !42, discriminator: 0)
!42 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-qhinlz6v/site/triton/language")
!43 = !DILocation(line: 65, column: 26, scope: !29)
!44 = !DILocation(line: 263, column: 15, scope: !41, inlinedAt: !40)
!45 = !DILocation(line: 69, column: 50, scope: !4)
!46 = !DILocation(line: 68, column: 21, scope: !4)
!47 = !DILocation(line: 69, column: 4, scope: !4)
