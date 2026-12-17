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
  %15 = icmp slt i32 %11, %14
  br i1 %15, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %7
  %16 = srem i32 %8, 2, !dbg !14
  %17 = shl nsw i32 %16, 3, !dbg !14
  %18 = or disjoint i32 %17, 7, !dbg !14
  %19 = or disjoint i32 %17, 6, !dbg !14
  %20 = or disjoint i32 %17, 5, !dbg !14
  %21 = or disjoint i32 %17, 4, !dbg !14
  %22 = or disjoint i32 %17, 3, !dbg !14
  %23 = or disjoint i32 %17, 2, !dbg !14
  %24 = or disjoint i32 %17, 1, !dbg !14
  %25 = sdiv i32 %8, 2
  %26 = mul nsw i32 %16, 3072
  %27 = mul nsw i32 %24, 384
  %28 = mul nsw i32 %23, 384
  %29 = mul nsw i32 %22, 384
  %30 = mul nsw i32 %21, 384
  %31 = mul nsw i32 %20, 384
  %32 = mul nsw i32 %19, 384
  %33 = mul nsw i32 %18, 384
  %34 = sext i32 %17 to i64
  %35 = getelementptr i64, ptr addrspace(1) %1, i64 %34
  %36 = sext i32 %24 to i64
  %37 = getelementptr i64, ptr addrspace(1) %1, i64 %36
  %38 = sext i32 %23 to i64
  %39 = getelementptr i64, ptr addrspace(1) %1, i64 %38
  %40 = sext i32 %22 to i64
  %41 = getelementptr i64, ptr addrspace(1) %1, i64 %40
  %42 = sext i32 %21 to i64
  %43 = getelementptr i64, ptr addrspace(1) %1, i64 %42
  %44 = sext i32 %20 to i64
  %45 = getelementptr i64, ptr addrspace(1) %1, i64 %44
  %46 = sext i32 %19 to i64
  %47 = getelementptr i64, ptr addrspace(1) %1, i64 %46
  %48 = sext i32 %18 to i64
  %49 = getelementptr i64, ptr addrspace(1) %1, i64 %48
  %50 = and i32 %8, 1
  %51 = and i32 %8, -2
  %52 = icmp eq i32 %50, 0
  %53 = getelementptr float, ptr addrspace(2) @global_smem, i32 %51
  %54 = getelementptr i8, ptr addrspace(2) %53, i32 4
  %55 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %51
  %56 = getelementptr i8, ptr addrspace(2) %55, i32 4
  %57 = icmp eq i32 %16, 0
  %58 = icmp slt i32 %8, 64
  %59 = and i1 %58, %57
  br label %60

60:                                               ; preds = %.lr.ph, %.critedge
  %61 = phi i32 [ %11, %.lr.ph ], [ %198, %.critedge ]
  %62 = sdiv i32 %61, %6
  %63 = sdiv i32 %62, %5
  %64 = alloca [16 x float], align 4, !dbg !15
  %65 = alloca [8 x i64], align 8, !dbg !16
  %66 = getelementptr inbounds i8, ptr %65, i32 8, !dbg !16
  %67 = getelementptr inbounds i8, ptr %65, i32 16, !dbg !16
  %68 = getelementptr inbounds i8, ptr %65, i32 24, !dbg !16
  %69 = getelementptr inbounds i8, ptr %65, i32 32, !dbg !16
  %70 = getelementptr inbounds i8, ptr %65, i32 40, !dbg !16
  %71 = getelementptr inbounds i8, ptr %65, i32 48, !dbg !16
  %72 = getelementptr inbounds i8, ptr %65, i32 56, !dbg !16
  %73 = alloca [32 x bfloat], align 2, !dbg !17
  %74 = getelementptr inbounds i8, ptr %73, i32 2, !dbg !17
  %75 = getelementptr inbounds i8, ptr %73, i32 4, !dbg !17
  %76 = getelementptr inbounds i8, ptr %73, i32 6, !dbg !17
  %77 = getelementptr inbounds i8, ptr %73, i32 8, !dbg !17
  %78 = getelementptr inbounds i8, ptr %73, i32 10, !dbg !17
  %79 = getelementptr inbounds i8, ptr %73, i32 12, !dbg !17
  %80 = getelementptr inbounds i8, ptr %73, i32 14, !dbg !17
  %81 = shl i32 %63, 5, !dbg !18
  %82 = add i32 %81, %25, !dbg !19
  %83 = icmp slt i32 %82, 6144, !dbg !20
  br i1 %83, label %.preheader, label %.critedge

.preheader:                                       ; preds = %60, %.preheader
  %84 = phi i32 [ %87, %.preheader ], [ 0, %60 ]
  %.idx14 = shl nuw nsw i32 %84, 2, !dbg !17
  %85 = getelementptr i8, ptr %73, i32 %.idx14, !dbg !17
  store bfloat 0xR0000, ptr %85, align 2, !dbg !17
  %86 = getelementptr i8, ptr %85, i32 2, !dbg !17
  store bfloat 0xR0000, ptr %86, align 2, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %87 = add nuw nsw i32 %84, 1, !dbg !17
  %exitcond.not = icmp eq i32 %87, 4, !dbg !17
  br i1 %exitcond.not, label %88, label %.preheader, !dbg !17

88:                                               ; preds = %.preheader
  %89 = srem i32 %82, 384, !dbg !21
  %90 = sext i32 %89 to i64, !dbg !22
  %91 = getelementptr bfloat, ptr addrspace(1) %0, i64 %90, !dbg !22
  %92 = sdiv i32 %82, 384, !dbg !23
  %93 = mul i32 %92, 6144, !dbg !24
  %94 = add i32 %93, %26, !dbg !25
  %95 = add i32 %93, %27, !dbg !25
  %96 = add i32 %93, %28, !dbg !25
  %97 = add i32 %93, %29, !dbg !25
  %98 = add i32 %93, %30, !dbg !25
  %99 = add i32 %93, %31, !dbg !25
  %100 = add i32 %93, %32, !dbg !25
  %101 = add i32 %93, %33, !dbg !25
  %102 = sext i32 %94 to i64, !dbg !25
  %103 = getelementptr bfloat, ptr addrspace(1) %91, i64 %102, !dbg !25
  %104 = sext i32 %95 to i64, !dbg !25
  %105 = getelementptr bfloat, ptr addrspace(1) %91, i64 %104, !dbg !25
  %106 = sext i32 %96 to i64, !dbg !25
  %107 = getelementptr bfloat, ptr addrspace(1) %91, i64 %106, !dbg !25
  %108 = sext i32 %97 to i64, !dbg !25
  %109 = getelementptr bfloat, ptr addrspace(1) %91, i64 %108, !dbg !25
  %110 = sext i32 %98 to i64, !dbg !25
  %111 = getelementptr bfloat, ptr addrspace(1) %91, i64 %110, !dbg !25
  %112 = sext i32 %99 to i64, !dbg !25
  %113 = getelementptr bfloat, ptr addrspace(1) %91, i64 %112, !dbg !25
  %114 = sext i32 %100 to i64, !dbg !25
  %115 = getelementptr bfloat, ptr addrspace(1) %91, i64 %114, !dbg !25
  %116 = sext i32 %101 to i64, !dbg !25
  %117 = getelementptr bfloat, ptr addrspace(1) %91, i64 %116, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %103, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %105, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %107, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %109, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %111, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %113, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %115, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %117, i32 0, i32 2), !dbg !17
  br label %118, !dbg !16

118:                                              ; preds = %88, %118
  %119 = phi i32 [ 0, %88 ], [ %124, %118 ]
  %.idx = shl nuw nsw i32 %119, 4, !dbg !16
  %120 = getelementptr i8, ptr %65, i32 %.idx, !dbg !16
  store i32 0, ptr %120, align 8, !dbg !16
  %121 = getelementptr inbounds i32, ptr %120, i32 1, !dbg !16
  store i32 0, ptr %121, align 8, !dbg !16
  %122 = getelementptr inbounds i32, ptr %120, i32 2, !dbg !16
  store i32 0, ptr %122, align 8, !dbg !16
  %123 = getelementptr inbounds i32, ptr %120, i32 3, !dbg !16
  store i32 0, ptr %123, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %124 = add nuw nsw i32 %119, 1, !dbg !16
  %exitcond22.not = icmp eq i32 %124, 4, !dbg !16
  br i1 %exitcond22.not, label %125, label %118, !dbg !16

125:                                              ; preds = %118
  %126 = shl nsw i32 %92, 4, !dbg !26
  %127 = sext i32 %126 to i64, !dbg !27
  %128 = getelementptr i64, ptr addrspace(1) %35, i64 %127, !dbg !27
  %129 = getelementptr i64, ptr addrspace(1) %37, i64 %127, !dbg !27
  %130 = getelementptr i64, ptr addrspace(1) %39, i64 %127, !dbg !27
  %131 = getelementptr i64, ptr addrspace(1) %41, i64 %127, !dbg !27
  %132 = getelementptr i64, ptr addrspace(1) %43, i64 %127, !dbg !27
  %133 = getelementptr i64, ptr addrspace(1) %45, i64 %127, !dbg !27
  %134 = getelementptr i64, ptr addrspace(1) %47, i64 %127, !dbg !27
  %135 = getelementptr i64, ptr addrspace(1) %49, i64 %127, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %128, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %129, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %130, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %131, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %132, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %133, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %134, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %135, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %136 = load i64, ptr %65, align 8, !dbg !16
  %137 = load i64, ptr %66, align 8, !dbg !16
  %138 = sitofp i64 %136 to float, !dbg !28
  %139 = sitofp i64 %137 to float, !dbg !28
  %140 = load bfloat, ptr %73, align 2, !dbg !17
  %141 = fpext bfloat %140 to float, !dbg !17
  %142 = load bfloat, ptr %74, align 2, !dbg !17
  %143 = fpext bfloat %142 to float, !dbg !17
  %144 = fmul float %138, %141, !dbg !29
  %145 = fmul float %139, %143, !dbg !29
  br label %146, !dbg !12

146:                                              ; preds = %125, %146
  %.pn716 = phi float [ %145, %125 ], [ %164, %146 ]
  %.pn915 = phi float [ %144, %125 ], [ %163, %146 ]
  %147 = phi i32 [ 1, %125 ], [ %165, %146 ]
  %148 = shl nuw nsw i32 %147, 1, !dbg !14
  %149 = getelementptr i64, ptr %65, i32 %148, !dbg !16
  %150 = load i64, ptr %149, align 8, !dbg !16
  %151 = getelementptr i8, ptr %149, i32 8, !dbg !16
  %152 = load i64, ptr %151, align 8, !dbg !16
  %153 = sitofp i64 %150 to float, !dbg !28
  %154 = sitofp i64 %152 to float, !dbg !28
  %155 = getelementptr bfloat, ptr %73, i32 %148, !dbg !17
  %156 = load bfloat, ptr %155, align 2, !dbg !17
  %157 = fpext bfloat %156 to float, !dbg !17
  %158 = getelementptr i8, ptr %155, i32 2, !dbg !17
  %159 = load bfloat, ptr %158, align 2, !dbg !17
  %160 = fpext bfloat %159 to float, !dbg !17
  %161 = fmul float %153, %157, !dbg !29
  %162 = fmul float %154, %160, !dbg !29
  %163 = fadd float %.pn915, %161, !dbg !30
  %164 = fadd float %.pn716, %162, !dbg !30
  %165 = add nuw nsw i32 %147, 1, !dbg !12
  %exitcond23.not = icmp eq i32 %165, 4, !dbg !12
  br i1 %exitcond23.not, label %166, label %146, !dbg !12

166:                                              ; preds = %146
  %167 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %168 = fadd float %163, %164, !dbg !30
  store float %168, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %52, label %169, label %173, !dbg !12

169:                                              ; preds = %166
  %170 = load float, ptr addrspace(2) %53, align 8, !dbg !12
  %171 = load float, ptr addrspace(2) %54, align 4, !dbg !12
  %172 = fadd float %170, %171, !dbg !30
  store float %172, ptr addrspace(2) %53, align 8, !dbg !12
  br label %173, !dbg !12

173:                                              ; preds = %169, %166
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %174 = load float, ptr addrspace(2) %53, align 8, !dbg !12
  br label %175, !dbg !7

175:                                              ; preds = %173, %175
  %.pn1118 = phi float [ %139, %173 ], [ %184, %175 ]
  %.pn1317 = phi float [ %138, %173 ], [ %183, %175 ]
  %176 = phi i32 [ 1, %173 ], [ %185, %175 ]
  %.idx28 = shl i32 %176, 4, !dbg !16
  %177 = getelementptr i8, ptr %65, i32 %.idx28, !dbg !16
  %178 = load i64, ptr %177, align 8, !dbg !16
  %179 = getelementptr i8, ptr %177, i32 8, !dbg !16
  %180 = load i64, ptr %179, align 8, !dbg !16
  %181 = sitofp i64 %178 to float, !dbg !28
  %182 = sitofp i64 %180 to float, !dbg !28
  %183 = fadd float %.pn1317, %181, !dbg !31
  %184 = fadd float %.pn1118, %182, !dbg !31
  %185 = add nuw nsw i32 %176, 1, !dbg !7
  %exitcond24.not = icmp eq i32 %185, 4, !dbg !7
  br i1 %exitcond24.not, label %186, label %175, !dbg !7

186:                                              ; preds = %175
  %187 = fadd float %183, %184, !dbg !31
  store float %187, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %52, label %188, label %192, !dbg !7

188:                                              ; preds = %186
  %189 = load float, ptr addrspace(2) %55, align 8, !dbg !7
  %190 = load float, ptr addrspace(2) %56, align 4, !dbg !7
  %191 = fadd float %189, %190, !dbg !31
  store float %191, ptr addrspace(2) %55, align 8, !dbg !7
  br label %192, !dbg !7

192:                                              ; preds = %188, %186
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %59, label %193, label %.critedge, !dbg !15

193:                                              ; preds = %192
  %194 = sext i32 %82 to i64, !dbg !32
  %195 = getelementptr float, ptr addrspace(1) %2, i64 %194, !dbg !32
  %196 = load float, ptr addrspace(2) %55, align 8, !dbg !7
  store float %174, ptr %64, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %195, ptr nonnull %64, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %197 = getelementptr float, ptr addrspace(1) %3, i64 %194, !dbg !33
  store float %196, ptr %64, align 4, !dbg !34
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !34
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %197, ptr nonnull %64, i32 0, i32 4), !dbg !34
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !34
  br label %.critedge, !dbg !34

.critedge:                                        ; preds = %192, %60, %193
  %198 = add i32 %61, %12
  %199 = icmp slt i32 %198, %14
  br i1 %199, label %60, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge, %7
  ret void, !dbg !35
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
!30 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !12)
!31 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!32 = !DILocation(line: 16, column: 21, scope: !4)
!33 = !DILocation(line: 17, column: 21, scope: !4)
!34 = !DILocation(line: 17, column: 27, scope: !4)
!35 = !DILocation(line: 15, column: 4, scope: !4)
