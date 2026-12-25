; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local amdgpu_gfx_whole_wave void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
  %9 = tail call i32 @llvm.xpu.load_param(i32 0)
  %10 = tail call i32 @llvm.xpu.load_param(i32 1)
  %11 = mul i32 %6, %5
  %12 = mul i32 %11, %7
  %13 = tail call i32 @llvm.xpu.core_id()
  %14 = icmp slt i32 %9, %12
  br i1 %14, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %15 = shl i32 %13, 1
  %16 = or disjoint i32 %15, 1
  %17 = getelementptr i8, ptr addrspace(1) %1, i64 8
  %18 = getelementptr i8, ptr addrspace(1) %1, i64 16
  %19 = getelementptr i8, ptr addrspace(1) %1, i64 24
  %20 = getelementptr i8, ptr addrspace(1) %1, i64 32
  %21 = getelementptr i8, ptr addrspace(1) %1, i64 40
  %22 = getelementptr i8, ptr addrspace(1) %1, i64 48
  %23 = getelementptr i8, ptr addrspace(1) %1, i64 56
  %24 = getelementptr i8, ptr addrspace(1) %1, i64 64
  %25 = getelementptr i8, ptr addrspace(1) %1, i64 72
  %26 = getelementptr i8, ptr addrspace(1) %1, i64 80
  %27 = getelementptr i8, ptr addrspace(1) %1, i64 88
  br label %28

28:                                               ; preds = %.lr.ph, %.critedge90
  %29 = phi i32 [ %9, %.lr.ph ], [ %607, %.critedge90 ]
  %30 = sdiv i32 %29, %7
  %31 = sdiv i32 %30, %6
  %32 = alloca [32 x float], align 4, !dbg !7
  %33 = getelementptr inbounds nuw i8, ptr %32, i32 4, !dbg !7
  %34 = getelementptr inbounds nuw i8, ptr %32, i32 8, !dbg !7
  %35 = getelementptr inbounds nuw i8, ptr %32, i32 12, !dbg !7
  %36 = getelementptr inbounds nuw i8, ptr %32, i32 16, !dbg !7
  %37 = getelementptr inbounds nuw i8, ptr %32, i32 20, !dbg !7
  %38 = getelementptr inbounds nuw i8, ptr %32, i32 24, !dbg !7
  %39 = getelementptr inbounds nuw i8, ptr %32, i32 28, !dbg !7
  %40 = getelementptr inbounds nuw i8, ptr %32, i32 32, !dbg !7
  %41 = getelementptr inbounds nuw i8, ptr %32, i32 36, !dbg !7
  %42 = getelementptr inbounds nuw i8, ptr %32, i32 40, !dbg !7
  %43 = getelementptr inbounds nuw i8, ptr %32, i32 44, !dbg !7
  %44 = getelementptr inbounds nuw i8, ptr %32, i32 64, !dbg !7
  %45 = getelementptr inbounds nuw i8, ptr %32, i32 68, !dbg !7
  %46 = getelementptr inbounds nuw i8, ptr %32, i32 72, !dbg !7
  %47 = getelementptr inbounds nuw i8, ptr %32, i32 76, !dbg !7
  %48 = getelementptr inbounds nuw i8, ptr %32, i32 80, !dbg !7
  %49 = getelementptr inbounds nuw i8, ptr %32, i32 84, !dbg !7
  %50 = getelementptr inbounds nuw i8, ptr %32, i32 88, !dbg !7
  %51 = getelementptr inbounds nuw i8, ptr %32, i32 92, !dbg !7
  %52 = getelementptr inbounds nuw i8, ptr %32, i32 96, !dbg !7
  %53 = getelementptr inbounds nuw i8, ptr %32, i32 100, !dbg !7
  %54 = getelementptr inbounds nuw i8, ptr %32, i32 104, !dbg !7
  %55 = getelementptr inbounds nuw i8, ptr %32, i32 108, !dbg !7
  %56 = alloca [16 x i64], align 8, !dbg !8
  %57 = getelementptr inbounds nuw i8, ptr %56, i32 8, !dbg !8
  %58 = getelementptr inbounds nuw i8, ptr %56, i32 16, !dbg !8
  %59 = getelementptr inbounds nuw i8, ptr %56, i32 24, !dbg !8
  %60 = getelementptr inbounds nuw i8, ptr %56, i32 32, !dbg !8
  %61 = getelementptr inbounds nuw i8, ptr %56, i32 40, !dbg !8
  %62 = getelementptr inbounds nuw i8, ptr %56, i32 48, !dbg !8
  %63 = getelementptr inbounds nuw i8, ptr %56, i32 56, !dbg !8
  %64 = getelementptr inbounds nuw i8, ptr %56, i32 64, !dbg !8
  %65 = getelementptr inbounds nuw i8, ptr %56, i32 72, !dbg !8
  %66 = getelementptr inbounds nuw i8, ptr %56, i32 80, !dbg !8
  %67 = getelementptr inbounds nuw i8, ptr %56, i32 88, !dbg !8
  %68 = alloca [32 x float], align 4, !dbg !9
  %69 = getelementptr inbounds nuw i8, ptr %68, i32 4, !dbg !9
  %70 = getelementptr inbounds nuw i8, ptr %68, i32 64, !dbg !9
  %71 = getelementptr inbounds nuw i8, ptr %68, i32 68, !dbg !9
  %72 = getelementptr inbounds nuw i8, ptr %68, i32 72, !dbg !9
  %73 = getelementptr inbounds nuw i8, ptr %68, i32 76, !dbg !9
  %74 = getelementptr inbounds nuw i8, ptr %68, i32 80, !dbg !9
  %75 = getelementptr inbounds nuw i8, ptr %68, i32 84, !dbg !9
  %76 = getelementptr inbounds nuw i8, ptr %68, i32 88, !dbg !9
  %77 = getelementptr inbounds nuw i8, ptr %68, i32 92, !dbg !9
  %78 = getelementptr inbounds nuw i8, ptr %68, i32 96, !dbg !9
  %79 = getelementptr inbounds nuw i8, ptr %68, i32 100, !dbg !9
  %80 = getelementptr inbounds nuw i8, ptr %68, i32 104, !dbg !9
  %81 = getelementptr inbounds nuw i8, ptr %68, i32 108, !dbg !9
  %82 = shl i32 %31, 7, !dbg !10
  %83 = add i32 %82, %15, !dbg !11
  %84 = add i32 %82, %16, !dbg !11
  %85 = icmp slt i32 %83, 144, !dbg !12
  %86 = icmp slt i32 %84, 144, !dbg !12
  %87 = srem i32 %83, 12, !dbg !13
  %88 = srem i32 %84, 12, !dbg !13
  %89 = sdiv i32 %83, 12, !dbg !14
  %90 = sdiv i32 %84, 12, !dbg !14
  %91 = mul i32 %83, 12, !dbg !15
  %92 = mul i32 %84, 12, !dbg !15
  %93 = sext i32 %91 to i64, !dbg !16
  %94 = getelementptr float, ptr addrspace(1) %0, i64 %93, !dbg !16
  %95 = sext i32 %92 to i64, !dbg !16
  %96 = getelementptr float, ptr addrspace(1) %0, i64 %95, !dbg !16
  store i32 0, ptr %68, align 4, !dbg !9
  %97 = getelementptr inbounds i32, ptr %68, i32 1, !dbg !9
  store i32 0, ptr %97, align 4, !dbg !9
  %98 = getelementptr inbounds i32, ptr %68, i32 2, !dbg !9
  store i32 0, ptr %98, align 4, !dbg !9
  %99 = getelementptr inbounds i32, ptr %68, i32 3, !dbg !9
  store i32 0, ptr %99, align 4, !dbg !9
  %100 = getelementptr inbounds i32, ptr %68, i32 4, !dbg !9
  store i32 0, ptr %100, align 4, !dbg !9
  %101 = getelementptr inbounds i32, ptr %68, i32 5, !dbg !9
  store i32 0, ptr %101, align 4, !dbg !9
  %102 = getelementptr inbounds i32, ptr %68, i32 6, !dbg !9
  store i32 0, ptr %102, align 4, !dbg !9
  %103 = getelementptr inbounds i32, ptr %68, i32 7, !dbg !9
  store i32 0, ptr %103, align 4, !dbg !9
  %104 = getelementptr inbounds i32, ptr %68, i32 8, !dbg !9
  store i32 0, ptr %104, align 4, !dbg !9
  %105 = getelementptr inbounds i32, ptr %68, i32 9, !dbg !9
  store i32 0, ptr %105, align 4, !dbg !9
  %106 = getelementptr inbounds i32, ptr %68, i32 10, !dbg !9
  store i32 0, ptr %106, align 4, !dbg !9
  %107 = getelementptr inbounds i32, ptr %68, i32 11, !dbg !9
  store i32 0, ptr %107, align 4, !dbg !9
  %108 = getelementptr inbounds i32, ptr %68, i32 12, !dbg !9
  store i32 0, ptr %108, align 4, !dbg !9
  %109 = getelementptr inbounds i32, ptr %68, i32 13, !dbg !9
  store i32 0, ptr %109, align 4, !dbg !9
  %110 = getelementptr inbounds i32, ptr %68, i32 14, !dbg !9
  store i32 0, ptr %110, align 4, !dbg !9
  %111 = getelementptr inbounds i32, ptr %68, i32 15, !dbg !9
  store i32 0, ptr %111, align 4, !dbg !9
  %112 = getelementptr inbounds i32, ptr %68, i32 16, !dbg !9
  store i32 0, ptr %112, align 4, !dbg !9
  %113 = getelementptr inbounds i32, ptr %68, i32 17, !dbg !9
  store i32 0, ptr %113, align 4, !dbg !9
  %114 = getelementptr inbounds i32, ptr %68, i32 18, !dbg !9
  store i32 0, ptr %114, align 4, !dbg !9
  %115 = getelementptr inbounds i32, ptr %68, i32 19, !dbg !9
  store i32 0, ptr %115, align 4, !dbg !9
  %116 = getelementptr inbounds i32, ptr %68, i32 20, !dbg !9
  store i32 0, ptr %116, align 4, !dbg !9
  %117 = getelementptr inbounds i32, ptr %68, i32 21, !dbg !9
  store i32 0, ptr %117, align 4, !dbg !9
  %118 = getelementptr inbounds i32, ptr %68, i32 22, !dbg !9
  store i32 0, ptr %118, align 4, !dbg !9
  %119 = getelementptr inbounds i32, ptr %68, i32 23, !dbg !9
  store i32 0, ptr %119, align 4, !dbg !9
  %120 = getelementptr inbounds i32, ptr %68, i32 24, !dbg !9
  store i32 0, ptr %120, align 4, !dbg !9
  %121 = getelementptr inbounds i32, ptr %68, i32 25, !dbg !9
  store i32 0, ptr %121, align 4, !dbg !9
  %122 = getelementptr inbounds i32, ptr %68, i32 26, !dbg !9
  store i32 0, ptr %122, align 4, !dbg !9
  %123 = getelementptr inbounds i32, ptr %68, i32 27, !dbg !9
  store i32 0, ptr %123, align 4, !dbg !9
  %124 = getelementptr inbounds i32, ptr %68, i32 28, !dbg !9
  store i32 0, ptr %124, align 4, !dbg !9
  %125 = getelementptr inbounds i32, ptr %68, i32 29, !dbg !9
  store i32 0, ptr %125, align 4, !dbg !9
  %126 = getelementptr inbounds i32, ptr %68, i32 30, !dbg !9
  store i32 0, ptr %126, align 4, !dbg !9
  %127 = getelementptr inbounds i32, ptr %68, i32 31, !dbg !9
  store i32 0, ptr %127, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  br i1 %85, label %.critedge, label %.critedge30, !dbg !9

.critedge:                                        ; preds = %28
  %128 = getelementptr inbounds nuw i8, ptr %68, i32 44, !dbg !9
  %129 = getelementptr inbounds nuw i8, ptr %68, i32 40, !dbg !9
  %130 = getelementptr inbounds nuw i8, ptr %68, i32 36, !dbg !9
  %131 = getelementptr inbounds nuw i8, ptr %68, i32 32, !dbg !9
  %132 = getelementptr inbounds nuw i8, ptr %68, i32 28, !dbg !9
  %133 = getelementptr inbounds nuw i8, ptr %68, i32 24, !dbg !9
  %134 = getelementptr inbounds nuw i8, ptr %68, i32 20, !dbg !9
  %135 = getelementptr inbounds nuw i8, ptr %68, i32 16, !dbg !9
  %136 = getelementptr inbounds nuw i8, ptr %68, i32 12, !dbg !9
  %137 = getelementptr inbounds nuw i8, ptr %68, i32 8, !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %94, i32 0, i32 4), !dbg !9
  %138 = getelementptr i8, ptr addrspace(1) %94, i64 4, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %138, i32 0, i32 4), !dbg !9
  %139 = getelementptr i8, ptr addrspace(1) %94, i64 8, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %137, ptr addrspace(1) %139, i32 0, i32 4), !dbg !9
  %140 = getelementptr i8, ptr addrspace(1) %94, i64 12, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %136, ptr addrspace(1) %140, i32 0, i32 4), !dbg !9
  %141 = getelementptr i8, ptr addrspace(1) %94, i64 16, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %135, ptr addrspace(1) %141, i32 0, i32 4), !dbg !9
  %142 = getelementptr i8, ptr addrspace(1) %94, i64 20, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %134, ptr addrspace(1) %142, i32 0, i32 4), !dbg !9
  %143 = getelementptr i8, ptr addrspace(1) %94, i64 24, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %133, ptr addrspace(1) %143, i32 0, i32 4), !dbg !9
  %144 = getelementptr i8, ptr addrspace(1) %94, i64 28, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %132, ptr addrspace(1) %144, i32 0, i32 4), !dbg !9
  %145 = add i32 %91, 8, !dbg !17
  %146 = sext i32 %145 to i64, !dbg !16
  %147 = getelementptr float, ptr addrspace(1) %0, i64 %146, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %131, ptr addrspace(1) %147, i32 0, i32 4), !dbg !9
  %148 = add i32 %91, 9, !dbg !17
  %149 = sext i32 %148 to i64, !dbg !16
  %150 = getelementptr float, ptr addrspace(1) %0, i64 %149, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %130, ptr addrspace(1) %150, i32 0, i32 4), !dbg !9
  %151 = add i32 %91, 10, !dbg !17
  %152 = sext i32 %151 to i64, !dbg !16
  %153 = getelementptr float, ptr addrspace(1) %0, i64 %152, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %129, ptr addrspace(1) %153, i32 0, i32 4), !dbg !9
  %154 = add i32 %91, 11, !dbg !17
  %155 = sext i32 %154 to i64, !dbg !16
  %156 = getelementptr float, ptr addrspace(1) %0, i64 %155, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %128, ptr addrspace(1) %156, i32 0, i32 4), !dbg !9
  br label %.critedge30, !dbg !9

.critedge30:                                      ; preds = %.critedge, %28
  br i1 %86, label %.critedge32, label %.critedge42, !dbg !9

.critedge32:                                      ; preds = %.critedge30
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %96, i32 0, i32 4), !dbg !9
  %157 = getelementptr i8, ptr addrspace(1) %96, i64 4, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %157, i32 0, i32 4), !dbg !9
  %158 = getelementptr i8, ptr addrspace(1) %96, i64 8, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %158, i32 0, i32 4), !dbg !9
  %159 = getelementptr i8, ptr addrspace(1) %96, i64 12, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %159, i32 0, i32 4), !dbg !9
  %160 = add i32 %92, 4, !dbg !17
  %161 = sext i32 %160 to i64, !dbg !16
  %162 = getelementptr float, ptr addrspace(1) %0, i64 %161, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %162, i32 0, i32 4), !dbg !9
  %163 = add i32 %92, 5, !dbg !17
  %164 = sext i32 %163 to i64, !dbg !16
  %165 = getelementptr float, ptr addrspace(1) %0, i64 %164, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %165, i32 0, i32 4), !dbg !9
  %166 = add i32 %92, 6, !dbg !17
  %167 = sext i32 %166 to i64, !dbg !16
  %168 = getelementptr float, ptr addrspace(1) %0, i64 %167, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %168, i32 0, i32 4), !dbg !9
  %169 = add i32 %92, 7, !dbg !17
  %170 = sext i32 %169 to i64, !dbg !16
  %171 = getelementptr float, ptr addrspace(1) %0, i64 %170, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %171, i32 0, i32 4), !dbg !9
  %172 = add i32 %92, 8, !dbg !17
  %173 = sext i32 %172 to i64, !dbg !16
  %174 = getelementptr float, ptr addrspace(1) %0, i64 %173, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %174, i32 0, i32 4), !dbg !9
  %175 = add i32 %92, 9, !dbg !17
  %176 = sext i32 %175 to i64, !dbg !16
  %177 = getelementptr float, ptr addrspace(1) %0, i64 %176, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %177, i32 0, i32 4), !dbg !9
  %178 = add i32 %92, 10, !dbg !17
  %179 = sext i32 %178 to i64, !dbg !16
  %180 = getelementptr float, ptr addrspace(1) %0, i64 %179, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %180, i32 0, i32 4), !dbg !9
  %181 = add i32 %92, 11, !dbg !17
  %182 = sext i32 %181 to i64, !dbg !16
  %183 = getelementptr float, ptr addrspace(1) %0, i64 %182, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %183, i32 0, i32 4), !dbg !9
  br label %.critedge42, !dbg !9

.critedge42:                                      ; preds = %.critedge30, %.critedge32
  store i32 0, ptr %56, align 8, !dbg !8
  %184 = getelementptr inbounds i32, ptr %56, i32 1, !dbg !8
  store i32 0, ptr %184, align 8, !dbg !8
  %185 = getelementptr inbounds i32, ptr %56, i32 2, !dbg !8
  store i32 0, ptr %185, align 8, !dbg !8
  %186 = getelementptr inbounds i32, ptr %56, i32 3, !dbg !8
  store i32 0, ptr %186, align 8, !dbg !8
  %187 = getelementptr inbounds i32, ptr %56, i32 4, !dbg !8
  store i32 0, ptr %187, align 8, !dbg !8
  %188 = getelementptr inbounds i32, ptr %56, i32 5, !dbg !8
  store i32 0, ptr %188, align 8, !dbg !8
  %189 = getelementptr inbounds i32, ptr %56, i32 6, !dbg !8
  store i32 0, ptr %189, align 8, !dbg !8
  %190 = getelementptr inbounds i32, ptr %56, i32 7, !dbg !8
  store i32 0, ptr %190, align 8, !dbg !8
  %191 = getelementptr inbounds i32, ptr %56, i32 8, !dbg !8
  store i32 0, ptr %191, align 8, !dbg !8
  %192 = getelementptr inbounds i32, ptr %56, i32 9, !dbg !8
  store i32 0, ptr %192, align 8, !dbg !8
  %193 = getelementptr inbounds i32, ptr %56, i32 10, !dbg !8
  store i32 0, ptr %193, align 8, !dbg !8
  %194 = getelementptr inbounds i32, ptr %56, i32 11, !dbg !8
  store i32 0, ptr %194, align 8, !dbg !8
  %195 = getelementptr inbounds i32, ptr %56, i32 12, !dbg !8
  store i32 0, ptr %195, align 8, !dbg !8
  %196 = getelementptr inbounds i32, ptr %56, i32 13, !dbg !8
  store i32 0, ptr %196, align 8, !dbg !8
  %197 = getelementptr inbounds i32, ptr %56, i32 14, !dbg !8
  store i32 0, ptr %197, align 8, !dbg !8
  %198 = getelementptr inbounds i32, ptr %56, i32 15, !dbg !8
  store i32 0, ptr %198, align 8, !dbg !8
  %199 = getelementptr inbounds i32, ptr %56, i32 16, !dbg !8
  store i32 0, ptr %199, align 8, !dbg !8
  %200 = getelementptr inbounds i32, ptr %56, i32 17, !dbg !8
  store i32 0, ptr %200, align 8, !dbg !8
  %201 = getelementptr inbounds i32, ptr %56, i32 18, !dbg !8
  store i32 0, ptr %201, align 8, !dbg !8
  %202 = getelementptr inbounds i32, ptr %56, i32 19, !dbg !8
  store i32 0, ptr %202, align 8, !dbg !8
  %203 = getelementptr inbounds i32, ptr %56, i32 20, !dbg !8
  store i32 0, ptr %203, align 8, !dbg !8
  %204 = getelementptr inbounds i32, ptr %56, i32 21, !dbg !8
  store i32 0, ptr %204, align 8, !dbg !8
  %205 = getelementptr inbounds i32, ptr %56, i32 22, !dbg !8
  store i32 0, ptr %205, align 8, !dbg !8
  %206 = getelementptr inbounds i32, ptr %56, i32 23, !dbg !8
  store i32 0, ptr %206, align 8, !dbg !8
  %207 = getelementptr inbounds i32, ptr %56, i32 24, !dbg !8
  store i32 0, ptr %207, align 8, !dbg !8
  %208 = getelementptr inbounds i32, ptr %56, i32 25, !dbg !8
  store i32 0, ptr %208, align 8, !dbg !8
  %209 = getelementptr inbounds i32, ptr %56, i32 26, !dbg !8
  store i32 0, ptr %209, align 8, !dbg !8
  %210 = getelementptr inbounds i32, ptr %56, i32 27, !dbg !8
  store i32 0, ptr %210, align 8, !dbg !8
  %211 = getelementptr inbounds i32, ptr %56, i32 28, !dbg !8
  store i32 0, ptr %211, align 8, !dbg !8
  %212 = getelementptr inbounds i32, ptr %56, i32 29, !dbg !8
  store i32 0, ptr %212, align 8, !dbg !8
  %213 = getelementptr inbounds i32, ptr %56, i32 30, !dbg !8
  store i32 0, ptr %213, align 8, !dbg !8
  %214 = getelementptr inbounds i32, ptr %56, i32 31, !dbg !8
  store i32 0, ptr %214, align 8, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %1, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %17, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %18, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %19, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %20, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %21, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %22, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %23, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %24, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %25, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %26, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %27, i32 0, i32 8), !dbg !8
  %215 = shl nsw i32 %88, 13, !dbg !18
  %216 = shl i32 %90, 26, !dbg !19
  %217 = add i32 %215, %216, !dbg !20
  %218 = sext i32 %217 to i64, !dbg !21
  %219 = getelementptr float, ptr addrspace(1) %2, i64 %218, !dbg !21
  store i32 0, ptr %32, align 4, !dbg !7
  %220 = getelementptr inbounds i32, ptr %32, i32 1, !dbg !7
  store i32 0, ptr %220, align 4, !dbg !7
  %221 = getelementptr inbounds i32, ptr %32, i32 2, !dbg !7
  store i32 0, ptr %221, align 4, !dbg !7
  %222 = getelementptr inbounds i32, ptr %32, i32 3, !dbg !7
  store i32 0, ptr %222, align 4, !dbg !7
  %223 = getelementptr inbounds i32, ptr %32, i32 4, !dbg !7
  store i32 0, ptr %223, align 4, !dbg !7
  %224 = getelementptr inbounds i32, ptr %32, i32 5, !dbg !7
  store i32 0, ptr %224, align 4, !dbg !7
  %225 = getelementptr inbounds i32, ptr %32, i32 6, !dbg !7
  store i32 0, ptr %225, align 4, !dbg !7
  %226 = getelementptr inbounds i32, ptr %32, i32 7, !dbg !7
  store i32 0, ptr %226, align 4, !dbg !7
  %227 = getelementptr inbounds i32, ptr %32, i32 8, !dbg !7
  store i32 0, ptr %227, align 4, !dbg !7
  %228 = getelementptr inbounds i32, ptr %32, i32 9, !dbg !7
  store i32 0, ptr %228, align 4, !dbg !7
  %229 = getelementptr inbounds i32, ptr %32, i32 10, !dbg !7
  store i32 0, ptr %229, align 4, !dbg !7
  %230 = getelementptr inbounds i32, ptr %32, i32 11, !dbg !7
  store i32 0, ptr %230, align 4, !dbg !7
  %231 = getelementptr inbounds i32, ptr %32, i32 12, !dbg !7
  store i32 0, ptr %231, align 4, !dbg !7
  %232 = getelementptr inbounds i32, ptr %32, i32 13, !dbg !7
  store i32 0, ptr %232, align 4, !dbg !7
  %233 = getelementptr inbounds i32, ptr %32, i32 14, !dbg !7
  store i32 0, ptr %233, align 4, !dbg !7
  %234 = getelementptr inbounds i32, ptr %32, i32 15, !dbg !7
  store i32 0, ptr %234, align 4, !dbg !7
  %235 = getelementptr inbounds i32, ptr %32, i32 16, !dbg !7
  store i32 0, ptr %235, align 4, !dbg !7
  %236 = getelementptr inbounds i32, ptr %32, i32 17, !dbg !7
  store i32 0, ptr %236, align 4, !dbg !7
  %237 = getelementptr inbounds i32, ptr %32, i32 18, !dbg !7
  store i32 0, ptr %237, align 4, !dbg !7
  %238 = getelementptr inbounds i32, ptr %32, i32 19, !dbg !7
  store i32 0, ptr %238, align 4, !dbg !7
  %239 = getelementptr inbounds i32, ptr %32, i32 20, !dbg !7
  store i32 0, ptr %239, align 4, !dbg !7
  %240 = getelementptr inbounds i32, ptr %32, i32 21, !dbg !7
  store i32 0, ptr %240, align 4, !dbg !7
  %241 = getelementptr inbounds i32, ptr %32, i32 22, !dbg !7
  store i32 0, ptr %241, align 4, !dbg !7
  %242 = getelementptr inbounds i32, ptr %32, i32 23, !dbg !7
  store i32 0, ptr %242, align 4, !dbg !7
  %243 = getelementptr inbounds i32, ptr %32, i32 24, !dbg !7
  store i32 0, ptr %243, align 4, !dbg !7
  %244 = getelementptr inbounds i32, ptr %32, i32 25, !dbg !7
  store i32 0, ptr %244, align 4, !dbg !7
  %245 = getelementptr inbounds i32, ptr %32, i32 26, !dbg !7
  store i32 0, ptr %245, align 4, !dbg !7
  %246 = getelementptr inbounds i32, ptr %32, i32 27, !dbg !7
  store i32 0, ptr %246, align 4, !dbg !7
  %247 = getelementptr inbounds i32, ptr %32, i32 28, !dbg !7
  store i32 0, ptr %247, align 4, !dbg !7
  %248 = getelementptr inbounds i32, ptr %32, i32 29, !dbg !7
  store i32 0, ptr %248, align 4, !dbg !7
  %249 = getelementptr inbounds i32, ptr %32, i32 30, !dbg !7
  store i32 0, ptr %249, align 4, !dbg !7
  %250 = getelementptr inbounds i32, ptr %32, i32 31, !dbg !7
  store i32 0, ptr %250, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %85, label %.critedge44, label %.critedge54, !dbg !7

.critedge44:                                      ; preds = %.critedge42
  %251 = shl nsw i32 %87, 13, !dbg !18
  %252 = shl i32 %89, 26, !dbg !19
  %253 = add i32 %251, %252, !dbg !20
  %254 = sext i32 %253 to i64, !dbg !21
  %255 = getelementptr float, ptr addrspace(1) %2, i64 %254, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %32, ptr addrspace(1) %255, i32 0, i32 4), !dbg !7
  %256 = or disjoint i32 %251, 1, !dbg !22
  %257 = add i32 %256, %252, !dbg !20
  %258 = sext i32 %257 to i64, !dbg !21
  %259 = getelementptr float, ptr addrspace(1) %2, i64 %258, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %33, ptr addrspace(1) %259, i32 0, i32 4), !dbg !7
  %260 = or disjoint i32 %251, 2, !dbg !22
  %261 = add i32 %260, %252, !dbg !20
  %262 = sext i32 %261 to i64, !dbg !21
  %263 = getelementptr float, ptr addrspace(1) %2, i64 %262, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %263, i32 0, i32 4), !dbg !7
  %264 = or disjoint i32 %251, 3, !dbg !22
  %265 = add i32 %264, %252, !dbg !20
  %266 = sext i32 %265 to i64, !dbg !21
  %267 = getelementptr float, ptr addrspace(1) %2, i64 %266, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %267, i32 0, i32 4), !dbg !7
  %268 = or disjoint i32 %251, 4, !dbg !22
  %269 = add i32 %268, %252, !dbg !20
  %270 = sext i32 %269 to i64, !dbg !21
  %271 = getelementptr float, ptr addrspace(1) %2, i64 %270, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %271, i32 0, i32 4), !dbg !7
  %272 = or disjoint i32 %251, 5, !dbg !22
  %273 = add i32 %272, %252, !dbg !20
  %274 = sext i32 %273 to i64, !dbg !21
  %275 = getelementptr float, ptr addrspace(1) %2, i64 %274, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %275, i32 0, i32 4), !dbg !7
  %276 = or disjoint i32 %251, 6, !dbg !22
  %277 = add i32 %276, %252, !dbg !20
  %278 = sext i32 %277 to i64, !dbg !21
  %279 = getelementptr float, ptr addrspace(1) %2, i64 %278, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %279, i32 0, i32 4), !dbg !7
  %280 = or disjoint i32 %251, 7, !dbg !22
  %281 = add i32 %280, %252, !dbg !20
  %282 = sext i32 %281 to i64, !dbg !21
  %283 = getelementptr float, ptr addrspace(1) %2, i64 %282, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %283, i32 0, i32 4), !dbg !7
  %284 = or disjoint i32 %251, 8, !dbg !22
  %285 = add i32 %284, %252, !dbg !20
  %286 = sext i32 %285 to i64, !dbg !21
  %287 = getelementptr float, ptr addrspace(1) %2, i64 %286, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %287, i32 0, i32 4), !dbg !7
  %288 = or disjoint i32 %251, 9, !dbg !22
  %289 = add i32 %288, %252, !dbg !20
  %290 = sext i32 %289 to i64, !dbg !21
  %291 = getelementptr float, ptr addrspace(1) %2, i64 %290, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %291, i32 0, i32 4), !dbg !7
  %292 = or disjoint i32 %251, 10, !dbg !22
  %293 = add i32 %292, %252, !dbg !20
  %294 = sext i32 %293 to i64, !dbg !21
  %295 = getelementptr float, ptr addrspace(1) %2, i64 %294, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %295, i32 0, i32 4), !dbg !7
  %296 = or disjoint i32 %251, 11, !dbg !22
  %297 = add i32 %296, %252, !dbg !20
  %298 = sext i32 %297 to i64, !dbg !21
  %299 = getelementptr float, ptr addrspace(1) %2, i64 %298, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %299, i32 0, i32 4), !dbg !7
  br label %.critedge54, !dbg !7

.critedge54:                                      ; preds = %.critedge44, %.critedge42
  br i1 %86, label %.critedge56, label %.critedge66, !dbg !7

.critedge56:                                      ; preds = %.critedge54
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %219, i32 0, i32 4), !dbg !7
  %300 = or disjoint i32 %215, 1, !dbg !22
  %301 = add i32 %300, %216, !dbg !20
  %302 = sext i32 %301 to i64, !dbg !21
  %303 = getelementptr float, ptr addrspace(1) %2, i64 %302, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %303, i32 0, i32 4), !dbg !7
  %304 = or disjoint i32 %215, 2, !dbg !22
  %305 = add i32 %304, %216, !dbg !20
  %306 = sext i32 %305 to i64, !dbg !21
  %307 = getelementptr float, ptr addrspace(1) %2, i64 %306, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %307, i32 0, i32 4), !dbg !7
  %308 = or disjoint i32 %215, 3, !dbg !22
  %309 = add i32 %308, %216, !dbg !20
  %310 = sext i32 %309 to i64, !dbg !21
  %311 = getelementptr float, ptr addrspace(1) %2, i64 %310, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %311, i32 0, i32 4), !dbg !7
  %312 = or disjoint i32 %215, 4, !dbg !22
  %313 = add i32 %312, %216, !dbg !20
  %314 = sext i32 %313 to i64, !dbg !21
  %315 = getelementptr float, ptr addrspace(1) %2, i64 %314, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %315, i32 0, i32 4), !dbg !7
  %316 = or disjoint i32 %215, 5, !dbg !22
  %317 = add i32 %316, %216, !dbg !20
  %318 = sext i32 %317 to i64, !dbg !21
  %319 = getelementptr float, ptr addrspace(1) %2, i64 %318, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %319, i32 0, i32 4), !dbg !7
  %320 = or disjoint i32 %215, 6, !dbg !22
  %321 = add i32 %320, %216, !dbg !20
  %322 = sext i32 %321 to i64, !dbg !21
  %323 = getelementptr float, ptr addrspace(1) %2, i64 %322, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %323, i32 0, i32 4), !dbg !7
  %324 = or disjoint i32 %215, 7, !dbg !22
  %325 = add i32 %324, %216, !dbg !20
  %326 = sext i32 %325 to i64, !dbg !21
  %327 = getelementptr float, ptr addrspace(1) %2, i64 %326, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %327, i32 0, i32 4), !dbg !7
  %328 = or disjoint i32 %215, 8, !dbg !22
  %329 = add i32 %328, %216, !dbg !20
  %330 = sext i32 %329 to i64, !dbg !21
  %331 = getelementptr float, ptr addrspace(1) %2, i64 %330, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %331, i32 0, i32 4), !dbg !7
  %332 = or disjoint i32 %215, 9, !dbg !22
  %333 = add i32 %332, %216, !dbg !20
  %334 = sext i32 %333 to i64, !dbg !21
  %335 = getelementptr float, ptr addrspace(1) %2, i64 %334, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %335, i32 0, i32 4), !dbg !7
  %336 = or disjoint i32 %215, 10, !dbg !22
  %337 = add i32 %336, %216, !dbg !20
  %338 = sext i32 %337 to i64, !dbg !21
  %339 = getelementptr float, ptr addrspace(1) %2, i64 %338, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %339, i32 0, i32 4), !dbg !7
  %340 = or disjoint i32 %215, 11, !dbg !22
  %341 = add i32 %340, %216, !dbg !20
  %342 = sext i32 %341 to i64, !dbg !21
  %343 = getelementptr float, ptr addrspace(1) %2, i64 %342, !dbg !21
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %343, i32 0, i32 4), !dbg !7
  br label %.critedge66, !dbg !7

.critedge66:                                      ; preds = %.critedge54, %.critedge56
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %344 = load float, ptr %68, align 4, !dbg !9
  %345 = load float, ptr %69, align 4, !dbg !9
  %346 = load float, ptr %70, align 4, !dbg !9
  %347 = load float, ptr %71, align 4, !dbg !9
  %348 = fmul float %344, 0x3FC6A09E60000000, !dbg !23
  %349 = fmul float %345, 0x3FC6A09E60000000, !dbg !23
  %350 = fmul float %346, 0x3FC6A09E60000000, !dbg !23
  %351 = fmul float %347, 0x3FC6A09E60000000, !dbg !23
  %352 = load i64, ptr %56, align 8, !dbg !8
  %353 = load i64, ptr %57, align 8, !dbg !8
  %354 = sitofp i64 %352 to float, !dbg !24
  %355 = sitofp i64 %353 to float, !dbg !24
  %356 = fsub float 1.000000e+00, %354, !dbg !25
  %357 = fsub float 1.000000e+00, %355, !dbg !25
  %358 = fmul float %356, 0xC7EFFFFFE0000000, !dbg !26
  %359 = fmul float %357, 0xC7EFFFFFE0000000, !dbg !26
  %360 = fadd float %348, %358, !dbg !27
  %361 = fadd float %349, %359, !dbg !27
  %362 = fadd float %350, %358, !dbg !27
  %363 = fadd float %351, %359, !dbg !27
  %364 = load float, ptr %32, align 4, !dbg !7
  %365 = load float, ptr %33, align 4, !dbg !7
  %366 = load float, ptr %44, align 4, !dbg !7
  %367 = load float, ptr %45, align 4, !dbg !7
  %368 = fadd float %364, %360, !dbg !28
  %369 = fadd float %365, %361, !dbg !28
  %370 = fadd float %362, %366, !dbg !28
  %371 = fadd float %363, %367, !dbg !28
  %372 = select i1 %85, float %368, float 0xFFF0000000000000, !dbg !29
  %373 = select i1 %85, float %369, float 0xFFF0000000000000, !dbg !29
  %374 = select i1 %86, float %370, float 0xFFF0000000000000, !dbg !29
  %375 = select i1 %86, float %371, float 0xFFF0000000000000, !dbg !29
  br label %376

376:                                              ; preds = %.critedge66, %376
  %.pn494 = phi float [ %375, %.critedge66 ], [ %426, %376 ]
  %.pn693 = phi float [ %374, %.critedge66 ], [ %424, %376 ]
  %.pn892 = phi float [ %373, %.critedge66 ], [ %422, %376 ]
  %.pn1091 = phi float [ %372, %.critedge66 ], [ %420, %376 ]
  %377 = phi i32 [ 1, %.critedge66 ], [ %427, %376 ]
  %378 = icmp samesign ult i32 %377, 6, !dbg !30
  %379 = and i1 %85, %378, !dbg !31
  %380 = and i1 %86, %378, !dbg !31
  %381 = getelementptr float, ptr %68, i32 %377, !dbg !9
  %382 = load float, ptr %381, align 4, !dbg !9
  %383 = getelementptr i8, ptr %381, i32 64, !dbg !9
  %384 = load float, ptr %383, align 4, !dbg !9
  %385 = getelementptr i8, ptr %381, i32 128, !dbg !9
  %386 = load float, ptr %385, align 4, !dbg !9
  %387 = getelementptr i8, ptr %381, i32 192, !dbg !9
  %388 = load float, ptr %387, align 4, !dbg !9
  %389 = fmul float %382, 0x3FC6A09E60000000, !dbg !23
  %390 = fmul float %384, 0x3FC6A09E60000000, !dbg !23
  %391 = fmul float %386, 0x3FC6A09E60000000, !dbg !23
  %392 = fmul float %388, 0x3FC6A09E60000000, !dbg !23
  %.idx20 = shl nuw nsw i32 %377, 4, !dbg !8
  %393 = getelementptr i8, ptr %56, i32 %.idx20, !dbg !8
  %394 = load i64, ptr %393, align 8, !dbg !8
  %395 = getelementptr i8, ptr %393, i32 8, !dbg !8
  %396 = load i64, ptr %395, align 8, !dbg !8
  %397 = sitofp i64 %394 to float, !dbg !24
  %398 = sitofp i64 %396 to float, !dbg !24
  %399 = fsub float 1.000000e+00, %397, !dbg !25
  %400 = fsub float 1.000000e+00, %398, !dbg !25
  %401 = fmul float %399, 0xC7EFFFFFE0000000, !dbg !26
  %402 = fmul float %400, 0xC7EFFFFFE0000000, !dbg !26
  %403 = fadd float %389, %401, !dbg !27
  %404 = fadd float %390, %402, !dbg !27
  %405 = fadd float %391, %401, !dbg !27
  %406 = fadd float %392, %402, !dbg !27
  %407 = getelementptr float, ptr %32, i32 %377, !dbg !7
  %408 = load float, ptr %407, align 4, !dbg !7
  %409 = getelementptr i8, ptr %407, i32 64, !dbg !7
  %410 = load float, ptr %409, align 4, !dbg !7
  %411 = getelementptr i8, ptr %407, i32 128, !dbg !7
  %412 = load float, ptr %411, align 4, !dbg !7
  %413 = getelementptr i8, ptr %407, i32 192, !dbg !7
  %414 = load float, ptr %413, align 4, !dbg !7
  %415 = fadd float %408, %403, !dbg !28
  %416 = fadd float %410, %404, !dbg !28
  %417 = fadd float %405, %412, !dbg !28
  %418 = fadd float %406, %414, !dbg !28
  %419 = call float @llvm.maximum.f32(float %.pn1091, float %415), !dbg !32
  %420 = select i1 %379, float %419, float %.pn1091, !dbg !29
  %421 = call float @llvm.maximum.f32(float %.pn892, float %416), !dbg !32
  %422 = select i1 %379, float %421, float %.pn892, !dbg !29
  %423 = call float @llvm.maximum.f32(float %.pn693, float %417), !dbg !32
  %424 = select i1 %380, float %423, float %.pn693, !dbg !29
  %425 = call float @llvm.maximum.f32(float %.pn494, float %418), !dbg !32
  %426 = select i1 %380, float %425, float %.pn494, !dbg !29
  %427 = add nuw nsw i32 %377, 1
  %exitcond.not = icmp eq i32 %427, 8
  br i1 %exitcond.not, label %428, label %376

428:                                              ; preds = %376
  %429 = call i32 @llvm.xpu.load_param(i32 2)
  %430 = call float @llvm.maximum.f32(float %420, float %422), !dbg !32
  %431 = call float @llvm.maximum.f32(float %424, float %426), !dbg !32
  %432 = fsub float %368, %430, !dbg !38
  %433 = fsub float %369, %430, !dbg !38
  %434 = fsub float %370, %431, !dbg !38
  %435 = fsub float %371, %431, !dbg !38
  %436 = call float @llvm.exp2.f32(float %432), !dbg !39
  %437 = call float @llvm.exp2.f32(float %433), !dbg !39
  %438 = call float @llvm.exp2.f32(float %434), !dbg !39
  %439 = call float @llvm.exp2.f32(float %435), !dbg !39
  %440 = select i1 %85, float %436, float 0.000000e+00, !dbg !40
  %441 = select i1 %85, float %437, float 0.000000e+00, !dbg !40
  %442 = select i1 %86, float %438, float 0.000000e+00, !dbg !40
  %443 = select i1 %86, float %439, float 0.000000e+00, !dbg !40
  br label %444

444:                                              ; preds = %428, %444
  %.pn1298 = phi float [ %443, %428 ], [ %502, %444 ]
  %.pn1497 = phi float [ %442, %428 ], [ %501, %444 ]
  %.pn1696 = phi float [ %441, %428 ], [ %500, %444 ]
  %.pn1895 = phi float [ %440, %428 ], [ %499, %444 ]
  %445 = phi i32 [ 1, %428 ], [ %503, %444 ]
  %446 = icmp samesign ult i32 %445, 6, !dbg !30
  %447 = and i1 %85, %446, !dbg !31
  %448 = and i1 %86, %446, !dbg !31
  %449 = getelementptr float, ptr %68, i32 %445, !dbg !9
  %450 = load float, ptr %449, align 4, !dbg !9
  %451 = getelementptr i8, ptr %449, i32 64, !dbg !9
  %452 = load float, ptr %451, align 4, !dbg !9
  %453 = getelementptr i8, ptr %449, i32 128, !dbg !9
  %454 = load float, ptr %453, align 4, !dbg !9
  %455 = getelementptr i8, ptr %449, i32 192, !dbg !9
  %456 = load float, ptr %455, align 4, !dbg !9
  %457 = fmul float %450, 0x3FC6A09E60000000, !dbg !23
  %458 = fmul float %452, 0x3FC6A09E60000000, !dbg !23
  %459 = fmul float %454, 0x3FC6A09E60000000, !dbg !23
  %460 = fmul float %456, 0x3FC6A09E60000000, !dbg !23
  %.idx19 = shl nuw nsw i32 %445, 4, !dbg !8
  %461 = getelementptr i8, ptr %56, i32 %.idx19, !dbg !8
  %462 = load i64, ptr %461, align 8, !dbg !8
  %463 = getelementptr i8, ptr %461, i32 8, !dbg !8
  %464 = load i64, ptr %463, align 8, !dbg !8
  %465 = sitofp i64 %462 to float, !dbg !24
  %466 = sitofp i64 %464 to float, !dbg !24
  %467 = fsub float 1.000000e+00, %465, !dbg !25
  %468 = fsub float 1.000000e+00, %466, !dbg !25
  %469 = fmul float %467, 0xC7EFFFFFE0000000, !dbg !26
  %470 = fmul float %468, 0xC7EFFFFFE0000000, !dbg !26
  %471 = fadd float %457, %469, !dbg !27
  %472 = fadd float %458, %470, !dbg !27
  %473 = fadd float %459, %469, !dbg !27
  %474 = fadd float %460, %470, !dbg !27
  %475 = getelementptr float, ptr %32, i32 %445, !dbg !7
  %476 = load float, ptr %475, align 4, !dbg !7
  %477 = getelementptr i8, ptr %475, i32 64, !dbg !7
  %478 = load float, ptr %477, align 4, !dbg !7
  %479 = getelementptr i8, ptr %475, i32 128, !dbg !7
  %480 = load float, ptr %479, align 4, !dbg !7
  %481 = getelementptr i8, ptr %475, i32 192, !dbg !7
  %482 = load float, ptr %481, align 4, !dbg !7
  %483 = fadd float %476, %471, !dbg !28
  %484 = fadd float %478, %472, !dbg !28
  %485 = fadd float %473, %480, !dbg !28
  %486 = fadd float %474, %482, !dbg !28
  %487 = fsub float %483, %430, !dbg !38
  %488 = fsub float %484, %430, !dbg !38
  %489 = fsub float %485, %431, !dbg !38
  %490 = fsub float %486, %431, !dbg !38
  %491 = call float @llvm.exp2.f32(float %487), !dbg !39
  %492 = call float @llvm.exp2.f32(float %488), !dbg !39
  %493 = call float @llvm.exp2.f32(float %489), !dbg !39
  %494 = call float @llvm.exp2.f32(float %490), !dbg !39
  %495 = select i1 %447, float %491, float 0.000000e+00, !dbg !40
  %496 = select i1 %447, float %492, float 0.000000e+00, !dbg !40
  %497 = select i1 %448, float %493, float 0.000000e+00, !dbg !40
  %498 = select i1 %448, float %494, float 0.000000e+00, !dbg !40
  %499 = fadd float %.pn1895, %495, !dbg !41
  %500 = fadd float %.pn1696, %496, !dbg !41
  %501 = fadd float %.pn1497, %497, !dbg !41
  %502 = fadd float %.pn1298, %498, !dbg !41
  %503 = add nuw nsw i32 %445, 1
  %exitcond106.not = icmp eq i32 %503, 8
  br i1 %exitcond106.not, label %504, label %444

504:                                              ; preds = %444
  %505 = fadd float %499, %500, !dbg !41
  %506 = fadd float %501, %502, !dbg !41
  br label %507, !dbg !46

507:                                              ; preds = %504, %507
  %508 = phi i32 [ 0, %504 ], [ %559, %507 ]
  %509 = getelementptr float, ptr %68, i32 %508, !dbg !9
  %510 = load float, ptr %509, align 4, !dbg !9
  %511 = getelementptr i8, ptr %509, i32 64, !dbg !9
  %512 = load float, ptr %511, align 4, !dbg !9
  %513 = getelementptr i8, ptr %509, i32 128, !dbg !9
  %514 = load float, ptr %513, align 4, !dbg !9
  %515 = getelementptr i8, ptr %509, i32 192, !dbg !9
  %516 = load float, ptr %515, align 4, !dbg !9
  %517 = fmul float %510, 0x3FC6A09E60000000, !dbg !23
  %518 = fmul float %512, 0x3FC6A09E60000000, !dbg !23
  %519 = fmul float %514, 0x3FC6A09E60000000, !dbg !23
  %520 = fmul float %516, 0x3FC6A09E60000000, !dbg !23
  %.idx = shl nuw nsw i32 %508, 4, !dbg !8
  %521 = getelementptr i8, ptr %56, i32 %.idx, !dbg !8
  %522 = load i64, ptr %521, align 8, !dbg !8
  %523 = getelementptr i8, ptr %521, i32 8, !dbg !8
  %524 = load i64, ptr %523, align 8, !dbg !8
  %525 = sitofp i64 %522 to float, !dbg !24
  %526 = sitofp i64 %524 to float, !dbg !24
  %527 = fsub float 1.000000e+00, %525, !dbg !25
  %528 = fsub float 1.000000e+00, %526, !dbg !25
  %529 = fmul float %527, 0xC7EFFFFFE0000000, !dbg !26
  %530 = fmul float %528, 0xC7EFFFFFE0000000, !dbg !26
  %531 = fadd float %517, %529, !dbg !27
  %532 = fadd float %518, %530, !dbg !27
  %533 = fadd float %519, %529, !dbg !27
  %534 = fadd float %520, %530, !dbg !27
  %535 = getelementptr float, ptr %32, i32 %508, !dbg !7
  %536 = load float, ptr %535, align 4, !dbg !7
  %537 = getelementptr i8, ptr %535, i32 64, !dbg !7
  %538 = load float, ptr %537, align 4, !dbg !7
  %539 = getelementptr i8, ptr %535, i32 128, !dbg !7
  %540 = load float, ptr %539, align 4, !dbg !7
  %541 = getelementptr i8, ptr %535, i32 192, !dbg !7
  %542 = load float, ptr %541, align 4, !dbg !7
  %543 = fadd float %536, %531, !dbg !28
  %544 = fadd float %538, %532, !dbg !28
  %545 = fadd float %533, %540, !dbg !28
  %546 = fadd float %534, %542, !dbg !28
  %547 = fsub float %543, %430, !dbg !38
  %548 = fsub float %544, %430, !dbg !38
  %549 = fsub float %545, %431, !dbg !38
  %550 = fsub float %546, %431, !dbg !38
  %551 = call float @llvm.exp2.f32(float %547), !dbg !39
  %552 = call float @llvm.exp2.f32(float %548), !dbg !39
  %553 = call float @llvm.exp2.f32(float %549), !dbg !39
  %554 = call float @llvm.exp2.f32(float %550), !dbg !39
  %555 = fdiv float %551, %505, !dbg !47
  %556 = fdiv float %552, %505, !dbg !47
  %557 = fdiv float %553, %506, !dbg !47
  %558 = fdiv float %554, %506, !dbg !47
  store float %555, ptr %535, align 4, !dbg !46
  store float %556, ptr %537, align 4, !dbg !46
  store float %557, ptr %539, align 4, !dbg !46
  store float %558, ptr %541, align 4, !dbg !46
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !46
  %559 = add nuw nsw i32 %508, 1, !dbg !46
  %exitcond107.not = icmp eq i32 %559, 8, !dbg !46
  br i1 %exitcond107.not, label %560, label %507, !dbg !46

560:                                              ; preds = %507
  br i1 %85, label %.critedge68, label %.critedge78, !dbg !46

.critedge68:                                      ; preds = %560
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %94, ptr nonnull %32, i32 0, i32 4), !dbg !46
  %561 = getelementptr i8, ptr addrspace(1) %94, i64 4, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %561, ptr nonnull %33, i32 0, i32 4), !dbg !46
  %562 = getelementptr i8, ptr addrspace(1) %94, i64 8, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %562, ptr nonnull %34, i32 0, i32 4), !dbg !46
  %563 = getelementptr i8, ptr addrspace(1) %94, i64 12, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %563, ptr nonnull %35, i32 0, i32 4), !dbg !46
  %564 = getelementptr i8, ptr addrspace(1) %94, i64 16, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %564, ptr nonnull %36, i32 0, i32 4), !dbg !46
  %565 = getelementptr i8, ptr addrspace(1) %94, i64 20, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %565, ptr nonnull %37, i32 0, i32 4), !dbg !46
  %566 = getelementptr i8, ptr addrspace(1) %94, i64 24, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %566, ptr nonnull %38, i32 0, i32 4), !dbg !46
  %567 = getelementptr i8, ptr addrspace(1) %94, i64 28, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %567, ptr nonnull %39, i32 0, i32 4), !dbg !46
  %568 = add i32 %91, 8, !dbg !17
  %569 = sext i32 %568 to i64, !dbg !16
  %570 = getelementptr float, ptr addrspace(1) %0, i64 %569, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %570, ptr nonnull %40, i32 0, i32 4), !dbg !46
  %571 = add i32 %91, 9, !dbg !17
  %572 = sext i32 %571 to i64, !dbg !16
  %573 = getelementptr float, ptr addrspace(1) %0, i64 %572, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %573, ptr nonnull %41, i32 0, i32 4), !dbg !46
  %574 = add i32 %91, 10, !dbg !17
  %575 = sext i32 %574 to i64, !dbg !16
  %576 = getelementptr float, ptr addrspace(1) %0, i64 %575, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %576, ptr nonnull %42, i32 0, i32 4), !dbg !46
  %577 = add i32 %91, 11, !dbg !17
  %578 = sext i32 %577 to i64, !dbg !16
  %579 = getelementptr float, ptr addrspace(1) %0, i64 %578, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %579, ptr nonnull %43, i32 0, i32 4), !dbg !46
  br label %.critedge78, !dbg !46

.critedge78:                                      ; preds = %.critedge68, %560
  br i1 %86, label %.critedge80, label %.critedge90, !dbg !46

.critedge80:                                      ; preds = %.critedge78
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %96, ptr nonnull %44, i32 0, i32 4), !dbg !46
  %580 = getelementptr i8, ptr addrspace(1) %96, i64 4, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %580, ptr nonnull %45, i32 0, i32 4), !dbg !46
  %581 = getelementptr i8, ptr addrspace(1) %96, i64 8, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %581, ptr nonnull %46, i32 0, i32 4), !dbg !46
  %582 = getelementptr i8, ptr addrspace(1) %96, i64 12, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %582, ptr nonnull %47, i32 0, i32 4), !dbg !46
  %583 = add i32 %92, 4, !dbg !17
  %584 = sext i32 %583 to i64, !dbg !16
  %585 = getelementptr float, ptr addrspace(1) %0, i64 %584, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %585, ptr nonnull %48, i32 0, i32 4), !dbg !46
  %586 = add i32 %92, 5, !dbg !17
  %587 = sext i32 %586 to i64, !dbg !16
  %588 = getelementptr float, ptr addrspace(1) %0, i64 %587, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %588, ptr nonnull %49, i32 0, i32 4), !dbg !46
  %589 = add i32 %92, 6, !dbg !17
  %590 = sext i32 %589 to i64, !dbg !16
  %591 = getelementptr float, ptr addrspace(1) %0, i64 %590, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %591, ptr nonnull %50, i32 0, i32 4), !dbg !46
  %592 = add i32 %92, 7, !dbg !17
  %593 = sext i32 %592 to i64, !dbg !16
  %594 = getelementptr float, ptr addrspace(1) %0, i64 %593, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %594, ptr nonnull %51, i32 0, i32 4), !dbg !46
  %595 = add i32 %92, 8, !dbg !17
  %596 = sext i32 %595 to i64, !dbg !16
  %597 = getelementptr float, ptr addrspace(1) %0, i64 %596, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %597, ptr nonnull %52, i32 0, i32 4), !dbg !46
  %598 = add i32 %92, 9, !dbg !17
  %599 = sext i32 %598 to i64, !dbg !16
  %600 = getelementptr float, ptr addrspace(1) %0, i64 %599, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %600, ptr nonnull %53, i32 0, i32 4), !dbg !46
  %601 = add i32 %92, 10, !dbg !17
  %602 = sext i32 %601 to i64, !dbg !16
  %603 = getelementptr float, ptr addrspace(1) %0, i64 %602, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %603, ptr nonnull %54, i32 0, i32 4), !dbg !46
  %604 = add i32 %92, 11, !dbg !17
  %605 = sext i32 %604 to i64, !dbg !16
  %606 = getelementptr float, ptr addrspace(1) %0, i64 %605, !dbg !16
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %606, ptr nonnull %55, i32 0, i32 4), !dbg !46
  br label %.critedge90, !dbg !46

.critedge90:                                      ; preds = %.critedge78, %.critedge80
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !46
  %607 = add i32 %29, %10
  %608 = icmp slt i32 %607, %12
  br i1 %608, label %28, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge90, %8
  ret void, !dbg !48
}

; Function Attrs: nofree nosync nounwind memory(none)
; Unknown intrinsic
declare i32 @llvm.xpu.load_param(i32) #1

; Function Attrs: nofree nosync nounwind memory(none)
; Unknown intrinsic
declare i32 @llvm.xpu.core_id() #1

; Function Attrs: nounwind
; Unknown intrinsic
declare void @llvm.xpu.mfence.v2(i32) #2

; Function Attrs: nounwind memory(argmem: readwrite)
; Unknown intrinsic
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #3

; Function Attrs: mustprogress nocallback nocreateundeforpoison nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.maximum.f32(float, float) #4

; Function Attrs: mustprogress nocallback nocreateundeforpoison nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.exp2.f32(float) #4

; Function Attrs: nounwind memory(argmem: readwrite)
; Unknown intrinsic
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #3

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly captures(none), i8, i64, i1 immarg) #5

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nocreateundeforpoison nofree nosync nounwind speculatable willreturn memory(none) }
attributes #5 = { nocallback nofree nounwind willreturn memory(argmem: write) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "cwejwkfaj4maymcoinbylnbr6hsmvh3dkn7csdl6e5s2aapfhdu3.py", directory: "/data2/zhaoweiming/f06-all-models-20261119/runs/4d878f30dd28723fd736-float32-1798104225719888009/torchinductor_cache_dir/we")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @triton_unk__1, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "triton_unk__1", linkageName: "triton_unk__1", scope: !1, file: !1, line: 21, type: !5, scopeLine: 21, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 41, column: 62, scope: !4)
!8 = !DILocation(line: 40, column: 37, scope: !4)
!9 = !DILocation(line: 39, column: 49, scope: !4)
!10 = !DILocation(line: 27, column: 33, scope: !4)
!11 = !DILocation(line: 28, column: 23, scope: !4)
!12 = !DILocation(line: 29, column: 21, scope: !4)
!13 = !DILocation(line: 37, column: 19, scope: !4)
!14 = !DILocation(line: 38, column: 19, scope: !4)
!15 = !DILocation(line: 39, column: 44, scope: !4)
!16 = !DILocation(line: 39, column: 34, scope: !4)
!17 = !DILocation(line: 39, column: 41, scope: !4)
!18 = !DILocation(line: 41, column: 43, scope: !4)
!19 = !DILocation(line: 41, column: 57, scope: !4)
!20 = !DILocation(line: 41, column: 48, scope: !4)
!21 = !DILocation(line: 41, column: 31, scope: !4)
!22 = !DILocation(line: 41, column: 38, scope: !4)
!23 = !DILocation(line: 43, column: 18, scope: !4)
!24 = !DILocation(line: 44, column: 19, scope: !4)
!25 = !DILocation(line: 46, column: 18, scope: !4)
!26 = !DILocation(line: 48, column: 18, scope: !4)
!27 = !DILocation(line: 49, column: 18, scope: !4)
!28 = !DILocation(line: 50, column: 19, scope: !4)
!29 = !DILocation(line: 53, column: 45, scope: !4)
!30 = !DILocation(line: 32, column: 25, scope: !4)
!31 = !DILocation(line: 39, column: 59, scope: !4)
!32 = !DILocation(line: 113, column: 29, scope: !33, inlinedAt: !35)
!33 = distinct !DILexicalBlockFile(scope: !4, file: !34, discriminator: 0)
!34 = !DIFile(filename: "triton_helpers.py", directory: "/root/miniconda/envs/python310_torch29_cuda/lib/python3.10/site-packages/torch/_inductor/runtime")
!35 = !DILocation(line: 123, column: 29, scope: !33, inlinedAt: !36)
!36 = !DILocation(line: 54, column: 39, scope: !37)
!37 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!38 = !DILocation(line: 55, column: 20, scope: !4)
!39 = !DILocation(line: 56, column: 26, scope: !4)
!40 = !DILocation(line: 58, column: 45, scope: !4)
!41 = !DILocation(line: 263, column: 15, scope: !42, inlinedAt: !44)
!42 = distinct !DILexicalBlockFile(scope: !4, file: !43, discriminator: 0)
!43 = !DIFile(filename: "standard.py", directory: "/data2/zhaoweiming/f06-all-models-20261119/validation/resume-v64-c7011af2ad01e236/runtime/triton/language")
!44 = !DILocation(line: 296, column: 36, scope: !42, inlinedAt: !45)
!45 = !DILocation(line: 59, column: 26, scope: !37)
!46 = !DILocation(line: 63, column: 50, scope: !4)
!47 = !DILocation(line: 62, column: 21, scope: !4)
!48 = !DILocation(line: 63, column: 4, scope: !4)
