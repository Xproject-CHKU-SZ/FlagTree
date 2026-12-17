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
  %14 = alloca [32 x bfloat], align 2, !dbg !8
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
  store bfloat 0xRFF80, ptr %24, align 2, !dbg !8
  %25 = getelementptr i8, ptr %24, i32 2, !dbg !8
  store bfloat 0xRFF80, ptr %25, align 2, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %26 = add nuw nsw i32 %23, 1, !dbg !8
  %exitcond.not = icmp eq i32 %26, 16, !dbg !8
  br i1 %exitcond.not, label %27, label %.preheader, !dbg !8

27:                                               ; preds = %.preheader
  %28 = mul i32 %21, 28, !dbg !13
  %29 = sext i32 %28 to i64, !dbg !14
  %30 = getelementptr bfloat, ptr addrspace(1) %0, i64 %29, !dbg !14
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %14, ptr addrspace(1) %30, i32 0, i32 56), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %31 = load bfloat, ptr %14, align 2, !dbg !8
  %32 = fpext bfloat %31 to float, !dbg !8
  %33 = load bfloat, ptr %17, align 2, !dbg !8
  %34 = fpext bfloat %33 to float, !dbg !8
  br label %35, !dbg !15

35:                                               ; preds = %27, %35
  %.pn718 = phi float [ %34, %27 ], [ %44, %35 ]
  %.pn917 = phi float [ %32, %27 ], [ %43, %35 ]
  %36 = phi i32 [ 1, %27 ], [ %45, %35 ]
  %.idx15 = shl nuw nsw i32 %36, 2, !dbg !8
  %37 = getelementptr i8, ptr %14, i32 %.idx15, !dbg !8
  %38 = load bfloat, ptr %37, align 2, !dbg !8
  %39 = fpext bfloat %38 to float, !dbg !8
  %40 = getelementptr i8, ptr %37, i32 2, !dbg !8
  %41 = load bfloat, ptr %40, align 2, !dbg !8
  %42 = fpext bfloat %41 to float, !dbg !8
  %43 = call float @llvm.maxnum.f32(float %.pn917, float %39), !dbg !20
  %44 = call float @llvm.maxnum.f32(float %.pn718, float %42), !dbg !20
  %45 = add nuw nsw i32 %36, 1, !dbg !15
  %exitcond24.not = icmp eq i32 %45, 16, !dbg !15
  br i1 %exitcond24.not, label %46, label %35, !dbg !15

46:                                               ; preds = %35
  %47 = call i32 @llvm.xpu.load_param(i32 2), !dbg !15
  %48 = call float @llvm.maxnum.f32(float %43, float %44), !dbg !20
  %49 = fsub float %32, %48, !dbg !21
  %50 = fsub float %34, %48, !dbg !21
  %51 = call float @llvm.exp2.f32(float %49), !dbg !22
  %52 = call float @llvm.exp2.f32(float %50), !dbg !22
  br label %53, !dbg !23

53:                                               ; preds = %46, %53
  %.pn1120 = phi float [ %52, %46 ], [ %69, %53 ]
  %.pn1319 = phi float [ %51, %46 ], [ %68, %53 ]
  %54 = phi i32 [ 1, %46 ], [ %70, %53 ]
  %55 = icmp ult i32 %54, 14, !dbg !25
  %.idx14 = shl nuw nsw i32 %54, 2, !dbg !8
  %56 = getelementptr i8, ptr %14, i32 %.idx14, !dbg !8
  %57 = load bfloat, ptr %56, align 2, !dbg !8
  %58 = fpext bfloat %57 to float, !dbg !8
  %59 = getelementptr i8, ptr %56, i32 2, !dbg !8
  %60 = load bfloat, ptr %59, align 2, !dbg !8
  %61 = fpext bfloat %60 to float, !dbg !8
  %62 = fsub float %58, %48, !dbg !21
  %63 = fsub float %61, %48, !dbg !21
  %64 = call float @llvm.exp2.f32(float %62), !dbg !22
  %65 = call float @llvm.exp2.f32(float %63), !dbg !22
  %66 = select i1 %55, float %64, float 0.000000e+00, !dbg !26
  %67 = select i1 %55, float %65, float 0.000000e+00, !dbg !26
  %68 = fadd float %.pn1319, %66, !dbg !27
  %69 = fadd float %.pn1120, %67, !dbg !27
  %70 = add nuw nsw i32 %54, 1, !dbg !23
  %exitcond25.not = icmp eq i32 %70, 16, !dbg !23
  br i1 %exitcond25.not, label %71, label %53, !dbg !23

71:                                               ; preds = %53
  %72 = fadd float %68, %69, !dbg !27
  br label %73, !dbg !10

73:                                               ; preds = %71, %73
  %74 = phi i32 [ 0, %71 ], [ %89, %73 ]
  %.idx = shl nuw nsw i32 %74, 2, !dbg !8
  %75 = getelementptr i8, ptr %14, i32 %.idx, !dbg !8
  %76 = load bfloat, ptr %75, align 2, !dbg !8
  %77 = fpext bfloat %76 to float, !dbg !8
  %78 = getelementptr i8, ptr %75, i32 2, !dbg !8
  %79 = load bfloat, ptr %78, align 2, !dbg !8
  %80 = fpext bfloat %79 to float, !dbg !8
  %81 = fsub float %77, %48, !dbg !21
  %82 = fsub float %80, %48, !dbg !21
  %83 = call float @llvm.exp2.f32(float %81), !dbg !22
  %84 = call float @llvm.exp2.f32(float %82), !dbg !22
  %85 = fdiv float %83, %72, !dbg !28
  %86 = fdiv float %84, %72, !dbg !28
  %87 = fptrunc float %85 to bfloat, !dbg !10
  store bfloat %87, ptr %75, align 2, !dbg !10
  %88 = fptrunc float %86 to bfloat, !dbg !10
  store bfloat %88, ptr %78, align 2, !dbg !10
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
