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
  %17 = shl nsw i32 %15, 4, !dbg !14
  %18 = icmp slt i32 %11, %14
  br i1 %18, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %7
  %19 = mul nsw i32 %15, 6144
  %invariant.op = or disjoint i32 %19, 384
  %invariant.op19 = or disjoint i32 %19, 768
  %invariant.op21 = or disjoint i32 %19, 1152
  %invariant.op23 = or disjoint i32 %19, 1536
  %invariant.op25 = or disjoint i32 %19, 1920
  %invariant.op27 = add nsw i32 %19, 2304
  %invariant.op29 = add nsw i32 %19, 2688
  %invariant.op31 = add nsw i32 %19, 3072
  %invariant.op33 = add nsw i32 %19, 3456
  %invariant.op35 = add nsw i32 %19, 3840
  %invariant.op37 = add nsw i32 %19, 4224
  %invariant.op39 = add nsw i32 %19, 4608
  %invariant.op41 = add nsw i32 %19, 4992
  %invariant.op43 = add nsw i32 %19, 5376
  %invariant.op45 = add nsw i32 %19, 5760
  %20 = icmp slt i32 %15, 1
  %21 = sext i32 %17 to i64
  %22 = getelementptr i64, ptr addrspace(1) %1, i64 %21
  %23 = and i32 %8, 1
  %24 = and i32 %8, -2
  %25 = icmp eq i32 %23, 0
  %26 = getelementptr float, ptr addrspace(2) @global_smem, i32 %24
  %27 = getelementptr i8, ptr addrspace(2) %26, i32 4
  %28 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %24
  %29 = getelementptr i8, ptr addrspace(2) %28, i32 4
  %30 = icmp eq i32 %15, 0
  %31 = icmp slt i32 %8, 64
  %32 = and i1 %31, %30
  br label %33

33:                                               ; preds = %.lr.ph, %.critedge
  %34 = phi i32 [ %11, %.lr.ph ], [ %185, %.critedge ]
  %35 = sdiv i32 %34, %6
  %36 = sdiv i32 %35, %5
  %37 = alloca [16 x float], align 4, !dbg !15
  %38 = alloca [16 x i64], align 8, !dbg !16
  %39 = alloca [16 x float], align 4, !dbg !17
  %40 = getelementptr inbounds i8, ptr %39, i32 4, !dbg !17
  %41 = getelementptr inbounds i8, ptr %39, i32 8, !dbg !17
  %42 = getelementptr inbounds i8, ptr %39, i32 12, !dbg !17
  %43 = getelementptr inbounds i8, ptr %39, i32 16, !dbg !17
  %44 = getelementptr inbounds i8, ptr %39, i32 20, !dbg !17
  %45 = getelementptr inbounds i8, ptr %39, i32 24, !dbg !17
  %46 = getelementptr inbounds i8, ptr %39, i32 28, !dbg !17
  %47 = getelementptr inbounds i8, ptr %39, i32 32, !dbg !17
  %48 = getelementptr inbounds i8, ptr %39, i32 36, !dbg !17
  %49 = getelementptr inbounds i8, ptr %39, i32 40, !dbg !17
  %50 = getelementptr inbounds i8, ptr %39, i32 44, !dbg !17
  %51 = getelementptr inbounds i8, ptr %39, i32 48, !dbg !17
  %52 = getelementptr inbounds i8, ptr %39, i32 52, !dbg !17
  %53 = getelementptr inbounds i8, ptr %39, i32 56, !dbg !17
  %54 = getelementptr inbounds i8, ptr %39, i32 60, !dbg !17
  %55 = shl i32 %36, 5, !dbg !18
  %56 = add i32 %55, %16, !dbg !19
  %57 = icmp slt i32 %56, 6144, !dbg !20
  br i1 %57, label %.preheader, label %.critedge

.preheader:                                       ; preds = %33, %.preheader
  %58 = phi i32 [ %61, %.preheader ], [ 0, %33 ]
  %.idx14 = shl nuw nsw i32 %58, 3, !dbg !17
  %59 = getelementptr i8, ptr %39, i32 %.idx14, !dbg !17
  store float 0.000000e+00, ptr %59, align 4, !dbg !17
  %60 = getelementptr i8, ptr %59, i32 4, !dbg !17
  store float 0.000000e+00, ptr %60, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %61 = add nuw nsw i32 %58, 1, !dbg !17
  %exitcond.not = icmp eq i32 %61, 8, !dbg !17
  br i1 %exitcond.not, label %62, label %.preheader, !dbg !17

62:                                               ; preds = %.preheader
  %63 = srem i32 %56, 384, !dbg !21
  %64 = sext i32 %63 to i64, !dbg !22
  %65 = getelementptr float, ptr addrspace(1) %0, i64 %64, !dbg !22
  %66 = sdiv i32 %56, 384, !dbg !23
  %67 = mul i32 %66, 6912, !dbg !24
  %68 = add i32 %67, %19, !dbg !25
  %.reass = add i32 %67, %invariant.op
  %.reass20 = add i32 %67, %invariant.op19
  %.reass22 = add i32 %67, %invariant.op21
  %.reass24 = add i32 %67, %invariant.op23
  %.reass26 = add i32 %67, %invariant.op25
  %.reass28 = add i32 %67, %invariant.op27
  %.reass30 = add i32 %67, %invariant.op29
  %.reass32 = add i32 %67, %invariant.op31
  %.reass34 = add i32 %67, %invariant.op33
  %.reass36 = add i32 %67, %invariant.op35
  %.reass38 = add i32 %67, %invariant.op37
  %.reass40 = add i32 %67, %invariant.op39
  %.reass42 = add i32 %67, %invariant.op41
  %.reass44 = add i32 %67, %invariant.op43
  %.reass46 = add i32 %67, %invariant.op45
  %69 = sext i32 %68 to i64, !dbg !25
  %70 = getelementptr float, ptr addrspace(1) %65, i64 %69, !dbg !25
  %71 = sext i32 %.reass to i64, !dbg !25
  %72 = getelementptr float, ptr addrspace(1) %65, i64 %71, !dbg !25
  %73 = sext i32 %.reass20 to i64, !dbg !25
  %74 = getelementptr float, ptr addrspace(1) %65, i64 %73, !dbg !25
  %75 = sext i32 %.reass22 to i64, !dbg !25
  %76 = getelementptr float, ptr addrspace(1) %65, i64 %75, !dbg !25
  %77 = sext i32 %.reass24 to i64, !dbg !25
  %78 = getelementptr float, ptr addrspace(1) %65, i64 %77, !dbg !25
  %79 = sext i32 %.reass26 to i64, !dbg !25
  %80 = getelementptr float, ptr addrspace(1) %65, i64 %79, !dbg !25
  %81 = sext i32 %.reass28 to i64, !dbg !25
  %82 = getelementptr float, ptr addrspace(1) %65, i64 %81, !dbg !25
  %83 = sext i32 %.reass30 to i64, !dbg !25
  %84 = getelementptr float, ptr addrspace(1) %65, i64 %83, !dbg !25
  %85 = sext i32 %.reass32 to i64, !dbg !25
  %86 = getelementptr float, ptr addrspace(1) %65, i64 %85, !dbg !25
  %87 = sext i32 %.reass34 to i64, !dbg !25
  %88 = getelementptr float, ptr addrspace(1) %65, i64 %87, !dbg !25
  %89 = sext i32 %.reass36 to i64, !dbg !25
  %90 = getelementptr float, ptr addrspace(1) %65, i64 %89, !dbg !25
  %91 = sext i32 %.reass38 to i64, !dbg !25
  %92 = getelementptr float, ptr addrspace(1) %65, i64 %91, !dbg !25
  %93 = sext i32 %.reass40 to i64, !dbg !25
  %94 = getelementptr float, ptr addrspace(1) %65, i64 %93, !dbg !25
  %95 = sext i32 %.reass42 to i64, !dbg !25
  %96 = getelementptr float, ptr addrspace(1) %65, i64 %95, !dbg !25
  %97 = sext i32 %.reass44 to i64, !dbg !25
  %98 = getelementptr float, ptr addrspace(1) %65, i64 %97, !dbg !25
  %99 = sext i32 %.reass46 to i64, !dbg !25
  %100 = getelementptr float, ptr addrspace(1) %65, i64 %99, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %70, i32 0, i32 4), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %72, i32 0, i32 4), !dbg !17
  %101 = select i1 %20, ptr addrspace(1) %74, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %101, i32 0, i32 4), !dbg !17
  %102 = select i1 %20, ptr addrspace(1) %76, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %102, i32 0, i32 4), !dbg !17
  %103 = select i1 %20, ptr addrspace(1) %78, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %103, i32 0, i32 4), !dbg !17
  %104 = select i1 %20, ptr addrspace(1) %80, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %104, i32 0, i32 4), !dbg !17
  %105 = select i1 %20, ptr addrspace(1) %82, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %105, i32 0, i32 4), !dbg !17
  %106 = select i1 %20, ptr addrspace(1) %84, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %106, i32 0, i32 4), !dbg !17
  %107 = select i1 %20, ptr addrspace(1) %86, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %107, i32 0, i32 4), !dbg !17
  %108 = select i1 %20, ptr addrspace(1) %88, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %108, i32 0, i32 4), !dbg !17
  %109 = select i1 %20, ptr addrspace(1) %90, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %109, i32 0, i32 4), !dbg !17
  %110 = select i1 %20, ptr addrspace(1) %92, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %110, i32 0, i32 4), !dbg !17
  %111 = select i1 %20, ptr addrspace(1) %94, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %111, i32 0, i32 4), !dbg !17
  %112 = select i1 %20, ptr addrspace(1) %96, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %112, i32 0, i32 4), !dbg !17
  %113 = select i1 %20, ptr addrspace(1) %98, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %113, i32 0, i32 4), !dbg !17
  %114 = select i1 %20, ptr addrspace(1) %100, ptr addrspace(1) %70, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %114, i32 0, i32 4), !dbg !17
  br label %115, !dbg !16

115:                                              ; preds = %62, %115
  %116 = phi i32 [ 0, %62 ], [ %121, %115 ]
  %.idx = shl nuw nsw i32 %116, 4, !dbg !16
  %117 = getelementptr i8, ptr %38, i32 %.idx, !dbg !16
  store i32 0, ptr %117, align 8, !dbg !16
  %118 = getelementptr inbounds i32, ptr %117, i32 1, !dbg !16
  store i32 0, ptr %118, align 8, !dbg !16
  %119 = getelementptr inbounds i32, ptr %117, i32 2, !dbg !16
  store i32 0, ptr %119, align 8, !dbg !16
  %120 = getelementptr inbounds i32, ptr %117, i32 3, !dbg !16
  store i32 0, ptr %120, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %121 = add nuw nsw i32 %116, 1, !dbg !16
  %exitcond50.not = icmp eq i32 %121, 8, !dbg !16
  br i1 %exitcond50.not, label %122, label %115, !dbg !16

122:                                              ; preds = %115
  %123 = mul nsw i32 %66, 18, !dbg !26
  %124 = sext i32 %123 to i64, !dbg !27
  %125 = getelementptr i64, ptr addrspace(1) %22, i64 %124, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %125, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %126 = load i64, ptr %38, align 8, !dbg !16
  %127 = sitofp i64 %126 to float, !dbg !28
  %128 = load float, ptr %39, align 4, !dbg !17
  %129 = load float, ptr %40, align 4, !dbg !17
  %130 = fmul float %128, %127, !dbg !29
  %131 = fmul float %129, %127, !dbg !29
  br label %132, !dbg !12

132:                                              ; preds = %122, %132
  %.pn716 = phi float [ %131, %122 ], [ %148, %132 ]
  %.pn915 = phi float [ %130, %122 ], [ %147, %132 ]
  %133 = phi i32 [ 1, %122 ], [ %149, %132 ]
  %134 = shl nuw nsw i32 %133, 1, !dbg !14
  %135 = or disjoint i32 %134, %17, !dbg !14
  %136 = or disjoint i32 %135, 1, !dbg !14
  %137 = icmp slt i32 %135, 18, !dbg !30
  %138 = icmp slt i32 %136, 18, !dbg !30
  %139 = getelementptr float, ptr %39, i32 %134, !dbg !17
  %140 = load float, ptr %139, align 4, !dbg !17
  %141 = getelementptr i8, ptr %139, i32 4, !dbg !17
  %142 = load float, ptr %141, align 4, !dbg !17
  %143 = fmul float %140, %127, !dbg !29
  %144 = fmul float %142, %127, !dbg !29
  %145 = select i1 %137, float %143, float 0.000000e+00, !dbg !31
  %146 = select i1 %138, float %144, float 0.000000e+00, !dbg !31
  %147 = fadd float %.pn915, %145, !dbg !32
  %148 = fadd float %.pn716, %146, !dbg !32
  %149 = add nuw nsw i32 %133, 1, !dbg !12
  %exitcond51.not = icmp eq i32 %149, 8, !dbg !12
  br i1 %exitcond51.not, label %150, label %132, !dbg !12

150:                                              ; preds = %132
  %151 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %152 = fadd float %147, %148, !dbg !32
  store float %152, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %25, label %153, label %157, !dbg !12

153:                                              ; preds = %150
  %154 = load float, ptr addrspace(2) %26, align 8, !dbg !12
  %155 = load float, ptr addrspace(2) %27, align 4, !dbg !12
  %156 = fadd float %154, %155, !dbg !32
  store float %156, ptr addrspace(2) %26, align 8, !dbg !12
  br label %157, !dbg !12

157:                                              ; preds = %153, %150
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %158 = load float, ptr addrspace(2) %26, align 8, !dbg !12
  %159 = load i64, ptr %38, align 8
  %160 = sitofp i64 %159 to float
  br label %161, !dbg !7

161:                                              ; preds = %157, %161
  %.pn1118 = phi float [ %127, %157 ], [ %171, %161 ]
  %.pn1317 = phi float [ %127, %157 ], [ %170, %161 ]
  %162 = phi i32 [ 1, %157 ], [ %172, %161 ]
  %163 = shl nuw nsw i32 %162, 1, !dbg !14
  %164 = add nuw nsw i32 %163, %17, !dbg !14
  %165 = or disjoint i32 %164, 1, !dbg !14
  %166 = icmp slt i32 %164, 18, !dbg !30
  %167 = icmp slt i32 %165, 18, !dbg !30
  %168 = select i1 %166, float %160, float 0.000000e+00, !dbg !33
  %169 = select i1 %167, float %160, float 0.000000e+00, !dbg !33
  %170 = fadd float %.pn1317, %168, !dbg !34
  %171 = fadd float %.pn1118, %169, !dbg !34
  %172 = add nuw nsw i32 %162, 1, !dbg !7
  %exitcond52.not = icmp eq i32 %172, 8, !dbg !7
  br i1 %exitcond52.not, label %173, label %161, !dbg !7

173:                                              ; preds = %161
  %174 = fadd float %170, %171, !dbg !34
  store float %174, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %25, label %175, label %179, !dbg !7

175:                                              ; preds = %173
  %176 = load float, ptr addrspace(2) %28, align 8, !dbg !7
  %177 = load float, ptr addrspace(2) %29, align 4, !dbg !7
  %178 = fadd float %176, %177, !dbg !34
  store float %178, ptr addrspace(2) %28, align 8, !dbg !7
  br label %179, !dbg !7

179:                                              ; preds = %175, %173
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %32, label %180, label %.critedge, !dbg !15

180:                                              ; preds = %179
  %181 = sext i32 %56 to i64, !dbg !35
  %182 = getelementptr float, ptr addrspace(1) %2, i64 %181, !dbg !35
  %183 = load float, ptr addrspace(2) %28, align 8, !dbg !7
  store float %158, ptr %37, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %182, ptr nonnull %37, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %184 = getelementptr float, ptr addrspace(1) %3, i64 %181, !dbg !36
  store float %183, ptr %37, align 4, !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %184, ptr nonnull %37, i32 0, i32 4), !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  br label %.critedge, !dbg !37

.critedge:                                        ; preds = %179, %33, %180
  %185 = add i32 %34, %12
  %186 = icmp slt i32 %185, %14
  br i1 %186, label %33, label %._crit_edge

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
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-isolate/base")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 5, type: !5, scopeLine: 5, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/builds/base/site/triton/language")
!10 = !DILocation(line: 12, column: 33, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !13)
!13 = !DILocation(line: 11, column: 35, scope: !11)
!14 = !DILocation(line: 6, column: 39, scope: !4)
!15 = !DILocation(line: 14, column: 27, scope: !4)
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
!35 = !DILocation(line: 14, column: 21, scope: !4)
!36 = !DILocation(line: 15, column: 21, scope: !4)
!37 = !DILocation(line: 15, column: 27, scope: !4)
!38 = !DILocation(line: 13, column: 4, scope: !4)
