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
  %24 = shl nuw nsw i32 %23, 1
  %25 = shl i64 %3, 1
  %26 = mul i64 %25, %21
  %27 = getelementptr i8, ptr addrspace(1) %0, i64 %26
  %28 = icmp sge i32 %20, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %28, i1 true, i1 %.not45
  %29 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %30 = shl nuw nsw i32 %29, 2
  %31 = shl i64 %8, 2
  %32 = mul i64 %31, %21
  %33 = getelementptr i8, ptr addrspace(1) %5, i64 %32
  br label %34

34:                                               ; preds = %.lr.ph, %63
  %35 = phi i32 [ %14, %.lr.ph ], [ %64, %63 ]
  %36 = alloca [128 x bfloat], align 2, !dbg !7
  %37 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %39, label %38, !dbg !7

38:                                               ; preds = %34
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  br label %39, !dbg !7

39:                                               ; preds = %38, %34
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %40 = load <32 x half>, ptr %36, align 64, !dbg !8
  %41 = getelementptr inbounds i8, ptr %36, i32 64, !dbg !8
  %42 = load <32 x half>, ptr %41, align 64, !dbg !8
  %43 = getelementptr inbounds i8, ptr %36, i32 128, !dbg !8
  %44 = load <32 x half>, ptr %43, align 64, !dbg !8
  %45 = getelementptr inbounds i8, ptr %36, i32 192, !dbg !8
  %46 = load <32 x half>, ptr %45, align 64, !dbg !8
  %47 = call <32 x half> @llvm.xpu.vmerge_l_hf(<32 x half> zeroinitializer, <32 x half> %40), !dbg !9
  %48 = call <32 x half> @llvm.xpu.vmerge_h_hf(<32 x half> zeroinitializer, <32 x half> %40), !dbg !9
  %49 = call <32 x half> @llvm.xpu.vmerge_l_hf(<32 x half> zeroinitializer, <32 x half> %42), !dbg !9
  %50 = call <32 x half> @llvm.xpu.vmerge_h_hf(<32 x half> zeroinitializer, <32 x half> %42), !dbg !9
  %51 = call <32 x half> @llvm.xpu.vmerge_l_hf(<32 x half> zeroinitializer, <32 x half> %44), !dbg !9
  %52 = call <32 x half> @llvm.xpu.vmerge_h_hf(<32 x half> zeroinitializer, <32 x half> %44), !dbg !9
  %53 = call <32 x half> @llvm.xpu.vmerge_l_hf(<32 x half> zeroinitializer, <32 x half> %46), !dbg !9
  %54 = call <32 x half> @llvm.xpu.vmerge_h_hf(<32 x half> zeroinitializer, <32 x half> %46), !dbg !9
  store <32 x half> %47, ptr %37, align 64, !dbg !10
  %55 = getelementptr inbounds i8, ptr %37, i32 64, !dbg !10
  store <32 x half> %48, ptr %55, align 64, !dbg !10
  %56 = getelementptr inbounds i8, ptr %37, i32 128, !dbg !10
  store <32 x half> %49, ptr %56, align 64, !dbg !10
  %57 = getelementptr inbounds i8, ptr %37, i32 192, !dbg !10
  store <32 x half> %50, ptr %57, align 64, !dbg !10
  %58 = getelementptr inbounds i8, ptr %37, i32 256, !dbg !10
  store <32 x half> %51, ptr %58, align 64, !dbg !10
  %59 = getelementptr inbounds i8, ptr %37, i32 320, !dbg !10
  store <32 x half> %52, ptr %59, align 64, !dbg !10
  %60 = getelementptr inbounds i8, ptr %37, i32 384, !dbg !10
  store <32 x half> %53, ptr %60, align 64, !dbg !10
  %61 = getelementptr inbounds i8, ptr %37, i32 448, !dbg !10
  store <32 x half> %54, ptr %61, align 64, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %63, label %62, !dbg !7

62:                                               ; preds = %39
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %37, i32 0, i32 %30), !dbg !7
  br label %63, !dbg !7

63:                                               ; preds = %62, %39
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %64 = add i32 %35, %15
  %65 = icmp slt i32 %64, %17
  br i1 %65, label %34, label %._crit_edge

._crit_edge:                                      ; preds = %63, %13
  ret void, !dbg !11
}

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.load_param(i32) #1

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.core_id() #1

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #2

; Function Attrs: nounwind
declare void @llvm.xpu.mfence.v2(i32) #3

; Function Attrs: nofree nosync nounwind memory(none)
declare <32 x half> @llvm.xpu.vmerge_l_hf(<32 x half>, <32 x half>) #1

; Function Attrs: nofree nosync nounwind memory(none)
declare <32 x half> @llvm.xpu.vmerge_h_hf(<32 x half>, <32 x half>) #1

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
!9 = !DILocation(line: 66, column: 35, scope: !4)
!10 = !DILocation(line: 66, column: 25, scope: !4)
!11 = !DILocation(line: 67, column: 4, scope: !4)
