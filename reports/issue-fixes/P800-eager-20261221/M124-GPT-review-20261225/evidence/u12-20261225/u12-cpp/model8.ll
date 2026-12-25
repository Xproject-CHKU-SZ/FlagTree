; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_per__0(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
  %9 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %.fr = freeze i32 %9, !dbg !12
  %10 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 8208), i32 %.fr, !dbg !7
  store float 0.000000e+00, ptr addrspace(2) %10, align 4, !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %11 = getelementptr float, ptr addrspace(2) @global_smem, i32 %.fr, !dbg !13
  store float 0xC7EFFFFFE0000000, ptr addrspace(2) %11, align 4, !dbg !13
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !13
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !13
  %12 = tail call i32 @llvm.xpu.load_param(i32 0)
  %13 = tail call i32 @llvm.xpu.load_param(i32 1)
  %14 = mul i32 %6, %5
  %15 = mul i32 %14, %7
  %16 = srem i32 %.fr, 8, !dbg !12
  %17 = sdiv i32 %.fr, 8
  %18 = shl nsw i32 %16, 1, !dbg !12
  %19 = icmp slt i32 %12, %15
  br i1 %19, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %20 = or disjoint i32 %18, 1, !dbg !12
  %21 = sub nsw i32 12, %18
  %22 = icmp slt i32 %16, 6
  %23 = icmp slt i32 %20, 12
  %24 = tail call i32 @llvm.umin.i32(i32 %21, i32 2)
  %25 = shl nuw nsw i32 %24, 2
  %26 = sext i32 %18 to i64
  %27 = getelementptr float, ptr addrspace(1) %1, i64 %26
  %28 = and i32 %.fr, 7
  %29 = and i32 %.fr, -8
  %30 = icmp eq i32 %28, 0
  %31 = getelementptr float, ptr addrspace(2) @global_smem, i32 %29
  %32 = getelementptr i8, ptr addrspace(2) %31, i32 4
  %33 = getelementptr i8, ptr addrspace(2) %31, i32 8
  %34 = getelementptr i8, ptr addrspace(2) %31, i32 12
  %35 = getelementptr i8, ptr addrspace(2) %31, i32 16
  %36 = getelementptr i8, ptr addrspace(2) %31, i32 20
  %37 = getelementptr i8, ptr addrspace(2) %31, i32 24
  %38 = getelementptr i8, ptr addrspace(2) %31, i32 28
  %39 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 8208), i32 %29
  %40 = getelementptr i8, ptr addrspace(2) %39, i32 4
  %41 = getelementptr i8, ptr addrspace(2) %39, i32 8
  %42 = getelementptr i8, ptr addrspace(2) %39, i32 12
  %43 = getelementptr i8, ptr addrspace(2) %39, i32 16
  %44 = getelementptr i8, ptr addrspace(2) %39, i32 20
  %45 = getelementptr i8, ptr addrspace(2) %39, i32 24
  %46 = getelementptr i8, ptr addrspace(2) %39, i32 28
  br i1 %22, label %.lr.ph.split.us, label %.lr.ph.split

.lr.ph.split.us:                                  ; preds = %.lr.ph, %131
  %47 = phi i32 [ %132, %131 ], [ %12, %.lr.ph ]
  %48 = sdiv i32 %47, %7
  %49 = sdiv i32 %48, %6
  %50 = alloca [16 x float], align 4, !dbg !15
  %51 = alloca [16 x float], align 4, !dbg !16
  %52 = alloca [16 x float], align 4, !dbg !17
  %53 = shl i32 %49, 3, !dbg !18
  %54 = add i32 %53, %17, !dbg !19
  %55 = icmp slt i32 %54, 144, !dbg !20
  br i1 %55, label %56, label %131

56:                                               ; preds = %.lr.ph.split.us
  %57 = mul i32 %54, 12, !dbg !21
  %58 = add i32 %57, %18, !dbg !22
  %59 = sext i32 %58 to i64, !dbg !23
  %60 = getelementptr float, ptr addrspace(1) %0, i64 %59, !dbg !23
  %61 = getelementptr inbounds i8, ptr %52, i32 4
  store float 0.000000e+00, ptr %52, align 4, !dbg !17
  store float 0.000000e+00, ptr %61, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %60, i32 0, i32 %25), !dbg !17
  %62 = getelementptr inbounds i8, ptr %51, i32 4
  store float 0.000000e+00, ptr %51, align 4, !dbg !16
  store float 0.000000e+00, ptr %62, align 4, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %27, i32 0, i32 %25), !dbg !16
  %63 = srem i32 %54, 12, !dbg !24
  %64 = sdiv i32 %54, 12, !dbg !25
  %65 = shl nsw i32 %63, 13, !dbg !26
  %66 = add nsw i32 %65, %18, !dbg !27
  %67 = shl i32 %64, 26, !dbg !28
  %68 = add i32 %66, %67, !dbg !29
  %69 = sext i32 %68 to i64, !dbg !30
  %70 = getelementptr float, ptr addrspace(1) %2, i64 %69, !dbg !30
  %71 = getelementptr inbounds i8, ptr %50, i32 4
  store float 0.000000e+00, ptr %50, align 4, !dbg !15
  store float 0.000000e+00, ptr %71, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %70, i32 0, i32 %25), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %72 = load float, ptr %52, align 4, !dbg !17
  %73 = load float, ptr %61, align 4, !dbg !17
  %74 = fmul float %72, 0x3FC6A09E60000000, !dbg !31
  %75 = fmul float %73, 0x3FC6A09E60000000, !dbg !31
  %76 = load float, ptr %51, align 4, !dbg !16
  %77 = load float, ptr %62, align 4, !dbg !16
  %78 = fadd float %74, %76, !dbg !32
  %79 = fadd float %75, %77, !dbg !32
  %80 = load float, ptr %50, align 4, !dbg !15
  %81 = load float, ptr %71, align 4, !dbg !15
  %82 = fadd float %78, %80, !dbg !33
  %83 = fadd float %79, %81, !dbg !33
  %84 = call i32 @llvm.xpu.load_param(i32 2), !dbg !13
  %85 = call float @llvm.maximum.f32(float %82, float %83), !dbg !34
  %86 = select i1 %23, float %85, float %82, !dbg !35
  store float %86, ptr addrspace(2) %11, align 4, !dbg !13
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !13
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !13
  br i1 %30, label %87, label %103, !dbg !13

87:                                               ; preds = %56
  %88 = load float, ptr addrspace(2) %31, align 8, !dbg !13
  %89 = load float, ptr addrspace(2) %32, align 4, !dbg !13
  %90 = load float, ptr addrspace(2) %33, align 8, !dbg !13
  %91 = load float, ptr addrspace(2) %34, align 4, !dbg !13
  %92 = load float, ptr addrspace(2) %35, align 8, !dbg !13
  %93 = load float, ptr addrspace(2) %36, align 4, !dbg !13
  %94 = load float, ptr addrspace(2) %37, align 8, !dbg !13
  %95 = load float, ptr addrspace(2) %38, align 4, !dbg !13
  %96 = call float @llvm.maximum.f32(float %88, float %89), !dbg !34
  %97 = call float @llvm.maximum.f32(float %96, float %90), !dbg !34
  %98 = call float @llvm.maximum.f32(float %97, float %91), !dbg !34
  %99 = call float @llvm.maximum.f32(float %98, float %92), !dbg !34
  %100 = call float @llvm.maximum.f32(float %99, float %93), !dbg !34
  %101 = call float @llvm.maximum.f32(float %100, float %94), !dbg !34
  %102 = call float @llvm.maximum.f32(float %101, float %95), !dbg !34
  store float %102, ptr addrspace(2) %31, align 8, !dbg !13
  br label %103, !dbg !13

103:                                              ; preds = %87, %56
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !13
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !13
  %104 = load float, ptr addrspace(2) %31, align 8, !dbg !13
  %105 = fsub float %82, %104, !dbg !36
  %106 = fsub float %83, %104, !dbg !36
  %107 = call float @llvm.exp2.f32(float %105), !dbg !37
  %108 = call float @llvm.exp2.f32(float %106), !dbg !37
  %109 = select i1 %23, float %108, float 0.000000e+00, !dbg !38
  %110 = fadd float %107, %109, !dbg !39
  store float %110, ptr addrspace(2) %10, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %30, label %111, label %127, !dbg !7

111:                                              ; preds = %103
  %112 = load float, ptr addrspace(2) %39, align 8, !dbg !7
  %113 = load float, ptr addrspace(2) %40, align 4, !dbg !7
  %114 = load float, ptr addrspace(2) %41, align 8, !dbg !7
  %115 = load float, ptr addrspace(2) %42, align 4, !dbg !7
  %116 = load float, ptr addrspace(2) %43, align 8, !dbg !7
  %117 = load float, ptr addrspace(2) %44, align 4, !dbg !7
  %118 = load float, ptr addrspace(2) %45, align 8, !dbg !7
  %119 = load float, ptr addrspace(2) %46, align 4, !dbg !7
  %120 = fadd float %112, %113, !dbg !39
  %121 = fadd float %120, %114, !dbg !39
  %122 = fadd float %121, %115, !dbg !39
  %123 = fadd float %122, %116, !dbg !39
  %124 = fadd float %123, %117, !dbg !39
  %125 = fadd float %124, %118, !dbg !39
  %126 = fadd float %125, %119, !dbg !39
  store float %126, ptr addrspace(2) %39, align 8, !dbg !7
  br label %127, !dbg !7

127:                                              ; preds = %111, %103
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %128 = load float, ptr addrspace(2) %39, align 8, !dbg !7
  %129 = fdiv float %107, %128, !dbg !40
  %130 = fdiv float %108, %128, !dbg !40
  store float %129, ptr %50, align 4, !dbg !41
  store float %130, ptr %71, align 4, !dbg !41
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !41
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %60, ptr nonnull %50, i32 0, i32 %25), !dbg !41
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !41
  br label %131

131:                                              ; preds = %127, %.lr.ph.split.us
  %132 = add i32 %47, %13
  %133 = icmp slt i32 %132, %15
  br i1 %133, label %.lr.ph.split.us, label %._crit_edge

.lr.ph.split:                                     ; preds = %.lr.ph, %.lr.ph.split
  %134 = phi i32 [ %135, %.lr.ph.split ], [ %12, %.lr.ph ]
  %135 = add i32 %134, %13
  %136 = icmp slt i32 %135, %15
  br i1 %136, label %.lr.ph.split, label %._crit_edge

._crit_edge:                                      ; preds = %.lr.ph.split, %131, %8
  ret void, !dbg !42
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

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.maximum.f32(float, float) #4

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.exp2.f32(float) #4

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #3

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i32 @llvm.umin.i32(i32, i32) #5

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #5 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-yqy_0r82")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @triton_per__0, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_per__0", linkageName: "triton_per__0", scope: !1, file: !1, line: 32, type: !5, scopeLine: 32, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!10 = !DILocation(line: 65, column: 26, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 41, column: 28, scope: !4)
!13 = !DILocation(line: 26, column: 29, scope: !11, inlinedAt: !14)
!14 = !DILocation(line: 60, column: 39, scope: !11)
!15 = !DILocation(line: 52, column: 61, scope: !4)
!16 = !DILocation(line: 51, column: 37, scope: !4)
!17 = !DILocation(line: 50, column: 49, scope: !4)
!18 = !DILocation(line: 38, column: 33, scope: !4)
!19 = !DILocation(line: 39, column: 23, scope: !4)
!20 = !DILocation(line: 40, column: 21, scope: !4)
!21 = !DILocation(line: 50, column: 44, scope: !4)
!22 = !DILocation(line: 50, column: 41, scope: !4)
!23 = !DILocation(line: 50, column: 34, scope: !4)
!24 = !DILocation(line: 48, column: 19, scope: !4)
!25 = !DILocation(line: 49, column: 19, scope: !4)
!26 = !DILocation(line: 52, column: 42, scope: !4)
!27 = !DILocation(line: 52, column: 37, scope: !4)
!28 = !DILocation(line: 52, column: 56, scope: !4)
!29 = !DILocation(line: 52, column: 47, scope: !4)
!30 = !DILocation(line: 52, column: 30, scope: !4)
!31 = !DILocation(line: 54, column: 18, scope: !4)
!32 = !DILocation(line: 55, column: 18, scope: !4)
!33 = !DILocation(line: 56, column: 18, scope: !4)
!34 = !DILocation(line: 22, column: 29, scope: !11, inlinedAt: !13)
!35 = !DILocation(line: 59, column: 44, scope: !4)
!36 = !DILocation(line: 61, column: 19, scope: !4)
!37 = !DILocation(line: 62, column: 26, scope: !4)
!38 = !DILocation(line: 64, column: 45, scope: !4)
!39 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!40 = !DILocation(line: 68, column: 21, scope: !4)
!41 = !DILocation(line: 69, column: 50, scope: !4)
!42 = !DILocation(line: 69, column: 4, scope: !4)
