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

13:                                               ; preds = %.lr.ph, %149
  %14 = phi i32 [ %5, %.lr.ph ], [ %150, %149 ]
  %15 = sdiv i32 %14, %3
  %16 = sdiv i32 %15, %2
  %17 = alloca [64 x bfloat], align 2, !dbg !8
  %18 = getelementptr inbounds i8, ptr %17, i32 64, !dbg !8
  %19 = shl i32 %16, 7, !dbg !9
  %20 = add i32 %19, %11, !dbg !10
  %21 = add i32 %19, %12, !dbg !10
  %22 = icmp slt i32 %20, 144, !dbg !11
  %23 = icmp slt i32 %21, 144, !dbg !11
  br i1 %22, label %.preheader, label %149

.preheader:                                       ; preds = %13, %.preheader
  %24 = phi i32 [ %27, %.preheader ], [ 0, %13 ]
  %.idx23 = shl nuw nsw i32 %24, 2, !dbg !8
  %25 = getelementptr i8, ptr %17, i32 %.idx23, !dbg !8
  store bfloat 0xRFF80, ptr %25, align 2, !dbg !8
  %26 = getelementptr i8, ptr %25, i32 2, !dbg !8
  store bfloat 0xRFF80, ptr %26, align 2, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %27 = add nuw nsw i32 %24, 1, !dbg !8
  %exitcond.not = icmp eq i32 %27, 32, !dbg !8
  br i1 %exitcond.not, label %28, label %.preheader, !dbg !8

28:                                               ; preds = %.preheader
  %29 = mul i32 %20, 28, !dbg !12
  %30 = mul i32 %21, 28, !dbg !12
  %31 = sext i32 %29 to i64, !dbg !13
  %32 = getelementptr bfloat, ptr addrspace(1) %0, i64 %31, !dbg !13
  %33 = sext i32 %30 to i64, !dbg !13
  %34 = getelementptr bfloat, ptr addrspace(1) %0, i64 %33, !dbg !13
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %17, ptr addrspace(1) %32, i32 0, i32 56), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %18, ptr addrspace(1) %34, i32 0, i32 56), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %35 = load bfloat, ptr %17, align 2, !dbg !8
  %36 = fpext bfloat %35 to float, !dbg !8
  %37 = getelementptr inbounds i8, ptr %17, i32 2, !dbg !8
  %38 = load bfloat, ptr %37, align 2, !dbg !8
  %39 = fpext bfloat %38 to float, !dbg !8
  %40 = load bfloat, ptr %18, align 2, !dbg !8
  %41 = fpext bfloat %40 to float, !dbg !8
  %42 = getelementptr inbounds i8, ptr %17, i32 66, !dbg !8
  %43 = load bfloat, ptr %42, align 2, !dbg !8
  %44 = fpext bfloat %43 to float, !dbg !8
  br label %45, !dbg !14

45:                                               ; preds = %28, %45
  %.pn627 = phi float [ %44, %28 ], [ %62, %45 ]
  %.pn826 = phi float [ %41, %28 ], [ %61, %45 ]
  %.pn1025 = phi float [ %39, %28 ], [ %60, %45 ]
  %.pn1224 = phi float [ %36, %28 ], [ %59, %45 ]
  %46 = phi i32 [ 1, %28 ], [ %63, %45 ]
  %.idx22 = shl nuw nsw i32 %46, 2, !dbg !8
  %47 = getelementptr i8, ptr %17, i32 %.idx22, !dbg !8
  %48 = load bfloat, ptr %47, align 2, !dbg !8
  %49 = fpext bfloat %48 to float, !dbg !8
  %50 = getelementptr i8, ptr %47, i32 2, !dbg !8
  %51 = load bfloat, ptr %50, align 2, !dbg !8
  %52 = fpext bfloat %51 to float, !dbg !8
  %53 = getelementptr i8, ptr %47, i32 64, !dbg !8
  %54 = load bfloat, ptr %53, align 2, !dbg !8
  %55 = fpext bfloat %54 to float, !dbg !8
  %56 = getelementptr i8, ptr %47, i32 66, !dbg !8
  %57 = load bfloat, ptr %56, align 2, !dbg !8
  %58 = fpext bfloat %57 to float, !dbg !8
  %59 = call float @llvm.maxnum.f32(float %.pn1224, float %49), !dbg !19
  %60 = call float @llvm.maxnum.f32(float %.pn1025, float %52), !dbg !19
  %61 = call float @llvm.maxnum.f32(float %.pn826, float %55), !dbg !19
  %62 = call float @llvm.maxnum.f32(float %.pn627, float %58), !dbg !19
  %63 = add nuw nsw i32 %46, 1, !dbg !14
  %exitcond39.not = icmp eq i32 %63, 16, !dbg !14
  br i1 %exitcond39.not, label %64, label %45, !dbg !14

64:                                               ; preds = %45
  %65 = call i32 @llvm.xpu.load_param(i32 2), !dbg !14
  %66 = call float @llvm.maxnum.f32(float %59, float %60), !dbg !19
  %67 = call float @llvm.maxnum.f32(float %61, float %62), !dbg !19
  %68 = fsub float %36, %66, !dbg !20
  %69 = fsub float %39, %66, !dbg !20
  %70 = fsub float %41, %67, !dbg !20
  %71 = fsub float %44, %67, !dbg !20
  %72 = call float @llvm.exp2.f32(float %68), !dbg !21
  %73 = call float @llvm.exp2.f32(float %69), !dbg !21
  %74 = call float @llvm.exp2.f32(float %70), !dbg !21
  %75 = call float @llvm.exp2.f32(float %71), !dbg !21
  %76 = select i1 %23, float %74, float 0.000000e+00, !dbg !22
  %77 = select i1 %23, float %75, float 0.000000e+00, !dbg !22
  br label %78, !dbg !23

78:                                               ; preds = %64, %78
  %.pn1431 = phi float [ %77, %64 ], [ %109, %78 ]
  %.pn1630 = phi float [ %76, %64 ], [ %108, %78 ]
  %.pn1829 = phi float [ %73, %64 ], [ %107, %78 ]
  %.pn2028 = phi float [ %72, %64 ], [ %106, %78 ]
  %79 = phi i32 [ 1, %64 ], [ %110, %78 ]
  %80 = icmp ult i32 %79, 14, !dbg !25
  %81 = and i1 %23, %80, !dbg !26
  %.idx21 = shl nuw nsw i32 %79, 2, !dbg !8
  %82 = getelementptr i8, ptr %17, i32 %.idx21, !dbg !8
  %83 = load bfloat, ptr %82, align 2, !dbg !8
  %84 = fpext bfloat %83 to float, !dbg !8
  %85 = getelementptr i8, ptr %82, i32 2, !dbg !8
  %86 = load bfloat, ptr %85, align 2, !dbg !8
  %87 = fpext bfloat %86 to float, !dbg !8
  %88 = getelementptr i8, ptr %82, i32 64, !dbg !8
  %89 = load bfloat, ptr %88, align 2, !dbg !8
  %90 = fpext bfloat %89 to float, !dbg !8
  %91 = getelementptr i8, ptr %82, i32 66, !dbg !8
  %92 = load bfloat, ptr %91, align 2, !dbg !8
  %93 = fpext bfloat %92 to float, !dbg !8
  %94 = fsub float %84, %66, !dbg !20
  %95 = fsub float %87, %66, !dbg !20
  %96 = fsub float %90, %67, !dbg !20
  %97 = fsub float %93, %67, !dbg !20
  %98 = call float @llvm.exp2.f32(float %94), !dbg !21
  %99 = call float @llvm.exp2.f32(float %95), !dbg !21
  %100 = call float @llvm.exp2.f32(float %96), !dbg !21
  %101 = call float @llvm.exp2.f32(float %97), !dbg !21
  %102 = select i1 %80, float %98, float 0.000000e+00, !dbg !22
  %103 = select i1 %80, float %99, float 0.000000e+00, !dbg !22
  %104 = select i1 %81, float %100, float 0.000000e+00, !dbg !22
  %105 = select i1 %81, float %101, float 0.000000e+00, !dbg !22
  %106 = fadd float %.pn2028, %102, !dbg !27
  %107 = fadd float %.pn1829, %103, !dbg !27
  %108 = fadd float %.pn1630, %104, !dbg !27
  %109 = fadd float %.pn1431, %105, !dbg !27
  %110 = add nuw nsw i32 %79, 1, !dbg !23
  %exitcond40.not = icmp eq i32 %110, 16, !dbg !23
  br i1 %exitcond40.not, label %111, label %78, !dbg !23

111:                                              ; preds = %78
  %112 = fadd float %106, %107, !dbg !27
  %113 = fadd float %108, %109, !dbg !27
  br label %114, !dbg !28

114:                                              ; preds = %111, %114
  %115 = phi i32 [ 0, %111 ], [ %144, %114 ]
  %.idx = shl nuw nsw i32 %115, 2, !dbg !8
  %116 = getelementptr i8, ptr %17, i32 %.idx, !dbg !8
  %117 = load bfloat, ptr %116, align 2, !dbg !8
  %118 = fpext bfloat %117 to float, !dbg !8
  %119 = getelementptr i8, ptr %116, i32 2, !dbg !8
  %120 = load bfloat, ptr %119, align 2, !dbg !8
  %121 = fpext bfloat %120 to float, !dbg !8
  %122 = getelementptr i8, ptr %116, i32 64, !dbg !8
  %123 = load bfloat, ptr %122, align 2, !dbg !8
  %124 = fpext bfloat %123 to float, !dbg !8
  %125 = getelementptr i8, ptr %116, i32 66, !dbg !8
  %126 = load bfloat, ptr %125, align 2, !dbg !8
  %127 = fpext bfloat %126 to float, !dbg !8
  %128 = fsub float %118, %66, !dbg !20
  %129 = fsub float %121, %66, !dbg !20
  %130 = fsub float %124, %67, !dbg !20
  %131 = fsub float %127, %67, !dbg !20
  %132 = call float @llvm.exp2.f32(float %128), !dbg !21
  %133 = call float @llvm.exp2.f32(float %129), !dbg !21
  %134 = call float @llvm.exp2.f32(float %130), !dbg !21
  %135 = call float @llvm.exp2.f32(float %131), !dbg !21
  %136 = fdiv float %132, %112, !dbg !29
  %137 = fdiv float %133, %112, !dbg !29
  %138 = fdiv float %134, %113, !dbg !29
  %139 = fdiv float %135, %113, !dbg !29
  %140 = fptrunc float %136 to bfloat, !dbg !28
  store bfloat %140, ptr %116, align 2, !dbg !28
  %141 = fptrunc float %137 to bfloat, !dbg !28
  store bfloat %141, ptr %119, align 2, !dbg !28
  %142 = fptrunc float %138 to bfloat, !dbg !28
  store bfloat %142, ptr %122, align 2, !dbg !28
  %143 = fptrunc float %139 to bfloat, !dbg !28
  store bfloat %143, ptr %125, align 2, !dbg !28
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !28
  %144 = add nuw nsw i32 %115, 1, !dbg !28
  %exitcond41.not = icmp eq i32 %144, 16, !dbg !28
  br i1 %exitcond41.not, label %145, label %114, !dbg !28

145:                                              ; preds = %114
  %146 = add i32 %29, 28, !dbg !30
  %147 = sext i32 %146 to i64, !dbg !13
  %148 = getelementptr bfloat, ptr addrspace(1) %0, i64 %147, !dbg !13
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %32, ptr nonnull %17, i32 0, i32 56), !dbg !28
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %148, ptr nonnull %18, i32 0, i32 56), !dbg !28
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !28
  br label %149

149:                                              ; preds = %145, %13
  %150 = add i32 %14, %6
  %151 = icmp slt i32 %150, %8
  br i1 %151, label %13, label %._crit_edge

._crit_edge:                                      ; preds = %149, %4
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
