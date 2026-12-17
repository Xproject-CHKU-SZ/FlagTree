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
  %19 = mul nsw i32 %15, 3072
  %invariant.op = or disjoint i32 %19, 384
  %invariant.op19 = or disjoint i32 %19, 768
  %invariant.op21 = add nsw i32 %19, 1152
  %invariant.op23 = add nsw i32 %19, 1536
  %invariant.op25 = add nsw i32 %19, 1920
  %invariant.op27 = add nsw i32 %19, 2304
  %invariant.op29 = add nsw i32 %19, 2688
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
  %34 = phi i32 [ %11, %.lr.ph ], [ %150, %.critedge ]
  %35 = sdiv i32 %34, %6
  %36 = sdiv i32 %35, %5
  %37 = alloca [16 x float], align 4, !dbg !15
  %38 = alloca [8 x i64], align 8, !dbg !16
  %39 = alloca [16 x float], align 4, !dbg !17
  %40 = getelementptr inbounds i8, ptr %39, i32 4, !dbg !17
  %41 = getelementptr inbounds i8, ptr %39, i32 8, !dbg !17
  %42 = getelementptr inbounds i8, ptr %39, i32 12, !dbg !17
  %43 = getelementptr inbounds i8, ptr %39, i32 16, !dbg !17
  %44 = getelementptr inbounds i8, ptr %39, i32 20, !dbg !17
  %45 = getelementptr inbounds i8, ptr %39, i32 24, !dbg !17
  %46 = getelementptr inbounds i8, ptr %39, i32 28, !dbg !17
  %47 = shl i32 %36, 5, !dbg !18
  %48 = add i32 %47, %16, !dbg !19
  %49 = icmp slt i32 %48, 6144, !dbg !20
  br i1 %49, label %.preheader, label %.critedge

.preheader:                                       ; preds = %33, %.preheader
  %50 = phi i32 [ %53, %.preheader ], [ 0, %33 ]
  %.idx14 = shl nuw nsw i32 %50, 3, !dbg !17
  %51 = getelementptr i8, ptr %39, i32 %.idx14, !dbg !17
  store float 0.000000e+00, ptr %51, align 4, !dbg !17
  %52 = getelementptr i8, ptr %51, i32 4, !dbg !17
  store float 0.000000e+00, ptr %52, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %53 = add nuw nsw i32 %50, 1, !dbg !17
  %exitcond.not = icmp eq i32 %53, 4, !dbg !17
  br i1 %exitcond.not, label %54, label %.preheader, !dbg !17

54:                                               ; preds = %.preheader
  %55 = srem i32 %48, 384, !dbg !21
  %56 = sext i32 %55 to i64, !dbg !22
  %57 = getelementptr float, ptr addrspace(1) %0, i64 %56, !dbg !22
  %58 = sdiv i32 %48, 384, !dbg !23
  %59 = mul i32 %58, 4992, !dbg !24
  %60 = add i32 %59, %19, !dbg !25
  %.reass = add i32 %59, %invariant.op
  %.reass20 = add i32 %59, %invariant.op19
  %.reass22 = add i32 %59, %invariant.op21
  %.reass24 = add i32 %59, %invariant.op23
  %.reass26 = add i32 %59, %invariant.op25
  %.reass28 = add i32 %59, %invariant.op27
  %.reass30 = add i32 %59, %invariant.op29
  %61 = sext i32 %60 to i64, !dbg !25
  %62 = getelementptr float, ptr addrspace(1) %57, i64 %61, !dbg !25
  %63 = sext i32 %.reass to i64, !dbg !25
  %64 = getelementptr float, ptr addrspace(1) %57, i64 %63, !dbg !25
  %65 = sext i32 %.reass20 to i64, !dbg !25
  %66 = getelementptr float, ptr addrspace(1) %57, i64 %65, !dbg !25
  %67 = sext i32 %.reass22 to i64, !dbg !25
  %68 = getelementptr float, ptr addrspace(1) %57, i64 %67, !dbg !25
  %69 = sext i32 %.reass24 to i64, !dbg !25
  %70 = getelementptr float, ptr addrspace(1) %57, i64 %69, !dbg !25
  %71 = sext i32 %.reass26 to i64, !dbg !25
  %72 = getelementptr float, ptr addrspace(1) %57, i64 %71, !dbg !25
  %73 = sext i32 %.reass28 to i64, !dbg !25
  %74 = getelementptr float, ptr addrspace(1) %57, i64 %73, !dbg !25
  %75 = sext i32 %.reass30 to i64, !dbg !25
  %76 = getelementptr float, ptr addrspace(1) %57, i64 %75, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %62, i32 0, i32 4), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %64, i32 0, i32 4), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %66, i32 0, i32 4), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %68, i32 0, i32 4), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %70, i32 0, i32 4), !dbg !17
  %77 = select i1 %20, ptr addrspace(1) %72, ptr addrspace(1) %62, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %77, i32 0, i32 4), !dbg !17
  %78 = select i1 %20, ptr addrspace(1) %74, ptr addrspace(1) %62, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %78, i32 0, i32 4), !dbg !17
  %79 = select i1 %20, ptr addrspace(1) %76, ptr addrspace(1) %62, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %79, i32 0, i32 4), !dbg !17
  br label %80, !dbg !16

80:                                               ; preds = %54, %80
  %81 = phi i32 [ 0, %54 ], [ %86, %80 ]
  %.idx = shl nuw nsw i32 %81, 4, !dbg !16
  %82 = getelementptr i8, ptr %38, i32 %.idx, !dbg !16
  store i32 0, ptr %82, align 8, !dbg !16
  %83 = getelementptr inbounds i32, ptr %82, i32 1, !dbg !16
  store i32 0, ptr %83, align 8, !dbg !16
  %84 = getelementptr inbounds i32, ptr %82, i32 2, !dbg !16
  store i32 0, ptr %84, align 8, !dbg !16
  %85 = getelementptr inbounds i32, ptr %82, i32 3, !dbg !16
  store i32 0, ptr %85, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %86 = add nuw nsw i32 %81, 1, !dbg !16
  %exitcond34.not = icmp eq i32 %86, 4, !dbg !16
  br i1 %exitcond34.not, label %87, label %80, !dbg !16

87:                                               ; preds = %80
  %88 = mul nsw i32 %58, 13, !dbg !26
  %89 = sext i32 %88 to i64, !dbg !27
  %90 = getelementptr i64, ptr addrspace(1) %22, i64 %89, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %90, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %91 = load i64, ptr %38, align 8, !dbg !16
  %92 = sitofp i64 %91 to float, !dbg !28
  %93 = load float, ptr %39, align 4, !dbg !17
  %94 = load float, ptr %40, align 4, !dbg !17
  %95 = fmul float %93, %92, !dbg !29
  %96 = fmul float %94, %92, !dbg !29
  br label %97, !dbg !12

97:                                               ; preds = %87, %97
  %.pn716 = phi float [ %96, %87 ], [ %113, %97 ]
  %.pn915 = phi float [ %95, %87 ], [ %112, %97 ]
  %98 = phi i32 [ 1, %87 ], [ %114, %97 ]
  %99 = shl nuw nsw i32 %98, 1, !dbg !14
  %100 = or disjoint i32 %99, %17, !dbg !14
  %101 = or disjoint i32 %100, 1, !dbg !14
  %102 = icmp slt i32 %100, 13, !dbg !30
  %103 = icmp slt i32 %101, 13, !dbg !30
  %104 = getelementptr float, ptr %39, i32 %99, !dbg !17
  %105 = load float, ptr %104, align 4, !dbg !17
  %106 = getelementptr i8, ptr %104, i32 4, !dbg !17
  %107 = load float, ptr %106, align 4, !dbg !17
  %108 = fmul float %105, %92, !dbg !29
  %109 = fmul float %107, %92, !dbg !29
  %110 = select i1 %102, float %108, float 0.000000e+00, !dbg !31
  %111 = select i1 %103, float %109, float 0.000000e+00, !dbg !31
  %112 = fadd float %.pn915, %110, !dbg !32
  %113 = fadd float %.pn716, %111, !dbg !32
  %114 = add nuw nsw i32 %98, 1, !dbg !12
  %exitcond35.not = icmp eq i32 %114, 4, !dbg !12
  br i1 %exitcond35.not, label %115, label %97, !dbg !12

115:                                              ; preds = %97
  %116 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %117 = fadd float %112, %113, !dbg !32
  store float %117, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %25, label %118, label %122, !dbg !12

118:                                              ; preds = %115
  %119 = load float, ptr addrspace(2) %26, align 8, !dbg !12
  %120 = load float, ptr addrspace(2) %27, align 4, !dbg !12
  %121 = fadd float %119, %120, !dbg !32
  store float %121, ptr addrspace(2) %26, align 8, !dbg !12
  br label %122, !dbg !12

122:                                              ; preds = %118, %115
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %123 = load float, ptr addrspace(2) %26, align 8, !dbg !12
  %124 = load i64, ptr %38, align 8
  %125 = sitofp i64 %124 to float
  br label %126, !dbg !7

126:                                              ; preds = %122, %126
  %.pn1118 = phi float [ %92, %122 ], [ %136, %126 ]
  %.pn1317 = phi float [ %92, %122 ], [ %135, %126 ]
  %127 = phi i32 [ 1, %122 ], [ %137, %126 ]
  %128 = shl nuw nsw i32 %127, 1, !dbg !14
  %129 = add nuw nsw i32 %128, %17, !dbg !14
  %130 = or disjoint i32 %129, 1, !dbg !14
  %131 = icmp slt i32 %129, 13, !dbg !30
  %132 = icmp slt i32 %130, 13, !dbg !30
  %133 = select i1 %131, float %125, float 0.000000e+00, !dbg !33
  %134 = select i1 %132, float %125, float 0.000000e+00, !dbg !33
  %135 = fadd float %.pn1317, %133, !dbg !34
  %136 = fadd float %.pn1118, %134, !dbg !34
  %137 = add nuw nsw i32 %127, 1, !dbg !7
  %exitcond36.not = icmp eq i32 %137, 4, !dbg !7
  br i1 %exitcond36.not, label %138, label %126, !dbg !7

138:                                              ; preds = %126
  %139 = fadd float %135, %136, !dbg !34
  store float %139, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %25, label %140, label %144, !dbg !7

140:                                              ; preds = %138
  %141 = load float, ptr addrspace(2) %28, align 8, !dbg !7
  %142 = load float, ptr addrspace(2) %29, align 4, !dbg !7
  %143 = fadd float %141, %142, !dbg !34
  store float %143, ptr addrspace(2) %28, align 8, !dbg !7
  br label %144, !dbg !7

144:                                              ; preds = %140, %138
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %32, label %145, label %.critedge, !dbg !15

145:                                              ; preds = %144
  %146 = sext i32 %48 to i64, !dbg !35
  %147 = getelementptr float, ptr addrspace(1) %2, i64 %146, !dbg !35
  %148 = load float, ptr addrspace(2) %28, align 8, !dbg !7
  store float %123, ptr %37, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %147, ptr nonnull %37, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %149 = getelementptr float, ptr addrspace(1) %3, i64 %146, !dbg !36
  store float %148, ptr %37, align 4, !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %149, ptr nonnull %37, i32 0, i32 4), !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  br label %.critedge, !dbg !37

.critedge:                                        ; preds = %144, %33, %145
  %150 = add i32 %34, %12
  %151 = icmp slt i32 %150, %14
  br i1 %151, label %33, label %._crit_edge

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
!14 = !DILocation(line: 7, column: 18, scope: !4)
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
