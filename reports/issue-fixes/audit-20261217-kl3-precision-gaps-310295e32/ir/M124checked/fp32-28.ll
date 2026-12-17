; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @_row_softmax(ptr addrspace(1) %0, i32 %1, i32 %2, i32 %3) local_unnamed_addr #0 !dbg !4 {
  %5 = tail call i32 @llvm.xpu.load_param(i32 0)
  %6 = tail call i32 @llvm.xpu.load_param(i32 1)
  %7 = mul i32 %2, %1
  %8 = mul i32 %7, %3
  %9 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %10 = icmp slt i32 %5, %8
  br i1 %10, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %4
  %11 = shl i32 %9, 1
  %12 = or disjoint i32 %11, 1
  br label %13

13:                                               ; preds = %.lr.ph, %129
  %14 = phi i32 [ %5, %.lr.ph ], [ %130, %129 ]
  %15 = sdiv i32 %14, %3
  %16 = sdiv i32 %15, %2
  %17 = alloca [64 x float], align 4, !dbg !8
  %18 = getelementptr inbounds i8, ptr %17, i32 128, !dbg !8
  %19 = shl i32 %16, 7, !dbg !9
  %20 = add i32 %19, %11, !dbg !10
  %21 = add i32 %19, %12, !dbg !10
  %22 = icmp slt i32 %20, 144, !dbg !11
  %23 = icmp slt i32 %21, 144, !dbg !11
  br i1 %22, label %.preheader, label %129

.preheader:                                       ; preds = %13, %.preheader
  %24 = phi i32 [ %27, %.preheader ], [ 0, %13 ]
  %.idx23 = shl nuw nsw i32 %24, 3, !dbg !8
  %25 = getelementptr i8, ptr %17, i32 %.idx23, !dbg !8
  store float 0xFFF0000000000000, ptr %25, align 4, !dbg !8
  %26 = getelementptr i8, ptr %25, i32 4, !dbg !8
  store float 0xFFF0000000000000, ptr %26, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %27 = add nuw nsw i32 %24, 1, !dbg !8
  %exitcond.not = icmp eq i32 %27, 32, !dbg !8
  br i1 %exitcond.not, label %28, label %.preheader, !dbg !8

28:                                               ; preds = %.preheader
  %29 = mul i32 %20, 28, !dbg !12
  %30 = mul i32 %21, 28, !dbg !12
  %31 = sext i32 %29 to i64, !dbg !13
  %32 = getelementptr float, ptr addrspace(1) %0, i64 %31, !dbg !13
  %33 = sext i32 %30 to i64, !dbg !13
  %34 = getelementptr float, ptr addrspace(1) %0, i64 %33, !dbg !13
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %17, ptr addrspace(1) %32, i32 0, i32 112), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %18, ptr addrspace(1) %34, i32 0, i32 112), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %35 = load float, ptr %17, align 4, !dbg !8
  %36 = getelementptr inbounds i8, ptr %17, i32 4, !dbg !8
  %37 = load float, ptr %36, align 4, !dbg !8
  %38 = load float, ptr %18, align 4, !dbg !8
  %39 = getelementptr inbounds i8, ptr %17, i32 132, !dbg !8
  %40 = load float, ptr %39, align 4, !dbg !8
  br label %41, !dbg !14

41:                                               ; preds = %28, %41
  %.pn627 = phi float [ %40, %28 ], [ %54, %41 ]
  %.pn826 = phi float [ %38, %28 ], [ %53, %41 ]
  %.pn1025 = phi float [ %37, %28 ], [ %52, %41 ]
  %.pn1224 = phi float [ %35, %28 ], [ %51, %41 ]
  %42 = phi i32 [ 1, %28 ], [ %55, %41 ]
  %.idx22 = shl nuw nsw i32 %42, 3, !dbg !8
  %43 = getelementptr i8, ptr %17, i32 %.idx22, !dbg !8
  %44 = load float, ptr %43, align 4, !dbg !8
  %45 = getelementptr i8, ptr %43, i32 4, !dbg !8
  %46 = load float, ptr %45, align 4, !dbg !8
  %47 = getelementptr i8, ptr %43, i32 128, !dbg !8
  %48 = load float, ptr %47, align 4, !dbg !8
  %49 = getelementptr i8, ptr %43, i32 132, !dbg !8
  %50 = load float, ptr %49, align 4, !dbg !8
  %51 = call float @llvm.maxnum.f32(float %.pn1224, float %44), !dbg !19
  %52 = call float @llvm.maxnum.f32(float %.pn1025, float %46), !dbg !19
  %53 = call float @llvm.maxnum.f32(float %.pn826, float %48), !dbg !19
  %54 = call float @llvm.maxnum.f32(float %.pn627, float %50), !dbg !19
  %55 = add nuw nsw i32 %42, 1, !dbg !14
  %exitcond39.not = icmp eq i32 %55, 16, !dbg !14
  br i1 %exitcond39.not, label %56, label %41, !dbg !14

56:                                               ; preds = %41
  %57 = call i32 @llvm.xpu.load_param(i32 2), !dbg !14
  %58 = call float @llvm.maxnum.f32(float %51, float %52), !dbg !19
  %59 = call float @llvm.maxnum.f32(float %53, float %54), !dbg !19
  %60 = fsub float %35, %58, !dbg !20
  %61 = fsub float %37, %58, !dbg !20
  %62 = fsub float %38, %59, !dbg !20
  %63 = fsub float %40, %59, !dbg !20
  %64 = call float @llvm.exp2.f32(float %60), !dbg !21
  %65 = call float @llvm.exp2.f32(float %61), !dbg !21
  %66 = call float @llvm.exp2.f32(float %62), !dbg !21
  %67 = call float @llvm.exp2.f32(float %63), !dbg !21
  %68 = select i1 %23, float %66, float 0.000000e+00, !dbg !22
  %69 = select i1 %23, float %67, float 0.000000e+00, !dbg !22
  br label %70, !dbg !23

70:                                               ; preds = %56, %70
  %.pn1431 = phi float [ %69, %56 ], [ %97, %70 ]
  %.pn1630 = phi float [ %68, %56 ], [ %96, %70 ]
  %.pn1829 = phi float [ %65, %56 ], [ %95, %70 ]
  %.pn2028 = phi float [ %64, %56 ], [ %94, %70 ]
  %71 = phi i32 [ 1, %56 ], [ %98, %70 ]
  %72 = icmp ult i32 %71, 14, !dbg !25
  %73 = and i1 %23, %72, !dbg !26
  %.idx21 = shl nuw nsw i32 %71, 3, !dbg !8
  %74 = getelementptr i8, ptr %17, i32 %.idx21, !dbg !8
  %75 = load float, ptr %74, align 4, !dbg !8
  %76 = getelementptr i8, ptr %74, i32 4, !dbg !8
  %77 = load float, ptr %76, align 4, !dbg !8
  %78 = getelementptr i8, ptr %74, i32 128, !dbg !8
  %79 = load float, ptr %78, align 4, !dbg !8
  %80 = getelementptr i8, ptr %74, i32 132, !dbg !8
  %81 = load float, ptr %80, align 4, !dbg !8
  %82 = fsub float %75, %58, !dbg !20
  %83 = fsub float %77, %58, !dbg !20
  %84 = fsub float %79, %59, !dbg !20
  %85 = fsub float %81, %59, !dbg !20
  %86 = call float @llvm.exp2.f32(float %82), !dbg !21
  %87 = call float @llvm.exp2.f32(float %83), !dbg !21
  %88 = call float @llvm.exp2.f32(float %84), !dbg !21
  %89 = call float @llvm.exp2.f32(float %85), !dbg !21
  %90 = select i1 %72, float %86, float 0.000000e+00, !dbg !22
  %91 = select i1 %72, float %87, float 0.000000e+00, !dbg !22
  %92 = select i1 %73, float %88, float 0.000000e+00, !dbg !22
  %93 = select i1 %73, float %89, float 0.000000e+00, !dbg !22
  %94 = fadd float %.pn2028, %90, !dbg !27
  %95 = fadd float %.pn1829, %91, !dbg !27
  %96 = fadd float %.pn1630, %92, !dbg !27
  %97 = fadd float %.pn1431, %93, !dbg !27
  %98 = add nuw nsw i32 %71, 1, !dbg !23
  %exitcond40.not = icmp eq i32 %98, 16, !dbg !23
  br i1 %exitcond40.not, label %99, label %70, !dbg !23

99:                                               ; preds = %70
  %100 = fadd float %94, %95, !dbg !27
  %101 = fadd float %96, %97, !dbg !27
  br label %102, !dbg !28

102:                                              ; preds = %99, %102
  %103 = phi i32 [ 0, %99 ], [ %124, %102 ]
  %.idx = shl nuw nsw i32 %103, 3, !dbg !8
  %104 = getelementptr i8, ptr %17, i32 %.idx, !dbg !8
  %105 = load float, ptr %104, align 4, !dbg !8
  %106 = getelementptr i8, ptr %104, i32 4, !dbg !8
  %107 = load float, ptr %106, align 4, !dbg !8
  %108 = getelementptr i8, ptr %104, i32 128, !dbg !8
  %109 = load float, ptr %108, align 4, !dbg !8
  %110 = getelementptr i8, ptr %104, i32 132, !dbg !8
  %111 = load float, ptr %110, align 4, !dbg !8
  %112 = fsub float %105, %58, !dbg !20
  %113 = fsub float %107, %58, !dbg !20
  %114 = fsub float %109, %59, !dbg !20
  %115 = fsub float %111, %59, !dbg !20
  %116 = call float @llvm.exp2.f32(float %112), !dbg !21
  %117 = call float @llvm.exp2.f32(float %113), !dbg !21
  %118 = call float @llvm.exp2.f32(float %114), !dbg !21
  %119 = call float @llvm.exp2.f32(float %115), !dbg !21
  %120 = fdiv float %116, %100, !dbg !29
  %121 = fdiv float %117, %100, !dbg !29
  %122 = fdiv float %118, %101, !dbg !29
  %123 = fdiv float %119, %101, !dbg !29
  store float %120, ptr %104, align 4, !dbg !28
  store float %121, ptr %106, align 4, !dbg !28
  store float %122, ptr %108, align 4, !dbg !28
  store float %123, ptr %110, align 4, !dbg !28
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !28
  %124 = add nuw nsw i32 %103, 1, !dbg !28
  %exitcond41.not = icmp eq i32 %124, 16, !dbg !28
  br i1 %exitcond41.not, label %125, label %102, !dbg !28

125:                                              ; preds = %102
  %126 = add i32 %29, 28, !dbg !30
  %127 = sext i32 %126 to i64, !dbg !13
  %128 = getelementptr float, ptr addrspace(1) %0, i64 %127, !dbg !13
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %32, ptr nonnull %17, i32 0, i32 112), !dbg !28
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %128, ptr nonnull %18, i32 0, i32 112), !dbg !28
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !28
  br label %129

129:                                              ; preds = %125, %13
  %130 = add i32 %14, %6
  %131 = icmp slt i32 %130, %8
  br i1 %131, label %13, label %._crit_edge

._crit_edge:                                      ; preds = %129, %4
  ret void, !dbg !31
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
declare float @llvm.maxnum.f32(float, float) #4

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
!1 = !DIFile(filename: "test_row_window.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/contrast/lowered/M124checked")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_row_softmax, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_row_softmax", linkageName: "_row_softmax", scope: !1, file: !1, line: 13, type: !5, scopeLine: 13, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 15, column: 23, scope: !4)
!8 = !DILocation(line: 18, column: 29, scope: !4)
!9 = !DILocation(line: 14, column: 29, scope: !4)
!10 = !DILocation(line: 14, column: 37, scope: !4)
!11 = !DILocation(line: 16, column: 19, scope: !4)
!12 = !DILocation(line: 17, column: 20, scope: !4)
!13 = !DILocation(line: 18, column: 20, scope: !4)
!14 = !DILocation(line: 191, column: 40, scope: !15, inlinedAt: !17)
!15 = distinct !DILexicalBlockFile(scope: !4, file: !16, discriminator: 0)
!16 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/builds/M124checked/site/triton/language")
!17 = !DILocation(line: 19, column: 21, scope: !18)
!18 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!19 = !DILocation(line: 170, column: 27, scope: !15, inlinedAt: !14)
!20 = !DILocation(line: 20, column: 21, scope: !4)
!21 = !DILocation(line: 20, column: 17, scope: !4)
!22 = !DILocation(line: 21, column: 38, scope: !4)
!23 = !DILocation(line: 296, column: 36, scope: !15, inlinedAt: !24)
!24 = !DILocation(line: 21, column: 43, scope: !18)
!25 = !DILocation(line: 16, column: 34, scope: !4)
!26 = !DILocation(line: 16, column: 28, scope: !4)
!27 = !DILocation(line: 263, column: 15, scope: !15, inlinedAt: !23)
!28 = !DILocation(line: 22, column: 46, scope: !4)
!29 = !DILocation(line: 22, column: 32, scope: !4)
!30 = !DILocation(line: 17, column: 28, scope: !4)
!31 = !DILocation(line: 22, column: 4, scope: !4)
