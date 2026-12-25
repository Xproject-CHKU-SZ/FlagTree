; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_per__0(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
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
  %25 = getelementptr float, ptr addrspace(1) %1, i64 %24
  %26 = and i32 %9, 1
  %27 = and i32 %9, -2
  %28 = icmp eq i32 %26, 0
  %29 = getelementptr float, ptr addrspace(2) @global_smem, i32 %27
  %30 = getelementptr i8, ptr addrspace(2) %29, i32 4
  %31 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %27
  %32 = getelementptr i8, ptr addrspace(2) %31, i32 4
  br label %33

33:                                               ; preds = %.lr.ph, %226
  %34 = phi i32 [ %12, %.lr.ph ], [ %227, %226 ]
  %35 = sdiv i32 %34, %7
  %36 = sdiv i32 %35, %6
  %37 = alloca [16 x float], align 4, !dbg !15
  %38 = alloca [16 x float], align 4, !dbg !16
  %39 = alloca [16 x float], align 4, !dbg !17
  %40 = shl i32 %36, 5, !dbg !18
  %41 = add i32 %40, %17, !dbg !19
  %42 = icmp slt i32 %41, 144, !dbg !20
  br i1 %42, label %.preheader, label %226

.preheader:                                       ; preds = %33, %.preheader
  %43 = phi i32 [ %46, %.preheader ], [ 0, %33 ]
  %.idx20 = shl nuw nsw i32 %43, 3, !dbg !17
  %44 = getelementptr i8, ptr %39, i32 %.idx20, !dbg !17
  store float 0.000000e+00, ptr %44, align 4, !dbg !17
  %45 = getelementptr i8, ptr %44, i32 4, !dbg !17
  store float 0.000000e+00, ptr %45, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %46 = add nuw nsw i32 %43, 1, !dbg !17
  %exitcond.not = icmp eq i32 %46, 4, !dbg !17
  br i1 %exitcond.not, label %47, label %.preheader, !dbg !17

47:                                               ; preds = %.preheader
  %48 = mul i32 %41, 12, !dbg !21
  %49 = add i32 %48, %18, !dbg !22
  %50 = sext i32 %49 to i64, !dbg !23
  %51 = getelementptr float, ptr addrspace(1) %0, i64 %50, !dbg !23
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %51, i32 0, i32 %23), !dbg !17
  br label %52, !dbg !16

52:                                               ; preds = %47, %52
  %53 = phi i32 [ 0, %47 ], [ %56, %52 ]
  %.idx19 = shl nuw nsw i32 %53, 3, !dbg !16
  %54 = getelementptr i8, ptr %38, i32 %.idx19, !dbg !16
  store float 0.000000e+00, ptr %54, align 4, !dbg !16
  %55 = getelementptr i8, ptr %54, i32 4, !dbg !16
  store float 0.000000e+00, ptr %55, align 4, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %56 = add nuw nsw i32 %53, 1, !dbg !16
  %exitcond29.not = icmp eq i32 %56, 4, !dbg !16
  br i1 %exitcond29.not, label %57, label %52, !dbg !16

57:                                               ; preds = %52
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %25, i32 0, i32 %23), !dbg !16
  br label %58, !dbg !15

58:                                               ; preds = %57, %58
  %59 = phi i32 [ 0, %57 ], [ %62, %58 ]
  %.idx = shl nuw nsw i32 %59, 3, !dbg !15
  %60 = getelementptr i8, ptr %37, i32 %.idx, !dbg !15
  store float 0.000000e+00, ptr %60, align 4, !dbg !15
  %61 = getelementptr i8, ptr %60, i32 4, !dbg !15
  store float 0.000000e+00, ptr %61, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %62 = add nuw nsw i32 %59, 1, !dbg !15
  %exitcond30.not = icmp eq i32 %62, 4, !dbg !15
  br i1 %exitcond30.not, label %63, label %58, !dbg !15

63:                                               ; preds = %58
  %64 = srem i32 %41, 12, !dbg !24
  %65 = sdiv i32 %41, 12, !dbg !25
  %66 = shl nsw i32 %64, 13, !dbg !26
  %67 = shl i32 %65, 26, !dbg !27
  %68 = add i32 %67, %66, !dbg !28
  %69 = add i32 %68, %18, !dbg !29
  %70 = sext i32 %69 to i64, !dbg !30
  %71 = getelementptr float, ptr addrspace(1) %2, i64 %70, !dbg !30
  %72 = srem i32 %69, 12, !dbg !15
  %.sext = sext i32 %72 to i64, !dbg !15
  %73 = add nsw i64 %.sext, 12, !dbg !15
  %74 = icmp slt i32 %72, 0, !dbg !15
  %75 = select i1 %74, i64 %73, i64 %.sext, !dbg !15
  %76 = sub nsw i64 12, %75, !dbg !15
  %77 = call i64 @llvm.smin.i64(i64 %76, i64 8), !dbg !15
  %78 = add nsw i64 %75, -5, !dbg !15
  %79 = icmp ult i64 %78, 7, !dbg !15
  br i1 %79, label %80, label %94, !dbg !15

80:                                               ; preds = %63
  %81 = add nsw i32 %19, %66, !dbg !28
  %82 = add i32 %81, %67, !dbg !29
  %83 = sext i32 %82 to i64, !dbg !30
  %.tr21 = trunc nsw i64 %77 to i32, !dbg !15
  %84 = shl nsw i32 %.tr21, 2, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %71, i32 0, i32 %84), !dbg !15
  %85 = srem i32 %82, 12, !dbg !15
  %.sext38 = sext i32 %85 to i64, !dbg !15
  %86 = add nsw i64 %.sext38, 12, !dbg !15
  %87 = icmp slt i32 %85, 0, !dbg !15
  %88 = select i1 %87, i64 %86, i64 %.sext38, !dbg !15
  %89 = sub nsw i64 %83, %88, !dbg !15
  %90 = shl nsw i64 %89, 2, !dbg !15
  %91 = getelementptr i8, ptr addrspace(1) %2, i64 %90, !dbg !15
  %92 = getelementptr i8, ptr %37, i32 %84, !dbg !15
  %93 = sub nsw i32 32, %84, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr %92, ptr addrspace(1) %91, i32 0, i32 %93), !dbg !15
  br label %96, !dbg !15

94:                                               ; preds = %63
  %.tr = trunc nsw i64 %77 to i32, !dbg !15
  %95 = shl nsw i32 %.tr, 2, !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %71, i32 0, i32 %95), !dbg !15
  br label %96, !dbg !15

96:                                               ; preds = %94, %80
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %97 = load float, ptr %39, align 4, !dbg !17
  %98 = getelementptr inbounds i8, ptr %39, i32 4, !dbg !17
  %99 = load float, ptr %98, align 4, !dbg !17
  %100 = fmul float %97, 0x3FC6A09E60000000, !dbg !31
  %101 = fmul float %99, 0x3FC6A09E60000000, !dbg !31
  %102 = load float, ptr %38, align 4, !dbg !16
  %103 = getelementptr inbounds i8, ptr %38, i32 4, !dbg !16
  %104 = load float, ptr %103, align 4, !dbg !16
  %105 = fadd float %100, %102, !dbg !32
  %106 = fadd float %101, %104, !dbg !32
  %107 = load float, ptr %37, align 4, !dbg !15
  %108 = getelementptr inbounds i8, ptr %37, i32 4, !dbg !15
  %109 = load float, ptr %108, align 4, !dbg !15
  %110 = fadd float %105, %107, !dbg !33
  %111 = fadd float %106, %109, !dbg !33
  br label %112, !dbg !12

112:                                              ; preds = %96, %112
  %.pn1223 = phi float [ %111, %96 ], [ %140, %112 ]
  %.pn1422 = phi float [ %110, %96 ], [ %138, %112 ]
  %113 = phi i32 [ 1, %96 ], [ %141, %112 ]
  %114 = shl nuw nsw i32 %113, 1, !dbg !14
  %115 = or disjoint i32 %114, %18, !dbg !14
  %116 = or disjoint i32 %115, 1, !dbg !14
  %117 = icmp slt i32 %115, 12, !dbg !34
  %118 = icmp slt i32 %116, 12, !dbg !34
  %119 = getelementptr float, ptr %39, i32 %114, !dbg !17
  %120 = load float, ptr %119, align 4, !dbg !17
  %121 = getelementptr i8, ptr %119, i32 4, !dbg !17
  %122 = load float, ptr %121, align 4, !dbg !17
  %123 = fmul float %120, 0x3FC6A09E60000000, !dbg !31
  %124 = fmul float %122, 0x3FC6A09E60000000, !dbg !31
  %125 = getelementptr float, ptr %38, i32 %114, !dbg !16
  %126 = load float, ptr %125, align 4, !dbg !16
  %127 = getelementptr i8, ptr %125, i32 4, !dbg !16
  %128 = load float, ptr %127, align 4, !dbg !16
  %129 = fadd float %123, %126, !dbg !32
  %130 = fadd float %124, %128, !dbg !32
  %131 = getelementptr float, ptr %37, i32 %114, !dbg !15
  %132 = load float, ptr %131, align 4, !dbg !15
  %133 = getelementptr i8, ptr %131, i32 4, !dbg !15
  %134 = load float, ptr %133, align 4, !dbg !15
  %135 = fadd float %129, %132, !dbg !33
  %136 = fadd float %130, %134, !dbg !33
  %137 = call float @llvm.maximum.f32(float %.pn1422, float %135), !dbg !35
  %138 = select i1 %117, float %137, float %.pn1422, !dbg !36
  %139 = call float @llvm.maximum.f32(float %.pn1223, float %136), !dbg !35
  %140 = select i1 %118, float %139, float %.pn1223, !dbg !36
  %141 = add nuw nsw i32 %113, 1, !dbg !12
  %exitcond31.not = icmp eq i32 %141, 4, !dbg !12
  br i1 %exitcond31.not, label %142, label %112, !dbg !12

142:                                              ; preds = %112
  %143 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %144 = call float @llvm.maximum.f32(float %138, float %140), !dbg !35
  store float %144, ptr addrspace(2) %11, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %28, label %145, label %149, !dbg !12

145:                                              ; preds = %142
  %146 = load float, ptr addrspace(2) %29, align 8, !dbg !12
  %147 = load float, ptr addrspace(2) %30, align 4, !dbg !12
  %148 = call float @llvm.maximum.f32(float %146, float %147), !dbg !35
  store float %148, ptr addrspace(2) %29, align 8, !dbg !12
  br label %149, !dbg !12

149:                                              ; preds = %145, %142
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %150 = load float, ptr addrspace(2) %29, align 8, !dbg !12
  %151 = fsub float %110, %150, !dbg !37
  %152 = fsub float %111, %150, !dbg !37
  %153 = call float @llvm.exp2.f32(float %151), !dbg !38
  %154 = call float @llvm.exp2.f32(float %152), !dbg !38
  br label %155, !dbg !7

155:                                              ; preds = %149, %155
  %.pn1625 = phi float [ %154, %149 ], [ %187, %155 ]
  %.pn1824 = phi float [ %153, %149 ], [ %186, %155 ]
  %156 = phi i32 [ 1, %149 ], [ %188, %155 ]
  %157 = shl nuw nsw i32 %156, 1, !dbg !14
  %158 = or disjoint i32 %157, %18, !dbg !14
  %159 = or disjoint i32 %158, 1, !dbg !14
  %160 = icmp slt i32 %158, 12, !dbg !34
  %161 = icmp slt i32 %159, 12, !dbg !34
  %162 = getelementptr float, ptr %39, i32 %157, !dbg !17
  %163 = load float, ptr %162, align 4, !dbg !17
  %164 = getelementptr i8, ptr %162, i32 4, !dbg !17
  %165 = load float, ptr %164, align 4, !dbg !17
  %166 = fmul float %163, 0x3FC6A09E60000000, !dbg !31
  %167 = fmul float %165, 0x3FC6A09E60000000, !dbg !31
  %168 = getelementptr float, ptr %38, i32 %157, !dbg !16
  %169 = load float, ptr %168, align 4, !dbg !16
  %170 = getelementptr i8, ptr %168, i32 4, !dbg !16
  %171 = load float, ptr %170, align 4, !dbg !16
  %172 = fadd float %166, %169, !dbg !32
  %173 = fadd float %167, %171, !dbg !32
  %174 = getelementptr float, ptr %37, i32 %157, !dbg !15
  %175 = load float, ptr %174, align 4, !dbg !15
  %176 = getelementptr i8, ptr %174, i32 4, !dbg !15
  %177 = load float, ptr %176, align 4, !dbg !15
  %178 = fadd float %172, %175, !dbg !33
  %179 = fadd float %173, %177, !dbg !33
  %180 = fsub float %178, %150, !dbg !37
  %181 = fsub float %179, %150, !dbg !37
  %182 = call float @llvm.exp2.f32(float %180), !dbg !38
  %183 = call float @llvm.exp2.f32(float %181), !dbg !38
  %184 = select i1 %160, float %182, float 0.000000e+00, !dbg !39
  %185 = select i1 %161, float %183, float 0.000000e+00, !dbg !39
  %186 = fadd float %.pn1824, %184, !dbg !40
  %187 = fadd float %.pn1625, %185, !dbg !40
  %188 = add nuw nsw i32 %156, 1, !dbg !7
  %exitcond32.not = icmp eq i32 %188, 4, !dbg !7
  br i1 %exitcond32.not, label %189, label %155, !dbg !7

189:                                              ; preds = %155
  %190 = fadd float %186, %187, !dbg !40
  store float %190, ptr addrspace(2) %10, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %28, label %191, label %195, !dbg !7

191:                                              ; preds = %189
  %192 = load float, ptr addrspace(2) %31, align 8, !dbg !7
  %193 = load float, ptr addrspace(2) %32, align 4, !dbg !7
  %194 = fadd float %192, %193, !dbg !40
  store float %194, ptr addrspace(2) %31, align 8, !dbg !7
  br label %195, !dbg !7

195:                                              ; preds = %191, %189
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %196 = load float, ptr addrspace(2) %31, align 8, !dbg !7
  br label %197, !dbg !41

197:                                              ; preds = %195, %197
  %198 = phi i32 [ 0, %195 ], [ %224, %197 ]
  %199 = shl nuw nsw i32 %198, 1, !dbg !17
  %200 = getelementptr float, ptr %39, i32 %199, !dbg !17
  %201 = load float, ptr %200, align 4, !dbg !17
  %202 = getelementptr i8, ptr %200, i32 4, !dbg !17
  %203 = load float, ptr %202, align 4, !dbg !17
  %204 = fmul float %201, 0x3FC6A09E60000000, !dbg !31
  %205 = fmul float %203, 0x3FC6A09E60000000, !dbg !31
  %206 = getelementptr float, ptr %38, i32 %199, !dbg !16
  %207 = load float, ptr %206, align 4, !dbg !16
  %208 = getelementptr i8, ptr %206, i32 4, !dbg !16
  %209 = load float, ptr %208, align 4, !dbg !16
  %210 = fadd float %204, %207, !dbg !32
  %211 = fadd float %205, %209, !dbg !32
  %212 = getelementptr float, ptr %37, i32 %199, !dbg !15
  %213 = load float, ptr %212, align 4, !dbg !15
  %214 = getelementptr i8, ptr %212, i32 4, !dbg !15
  %215 = load float, ptr %214, align 4, !dbg !15
  %216 = fadd float %210, %213, !dbg !33
  %217 = fadd float %211, %215, !dbg !33
  %218 = fsub float %216, %150, !dbg !37
  %219 = fsub float %217, %150, !dbg !37
  %220 = call float @llvm.exp2.f32(float %218), !dbg !38
  %221 = call float @llvm.exp2.f32(float %219), !dbg !38
  %222 = fdiv float %220, %196, !dbg !42
  %223 = fdiv float %221, %196, !dbg !42
  store float %222, ptr %212, align 4, !dbg !41
  store float %223, ptr %214, align 4, !dbg !41
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !41
  %224 = add nuw nsw i32 %198, 1, !dbg !41
  %exitcond33.not = icmp eq i32 %224, 4, !dbg !41
  br i1 %exitcond33.not, label %225, label %197, !dbg !41

225:                                              ; preds = %197
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %51, ptr nonnull %37, i32 0, i32 %23), !dbg !41
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !41
  br label %226

226:                                              ; preds = %225, %33
  %227 = add i32 %34, %13
  %228 = icmp slt i32 %227, %15
  br i1 %228, label %33, label %._crit_edge

._crit_edge:                                      ; preds = %226, %8
  ret void, !dbg !43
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

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #5 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }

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
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!10 = !DILocation(line: 65, column: 26, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 26, column: 29, scope: !11, inlinedAt: !13)
!13 = !DILocation(line: 60, column: 39, scope: !11)
!14 = !DILocation(line: 41, column: 28, scope: !4)
!15 = !DILocation(line: 52, column: 61, scope: !4)
!16 = !DILocation(line: 51, column: 37, scope: !4)
!17 = !DILocation(line: 50, column: 49, scope: !4)
!18 = !DILocation(line: 38, column: 33, scope: !4)
!19 = !DILocation(line: 39, column: 23, scope: !4)
!20 = !DILocation(line: 40, column: 21, scope: !4)
!21 = !DILocation(line: 50, column: 44, scope: !4)
!22 = !DILocation(line: 50, column: 41, scope: !4)
!23 = !DILocation(line: 50, column: 34, scope: !4)
!24 = !DILocation(line: 48, column: 19, scope: !4)
!25 = !DILocation(line: 49, column: 19, scope: !4)
!26 = !DILocation(line: 52, column: 42, scope: !4)
!27 = !DILocation(line: 52, column: 56, scope: !4)
!28 = !DILocation(line: 52, column: 37, scope: !4)
!29 = !DILocation(line: 52, column: 47, scope: !4)
!30 = !DILocation(line: 52, column: 30, scope: !4)
!31 = !DILocation(line: 54, column: 18, scope: !4)
!32 = !DILocation(line: 55, column: 18, scope: !4)
!33 = !DILocation(line: 56, column: 18, scope: !4)
!34 = !DILocation(line: 43, column: 25, scope: !4)
!35 = !DILocation(line: 22, column: 29, scope: !11, inlinedAt: !12)
!36 = !DILocation(line: 59, column: 44, scope: !4)
!37 = !DILocation(line: 61, column: 19, scope: !4)
!38 = !DILocation(line: 62, column: 26, scope: !4)
!39 = !DILocation(line: 64, column: 45, scope: !4)
!40 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!41 = !DILocation(line: 69, column: 50, scope: !4)
!42 = !DILocation(line: 68, column: 21, scope: !4)
!43 = !DILocation(line: 69, column: 4, scope: !4)
