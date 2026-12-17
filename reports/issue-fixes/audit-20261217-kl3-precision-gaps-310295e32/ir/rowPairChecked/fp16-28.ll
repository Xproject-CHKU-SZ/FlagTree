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

.lr.ph:                                           ; preds = %4, %92
  %11 = phi i32 [ %93, %92 ], [ %5, %4 ]
  %12 = sdiv i32 %11, %3
  %13 = sdiv i32 %12, %2
  %14 = alloca [32 x half], align 2, !dbg !8
  %15 = shl i32 %13, 7, !dbg !9
  %16 = add i32 %15, %9
  %17 = getelementptr inbounds i8, ptr %14, i32 2
  br label %18, !dbg !10

18:                                               ; preds = %.lr.ph, %91
  %19 = phi i1 [ true, %.lr.ph ], [ false, %91 ]
  %20 = phi i32 [ 0, %.lr.ph ], [ 64, %91 ]
  %21 = add i32 %16, %20, !dbg !11
  %22 = icmp slt i32 %21, 144, !dbg !12
  br i1 %22, label %.preheader, label %91

.preheader:                                       ; preds = %18, %.preheader
  %23 = phi i32 [ %26, %.preheader ], [ 0, %18 ]
  %.idx16 = shl nuw nsw i32 %23, 2, !dbg !8
  %24 = getelementptr i8, ptr %14, i32 %.idx16, !dbg !8
  store half 0xHFC00, ptr %24, align 2, !dbg !8
  %25 = getelementptr i8, ptr %24, i32 2, !dbg !8
  store half 0xHFC00, ptr %25, align 2, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %26 = add nuw nsw i32 %23, 1, !dbg !8
  %exitcond.not = icmp eq i32 %26, 16, !dbg !8
  br i1 %exitcond.not, label %27, label %.preheader, !dbg !8

27:                                               ; preds = %.preheader
  %28 = mul i32 %21, 28, !dbg !13
  %29 = sext i32 %28 to i64, !dbg !14
  %30 = getelementptr half, ptr addrspace(1) %0, i64 %29, !dbg !14
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %14, ptr addrspace(1) %30, i32 0, i32 56), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %31 = load half, ptr %14, align 2, !dbg !8
  %32 = load half, ptr %17, align 2, !dbg !8
  %33 = fpext half %31 to float, !dbg !15
  %34 = fpext half %32 to float, !dbg !15
  br label %35, !dbg !16

35:                                               ; preds = %27, %35
  %.pn718 = phi float [ %34, %27 ], [ %44, %35 ]
  %.pn917 = phi float [ %33, %27 ], [ %43, %35 ]
  %36 = phi i32 [ 1, %27 ], [ %45, %35 ]
  %.idx15 = shl nuw nsw i32 %36, 2, !dbg !8
  %37 = getelementptr i8, ptr %14, i32 %.idx15, !dbg !8
  %38 = load half, ptr %37, align 2, !dbg !8
  %39 = getelementptr i8, ptr %37, i32 2, !dbg !8
  %40 = load half, ptr %39, align 2, !dbg !8
  %41 = fpext half %38 to float, !dbg !15
  %42 = fpext half %40 to float, !dbg !15
  %43 = call float @llvm.maxnum.f32(float %.pn917, float %41), !dbg !21
  %44 = call float @llvm.maxnum.f32(float %.pn718, float %42), !dbg !21
  %45 = add nuw nsw i32 %36, 1, !dbg !16
  %exitcond24.not = icmp eq i32 %45, 16, !dbg !16
  br i1 %exitcond24.not, label %46, label %35, !dbg !16

46:                                               ; preds = %35
  %47 = call i32 @llvm.xpu.load_param(i32 2), !dbg !16
  %48 = call float @llvm.maxnum.f32(float %43, float %44), !dbg !21
  %49 = fsub float %33, %48, !dbg !22
  %50 = fsub float %34, %48, !dbg !22
  %51 = call float @llvm.exp2.f32(float %49), !dbg !23
  %52 = call float @llvm.exp2.f32(float %50), !dbg !23
  br label %53, !dbg !24

53:                                               ; preds = %46, %53
  %.pn1120 = phi float [ %52, %46 ], [ %69, %53 ]
  %.pn1319 = phi float [ %51, %46 ], [ %68, %53 ]
  %54 = phi i32 [ 1, %46 ], [ %70, %53 ]
  %55 = icmp ult i32 %54, 14, !dbg !26
  %.idx14 = shl nuw nsw i32 %54, 2, !dbg !8
  %56 = getelementptr i8, ptr %14, i32 %.idx14, !dbg !8
  %57 = load half, ptr %56, align 2, !dbg !8
  %58 = getelementptr i8, ptr %56, i32 2, !dbg !8
  %59 = load half, ptr %58, align 2, !dbg !8
  %60 = fpext half %57 to float, !dbg !15
  %61 = fpext half %59 to float, !dbg !15
  %62 = fsub float %60, %48, !dbg !22
  %63 = fsub float %61, %48, !dbg !22
  %64 = call float @llvm.exp2.f32(float %62), !dbg !23
  %65 = call float @llvm.exp2.f32(float %63), !dbg !23
  %66 = select i1 %55, float %64, float 0.000000e+00, !dbg !27
  %67 = select i1 %55, float %65, float 0.000000e+00, !dbg !27
  %68 = fadd float %.pn1319, %66, !dbg !28
  %69 = fadd float %.pn1120, %67, !dbg !28
  %70 = add nuw nsw i32 %54, 1, !dbg !24
  %exitcond25.not = icmp eq i32 %70, 16, !dbg !24
  br i1 %exitcond25.not, label %71, label %53, !dbg !24

71:                                               ; preds = %53
  %72 = fadd float %68, %69, !dbg !28
  br label %73, !dbg !10

73:                                               ; preds = %71, %73
  %74 = phi i32 [ 0, %71 ], [ %89, %73 ]
  %.idx = shl nuw nsw i32 %74, 2, !dbg !8
  %75 = getelementptr i8, ptr %14, i32 %.idx, !dbg !8
  %76 = load half, ptr %75, align 2, !dbg !8
  %77 = getelementptr i8, ptr %75, i32 2, !dbg !8
  %78 = load half, ptr %77, align 2, !dbg !8
  %79 = fpext half %76 to float, !dbg !15
  %80 = fpext half %78 to float, !dbg !15
  %81 = fsub float %79, %48, !dbg !22
  %82 = fsub float %80, %48, !dbg !22
  %83 = call float @llvm.exp2.f32(float %81), !dbg !23
  %84 = call float @llvm.exp2.f32(float %82), !dbg !23
  %85 = fdiv float %83, %72, !dbg !29
  %86 = fdiv float %84, %72, !dbg !29
  %87 = fptrunc float %85 to half, !dbg !10
  %88 = fptrunc float %86 to half, !dbg !10
  store half %87, ptr %75, align 2, !dbg !10
  store half %88, ptr %77, align 2, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %89 = add nuw nsw i32 %74, 1, !dbg !10
  %exitcond26.not = icmp eq i32 %89, 16, !dbg !10
  br i1 %exitcond26.not, label %90, label %73, !dbg !10

90:                                               ; preds = %73
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %30, ptr nonnull %14, i32 0, i32 56), !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  br label %91

91:                                               ; preds = %90, %18
  br i1 %19, label %18, label %92, !dbg !10

92:                                               ; preds = %91
  %93 = add i32 %11, %6
  %94 = icmp slt i32 %93, %8
  br i1 %94, label %.lr.ph, label %._crit_edge

._crit_edge:                                      ; preds = %92, %4
  ret void, !dbg !30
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
!15 = !DILocation(line: 18, column: 60, scope: !4)
!16 = !DILocation(line: 191, column: 40, scope: !17, inlinedAt: !19)
!17 = distinct !DILexicalBlockFile(scope: !4, file: !18, discriminator: 0)
!18 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final/follow-up/recheck-115/builds/rowPairChecked/site/triton/language")
!19 = !DILocation(line: 19, column: 21, scope: !20)
!20 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!21 = !DILocation(line: 170, column: 27, scope: !17, inlinedAt: !16)
!22 = !DILocation(line: 20, column: 21, scope: !4)
!23 = !DILocation(line: 20, column: 17, scope: !4)
!24 = !DILocation(line: 296, column: 36, scope: !17, inlinedAt: !25)
!25 = !DILocation(line: 21, column: 43, scope: !20)
!26 = !DILocation(line: 16, column: 34, scope: !4)
!27 = !DILocation(line: 21, column: 38, scope: !4)
!28 = !DILocation(line: 263, column: 15, scope: !17, inlinedAt: !24)
!29 = !DILocation(line: 22, column: 32, scope: !4)
!30 = !DILocation(line: 22, column: 4, scope: !4)
