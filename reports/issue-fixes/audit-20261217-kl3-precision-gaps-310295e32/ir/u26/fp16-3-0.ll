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
  %34 = phi i32 [ %43, %.lr.ph.split.us.split.us ], [ %14, %.lr.ph.split.us ]
  tail call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %35 = tail call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %36 = tail call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %37 = tail call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %38 = tail call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %39 = tail call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %40 = tail call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %41 = tail call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %42 = tail call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  tail call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %43 = add i32 %34, %15
  %44 = icmp slt i32 %43, %17
  br i1 %44, label %.lr.ph.split.us.split.us, label %._crit_edge

.lr.ph.split.us.split:                            ; preds = %.lr.ph.split.us, %.lr.ph.split.us.split
  %45 = phi i32 [ %62, %.lr.ph.split.us.split ], [ %14, %.lr.ph.split.us ]
  %46 = alloca [128 x float], align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %47 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %48 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %49 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %50 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %51 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %52 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %53 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  %54 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> undef) #3, !dbg !8
  store <16 x float> %47, ptr %46, align 64, !dbg !9
  %55 = getelementptr inbounds i8, ptr %46, i32 64, !dbg !9
  store <16 x float> %48, ptr %55, align 64, !dbg !9
  %56 = getelementptr inbounds i8, ptr %46, i32 128, !dbg !9
  store <16 x float> %49, ptr %56, align 64, !dbg !9
  %57 = getelementptr inbounds i8, ptr %46, i32 192, !dbg !9
  store <16 x float> %50, ptr %57, align 64, !dbg !9
  %58 = getelementptr inbounds i8, ptr %46, i32 256, !dbg !9
  store <16 x float> %51, ptr %58, align 64, !dbg !9
  %59 = getelementptr inbounds i8, ptr %46, i32 320, !dbg !9
  store <16 x float> %52, ptr %59, align 64, !dbg !9
  %60 = getelementptr inbounds i8, ptr %46, i32 384, !dbg !9
  store <16 x float> %53, ptr %60, align 64, !dbg !9
  %61 = getelementptr inbounds i8, ptr %46, i32 448, !dbg !9
  store <16 x float> %54, ptr %61, align 64, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %46, i32 0, i32 %30), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %62 = add i32 %45, %15
  %63 = icmp slt i32 %62, %17
  br i1 %63, label %.lr.ph.split.us.split, label %._crit_edge

.lr.ph.split:                                     ; preds = %.lr.ph
  br i1 %.not4.fr, label %.lr.ph.split.split.us, label %.lr.ph.split.split

.lr.ph.split.split.us:                            ; preds = %.lr.ph.split, %.lr.ph.split.split.us
  %64 = phi i32 [ %81, %.lr.ph.split.split.us ], [ %14, %.lr.ph.split ]
  %65 = alloca [128 x half], align 2, !dbg !7
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %66 = load <32 x half>, ptr %65, align 64, !dbg !10
  %67 = getelementptr inbounds i8, ptr %65, i32 64, !dbg !10
  %68 = load <32 x half>, ptr %67, align 64, !dbg !10
  %69 = getelementptr inbounds i8, ptr %65, i32 128, !dbg !10
  %70 = load <32 x half>, ptr %69, align 64, !dbg !10
  %71 = getelementptr inbounds i8, ptr %65, i32 192, !dbg !10
  %72 = load <32 x half>, ptr %71, align 64, !dbg !10
  %73 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %66) #3, !dbg !8
  %74 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %66) #3, !dbg !8
  %75 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %68) #3, !dbg !8
  %76 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %68) #3, !dbg !8
  %77 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %70) #3, !dbg !8
  %78 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %70) #3, !dbg !8
  %79 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %72) #3, !dbg !8
  %80 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %72) #3, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %81 = add i32 %64, %15
  %82 = icmp slt i32 %81, %17
  br i1 %82, label %.lr.ph.split.split.us, label %._crit_edge

.lr.ph.split.split:                               ; preds = %.lr.ph.split, %.lr.ph.split.split
  %83 = phi i32 [ %108, %.lr.ph.split.split ], [ %14, %.lr.ph.split ]
  %84 = alloca [128 x half], align 2, !dbg !7
  %85 = alloca [128 x float], align 4, !dbg !7
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %86 = load <32 x half>, ptr %84, align 64, !dbg !10
  %87 = getelementptr inbounds i8, ptr %84, i32 64, !dbg !10
  %88 = load <32 x half>, ptr %87, align 64, !dbg !10
  %89 = getelementptr inbounds i8, ptr %84, i32 128, !dbg !10
  %90 = load <32 x half>, ptr %89, align 64, !dbg !10
  %91 = getelementptr inbounds i8, ptr %84, i32 192, !dbg !10
  %92 = load <32 x half>, ptr %91, align 64, !dbg !10
  %93 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %86) #3, !dbg !8
  %94 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %86) #3, !dbg !8
  %95 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %88) #3, !dbg !8
  %96 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %88) #3, !dbg !8
  %97 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %90) #3, !dbg !8
  %98 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %90) #3, !dbg !8
  %99 = call <16 x float> asm "vfp162float_l.rn $0, $1", "=&v,v"(<32 x half> %92) #3, !dbg !8
  %100 = call <16 x float> asm "vfp162float_h.rn $0, $1", "=&v,v"(<32 x half> %92) #3, !dbg !8
  store <16 x float> %93, ptr %85, align 64, !dbg !9
  %101 = getelementptr inbounds i8, ptr %85, i32 64, !dbg !9
  store <16 x float> %94, ptr %101, align 64, !dbg !9
  %102 = getelementptr inbounds i8, ptr %85, i32 128, !dbg !9
  store <16 x float> %95, ptr %102, align 64, !dbg !9
  %103 = getelementptr inbounds i8, ptr %85, i32 192, !dbg !9
  store <16 x float> %96, ptr %103, align 64, !dbg !9
  %104 = getelementptr inbounds i8, ptr %85, i32 256, !dbg !9
  store <16 x float> %97, ptr %104, align 64, !dbg !9
  %105 = getelementptr inbounds i8, ptr %85, i32 320, !dbg !9
  store <16 x float> %98, ptr %105, align 64, !dbg !9
  %106 = getelementptr inbounds i8, ptr %85, i32 384, !dbg !9
  store <16 x float> %99, ptr %106, align 64, !dbg !9
  %107 = getelementptr inbounds i8, ptr %85, i32 448, !dbg !9
  store <16 x float> %100, ptr %107, align 64, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %85, i32 0, i32 %30), !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %108 = add i32 %83, %15
  %109 = icmp slt i32 %108, %17
  br i1 %109, label %.lr.ph.split.split, label %._crit_edge

._crit_edge:                                      ; preds = %.lr.ph.split.split, %.lr.ph.split.split.us, %.lr.ph.split.us.split, %.lr.ph.split.us.split.us, %13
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
!8 = !DILocation(line: 66, column: 35, scope: !4)
!9 = !DILocation(line: 66, column: 25, scope: !4)
!10 = !DILocation(line: 65, column: 21, scope: !4)
!11 = !DILocation(line: 67, column: 4, scope: !4)
