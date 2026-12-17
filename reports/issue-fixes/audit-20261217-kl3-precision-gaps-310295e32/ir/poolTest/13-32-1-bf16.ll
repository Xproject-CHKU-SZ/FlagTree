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
  %34 = icmp slt i32 %21, 13
  %35 = icmp slt i32 %20, 13
  %36 = icmp slt i32 %19, 13
  %37 = sext i32 %17 to i64
  %38 = getelementptr i64, ptr addrspace(1) %1, i64 %37
  %39 = sext i32 %25 to i64
  %40 = getelementptr i64, ptr addrspace(1) %1, i64 %39
  %41 = sext i32 %24 to i64
  %42 = getelementptr i64, ptr addrspace(1) %1, i64 %41
  %43 = sext i32 %23 to i64
  %44 = getelementptr i64, ptr addrspace(1) %1, i64 %43
  %45 = sext i32 %22 to i64
  %46 = getelementptr i64, ptr addrspace(1) %1, i64 %45
  %47 = sext i32 %21 to i64
  %48 = getelementptr i64, ptr addrspace(1) %1, i64 %47
  %49 = sext i32 %20 to i64
  %50 = getelementptr i64, ptr addrspace(1) %1, i64 %49
  %51 = sext i32 %19 to i64
  %52 = getelementptr i64, ptr addrspace(1) %1, i64 %51
  %53 = and i32 %8, 1
  %54 = and i32 %8, -2
  %55 = icmp eq i32 %53, 0
  %56 = getelementptr float, ptr addrspace(2) @global_smem, i32 %54
  %57 = getelementptr i8, ptr addrspace(2) %56, i32 4
  %58 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %54
  %59 = getelementptr i8, ptr addrspace(2) %58, i32 4
  %60 = icmp eq i32 %15, 0
  %61 = icmp slt i32 %8, 64
  %62 = and i1 %61, %60
  br label %63

63:                                               ; preds = %.lr.ph, %.critedge
  %64 = phi i32 [ %11, %.lr.ph ], [ %225, %.critedge ]
  %65 = sdiv i32 %64, %6
  %66 = sdiv i32 %65, %5
  %67 = alloca [16 x float], align 4, !dbg !15
  %68 = alloca [8 x i64], align 8, !dbg !16
  %69 = getelementptr inbounds i8, ptr %68, i32 8, !dbg !16
  %70 = getelementptr inbounds i8, ptr %68, i32 16, !dbg !16
  %71 = getelementptr inbounds i8, ptr %68, i32 24, !dbg !16
  %72 = getelementptr inbounds i8, ptr %68, i32 32, !dbg !16
  %73 = getelementptr inbounds i8, ptr %68, i32 40, !dbg !16
  %74 = getelementptr inbounds i8, ptr %68, i32 48, !dbg !16
  %75 = getelementptr inbounds i8, ptr %68, i32 56, !dbg !16
  %76 = alloca [32 x bfloat], align 2, !dbg !17
  %77 = getelementptr inbounds i8, ptr %76, i32 2, !dbg !17
  %78 = getelementptr inbounds i8, ptr %76, i32 4, !dbg !17
  %79 = getelementptr inbounds i8, ptr %76, i32 6, !dbg !17
  %80 = getelementptr inbounds i8, ptr %76, i32 8, !dbg !17
  %81 = getelementptr inbounds i8, ptr %76, i32 10, !dbg !17
  %82 = getelementptr inbounds i8, ptr %76, i32 12, !dbg !17
  %83 = getelementptr inbounds i8, ptr %76, i32 14, !dbg !17
  %84 = shl i32 %66, 5, !dbg !18
  %85 = add i32 %84, %16, !dbg !19
  %86 = icmp slt i32 %85, 6144, !dbg !20
  br i1 %86, label %.preheader, label %.critedge

.preheader:                                       ; preds = %63, %.preheader
  %87 = phi i32 [ %90, %.preheader ], [ 0, %63 ]
  %.idx14 = shl nuw nsw i32 %87, 2, !dbg !17
  %88 = getelementptr i8, ptr %76, i32 %.idx14, !dbg !17
  store bfloat 0xR0000, ptr %88, align 2, !dbg !17
  %89 = getelementptr i8, ptr %88, i32 2, !dbg !17
  store bfloat 0xR0000, ptr %89, align 2, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %90 = add nuw nsw i32 %87, 1, !dbg !17
  %exitcond.not = icmp eq i32 %90, 4, !dbg !17
  br i1 %exitcond.not, label %91, label %.preheader, !dbg !17

91:                                               ; preds = %.preheader
  %92 = srem i32 %85, 384, !dbg !21
  %93 = sext i32 %92 to i64, !dbg !22
  %94 = getelementptr bfloat, ptr addrspace(1) %0, i64 %93, !dbg !22
  %95 = sdiv i32 %85, 384, !dbg !23
  %96 = mul i32 %95, 4992, !dbg !24
  %97 = add i32 %96, %26, !dbg !25
  %98 = add i32 %96, %27, !dbg !25
  %99 = add i32 %96, %28, !dbg !25
  %100 = add i32 %96, %29, !dbg !25
  %101 = add i32 %96, %30, !dbg !25
  %102 = add i32 %96, %32, !dbg !25
  %103 = add i32 %96, %33, !dbg !25
  %104 = sext i32 %97 to i64, !dbg !25
  %105 = getelementptr bfloat, ptr addrspace(1) %94, i64 %104, !dbg !25
  %106 = sext i32 %98 to i64, !dbg !25
  %107 = getelementptr bfloat, ptr addrspace(1) %94, i64 %106, !dbg !25
  %108 = sext i32 %99 to i64, !dbg !25
  %109 = getelementptr bfloat, ptr addrspace(1) %94, i64 %108, !dbg !25
  %110 = sext i32 %100 to i64, !dbg !25
  %111 = getelementptr bfloat, ptr addrspace(1) %94, i64 %110, !dbg !25
  %112 = sext i32 %101 to i64, !dbg !25
  %113 = getelementptr bfloat, ptr addrspace(1) %94, i64 %112, !dbg !25
  %114 = sext i32 %102 to i64, !dbg !25
  %115 = getelementptr bfloat, ptr addrspace(1) %94, i64 %114, !dbg !25
  %116 = sext i32 %103 to i64, !dbg !25
  %117 = getelementptr bfloat, ptr addrspace(1) %94, i64 %116, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %105, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %107, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %109, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %111, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %113, i32 0, i32 2), !dbg !17
  br i1 %34, label %118, label %122, !dbg !17

118:                                              ; preds = %91
  %119 = add i32 %96, %31, !dbg !25
  %120 = sext i32 %119 to i64, !dbg !25
  %121 = getelementptr bfloat, ptr addrspace(1) %94, i64 %120, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %121, i32 0, i32 2), !dbg !17
  br label %122, !dbg !17

122:                                              ; preds = %118, %91
  br i1 %35, label %123, label %124, !dbg !17

123:                                              ; preds = %122
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %115, i32 0, i32 2), !dbg !17
  br label %124, !dbg !17

124:                                              ; preds = %123, %122
  br i1 %36, label %125, label %.preheader34, !dbg !17

125:                                              ; preds = %124
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %117, i32 0, i32 2), !dbg !17
  br label %.preheader34, !dbg !17

.preheader34:                                     ; preds = %125, %124
  br label %126, !dbg !16

126:                                              ; preds = %.preheader34, %126
  %127 = phi i32 [ %132, %126 ], [ 0, %.preheader34 ]
  %.idx = shl nuw nsw i32 %127, 4, !dbg !16
  %128 = getelementptr i8, ptr %68, i32 %.idx, !dbg !16
  store i32 0, ptr %128, align 8, !dbg !16
  %129 = getelementptr inbounds i32, ptr %128, i32 1, !dbg !16
  store i32 0, ptr %129, align 8, !dbg !16
  %130 = getelementptr inbounds i32, ptr %128, i32 2, !dbg !16
  store i32 0, ptr %130, align 8, !dbg !16
  %131 = getelementptr inbounds i32, ptr %128, i32 3, !dbg !16
  store i32 0, ptr %131, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %132 = add nuw nsw i32 %127, 1, !dbg !16
  %exitcond22.not = icmp eq i32 %132, 4, !dbg !16
  br i1 %exitcond22.not, label %133, label %126, !dbg !16

133:                                              ; preds = %126
  %134 = mul nsw i32 %95, 13, !dbg !26
  %135 = sext i32 %134 to i64, !dbg !27
  %136 = getelementptr i64, ptr addrspace(1) %38, i64 %135, !dbg !27
  %137 = getelementptr i64, ptr addrspace(1) %40, i64 %135, !dbg !27
  %138 = getelementptr i64, ptr addrspace(1) %42, i64 %135, !dbg !27
  %139 = getelementptr i64, ptr addrspace(1) %44, i64 %135, !dbg !27
  %140 = getelementptr i64, ptr addrspace(1) %46, i64 %135, !dbg !27
  %141 = getelementptr i64, ptr addrspace(1) %50, i64 %135, !dbg !27
  %142 = getelementptr i64, ptr addrspace(1) %52, i64 %135, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %136, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %137, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %138, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %139, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %140, i32 0, i32 8), !dbg !16
  br i1 %34, label %143, label %145, !dbg !16

143:                                              ; preds = %133
  %144 = getelementptr i64, ptr addrspace(1) %48, i64 %135, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %144, i32 0, i32 8), !dbg !16
  br label %145, !dbg !16

145:                                              ; preds = %143, %133
  br i1 %35, label %146, label %147, !dbg !16

146:                                              ; preds = %145
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %141, i32 0, i32 8), !dbg !16
  br label %147, !dbg !16

147:                                              ; preds = %146, %145
  br i1 %36, label %148, label %149, !dbg !16

148:                                              ; preds = %147
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %142, i32 0, i32 8), !dbg !16
  br label %149, !dbg !16

149:                                              ; preds = %148, %147
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %150 = load i64, ptr %68, align 8, !dbg !16
  %151 = load i64, ptr %69, align 8, !dbg !16
  %152 = sitofp i64 %150 to float, !dbg !28
  %153 = sitofp i64 %151 to float, !dbg !28
  %154 = load bfloat, ptr %76, align 2, !dbg !17
  %155 = fpext bfloat %154 to float, !dbg !17
  %156 = load bfloat, ptr %77, align 2, !dbg !17
  %157 = fpext bfloat %156 to float, !dbg !17
  %158 = fmul float %152, %155, !dbg !29
  %159 = fmul float %153, %157, !dbg !29
  br label %160, !dbg !12

160:                                              ; preds = %149, %160
  %.pn716 = phi float [ %159, %149 ], [ %184, %160 ]
  %.pn915 = phi float [ %158, %149 ], [ %183, %160 ]
  %161 = phi i32 [ 1, %149 ], [ %185, %160 ]
  %162 = shl nuw nsw i32 %161, 1, !dbg !14
  %163 = or disjoint i32 %162, %17, !dbg !14
  %164 = or disjoint i32 %163, 1, !dbg !14
  %165 = icmp slt i32 %163, 13, !dbg !30
  %166 = icmp slt i32 %164, 13, !dbg !30
  %167 = getelementptr i64, ptr %68, i32 %162, !dbg !16
  %168 = load i64, ptr %167, align 8, !dbg !16
  %169 = getelementptr i8, ptr %167, i32 8, !dbg !16
  %170 = load i64, ptr %169, align 8, !dbg !16
  %171 = sitofp i64 %168 to float, !dbg !28
  %172 = sitofp i64 %170 to float, !dbg !28
  %173 = getelementptr bfloat, ptr %76, i32 %162, !dbg !17
  %174 = load bfloat, ptr %173, align 2, !dbg !17
  %175 = fpext bfloat %174 to float, !dbg !17
  %176 = getelementptr i8, ptr %173, i32 2, !dbg !17
  %177 = load bfloat, ptr %176, align 2, !dbg !17
  %178 = fpext bfloat %177 to float, !dbg !17
  %179 = fmul float %171, %175, !dbg !29
  %180 = fmul float %172, %178, !dbg !29
  %181 = select i1 %165, float %179, float 0.000000e+00, !dbg !31
  %182 = select i1 %166, float %180, float 0.000000e+00, !dbg !31
  %183 = fadd float %.pn915, %181, !dbg !32
  %184 = fadd float %.pn716, %182, !dbg !32
  %185 = add nuw nsw i32 %161, 1, !dbg !12
  %exitcond23.not = icmp eq i32 %185, 4, !dbg !12
  br i1 %exitcond23.not, label %186, label %160, !dbg !12

186:                                              ; preds = %160
  %187 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %188 = fadd float %183, %184, !dbg !32
  store float %188, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %55, label %189, label %193, !dbg !12

189:                                              ; preds = %186
  %190 = load float, ptr addrspace(2) %56, align 8, !dbg !12
  %191 = load float, ptr addrspace(2) %57, align 4, !dbg !12
  %192 = fadd float %190, %191, !dbg !32
  store float %192, ptr addrspace(2) %56, align 8, !dbg !12
  br label %193, !dbg !12

193:                                              ; preds = %189, %186
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %194 = load float, ptr addrspace(2) %56, align 8, !dbg !12
  br label %195, !dbg !7

195:                                              ; preds = %193, %195
  %.pn1118 = phi float [ %153, %193 ], [ %211, %195 ]
  %.pn1317 = phi float [ %152, %193 ], [ %210, %195 ]
  %196 = phi i32 [ 1, %193 ], [ %212, %195 ]
  %197 = shl nuw nsw i32 %196, 1, !dbg !14
  %198 = or disjoint i32 %197, %17, !dbg !14
  %199 = or disjoint i32 %198, 1, !dbg !14
  %200 = icmp slt i32 %198, 13, !dbg !30
  %201 = icmp slt i32 %199, 13, !dbg !30
  %202 = getelementptr i64, ptr %68, i32 %197, !dbg !16
  %203 = load i64, ptr %202, align 8, !dbg !16
  %204 = getelementptr i8, ptr %202, i32 8, !dbg !16
  %205 = load i64, ptr %204, align 8, !dbg !16
  %206 = sitofp i64 %203 to float, !dbg !28
  %207 = sitofp i64 %205 to float, !dbg !28
  %208 = select i1 %200, float %206, float 0.000000e+00, !dbg !33
  %209 = select i1 %201, float %207, float 0.000000e+00, !dbg !33
  %210 = fadd float %.pn1317, %208, !dbg !34
  %211 = fadd float %.pn1118, %209, !dbg !34
  %212 = add nuw nsw i32 %196, 1, !dbg !7
  %exitcond24.not = icmp eq i32 %212, 4, !dbg !7
  br i1 %exitcond24.not, label %213, label %195, !dbg !7

213:                                              ; preds = %195
  %214 = fadd float %210, %211, !dbg !34
  store float %214, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %55, label %215, label %219, !dbg !7

215:                                              ; preds = %213
  %216 = load float, ptr addrspace(2) %58, align 8, !dbg !7
  %217 = load float, ptr addrspace(2) %59, align 4, !dbg !7
  %218 = fadd float %216, %217, !dbg !34
  store float %218, ptr addrspace(2) %58, align 8, !dbg !7
  br label %219, !dbg !7

219:                                              ; preds = %215, %213
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %62, label %220, label %.critedge, !dbg !15

220:                                              ; preds = %219
  %221 = sext i32 %85 to i64, !dbg !35
  %222 = getelementptr float, ptr addrspace(1) %2, i64 %221, !dbg !35
  %223 = load float, ptr addrspace(2) %58, align 8, !dbg !7
  store float %194, ptr %67, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %222, ptr nonnull %67, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %224 = getelementptr float, ptr addrspace(1) %3, i64 %221, !dbg !36
  store float %223, ptr %67, align 4, !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %224, ptr nonnull %67, i32 0, i32 4), !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  br label %.critedge, !dbg !37

.critedge:                                        ; preds = %219, %63, %220
  %225 = add i32 %64, %12
  %226 = icmp slt i32 %225, %14
  br i1 %226, label %63, label %._crit_edge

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
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-complete/poolTest")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 7, type: !5, scopeLine: 7, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/builds/poolTest/site/triton/language")
!10 = !DILocation(line: 14, column: 33, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !13)
!13 = !DILocation(line: 13, column: 35, scope: !11)
!14 = !DILocation(line: 9, column: 18, scope: !4)
!15 = !DILocation(line: 16, column: 27, scope: !4)
!16 = !DILocation(line: 12, column: 34, scope: !4)
!17 = !DILocation(line: 11, column: 47, scope: !4)
!18 = !DILocation(line: 8, column: 25, scope: !4)
!19 = !DILocation(line: 8, column: 27, scope: !4)
!20 = !DILocation(line: 10, column: 20, scope: !4)
!21 = !DILocation(line: 11, column: 20, scope: !4)
!22 = !DILocation(line: 11, column: 16, scope: !4)
!23 = !DILocation(line: 11, column: 42, scope: !4)
!24 = !DILocation(line: 11, column: 37, scope: !4)
!25 = !DILocation(line: 11, column: 30, scope: !4)
!26 = !DILocation(line: 12, column: 24, scope: !4)
!27 = !DILocation(line: 12, column: 21, scope: !4)
!28 = !DILocation(line: 12, column: 80, scope: !4)
!29 = !DILocation(line: 13, column: 29, scope: !4)
!30 = !DILocation(line: 10, column: 12, scope: !4)
!31 = !DILocation(line: 13, column: 31, scope: !4)
!32 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !12)
!33 = !DILocation(line: 14, column: 29, scope: !4)
!34 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!35 = !DILocation(line: 16, column: 21, scope: !4)
!36 = !DILocation(line: 17, column: 21, scope: !4)
!37 = !DILocation(line: 17, column: 27, scope: !4)
!38 = !DILocation(line: 15, column: 4, scope: !4)
