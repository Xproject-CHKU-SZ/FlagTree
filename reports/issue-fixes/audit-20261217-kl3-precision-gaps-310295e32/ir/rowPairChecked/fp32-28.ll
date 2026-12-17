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

.lr.ph:                                           ; preds = %4, %82
  %11 = phi i32 [ %83, %82 ], [ %5, %4 ]
  %12 = sdiv i32 %11, %3
  %13 = sdiv i32 %12, %2
  %14 = alloca [32 x float], align 4, !dbg !8
  %15 = shl i32 %13, 7, !dbg !9
  %16 = add i32 %15, %9
  %17 = getelementptr inbounds i8, ptr %14, i32 4
  br label %18, !dbg !10

18:                                               ; preds = %.lr.ph, %81
  %19 = phi i1 [ true, %.lr.ph ], [ false, %81 ]
  %20 = phi i32 [ 0, %.lr.ph ], [ 64, %81 ]
  %21 = add i32 %16, %20, !dbg !11
  %22 = icmp slt i32 %21, 144, !dbg !12
  br i1 %22, label %.preheader, label %81

.preheader:                                       ; preds = %18, %.preheader
  %23 = phi i32 [ %26, %.preheader ], [ 0, %18 ]
  %.idx16 = shl nuw nsw i32 %23, 3, !dbg !8
  %24 = getelementptr i8, ptr %14, i32 %.idx16, !dbg !8
  store float 0xFFF0000000000000, ptr %24, align 4, !dbg !8
  %25 = getelementptr i8, ptr %24, i32 4, !dbg !8
  store float 0xFFF0000000000000, ptr %25, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %26 = add nuw nsw i32 %23, 1, !dbg !8
  %exitcond.not = icmp eq i32 %26, 16, !dbg !8
  br i1 %exitcond.not, label %27, label %.preheader, !dbg !8

27:                                               ; preds = %.preheader
  %28 = mul i32 %21, 28, !dbg !13
  %29 = sext i32 %28 to i64, !dbg !14
  %30 = getelementptr float, ptr addrspace(1) %0, i64 %29, !dbg !14
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %14, ptr addrspace(1) %30, i32 0, i32 112), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %31 = load float, ptr %14, align 4, !dbg !8
  %32 = load float, ptr %17, align 4, !dbg !8
  br label %33, !dbg !15

33:                                               ; preds = %27, %33
  %.pn718 = phi float [ %32, %27 ], [ %40, %33 ]
  %.pn917 = phi float [ %31, %27 ], [ %39, %33 ]
  %34 = phi i32 [ 1, %27 ], [ %41, %33 ]
  %.idx15 = shl nuw nsw i32 %34, 3, !dbg !8
  %35 = getelementptr i8, ptr %14, i32 %.idx15, !dbg !8
  %36 = load float, ptr %35, align 4, !dbg !8
  %37 = getelementptr i8, ptr %35, i32 4, !dbg !8
  %38 = load float, ptr %37, align 4, !dbg !8
  %39 = call float @llvm.maxnum.f32(float %.pn917, float %36), !dbg !20
  %40 = call float @llvm.maxnum.f32(float %.pn718, float %38), !dbg !20
  %41 = add nuw nsw i32 %34, 1, !dbg !15
  %exitcond24.not = icmp eq i32 %41, 16, !dbg !15
  br i1 %exitcond24.not, label %42, label %33, !dbg !15

42:                                               ; preds = %33
  %43 = call i32 @llvm.xpu.load_param(i32 2), !dbg !15
  %44 = call float @llvm.maxnum.f32(float %39, float %40), !dbg !20
  %45 = fsub float %31, %44, !dbg !21
  %46 = fsub float %32, %44, !dbg !21
  %47 = call float @llvm.exp2.f32(float %45), !dbg !22
  %48 = call float @llvm.exp2.f32(float %46), !dbg !22
  br label %49, !dbg !23

49:                                               ; preds = %42, %49
  %.pn1120 = phi float [ %48, %42 ], [ %63, %49 ]
  %.pn1319 = phi float [ %47, %42 ], [ %62, %49 ]
  %50 = phi i32 [ 1, %42 ], [ %64, %49 ]
  %51 = icmp ult i32 %50, 14, !dbg !25
  %.idx14 = shl nuw nsw i32 %50, 3, !dbg !8
  %52 = getelementptr i8, ptr %14, i32 %.idx14, !dbg !8
  %53 = load float, ptr %52, align 4, !dbg !8
  %54 = getelementptr i8, ptr %52, i32 4, !dbg !8
  %55 = load float, ptr %54, align 4, !dbg !8
  %56 = fsub float %53, %44, !dbg !21
  %57 = fsub float %55, %44, !dbg !21
  %58 = call float @llvm.exp2.f32(float %56), !dbg !22
  %59 = call float @llvm.exp2.f32(float %57), !dbg !22
  %60 = select i1 %51, float %58, float 0.000000e+00, !dbg !26
  %61 = select i1 %51, float %59, float 0.000000e+00, !dbg !26
  %62 = fadd float %.pn1319, %60, !dbg !27
  %63 = fadd float %.pn1120, %61, !dbg !27
  %64 = add nuw nsw i32 %50, 1, !dbg !23
  %exitcond25.not = icmp eq i32 %64, 16, !dbg !23
  br i1 %exitcond25.not, label %65, label %49, !dbg !23

65:                                               ; preds = %49
  %66 = fadd float %62, %63, !dbg !27
  br label %67, !dbg !10

67:                                               ; preds = %65, %67
  %68 = phi i32 [ 0, %65 ], [ %79, %67 ]
  %.idx = shl nuw nsw i32 %68, 3, !dbg !8
  %69 = getelementptr i8, ptr %14, i32 %.idx, !dbg !8
  %70 = load float, ptr %69, align 4, !dbg !8
  %71 = getelementptr i8, ptr %69, i32 4, !dbg !8
  %72 = load float, ptr %71, align 4, !dbg !8
  %73 = fsub float %70, %44, !dbg !21
  %74 = fsub float %72, %44, !dbg !21
  %75 = call float @llvm.exp2.f32(float %73), !dbg !22
  %76 = call float @llvm.exp2.f32(float %74), !dbg !22
  %77 = fdiv float %75, %66, !dbg !28
  %78 = fdiv float %76, %66, !dbg !28
  store float %77, ptr %69, align 4, !dbg !10
  store float %78, ptr %71, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %79 = add nuw nsw i32 %68, 1, !dbg !10
  %exitcond26.not = icmp eq i32 %79, 16, !dbg !10
  br i1 %exitcond26.not, label %80, label %67, !dbg !10

80:                                               ; preds = %67
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %30, ptr nonnull %14, i32 0, i32 112), !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  br label %81

81:                                               ; preds = %80, %18
  br i1 %19, label %18, label %82, !dbg !10

82:                                               ; preds = %81
  %83 = add i32 %11, %6
  %84 = icmp slt i32 %83, %8
  br i1 %84, label %.lr.ph, label %._crit_edge

._crit_edge:                                      ; preds = %82, %4
  ret void, !dbg !29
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
!1 = !DIFile(filename: "test_row_window.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/contrast/lowered/rowPairChecked")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_row_softmax, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_row_softmax", linkageName: "_row_softmax", scope: !1, file: !1, line: 13, type: !5, scopeLine: 13, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 15, column: 23, scope: !4)
!8 = !DILocation(line: 18, column: 29, scope: !4)
!9 = !DILocation(line: 14, column: 29, scope: !4)
!10 = !DILocation(line: 22, column: 46, scope: !4)
!11 = !DILocation(line: 14, column: 37, scope: !4)
!12 = !DILocation(line: 16, column: 19, scope: !4)
!13 = !DILocation(line: 17, column: 20, scope: !4)
!14 = !DILocation(line: 18, column: 20, scope: !4)
!15 = !DILocation(line: 191, column: 40, scope: !16, inlinedAt: !18)
!16 = distinct !DILexicalBlockFile(scope: !4, file: !17, discriminator: 0)
!17 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/builds/rowPairChecked/site/triton/language")
!18 = !DILocation(line: 19, column: 21, scope: !19)
!19 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!20 = !DILocation(line: 170, column: 27, scope: !16, inlinedAt: !15)
!21 = !DILocation(line: 20, column: 21, scope: !4)
!22 = !DILocation(line: 20, column: 17, scope: !4)
!23 = !DILocation(line: 296, column: 36, scope: !16, inlinedAt: !24)
!24 = !DILocation(line: 21, column: 43, scope: !19)
!25 = !DILocation(line: 16, column: 34, scope: !4)
!26 = !DILocation(line: 21, column: 38, scope: !4)
!27 = !DILocation(line: 263, column: 15, scope: !16, inlinedAt: !23)
!28 = !DILocation(line: 22, column: 32, scope: !4)
!29 = !DILocation(line: 22, column: 4, scope: !4)
