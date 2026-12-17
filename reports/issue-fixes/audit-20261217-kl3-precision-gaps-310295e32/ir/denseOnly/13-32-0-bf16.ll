; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @_pool2(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, ptr addrspace(1) %3, i32 %4, i32 %5, i32 %6) local_unnamed_addr #0 !dbg !4 {
  %8 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %9 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %8, !dbg !7
  store float 0.000000e+00, ptr addrspace(2) %9, align 4, !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %10 = getelementptr float, ptr addrspace(2) @global_smem, i32 %8, !dbg !12
  store float 0.000000e+00, ptr addrspace(2) %10, align 4, !dbg !12
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %11 = tail call i32 @llvm.xpu.load_param(i32 0)
  %12 = tail call i32 @llvm.xpu.load_param(i32 1)
  %13 = mul i32 %5, %4
  %14 = mul i32 %13, %6
  %15 = srem i32 %8, 2, !dbg !14
  %16 = sdiv i32 %8, 2
  %17 = shl nsw i32 %15, 3, !dbg !14
  %18 = icmp slt i32 %11, %14
  br i1 %18, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %7
  %19 = or disjoint i32 %17, 7, !dbg !14
  %20 = or disjoint i32 %17, 6, !dbg !14
  %21 = or disjoint i32 %17, 5, !dbg !14
  %22 = or disjoint i32 %17, 4, !dbg !14
  %23 = or disjoint i32 %17, 3, !dbg !14
  %24 = or disjoint i32 %17, 2, !dbg !14
  %25 = or disjoint i32 %17, 1, !dbg !14
  %26 = mul nsw i32 %15, 3072
  %27 = mul nsw i32 %25, 384
  %28 = mul nsw i32 %24, 384
  %29 = mul nsw i32 %23, 384
  %30 = mul nsw i32 %22, 384
  %31 = mul nsw i32 %21, 384
  %32 = mul nsw i32 %20, 384
  %33 = mul nsw i32 %19, 384
  %34 = icmp slt i32 %15, 1
  %35 = sext i32 %17 to i64
  %36 = getelementptr i64, ptr addrspace(1) %1, i64 %35
  %37 = sext i32 %25 to i64
  %38 = getelementptr i64, ptr addrspace(1) %1, i64 %37
  %39 = sext i32 %24 to i64
  %40 = getelementptr i64, ptr addrspace(1) %1, i64 %39
  %41 = sext i32 %23 to i64
  %42 = getelementptr i64, ptr addrspace(1) %1, i64 %41
  %43 = sext i32 %22 to i64
  %44 = getelementptr i64, ptr addrspace(1) %1, i64 %43
  %45 = sext i32 %21 to i64
  %46 = getelementptr i64, ptr addrspace(1) %1, i64 %45
  %47 = sext i32 %20 to i64
  %48 = getelementptr i64, ptr addrspace(1) %1, i64 %47
  %49 = sext i32 %19 to i64
  %50 = getelementptr i64, ptr addrspace(1) %1, i64 %49
  %51 = and i32 %8, 1
  %52 = and i32 %8, -2
  %53 = icmp eq i32 %51, 0
  %54 = getelementptr float, ptr addrspace(2) @global_smem, i32 %52
  %55 = getelementptr i8, ptr addrspace(2) %54, i32 4
  %56 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %52
  %57 = getelementptr i8, ptr addrspace(2) %56, i32 4
  %58 = icmp eq i32 %15, 0
  %59 = icmp slt i32 %8, 64
  %60 = and i1 %59, %58
  br label %61

61:                                               ; preds = %.lr.ph, %.critedge
  %62 = phi i32 [ %11, %.lr.ph ], [ %218, %.critedge ]
  %63 = sdiv i32 %62, %6
  %64 = sdiv i32 %63, %5
  %65 = alloca [16 x float], align 4, !dbg !15
  %66 = alloca [8 x i64], align 8, !dbg !16
  %67 = getelementptr inbounds i8, ptr %66, i32 8, !dbg !16
  %68 = getelementptr inbounds i8, ptr %66, i32 16, !dbg !16
  %69 = getelementptr inbounds i8, ptr %66, i32 24, !dbg !16
  %70 = getelementptr inbounds i8, ptr %66, i32 32, !dbg !16
  %71 = getelementptr inbounds i8, ptr %66, i32 40, !dbg !16
  %72 = getelementptr inbounds i8, ptr %66, i32 48, !dbg !16
  %73 = getelementptr inbounds i8, ptr %66, i32 56, !dbg !16
  %74 = alloca [32 x bfloat], align 2, !dbg !17
  %75 = getelementptr inbounds i8, ptr %74, i32 2, !dbg !17
  %76 = getelementptr inbounds i8, ptr %74, i32 4, !dbg !17
  %77 = getelementptr inbounds i8, ptr %74, i32 6, !dbg !17
  %78 = getelementptr inbounds i8, ptr %74, i32 8, !dbg !17
  %79 = getelementptr inbounds i8, ptr %74, i32 10, !dbg !17
  %80 = getelementptr inbounds i8, ptr %74, i32 12, !dbg !17
  %81 = getelementptr inbounds i8, ptr %74, i32 14, !dbg !17
  %82 = shl i32 %64, 5, !dbg !18
  %83 = add i32 %82, %16, !dbg !19
  %84 = icmp slt i32 %83, 6144, !dbg !20
  br i1 %84, label %.preheader, label %.critedge

.preheader:                                       ; preds = %61, %.preheader
  %85 = phi i32 [ %88, %.preheader ], [ 0, %61 ]
  %.idx14 = shl nuw nsw i32 %85, 2, !dbg !17
  %86 = getelementptr i8, ptr %74, i32 %.idx14, !dbg !17
  store bfloat 0xR0000, ptr %86, align 2, !dbg !17
  %87 = getelementptr i8, ptr %86, i32 2, !dbg !17
  store bfloat 0xR0000, ptr %87, align 2, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %88 = add nuw nsw i32 %85, 1, !dbg !17
  %exitcond.not = icmp eq i32 %88, 4, !dbg !17
  br i1 %exitcond.not, label %89, label %.preheader, !dbg !17

89:                                               ; preds = %.preheader
  %90 = srem i32 %83, 384, !dbg !21
  %91 = sext i32 %90 to i64, !dbg !22
  %92 = getelementptr bfloat, ptr addrspace(1) %0, i64 %91, !dbg !22
  %93 = sdiv i32 %83, 384, !dbg !23
  %94 = mul i32 %93, 4992, !dbg !24
  %95 = add i32 %94, %26, !dbg !25
  %96 = add i32 %94, %27, !dbg !25
  %97 = add i32 %94, %28, !dbg !25
  %98 = add i32 %94, %29, !dbg !25
  %99 = add i32 %94, %30, !dbg !25
  %100 = add i32 %94, %31, !dbg !25
  %101 = add i32 %94, %32, !dbg !25
  %102 = add i32 %94, %33, !dbg !25
  %103 = sext i32 %95 to i64, !dbg !25
  %104 = getelementptr bfloat, ptr addrspace(1) %92, i64 %103, !dbg !25
  %105 = sext i32 %96 to i64, !dbg !25
  %106 = getelementptr bfloat, ptr addrspace(1) %92, i64 %105, !dbg !25
  %107 = sext i32 %97 to i64, !dbg !25
  %108 = getelementptr bfloat, ptr addrspace(1) %92, i64 %107, !dbg !25
  %109 = sext i32 %98 to i64, !dbg !25
  %110 = getelementptr bfloat, ptr addrspace(1) %92, i64 %109, !dbg !25
  %111 = sext i32 %99 to i64, !dbg !25
  %112 = getelementptr bfloat, ptr addrspace(1) %92, i64 %111, !dbg !25
  %113 = sext i32 %100 to i64, !dbg !25
  %114 = getelementptr bfloat, ptr addrspace(1) %92, i64 %113, !dbg !25
  %115 = sext i32 %101 to i64, !dbg !25
  %116 = getelementptr bfloat, ptr addrspace(1) %92, i64 %115, !dbg !25
  %117 = sext i32 %102 to i64, !dbg !25
  %118 = getelementptr bfloat, ptr addrspace(1) %92, i64 %117, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %104, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %106, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %108, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %110, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %112, i32 0, i32 2), !dbg !17
  %119 = select i1 %34, ptr addrspace(1) %114, ptr addrspace(1) %104, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %119, i32 0, i32 2), !dbg !17
  %120 = select i1 %34, ptr addrspace(1) %116, ptr addrspace(1) %104, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %120, i32 0, i32 2), !dbg !17
  %121 = select i1 %34, ptr addrspace(1) %118, ptr addrspace(1) %104, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %121, i32 0, i32 2), !dbg !17
  br label %122, !dbg !16

122:                                              ; preds = %89, %122
  %123 = phi i32 [ 0, %89 ], [ %128, %122 ]
  %.idx = shl nuw nsw i32 %123, 4, !dbg !16
  %124 = getelementptr i8, ptr %66, i32 %.idx, !dbg !16
  store i32 0, ptr %124, align 8, !dbg !16
  %125 = getelementptr inbounds i32, ptr %124, i32 1, !dbg !16
  store i32 0, ptr %125, align 8, !dbg !16
  %126 = getelementptr inbounds i32, ptr %124, i32 2, !dbg !16
  store i32 0, ptr %126, align 8, !dbg !16
  %127 = getelementptr inbounds i32, ptr %124, i32 3, !dbg !16
  store i32 0, ptr %127, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %128 = add nuw nsw i32 %123, 1, !dbg !16
  %exitcond22.not = icmp eq i32 %128, 4, !dbg !16
  br i1 %exitcond22.not, label %129, label %122, !dbg !16

129:                                              ; preds = %122
  %130 = mul nsw i32 %93, 13, !dbg !26
  %131 = sext i32 %130 to i64, !dbg !27
  %132 = getelementptr i64, ptr addrspace(1) %36, i64 %131, !dbg !27
  %133 = getelementptr i64, ptr addrspace(1) %38, i64 %131, !dbg !27
  %134 = getelementptr i64, ptr addrspace(1) %40, i64 %131, !dbg !27
  %135 = getelementptr i64, ptr addrspace(1) %42, i64 %131, !dbg !27
  %136 = getelementptr i64, ptr addrspace(1) %44, i64 %131, !dbg !27
  %137 = getelementptr i64, ptr addrspace(1) %46, i64 %131, !dbg !27
  %138 = getelementptr i64, ptr addrspace(1) %48, i64 %131, !dbg !27
  %139 = getelementptr i64, ptr addrspace(1) %50, i64 %131, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %132, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %133, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %134, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %135, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %136, i32 0, i32 8), !dbg !16
  %140 = select i1 %34, ptr addrspace(1) %137, ptr addrspace(1) %132, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %140, i32 0, i32 8), !dbg !16
  %141 = select i1 %34, ptr addrspace(1) %138, ptr addrspace(1) %132, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %141, i32 0, i32 8), !dbg !16
  %142 = select i1 %34, ptr addrspace(1) %139, ptr addrspace(1) %132, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %142, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %143 = load i64, ptr %66, align 8, !dbg !16
  %144 = load i64, ptr %67, align 8, !dbg !16
  %145 = sitofp i64 %143 to float, !dbg !28
  %146 = sitofp i64 %144 to float, !dbg !28
  %147 = load bfloat, ptr %74, align 2, !dbg !17
  %148 = fpext bfloat %147 to float, !dbg !17
  %149 = load bfloat, ptr %75, align 2, !dbg !17
  %150 = fpext bfloat %149 to float, !dbg !17
  %151 = fmul float %145, %148, !dbg !29
  %152 = fmul float %146, %150, !dbg !29
  br label %153, !dbg !12

153:                                              ; preds = %129, %153
  %.pn716 = phi float [ %152, %129 ], [ %177, %153 ]
  %.pn915 = phi float [ %151, %129 ], [ %176, %153 ]
  %154 = phi i32 [ 1, %129 ], [ %178, %153 ]
  %155 = shl nuw nsw i32 %154, 1, !dbg !14
  %156 = or disjoint i32 %155, %17, !dbg !14
  %157 = or disjoint i32 %156, 1, !dbg !14
  %158 = icmp slt i32 %156, 13, !dbg !30
  %159 = icmp slt i32 %157, 13, !dbg !30
  %160 = getelementptr i64, ptr %66, i32 %155, !dbg !16
  %161 = load i64, ptr %160, align 8, !dbg !16
  %162 = getelementptr i8, ptr %160, i32 8, !dbg !16
  %163 = load i64, ptr %162, align 8, !dbg !16
  %164 = sitofp i64 %161 to float, !dbg !28
  %165 = sitofp i64 %163 to float, !dbg !28
  %166 = getelementptr bfloat, ptr %74, i32 %155, !dbg !17
  %167 = load bfloat, ptr %166, align 2, !dbg !17
  %168 = fpext bfloat %167 to float, !dbg !17
  %169 = getelementptr i8, ptr %166, i32 2, !dbg !17
  %170 = load bfloat, ptr %169, align 2, !dbg !17
  %171 = fpext bfloat %170 to float, !dbg !17
  %172 = fmul float %164, %168, !dbg !29
  %173 = fmul float %165, %171, !dbg !29
  %174 = select i1 %158, float %172, float 0.000000e+00, !dbg !31
  %175 = select i1 %159, float %173, float 0.000000e+00, !dbg !31
  %176 = fadd float %.pn915, %174, !dbg !32
  %177 = fadd float %.pn716, %175, !dbg !32
  %178 = add nuw nsw i32 %154, 1, !dbg !12
  %exitcond23.not = icmp eq i32 %178, 4, !dbg !12
  br i1 %exitcond23.not, label %179, label %153, !dbg !12

179:                                              ; preds = %153
  %180 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %181 = fadd float %176, %177, !dbg !32
  store float %181, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %53, label %182, label %186, !dbg !12

182:                                              ; preds = %179
  %183 = load float, ptr addrspace(2) %54, align 8, !dbg !12
  %184 = load float, ptr addrspace(2) %55, align 4, !dbg !12
  %185 = fadd float %183, %184, !dbg !32
  store float %185, ptr addrspace(2) %54, align 8, !dbg !12
  br label %186, !dbg !12

186:                                              ; preds = %182, %179
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %187 = load float, ptr addrspace(2) %54, align 8, !dbg !12
  br label %188, !dbg !7

188:                                              ; preds = %186, %188
  %.pn1118 = phi float [ %146, %186 ], [ %204, %188 ]
  %.pn1317 = phi float [ %145, %186 ], [ %203, %188 ]
  %189 = phi i32 [ 1, %186 ], [ %205, %188 ]
  %190 = shl nuw nsw i32 %189, 1, !dbg !14
  %191 = or disjoint i32 %190, %17, !dbg !14
  %192 = or disjoint i32 %191, 1, !dbg !14
  %193 = icmp slt i32 %191, 13, !dbg !30
  %194 = icmp slt i32 %192, 13, !dbg !30
  %195 = getelementptr i64, ptr %66, i32 %190, !dbg !16
  %196 = load i64, ptr %195, align 8, !dbg !16
  %197 = getelementptr i8, ptr %195, i32 8, !dbg !16
  %198 = load i64, ptr %197, align 8, !dbg !16
  %199 = sitofp i64 %196 to float, !dbg !28
  %200 = sitofp i64 %198 to float, !dbg !28
  %201 = select i1 %193, float %199, float 0.000000e+00, !dbg !33
  %202 = select i1 %194, float %200, float 0.000000e+00, !dbg !33
  %203 = fadd float %.pn1317, %201, !dbg !34
  %204 = fadd float %.pn1118, %202, !dbg !34
  %205 = add nuw nsw i32 %189, 1, !dbg !7
  %exitcond24.not = icmp eq i32 %205, 4, !dbg !7
  br i1 %exitcond24.not, label %206, label %188, !dbg !7

206:                                              ; preds = %188
  %207 = fadd float %203, %204, !dbg !34
  store float %207, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %53, label %208, label %212, !dbg !7

208:                                              ; preds = %206
  %209 = load float, ptr addrspace(2) %56, align 8, !dbg !7
  %210 = load float, ptr addrspace(2) %57, align 4, !dbg !7
  %211 = fadd float %209, %210, !dbg !34
  store float %211, ptr addrspace(2) %56, align 8, !dbg !7
  br label %212, !dbg !7

212:                                              ; preds = %208, %206
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %60, label %213, label %.critedge, !dbg !15

213:                                              ; preds = %212
  %214 = sext i32 %83 to i64, !dbg !35
  %215 = getelementptr float, ptr addrspace(1) %2, i64 %214, !dbg !35
  %216 = load float, ptr addrspace(2) %56, align 8, !dbg !7
  store float %187, ptr %65, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %215, ptr nonnull %65, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %217 = getelementptr float, ptr addrspace(1) %3, i64 %214, !dbg !36
  store float %216, ptr %65, align 4, !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %217, ptr nonnull %65, i32 0, i32 4), !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  br label %.critedge, !dbg !37

.critedge:                                        ; preds = %212, %61, %213
  %218 = add i32 %62, %12
  %219 = icmp slt i32 %218, %14
  br i1 %219, label %61, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge, %7
  ret void, !dbg !38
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

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #3

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly nocapture, i8, i64, i1 immarg) #4

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { nocallback nofree nounwind willreturn memory(argmem: write) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-complete/denseOnly")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 5, type: !5, scopeLine: 5, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/builds/denseOnly/site/triton/language")
!10 = !DILocation(line: 12, column: 33, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !13)
!13 = !DILocation(line: 11, column: 35, scope: !11)
!14 = !DILocation(line: 7, column: 18, scope: !4)
!15 = !DILocation(line: 17, column: 25, scope: !4)
!16 = !DILocation(line: 10, column: 34, scope: !4)
!17 = !DILocation(line: 9, column: 47, scope: !4)
!18 = !DILocation(line: 6, column: 25, scope: !4)
!19 = !DILocation(line: 6, column: 27, scope: !4)
!20 = !DILocation(line: 8, column: 20, scope: !4)
!21 = !DILocation(line: 9, column: 20, scope: !4)
!22 = !DILocation(line: 9, column: 16, scope: !4)
!23 = !DILocation(line: 9, column: 42, scope: !4)
!24 = !DILocation(line: 9, column: 37, scope: !4)
!25 = !DILocation(line: 9, column: 30, scope: !4)
!26 = !DILocation(line: 10, column: 24, scope: !4)
!27 = !DILocation(line: 10, column: 21, scope: !4)
!28 = !DILocation(line: 10, column: 80, scope: !4)
!29 = !DILocation(line: 11, column: 29, scope: !4)
!30 = !DILocation(line: 8, column: 12, scope: !4)
!31 = !DILocation(line: 11, column: 31, scope: !4)
!32 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !12)
!33 = !DILocation(line: 12, column: 29, scope: !4)
!34 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!35 = !DILocation(line: 17, column: 21, scope: !4)
!36 = !DILocation(line: 18, column: 21, scope: !4)
!37 = !DILocation(line: 18, column: 25, scope: !4)
!38 = !DILocation(line: 13, column: 4, scope: !4)
