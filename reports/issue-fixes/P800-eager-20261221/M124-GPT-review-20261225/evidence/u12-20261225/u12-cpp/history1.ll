; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
  %9 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %.fr = freeze i32 %9
  %10 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 1040), i32 %.fr, !dbg !7
  store float 0.000000e+00, ptr addrspace(2) %10, align 4, !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %11 = getelementptr float, ptr addrspace(2) @global_smem, i32 %.fr, !dbg !12
  store float 0xC7EFFFFFE0000000, ptr addrspace(2) %11, align 4, !dbg !12
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %12 = tail call i32 @llvm.xpu.load_param(i32 0)
  %13 = tail call i32 @llvm.xpu.load_param(i32 1)
  %14 = mul i32 %6, %5
  %15 = mul i32 %14, %7
  %16 = icmp slt i32 %12, %15
  br i1 %16, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %17 = sdiv i32 %.fr, 16
  %18 = srem i32 %.fr, 16
  %19 = icmp slt i32 %18, 12
  %20 = sext i32 %18 to i64
  %21 = getelementptr i64, ptr addrspace(1) %1, i64 %20
  %22 = and i32 %.fr, 15
  %23 = and i32 %.fr, -16
  %24 = icmp eq i32 %22, 0
  %25 = getelementptr float, ptr addrspace(2) @global_smem, i32 %23
  %26 = getelementptr i8, ptr addrspace(2) %25, i32 4
  %27 = getelementptr i8, ptr addrspace(2) %25, i32 8
  %28 = getelementptr i8, ptr addrspace(2) %25, i32 12
  %29 = getelementptr i8, ptr addrspace(2) %25, i32 16
  %30 = getelementptr i8, ptr addrspace(2) %25, i32 20
  %31 = getelementptr i8, ptr addrspace(2) %25, i32 24
  %32 = getelementptr i8, ptr addrspace(2) %25, i32 28
  %33 = getelementptr i8, ptr addrspace(2) %25, i32 32
  %34 = getelementptr i8, ptr addrspace(2) %25, i32 36
  %35 = getelementptr i8, ptr addrspace(2) %25, i32 40
  %36 = getelementptr i8, ptr addrspace(2) %25, i32 44
  %37 = getelementptr i8, ptr addrspace(2) %25, i32 48
  %38 = getelementptr i8, ptr addrspace(2) %25, i32 52
  %39 = getelementptr i8, ptr addrspace(2) %25, i32 56
  %40 = getelementptr i8, ptr addrspace(2) %25, i32 60
  %41 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 1040), i32 %23
  %42 = getelementptr i8, ptr addrspace(2) %41, i32 4
  %43 = getelementptr i8, ptr addrspace(2) %41, i32 8
  %44 = getelementptr i8, ptr addrspace(2) %41, i32 12
  %45 = getelementptr i8, ptr addrspace(2) %41, i32 16
  %46 = getelementptr i8, ptr addrspace(2) %41, i32 20
  %47 = getelementptr i8, ptr addrspace(2) %41, i32 24
  %48 = getelementptr i8, ptr addrspace(2) %41, i32 28
  %49 = getelementptr i8, ptr addrspace(2) %41, i32 32
  %50 = getelementptr i8, ptr addrspace(2) %41, i32 36
  %51 = getelementptr i8, ptr addrspace(2) %41, i32 40
  %52 = getelementptr i8, ptr addrspace(2) %41, i32 44
  %53 = getelementptr i8, ptr addrspace(2) %41, i32 48
  %54 = getelementptr i8, ptr addrspace(2) %41, i32 52
  %55 = getelementptr i8, ptr addrspace(2) %41, i32 56
  %56 = getelementptr i8, ptr addrspace(2) %41, i32 60
  br i1 %19, label %.lr.ph.split.us, label %.lr.ph.split

.lr.ph.split.us:                                  ; preds = %.lr.ph, %159
  %57 = phi i32 [ %160, %159 ], [ %12, %.lr.ph ]
  %58 = sdiv i32 %57, %7
  %59 = sdiv i32 %58, %6
  %60 = alloca [16 x float], align 4, !dbg !14
  %61 = alloca [8 x i64], align 8, !dbg !15
  %62 = alloca [16 x float], align 4, !dbg !16
  %63 = add i32 %59, %17, !dbg !17
  %64 = icmp slt i32 %63, 144, !dbg !18
  br i1 %64, label %65, label %159

65:                                               ; preds = %.lr.ph.split.us
  %66 = mul i32 %63, 12, !dbg !19
  %67 = add i32 %66, %18, !dbg !20
  %68 = sext i32 %67 to i64, !dbg !21
  %69 = getelementptr float, ptr addrspace(1) %0, i64 %68, !dbg !21
  store float 0.000000e+00, ptr %62, align 4, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %69, i32 0, i32 4), !dbg !16
  store i64 0, ptr %61, align 8, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %21, i32 0, i32 8), !dbg !15
  %70 = srem i32 %63, 12, !dbg !22
  %71 = sdiv i32 %63, 12, !dbg !23
  %72 = shl nsw i32 %70, 13, !dbg !24
  %73 = add nsw i32 %72, %18, !dbg !25
  %74 = shl i32 %71, 26, !dbg !26
  %75 = add i32 %73, %74, !dbg !27
  %76 = sext i32 %75 to i64, !dbg !28
  %77 = getelementptr float, ptr addrspace(1) %2, i64 %76, !dbg !28
  store float 0.000000e+00, ptr %60, align 4, !dbg !14
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !14
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %77, i32 0, i32 4), !dbg !14
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %78 = load float, ptr %62, align 4, !dbg !16
  %79 = fmul float %78, 0x3FC6A09E60000000, !dbg !29
  %80 = load i64, ptr %61, align 8, !dbg !15
  %81 = sitofp i64 %80 to float, !dbg !30
  %82 = fsub float 1.000000e+00, %81, !dbg !31
  %83 = fmul float %82, 0x47EFFFFFE0000000, !dbg !32
  %84 = fsub float %79, %83, !dbg !33
  %85 = load float, ptr %60, align 4, !dbg !14
  %86 = fadd float %85, %84, !dbg !34
  %87 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  store float %86, ptr addrspace(2) %11, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %24, label %88, label %120, !dbg !12

88:                                               ; preds = %65
  %89 = load float, ptr addrspace(2) %25, align 8, !dbg !12
  %90 = load float, ptr addrspace(2) %26, align 4, !dbg !12
  %91 = load float, ptr addrspace(2) %27, align 8, !dbg !12
  %92 = load float, ptr addrspace(2) %28, align 4, !dbg !12
  %93 = load float, ptr addrspace(2) %29, align 8, !dbg !12
  %94 = load float, ptr addrspace(2) %30, align 4, !dbg !12
  %95 = load float, ptr addrspace(2) %31, align 8, !dbg !12
  %96 = load float, ptr addrspace(2) %32, align 4, !dbg !12
  %97 = load float, ptr addrspace(2) %33, align 8, !dbg !12
  %98 = load float, ptr addrspace(2) %34, align 4, !dbg !12
  %99 = load float, ptr addrspace(2) %35, align 8, !dbg !12
  %100 = load float, ptr addrspace(2) %36, align 4, !dbg !12
  %101 = load float, ptr addrspace(2) %37, align 8, !dbg !12
  %102 = load float, ptr addrspace(2) %38, align 4, !dbg !12
  %103 = load float, ptr addrspace(2) %39, align 8, !dbg !12
  %104 = load float, ptr addrspace(2) %40, align 4, !dbg !12
  %105 = call float @llvm.maximum.f32(float %89, float %90), !dbg !35
  %106 = call float @llvm.maximum.f32(float %105, float %91), !dbg !35
  %107 = call float @llvm.maximum.f32(float %106, float %92), !dbg !35
  %108 = call float @llvm.maximum.f32(float %107, float %93), !dbg !35
  %109 = call float @llvm.maximum.f32(float %108, float %94), !dbg !35
  %110 = call float @llvm.maximum.f32(float %109, float %95), !dbg !35
  %111 = call float @llvm.maximum.f32(float %110, float %96), !dbg !35
  %112 = call float @llvm.maximum.f32(float %111, float %97), !dbg !35
  %113 = call float @llvm.maximum.f32(float %112, float %98), !dbg !35
  %114 = call float @llvm.maximum.f32(float %113, float %99), !dbg !35
  %115 = call float @llvm.maximum.f32(float %114, float %100), !dbg !35
  %116 = call float @llvm.maximum.f32(float %115, float %101), !dbg !35
  %117 = call float @llvm.maximum.f32(float %116, float %102), !dbg !35
  %118 = call float @llvm.maximum.f32(float %117, float %103), !dbg !35
  %119 = call float @llvm.maximum.f32(float %118, float %104), !dbg !35
  store float %119, ptr addrspace(2) %25, align 8, !dbg !12
  br label %120, !dbg !12

120:                                              ; preds = %88, %65
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %121 = load float, ptr addrspace(2) %25, align 8, !dbg !12
  %122 = fsub float %86, %121, !dbg !36
  %123 = call float @llvm.exp2.f32(float %122), !dbg !37
  store float %123, ptr addrspace(2) %10, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %24, label %124, label %156, !dbg !7

124:                                              ; preds = %120
  %125 = load float, ptr addrspace(2) %41, align 8, !dbg !7
  %126 = load float, ptr addrspace(2) %42, align 4, !dbg !7
  %127 = load float, ptr addrspace(2) %43, align 8, !dbg !7
  %128 = load float, ptr addrspace(2) %44, align 4, !dbg !7
  %129 = load float, ptr addrspace(2) %45, align 8, !dbg !7
  %130 = load float, ptr addrspace(2) %46, align 4, !dbg !7
  %131 = load float, ptr addrspace(2) %47, align 8, !dbg !7
  %132 = load float, ptr addrspace(2) %48, align 4, !dbg !7
  %133 = load float, ptr addrspace(2) %49, align 8, !dbg !7
  %134 = load float, ptr addrspace(2) %50, align 4, !dbg !7
  %135 = load float, ptr addrspace(2) %51, align 8, !dbg !7
  %136 = load float, ptr addrspace(2) %52, align 4, !dbg !7
  %137 = load float, ptr addrspace(2) %53, align 8, !dbg !7
  %138 = load float, ptr addrspace(2) %54, align 4, !dbg !7
  %139 = load float, ptr addrspace(2) %55, align 8, !dbg !7
  %140 = load float, ptr addrspace(2) %56, align 4, !dbg !7
  %141 = fadd float %125, %126, !dbg !38
  %142 = fadd float %141, %127, !dbg !38
  %143 = fadd float %142, %128, !dbg !38
  %144 = fadd float %143, %129, !dbg !38
  %145 = fadd float %144, %130, !dbg !38
  %146 = fadd float %145, %131, !dbg !38
  %147 = fadd float %146, %132, !dbg !38
  %148 = fadd float %147, %133, !dbg !38
  %149 = fadd float %148, %134, !dbg !38
  %150 = fadd float %149, %135, !dbg !38
  %151 = fadd float %150, %136, !dbg !38
  %152 = fadd float %151, %137, !dbg !38
  %153 = fadd float %152, %138, !dbg !38
  %154 = fadd float %153, %139, !dbg !38
  %155 = fadd float %154, %140, !dbg !38
  store float %155, ptr addrspace(2) %41, align 8, !dbg !7
  br label %156, !dbg !7

156:                                              ; preds = %124, %120
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %157 = load float, ptr addrspace(2) %41, align 8, !dbg !7
  %158 = fdiv float %123, %157, !dbg !39
  store float %158, ptr %60, align 4, !dbg !40
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !40
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %69, ptr nonnull %60, i32 0, i32 4), !dbg !40
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !40
  br label %159

159:                                              ; preds = %156, %.lr.ph.split.us
  %160 = add i32 %57, %13
  %161 = icmp slt i32 %160, %15
  br i1 %161, label %.lr.ph.split.us, label %._crit_edge

.lr.ph.split:                                     ; preds = %.lr.ph, %.lr.ph.split
  %162 = phi i32 [ %163, %.lr.ph.split ], [ %12, %.lr.ph ]
  %163 = add i32 %162, %13
  %164 = icmp slt i32 %163, %15
  br i1 %164, label %.lr.ph.split, label %._crit_edge

._crit_edge:                                      ; preds = %.lr.ph.split, %159, %8
  ret void, !dbg !41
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

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "op.py", directory: "/tmp/m124-u12-yqy_0r82")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @triton_unk__1, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_unk__1", linkageName: "triton_unk__1", scope: !1, file: !1, line: 72, type: !5, scopeLine: 72, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/tmp/m124-u12-yqy_0r82/site/triton/language")
!10 = !DILocation(line: 110, column: 26, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 26, column: 29, scope: !11, inlinedAt: !13)
!13 = !DILocation(line: 105, column: 39, scope: !11)
!14 = !DILocation(line: 92, column: 62, scope: !4)
!15 = !DILocation(line: 91, column: 37, scope: !4)
!16 = !DILocation(line: 90, column: 49, scope: !4)
!17 = !DILocation(line: 79, column: 23, scope: !4)
!18 = !DILocation(line: 80, column: 21, scope: !4)
!19 = !DILocation(line: 90, column: 44, scope: !4)
!20 = !DILocation(line: 90, column: 41, scope: !4)
!21 = !DILocation(line: 90, column: 34, scope: !4)
!22 = !DILocation(line: 88, column: 19, scope: !4)
!23 = !DILocation(line: 89, column: 19, scope: !4)
!24 = !DILocation(line: 92, column: 43, scope: !4)
!25 = !DILocation(line: 92, column: 38, scope: !4)
!26 = !DILocation(line: 92, column: 57, scope: !4)
!27 = !DILocation(line: 92, column: 48, scope: !4)
!28 = !DILocation(line: 92, column: 31, scope: !4)
!29 = !DILocation(line: 94, column: 18, scope: !4)
!30 = !DILocation(line: 95, column: 19, scope: !4)
!31 = !DILocation(line: 97, column: 18, scope: !4)
!32 = !DILocation(line: 99, column: 18, scope: !4)
!33 = !DILocation(line: 100, column: 18, scope: !4)
!34 = !DILocation(line: 101, column: 19, scope: !4)
!35 = !DILocation(line: 22, column: 29, scope: !11, inlinedAt: !12)
!36 = !DILocation(line: 106, column: 20, scope: !4)
!37 = !DILocation(line: 107, column: 26, scope: !4)
!38 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!39 = !DILocation(line: 113, column: 21, scope: !4)
!40 = !DILocation(line: 114, column: 50, scope: !4)
!41 = !DILocation(line: 114, column: 4, scope: !4)
