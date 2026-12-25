; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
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
  %27 = getelementptr i64, ptr addrspace(1) %1, i64 %26
  %28 = shl nuw nsw i32 %24, 3
  %29 = and i32 %.fr, 7
  %30 = and i32 %.fr, -8
  %31 = icmp eq i32 %29, 0
  %32 = getelementptr float, ptr addrspace(2) @global_smem, i32 %30
  %33 = getelementptr i8, ptr addrspace(2) %32, i32 4
  %34 = getelementptr i8, ptr addrspace(2) %32, i32 8
  %35 = getelementptr i8, ptr addrspace(2) %32, i32 12
  %36 = getelementptr i8, ptr addrspace(2) %32, i32 16
  %37 = getelementptr i8, ptr addrspace(2) %32, i32 20
  %38 = getelementptr i8, ptr addrspace(2) %32, i32 24
  %39 = getelementptr i8, ptr addrspace(2) %32, i32 28
  %40 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 8208), i32 %30
  %41 = getelementptr i8, ptr addrspace(2) %40, i32 4
  %42 = getelementptr i8, ptr addrspace(2) %40, i32 8
  %43 = getelementptr i8, ptr addrspace(2) %40, i32 12
  %44 = getelementptr i8, ptr addrspace(2) %40, i32 16
  %45 = getelementptr i8, ptr addrspace(2) %40, i32 20
  %46 = getelementptr i8, ptr addrspace(2) %40, i32 24
  %47 = getelementptr i8, ptr addrspace(2) %40, i32 28
  br i1 %22, label %.lr.ph.split.us, label %.lr.ph.split

.lr.ph.split.us:                                  ; preds = %.lr.ph, %141
  %48 = phi i32 [ %142, %141 ], [ %12, %.lr.ph ]
  %49 = sdiv i32 %48, %7
  %50 = sdiv i32 %49, %6
  %51 = alloca [16 x float], align 4, !dbg !15
  %52 = alloca [8 x i64], align 8, !dbg !16
  %53 = alloca [16 x float], align 4, !dbg !17
  %54 = shl i32 %50, 3, !dbg !18
  %55 = add i32 %54, %17, !dbg !19
  %56 = icmp slt i32 %55, 144, !dbg !20
  br i1 %56, label %57, label %141

57:                                               ; preds = %.lr.ph.split.us
  %58 = mul i32 %55, 12, !dbg !21
  %59 = add i32 %58, %18, !dbg !22
  %60 = sext i32 %59 to i64, !dbg !23
  %61 = getelementptr float, ptr addrspace(1) %0, i64 %60, !dbg !23
  %62 = getelementptr inbounds i8, ptr %53, i32 4
  store float 0.000000e+00, ptr %53, align 4, !dbg !17
  store float 0.000000e+00, ptr %62, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %61, i32 0, i32 %25), !dbg !17
  %63 = getelementptr inbounds i8, ptr %52, i32 8
  store i32 0, ptr %52, align 8, !dbg !16
  %64 = getelementptr inbounds i32, ptr %52, i32 1, !dbg !16
  store i32 0, ptr %64, align 8, !dbg !16
  %65 = getelementptr inbounds i32, ptr %52, i32 2, !dbg !16
  store i32 0, ptr %65, align 8, !dbg !16
  %66 = getelementptr inbounds i32, ptr %52, i32 3, !dbg !16
  store i32 0, ptr %66, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %27, i32 0, i32 %28), !dbg !16
  %67 = srem i32 %55, 12, !dbg !24
  %68 = sdiv i32 %55, 12, !dbg !25
  %69 = shl nsw i32 %67, 13, !dbg !26
  %70 = add nsw i32 %69, %18, !dbg !27
  %71 = shl i32 %68, 26, !dbg !28
  %72 = add i32 %70, %71, !dbg !29
  %73 = sext i32 %72 to i64, !dbg !30
  %74 = getelementptr float, ptr addrspace(1) %2, i64 %73, !dbg !30
  %75 = getelementptr inbounds i8, ptr %51, i32 4
  store float 0.000000e+00, ptr %51, align 4, !dbg !15
  store float 0.000000e+00, ptr %75, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %74, i32 0, i32 %25), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %76 = load float, ptr %53, align 4, !dbg !17
  %77 = load float, ptr %62, align 4, !dbg !17
  %78 = fmul float %76, 0x3FC6A09E60000000, !dbg !31
  %79 = fmul float %77, 0x3FC6A09E60000000, !dbg !31
  %80 = load i64, ptr %52, align 8, !dbg !16
  %81 = load i64, ptr %63, align 8, !dbg !16
  %82 = sitofp i64 %80 to float, !dbg !32
  %83 = sitofp i64 %81 to float, !dbg !32
  %84 = fsub float 1.000000e+00, %82, !dbg !33
  %85 = fsub float 1.000000e+00, %83, !dbg !33
  %86 = fmul float %84, 0x47EFFFFFE0000000, !dbg !34
  %87 = fmul float %85, 0x47EFFFFFE0000000, !dbg !34
  %88 = fsub float %78, %86, !dbg !35
  %89 = fsub float %79, %87, !dbg !35
  %90 = load float, ptr %51, align 4, !dbg !15
  %91 = load float, ptr %75, align 4, !dbg !15
  %92 = fadd float %90, %88, !dbg !36
  %93 = fadd float %91, %89, !dbg !36
  %94 = call i32 @llvm.xpu.load_param(i32 2), !dbg !13
  %95 = call float @llvm.maximum.f32(float %92, float %93), !dbg !37
  %96 = select i1 %23, float %95, float %92, !dbg !38
  store float %96, ptr addrspace(2) %11, align 4, !dbg !13
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !13
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !13
  br i1 %31, label %97, label %113, !dbg !13

97:                                               ; preds = %57
  %98 = load float, ptr addrspace(2) %32, align 8, !dbg !13
  %99 = load float, ptr addrspace(2) %33, align 4, !dbg !13
  %100 = load float, ptr addrspace(2) %34, align 8, !dbg !13
  %101 = load float, ptr addrspace(2) %35, align 4, !dbg !13
  %102 = load float, ptr addrspace(2) %36, align 8, !dbg !13
  %103 = load float, ptr addrspace(2) %37, align 4, !dbg !13
  %104 = load float, ptr addrspace(2) %38, align 8, !dbg !13
  %105 = load float, ptr addrspace(2) %39, align 4, !dbg !13
  %106 = call float @llvm.maximum.f32(float %98, float %99), !dbg !37
  %107 = call float @llvm.maximum.f32(float %106, float %100), !dbg !37
  %108 = call float @llvm.maximum.f32(float %107, float %101), !dbg !37
  %109 = call float @llvm.maximum.f32(float %108, float %102), !dbg !37
  %110 = call float @llvm.maximum.f32(float %109, float %103), !dbg !37
  %111 = call float @llvm.maximum.f32(float %110, float %104), !dbg !37
  %112 = call float @llvm.maximum.f32(float %111, float %105), !dbg !37
  store float %112, ptr addrspace(2) %32, align 8, !dbg !13
  br label %113, !dbg !13

113:                                              ; preds = %97, %57
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !13
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !13
  %114 = load float, ptr addrspace(2) %32, align 8, !dbg !13
  %115 = fsub float %92, %114, !dbg !39
  %116 = fsub float %93, %114, !dbg !39
  %117 = call float @llvm.exp2.f32(float %115), !dbg !40
  %118 = call float @llvm.exp2.f32(float %116), !dbg !40
  %119 = select i1 %23, float %118, float 0.000000e+00, !dbg !41
  %120 = fadd float %117, %119, !dbg !42
  store float %120, ptr addrspace(2) %10, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %31, label %121, label %137, !dbg !7

121:                                              ; preds = %113
  %122 = load float, ptr addrspace(2) %40, align 8, !dbg !7
  %123 = load float, ptr addrspace(2) %41, align 4, !dbg !7
  %124 = load float, ptr addrspace(2) %42, align 8, !dbg !7
  %125 = load float, ptr addrspace(2) %43, align 4, !dbg !7
  %126 = load float, ptr addrspace(2) %44, align 8, !dbg !7
  %127 = load float, ptr addrspace(2) %45, align 4, !dbg !7
  %128 = load float, ptr addrspace(2) %46, align 8, !dbg !7
  %129 = load float, ptr addrspace(2) %47, align 4, !dbg !7
  %130 = fadd float %122, %123, !dbg !42
  %131 = fadd float %130, %124, !dbg !42
  %132 = fadd float %131, %125, !dbg !42
  %133 = fadd float %132, %126, !dbg !42
  %134 = fadd float %133, %127, !dbg !42
  %135 = fadd float %134, %128, !dbg !42
  %136 = fadd float %135, %129, !dbg !42
  store float %136, ptr addrspace(2) %40, align 8, !dbg !7
  br label %137, !dbg !7

137:                                              ; preds = %121, %113
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %138 = load float, ptr addrspace(2) %40, align 8, !dbg !7
  %139 = fdiv float %117, %138, !dbg !43
  %140 = fdiv float %118, %138, !dbg !43
  store float %139, ptr %51, align 4, !dbg !44
  store float %140, ptr %75, align 4, !dbg !44
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !44
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %61, ptr nonnull %51, i32 0, i32 %25), !dbg !44
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !44
  br label %141

141:                                              ; preds = %137, %.lr.ph.split.us
  %142 = add i32 %48, %13
  %143 = icmp slt i32 %142, %15
  br i1 %143, label %.lr.ph.split.us, label %._crit_edge

.lr.ph.split:                                     ; preds = %.lr.ph, %.lr.ph.split
  %144 = phi i32 [ %145, %.lr.ph.split ], [ %12, %.lr.ph ]
  %145 = add i32 %144, %13
  %146 = icmp slt i32 %145, %15
  br i1 %146, label %.lr.ph.split, label %._crit_edge

._crit_edge:                                      ; preds = %.lr.ph.split, %141, %8
  ret void, !dbg !45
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

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly nocapture, i8, i64, i1 immarg) #6

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #5 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #6 = { nocallback nofree nounwind willreturn memory(argmem: write) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-qhinlz6v")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @triton_unk__1, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_unk__1", linkageName: "triton_unk__1", scope: !1, file: !1, line: 72, type: !5, scopeLine: 72, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-qhinlz6v/site/triton/language")
!10 = !DILocation(line: 110, column: 26, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 81, column: 28, scope: !4)
!13 = !DILocation(line: 26, column: 29, scope: !11, inlinedAt: !14)
!14 = !DILocation(line: 105, column: 39, scope: !11)
!15 = !DILocation(line: 92, column: 62, scope: !4)
!16 = !DILocation(line: 91, column: 37, scope: !4)
!17 = !DILocation(line: 90, column: 49, scope: !4)
!18 = !DILocation(line: 78, column: 33, scope: !4)
!19 = !DILocation(line: 79, column: 23, scope: !4)
!20 = !DILocation(line: 80, column: 21, scope: !4)
!21 = !DILocation(line: 90, column: 44, scope: !4)
!22 = !DILocation(line: 90, column: 41, scope: !4)
!23 = !DILocation(line: 90, column: 34, scope: !4)
!24 = !DILocation(line: 88, column: 19, scope: !4)
!25 = !DILocation(line: 89, column: 19, scope: !4)
!26 = !DILocation(line: 92, column: 43, scope: !4)
!27 = !DILocation(line: 92, column: 38, scope: !4)
!28 = !DILocation(line: 92, column: 57, scope: !4)
!29 = !DILocation(line: 92, column: 48, scope: !4)
!30 = !DILocation(line: 92, column: 31, scope: !4)
!31 = !DILocation(line: 94, column: 18, scope: !4)
!32 = !DILocation(line: 95, column: 19, scope: !4)
!33 = !DILocation(line: 97, column: 18, scope: !4)
!34 = !DILocation(line: 99, column: 18, scope: !4)
!35 = !DILocation(line: 100, column: 18, scope: !4)
!36 = !DILocation(line: 101, column: 19, scope: !4)
!37 = !DILocation(line: 22, column: 29, scope: !11, inlinedAt: !13)
!38 = !DILocation(line: 104, column: 45, scope: !4)
!39 = !DILocation(line: 106, column: 20, scope: !4)
!40 = !DILocation(line: 107, column: 26, scope: !4)
!41 = !DILocation(line: 109, column: 45, scope: !4)
!42 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!43 = !DILocation(line: 113, column: 21, scope: !4)
!44 = !DILocation(line: 114, column: 50, scope: !4)
!45 = !DILocation(line: 114, column: 4, scope: !4)
