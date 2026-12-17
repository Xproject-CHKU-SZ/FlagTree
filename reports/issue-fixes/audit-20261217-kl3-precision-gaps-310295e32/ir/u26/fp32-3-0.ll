; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @_full_tile(ptr addrspace(1) %0, i32 %1, i32 %2, i64 %3, i64 %4, ptr addrspace(1) %5, i32 %6, i32 %7, i64 %8, i64 %9, i32 %10, i32 %11, i32 %12) local_unnamed_addr #0 !dbg !4 {
  %14 = tail call i32 @llvm.xpu.load_param(i32 0)
  %15 = tail call i32 @llvm.xpu.load_param(i32 1)
  %16 = mul i32 %11, %10
  %17 = mul i32 %16, %12
  %18 = icmp slt i32 %14, %17
  br i1 %18, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %13
  %19 = tail call i32 @llvm.xpu.core_id()
  %20 = and i32 %19, 63
  %21 = zext nneg i32 %20 to i64
  %22 = icmp sge i32 %20, %1
  %.not3 = icmp slt i32 %2, 1
  %.not = select i1 %22, i1 true, i1 %.not3
  %23 = tail call i32 @llvm.umin.i32(i32 %2, i32 128)
  %24 = shl nuw nsw i32 %23, 2
  %25 = shl i64 %3, 2
  %26 = mul i64 %25, %21
  %27 = getelementptr i8, ptr addrspace(1) %0, i64 %26
  %28 = icmp sge i32 %20, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %28, i1 true, i1 %.not45
  %.not4.fr = freeze i1 %.not4
  %29 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %30 = shl nuw nsw i32 %29, 2
  %31 = shl i64 %8, 2
  %32 = mul i64 %31, %21
  %33 = getelementptr i8, ptr addrspace(1) %5, i64 %32
  br i1 %.not, label %.lr.ph.split.us, label %.lr.ph.split

.lr.ph.split.us:                                  ; preds = %.lr.ph
  br i1 %.not4.fr, label %.lr.ph.split.us.split.us, label %.lr.ph.split.us.split

.lr.ph.split.us.split.us:                         ; preds = %.lr.ph.split.us, %.lr.ph.split.us.split.us
  %34 = phi i32 [ %35, %.lr.ph.split.us.split.us ], [ %14, %.lr.ph.split.us ]
  tail call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %35 = add i32 %34, %15
  %36 = icmp slt i32 %35, %17
  br i1 %36, label %.lr.ph.split.us.split.us, label %._crit_edge

.lr.ph.split.us.split:                            ; preds = %.lr.ph.split.us, %.lr.ph.split.us.split
  %37 = phi i32 [ %39, %.lr.ph.split.us.split ], [ %14, %.lr.ph.split.us ]
  %38 = alloca [128 x float], align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %38, i32 0, i32 %30), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %39 = add i32 %37, %15
  %40 = icmp slt i32 %39, %17
  br i1 %40, label %.lr.ph.split.us.split, label %._crit_edge

.lr.ph.split:                                     ; preds = %.lr.ph
  br i1 %.not4.fr, label %.lr.ph.split.split.us, label %.lr.ph.split.split

.lr.ph.split.split.us:                            ; preds = %.lr.ph.split, %.lr.ph.split.split.us
  %41 = phi i32 [ %43, %.lr.ph.split.split.us ], [ %14, %.lr.ph.split ]
  %42 = alloca [128 x float], align 4, !dbg !7
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %43 = add i32 %41, %15
  %44 = icmp slt i32 %43, %17
  br i1 %44, label %.lr.ph.split.split.us, label %._crit_edge

.lr.ph.split.split:                               ; preds = %.lr.ph.split, %.lr.ph.split.split
  %45 = phi i32 [ %70, %.lr.ph.split.split ], [ %14, %.lr.ph.split ]
  %46 = alloca [128 x float], align 4, !dbg !7
  %47 = alloca [128 x float], align 4, !dbg !7
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %48 = load <16 x float>, ptr %46, align 64, !dbg !8
  %49 = getelementptr inbounds i8, ptr %46, i32 64, !dbg !8
  %50 = load <16 x float>, ptr %49, align 64, !dbg !8
  %51 = getelementptr inbounds i8, ptr %46, i32 128, !dbg !8
  %52 = load <16 x float>, ptr %51, align 64, !dbg !8
  %53 = getelementptr inbounds i8, ptr %46, i32 192, !dbg !8
  %54 = load <16 x float>, ptr %53, align 64, !dbg !8
  %55 = getelementptr inbounds i8, ptr %46, i32 256, !dbg !8
  %56 = load <16 x float>, ptr %55, align 64, !dbg !8
  %57 = getelementptr inbounds i8, ptr %46, i32 320, !dbg !8
  %58 = load <16 x float>, ptr %57, align 64, !dbg !8
  %59 = getelementptr inbounds i8, ptr %46, i32 384, !dbg !8
  %60 = load <16 x float>, ptr %59, align 64, !dbg !8
  %61 = getelementptr inbounds i8, ptr %46, i32 448, !dbg !8
  %62 = load <16 x float>, ptr %61, align 64, !dbg !8
  store <16 x float> %48, ptr %47, align 64, !dbg !9
  %63 = getelementptr inbounds i8, ptr %47, i32 64, !dbg !9
  store <16 x float> %50, ptr %63, align 64, !dbg !9
  %64 = getelementptr inbounds i8, ptr %47, i32 128, !dbg !9
  store <16 x float> %52, ptr %64, align 64, !dbg !9
  %65 = getelementptr inbounds i8, ptr %47, i32 192, !dbg !9
  store <16 x float> %54, ptr %65, align 64, !dbg !9
  %66 = getelementptr inbounds i8, ptr %47, i32 256, !dbg !9
  store <16 x float> %56, ptr %66, align 64, !dbg !9
  %67 = getelementptr inbounds i8, ptr %47, i32 320, !dbg !9
  store <16 x float> %58, ptr %67, align 64, !dbg !9
  %68 = getelementptr inbounds i8, ptr %47, i32 384, !dbg !9
  store <16 x float> %60, ptr %68, align 64, !dbg !9
  %69 = getelementptr inbounds i8, ptr %47, i32 448, !dbg !9
  store <16 x float> %62, ptr %69, align 64, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %47, i32 0, i32 %30), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %70 = add i32 %45, %15
  %71 = icmp slt i32 %70, %17
  br i1 %71, label %.lr.ph.split.split, label %._crit_edge

._crit_edge:                                      ; preds = %.lr.ph.split.split, %.lr.ph.split.split.us, %.lr.ph.split.us.split, %.lr.ph.split.us.split.us, %13
  ret void, !dbg !10
}

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.load_param(i32) #1

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.core_id() #1

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #2

; Function Attrs: nounwind
declare void @llvm.xpu.mfence.v2(i32) #3

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #2

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i32 @llvm.umin.i32(i32, i32) #4

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind memory(argmem: readwrite) }
attributes #3 = { nounwind }
attributes #4 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "test_masked_local_load.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/u26-direct/U26both")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_full_tile, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_full_tile", linkageName: "_full_tile", scope: !1, file: !1, line: 57, type: !5, scopeLine: 57, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 57, scope: !4)
!8 = !DILocation(line: 65, column: 21, scope: !4)
!9 = !DILocation(line: 66, column: 25, scope: !4)
!10 = !DILocation(line: 67, column: 4, scope: !4)
