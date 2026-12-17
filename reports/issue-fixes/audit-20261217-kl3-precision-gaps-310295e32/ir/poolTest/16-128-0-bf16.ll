; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @_pool2(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, ptr addrspace(1) %3, i32 %4, i32 %5, i32 %6) local_unnamed_addr #0 !dbg !4 {
  %8 = tail call i32 @llvm.xpu.load_param(i32 0)
  %9 = tail call i32 @llvm.xpu.load_param(i32 1)
  %10 = mul i32 %5, %4
  %11 = mul i32 %10, %6
  %12 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %13 = icmp slt i32 %8, %11
  br i1 %13, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %7
  %14 = shl i32 %12, 1
  %15 = or disjoint i32 %14, 1
  %16 = getelementptr i8, ptr addrspace(1) %1, i64 8
  %17 = getelementptr i8, ptr addrspace(1) %1, i64 16
  %18 = getelementptr i8, ptr addrspace(1) %1, i64 24
  %19 = getelementptr i8, ptr addrspace(1) %1, i64 32
  %20 = getelementptr i8, ptr addrspace(1) %1, i64 40
  %21 = getelementptr i8, ptr addrspace(1) %1, i64 48
  %22 = getelementptr i8, ptr addrspace(1) %1, i64 56
  %23 = getelementptr i8, ptr addrspace(1) %1, i64 64
  %24 = getelementptr i8, ptr addrspace(1) %1, i64 72
  %25 = getelementptr i8, ptr addrspace(1) %1, i64 80
  %26 = getelementptr i8, ptr addrspace(1) %1, i64 88
  %27 = getelementptr i8, ptr addrspace(1) %1, i64 96
  %28 = getelementptr i8, ptr addrspace(1) %1, i64 104
  %29 = getelementptr i8, ptr addrspace(1) %1, i64 112
  %30 = getelementptr i8, ptr addrspace(1) %1, i64 120
  %31 = icmp slt i32 %12, 64
  br label %32

32:                                               ; preds = %.lr.ph, %.critedge
  %33 = phi i32 [ %8, %.lr.ph ], [ %334, %.critedge ]
  %34 = sdiv i32 %33, %6
  %35 = sdiv i32 %34, %5
  %36 = alloca [16 x float], align 4, !dbg !8
  %37 = alloca [32 x i64], align 8, !dbg !9
  %38 = getelementptr inbounds i8, ptr %37, i32 8, !dbg !9
  %39 = getelementptr inbounds i8, ptr %37, i32 16, !dbg !9
  %40 = getelementptr inbounds i8, ptr %37, i32 24, !dbg !9
  %41 = getelementptr inbounds i8, ptr %37, i32 32, !dbg !9
  %42 = getelementptr inbounds i8, ptr %37, i32 40, !dbg !9
  %43 = getelementptr inbounds i8, ptr %37, i32 48, !dbg !9
  %44 = getelementptr inbounds i8, ptr %37, i32 56, !dbg !9
  %45 = getelementptr inbounds i8, ptr %37, i32 64, !dbg !9
  %46 = getelementptr inbounds i8, ptr %37, i32 72, !dbg !9
  %47 = getelementptr inbounds i8, ptr %37, i32 80, !dbg !9
  %48 = getelementptr inbounds i8, ptr %37, i32 88, !dbg !9
  %49 = getelementptr inbounds i8, ptr %37, i32 96, !dbg !9
  %50 = getelementptr inbounds i8, ptr %37, i32 104, !dbg !9
  %51 = getelementptr inbounds i8, ptr %37, i32 112, !dbg !9
  %52 = getelementptr inbounds i8, ptr %37, i32 120, !dbg !9
  %53 = getelementptr inbounds i8, ptr %37, i32 128, !dbg !9
  %54 = getelementptr inbounds i8, ptr %37, i32 136, !dbg !9
  %55 = getelementptr inbounds i8, ptr %37, i32 144, !dbg !9
  %56 = getelementptr inbounds i8, ptr %37, i32 152, !dbg !9
  %57 = getelementptr inbounds i8, ptr %37, i32 160, !dbg !9
  %58 = getelementptr inbounds i8, ptr %37, i32 168, !dbg !9
  %59 = getelementptr inbounds i8, ptr %37, i32 176, !dbg !9
  %60 = getelementptr inbounds i8, ptr %37, i32 184, !dbg !9
  %61 = getelementptr inbounds i8, ptr %37, i32 192, !dbg !9
  %62 = getelementptr inbounds i8, ptr %37, i32 200, !dbg !9
  %63 = getelementptr inbounds i8, ptr %37, i32 208, !dbg !9
  %64 = getelementptr inbounds i8, ptr %37, i32 216, !dbg !9
  %65 = getelementptr inbounds i8, ptr %37, i32 224, !dbg !9
  %66 = getelementptr inbounds i8, ptr %37, i32 232, !dbg !9
  %67 = getelementptr inbounds i8, ptr %37, i32 240, !dbg !9
  %68 = getelementptr inbounds i8, ptr %37, i32 248, !dbg !9
  %69 = alloca [32 x bfloat], align 2, !dbg !10
  %70 = getelementptr inbounds i8, ptr %69, i32 2, !dbg !10
  %71 = getelementptr inbounds i8, ptr %69, i32 4, !dbg !10
  %72 = getelementptr inbounds i8, ptr %69, i32 6, !dbg !10
  %73 = getelementptr inbounds i8, ptr %69, i32 8, !dbg !10
  %74 = getelementptr inbounds i8, ptr %69, i32 10, !dbg !10
  %75 = getelementptr inbounds i8, ptr %69, i32 12, !dbg !10
  %76 = getelementptr inbounds i8, ptr %69, i32 14, !dbg !10
  %77 = getelementptr inbounds i8, ptr %69, i32 16, !dbg !10
  %78 = getelementptr inbounds i8, ptr %69, i32 18, !dbg !10
  %79 = getelementptr inbounds i8, ptr %69, i32 20, !dbg !10
  %80 = getelementptr inbounds i8, ptr %69, i32 22, !dbg !10
  %81 = getelementptr inbounds i8, ptr %69, i32 24, !dbg !10
  %82 = getelementptr inbounds i8, ptr %69, i32 26, !dbg !10
  %83 = getelementptr inbounds i8, ptr %69, i32 28, !dbg !10
  %84 = getelementptr inbounds i8, ptr %69, i32 30, !dbg !10
  %85 = getelementptr inbounds i8, ptr %69, i32 32, !dbg !10
  %86 = getelementptr inbounds i8, ptr %69, i32 34, !dbg !10
  %87 = getelementptr inbounds i8, ptr %69, i32 36, !dbg !10
  %88 = getelementptr inbounds i8, ptr %69, i32 38, !dbg !10
  %89 = getelementptr inbounds i8, ptr %69, i32 40, !dbg !10
  %90 = getelementptr inbounds i8, ptr %69, i32 42, !dbg !10
  %91 = getelementptr inbounds i8, ptr %69, i32 44, !dbg !10
  %92 = getelementptr inbounds i8, ptr %69, i32 46, !dbg !10
  %93 = getelementptr inbounds i8, ptr %69, i32 48, !dbg !10
  %94 = getelementptr inbounds i8, ptr %69, i32 50, !dbg !10
  %95 = getelementptr inbounds i8, ptr %69, i32 52, !dbg !10
  %96 = getelementptr inbounds i8, ptr %69, i32 54, !dbg !10
  %97 = getelementptr inbounds i8, ptr %69, i32 56, !dbg !10
  %98 = getelementptr inbounds i8, ptr %69, i32 58, !dbg !10
  %99 = getelementptr inbounds i8, ptr %69, i32 60, !dbg !10
  %100 = getelementptr inbounds i8, ptr %69, i32 62, !dbg !10
  %101 = shl i32 %35, 7, !dbg !11
  %102 = add i32 %101, %14, !dbg !12
  %103 = add i32 %101, %15, !dbg !12
  %104 = icmp slt i32 %102, 6144, !dbg !13
  %105 = icmp slt i32 %103, 6144, !dbg !13
  br i1 %104, label %.preheader, label %.critedge

.preheader:                                       ; preds = %32, %.preheader
  %106 = phi i32 [ %109, %.preheader ], [ 0, %32 ]
  %.idx22 = shl nuw nsw i32 %106, 2, !dbg !10
  %107 = getelementptr i8, ptr %69, i32 %.idx22, !dbg !10
  store bfloat 0xR0000, ptr %107, align 2, !dbg !10
  %108 = getelementptr i8, ptr %107, i32 2, !dbg !10
  store bfloat 0xR0000, ptr %108, align 2, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %109 = add nuw nsw i32 %106, 1, !dbg !10
  %exitcond.not = icmp eq i32 %109, 16, !dbg !10
  br i1 %exitcond.not, label %110, label %.preheader, !dbg !10

110:                                              ; preds = %.preheader
  %111 = srem i32 %102, 384, !dbg !14
  %112 = srem i32 %103, 384, !dbg !14
  %113 = sext i32 %111 to i64, !dbg !15
  %114 = getelementptr bfloat, ptr addrspace(1) %0, i64 %113, !dbg !15
  %115 = sext i32 %112 to i64, !dbg !15
  %116 = getelementptr bfloat, ptr addrspace(1) %0, i64 %115, !dbg !15
  %117 = sdiv i32 %102, 384, !dbg !16
  %118 = sdiv i32 %103, 384, !dbg !16
  %119 = mul i32 %117, 6144, !dbg !17
  %120 = mul i32 %118, 6144, !dbg !17
  %121 = add i32 %119, 2304, !dbg !18
  %122 = add i32 %119, 2688, !dbg !18
  %123 = add i32 %119, 3072, !dbg !18
  %124 = add i32 %119, 3456, !dbg !18
  %125 = add i32 %119, 3840, !dbg !18
  %126 = add i32 %119, 4224, !dbg !18
  %127 = add i32 %119, 4608, !dbg !18
  %128 = add i32 %119, 4992, !dbg !18
  %129 = add i32 %119, 5376, !dbg !18
  %130 = add i32 %119, 5760, !dbg !18
  %131 = add i32 %120, 2304, !dbg !18
  %132 = add i32 %120, 2688, !dbg !18
  %133 = add i32 %120, 3072, !dbg !18
  %134 = add i32 %120, 3456, !dbg !18
  %135 = add i32 %120, 3840, !dbg !18
  %136 = add i32 %120, 4224, !dbg !18
  %137 = add i32 %120, 4608, !dbg !18
  %138 = add i32 %120, 4992, !dbg !18
  %139 = add i32 %120, 5376, !dbg !18
  %140 = add i32 %120, 5760, !dbg !18
  %141 = sext i32 %119 to i64, !dbg !18
  %142 = getelementptr bfloat, ptr addrspace(1) %114, i64 %141, !dbg !18
  %143 = getelementptr i8, ptr addrspace(1) %142, i64 768, !dbg !18
  %144 = getelementptr i8, ptr addrspace(1) %142, i64 1536, !dbg !18
  %145 = getelementptr i8, ptr addrspace(1) %142, i64 2304, !dbg !18
  %146 = getelementptr i8, ptr addrspace(1) %142, i64 3072, !dbg !18
  %147 = getelementptr i8, ptr addrspace(1) %142, i64 3840, !dbg !18
  %148 = sext i32 %121 to i64, !dbg !18
  %149 = getelementptr bfloat, ptr addrspace(1) %114, i64 %148, !dbg !18
  %150 = sext i32 %122 to i64, !dbg !18
  %151 = getelementptr bfloat, ptr addrspace(1) %114, i64 %150, !dbg !18
  %152 = sext i32 %123 to i64, !dbg !18
  %153 = getelementptr bfloat, ptr addrspace(1) %114, i64 %152, !dbg !18
  %154 = sext i32 %124 to i64, !dbg !18
  %155 = getelementptr bfloat, ptr addrspace(1) %114, i64 %154, !dbg !18
  %156 = sext i32 %125 to i64, !dbg !18
  %157 = getelementptr bfloat, ptr addrspace(1) %114, i64 %156, !dbg !18
  %158 = sext i32 %126 to i64, !dbg !18
  %159 = getelementptr bfloat, ptr addrspace(1) %114, i64 %158, !dbg !18
  %160 = sext i32 %127 to i64, !dbg !18
  %161 = getelementptr bfloat, ptr addrspace(1) %114, i64 %160, !dbg !18
  %162 = sext i32 %128 to i64, !dbg !18
  %163 = getelementptr bfloat, ptr addrspace(1) %114, i64 %162, !dbg !18
  %164 = sext i32 %129 to i64, !dbg !18
  %165 = getelementptr bfloat, ptr addrspace(1) %114, i64 %164, !dbg !18
  %166 = sext i32 %130 to i64, !dbg !18
  %167 = getelementptr bfloat, ptr addrspace(1) %114, i64 %166, !dbg !18
  %168 = sext i32 %120 to i64, !dbg !18
  %169 = getelementptr bfloat, ptr addrspace(1) %116, i64 %168, !dbg !18
  %170 = getelementptr i8, ptr addrspace(1) %169, i64 768, !dbg !18
  %171 = getelementptr i8, ptr addrspace(1) %169, i64 1536, !dbg !18
  %172 = getelementptr i8, ptr addrspace(1) %169, i64 2304, !dbg !18
  %173 = getelementptr i8, ptr addrspace(1) %169, i64 3072, !dbg !18
  %174 = getelementptr i8, ptr addrspace(1) %169, i64 3840, !dbg !18
  %175 = sext i32 %131 to i64, !dbg !18
  %176 = getelementptr bfloat, ptr addrspace(1) %116, i64 %175, !dbg !18
  %177 = sext i32 %132 to i64, !dbg !18
  %178 = getelementptr bfloat, ptr addrspace(1) %116, i64 %177, !dbg !18
  %179 = sext i32 %133 to i64, !dbg !18
  %180 = getelementptr bfloat, ptr addrspace(1) %116, i64 %179, !dbg !18
  %181 = sext i32 %134 to i64, !dbg !18
  %182 = getelementptr bfloat, ptr addrspace(1) %116, i64 %181, !dbg !18
  %183 = sext i32 %135 to i64, !dbg !18
  %184 = getelementptr bfloat, ptr addrspace(1) %116, i64 %183, !dbg !18
  %185 = sext i32 %136 to i64, !dbg !18
  %186 = getelementptr bfloat, ptr addrspace(1) %116, i64 %185, !dbg !18
  %187 = sext i32 %137 to i64, !dbg !18
  %188 = getelementptr bfloat, ptr addrspace(1) %116, i64 %187, !dbg !18
  %189 = sext i32 %138 to i64, !dbg !18
  %190 = getelementptr bfloat, ptr addrspace(1) %116, i64 %189, !dbg !18
  %191 = sext i32 %139 to i64, !dbg !18
  %192 = getelementptr bfloat, ptr addrspace(1) %116, i64 %191, !dbg !18
  %193 = sext i32 %140 to i64, !dbg !18
  %194 = getelementptr bfloat, ptr addrspace(1) %116, i64 %193, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %142, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %144, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %145, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %146, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %147, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %149, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %151, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %153, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %155, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %157, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %159, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %161, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %163, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %165, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %167, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %169, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %86, ptr addrspace(1) %170, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %87, ptr addrspace(1) %171, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %88, ptr addrspace(1) %172, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %89, ptr addrspace(1) %173, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %90, ptr addrspace(1) %174, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %91, ptr addrspace(1) %176, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %92, ptr addrspace(1) %178, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %93, ptr addrspace(1) %180, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %94, ptr addrspace(1) %182, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %95, ptr addrspace(1) %184, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %96, ptr addrspace(1) %186, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %97, ptr addrspace(1) %188, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %98, ptr addrspace(1) %190, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %99, ptr addrspace(1) %192, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %100, ptr addrspace(1) %194, i32 0, i32 2), !dbg !10
  br label %195, !dbg !9

195:                                              ; preds = %110, %195
  %196 = phi i32 [ 0, %110 ], [ %201, %195 ]
  %.idx21 = shl nuw nsw i32 %196, 4, !dbg !9
  %197 = getelementptr i8, ptr %37, i32 %.idx21, !dbg !9
  store i32 0, ptr %197, align 8, !dbg !9
  %198 = getelementptr inbounds i32, ptr %197, i32 1, !dbg !9
  store i32 0, ptr %198, align 8, !dbg !9
  %199 = getelementptr inbounds i32, ptr %197, i32 2, !dbg !9
  store i32 0, ptr %199, align 8, !dbg !9
  %200 = getelementptr inbounds i32, ptr %197, i32 3, !dbg !9
  store i32 0, ptr %200, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %201 = add nuw nsw i32 %196, 1, !dbg !9
  %exitcond38.not = icmp eq i32 %201, 16, !dbg !9
  br i1 %exitcond38.not, label %202, label %195, !dbg !9

202:                                              ; preds = %195
  %203 = shl nsw i32 %117, 4, !dbg !19
  %204 = shl nsw i32 %118, 4, !dbg !19
  %205 = sext i32 %203 to i64, !dbg !20
  %206 = getelementptr i64, ptr addrspace(1) %1, i64 %205, !dbg !20
  %207 = getelementptr i64, ptr addrspace(1) %16, i64 %205, !dbg !20
  %208 = getelementptr i64, ptr addrspace(1) %17, i64 %205, !dbg !20
  %209 = getelementptr i64, ptr addrspace(1) %18, i64 %205, !dbg !20
  %210 = getelementptr i64, ptr addrspace(1) %19, i64 %205, !dbg !20
  %211 = getelementptr i64, ptr addrspace(1) %20, i64 %205, !dbg !20
  %212 = getelementptr i64, ptr addrspace(1) %21, i64 %205, !dbg !20
  %213 = getelementptr i64, ptr addrspace(1) %22, i64 %205, !dbg !20
  %214 = getelementptr i64, ptr addrspace(1) %23, i64 %205, !dbg !20
  %215 = getelementptr i64, ptr addrspace(1) %24, i64 %205, !dbg !20
  %216 = getelementptr i64, ptr addrspace(1) %25, i64 %205, !dbg !20
  %217 = getelementptr i64, ptr addrspace(1) %26, i64 %205, !dbg !20
  %218 = getelementptr i64, ptr addrspace(1) %27, i64 %205, !dbg !20
  %219 = getelementptr i64, ptr addrspace(1) %28, i64 %205, !dbg !20
  %220 = getelementptr i64, ptr addrspace(1) %29, i64 %205, !dbg !20
  %221 = getelementptr i64, ptr addrspace(1) %30, i64 %205, !dbg !20
  %222 = sext i32 %204 to i64, !dbg !20
  %223 = getelementptr i64, ptr addrspace(1) %1, i64 %222, !dbg !20
  %224 = getelementptr i64, ptr addrspace(1) %16, i64 %222, !dbg !20
  %225 = getelementptr i64, ptr addrspace(1) %17, i64 %222, !dbg !20
  %226 = getelementptr i64, ptr addrspace(1) %18, i64 %222, !dbg !20
  %227 = getelementptr i64, ptr addrspace(1) %19, i64 %222, !dbg !20
  %228 = getelementptr i64, ptr addrspace(1) %20, i64 %222, !dbg !20
  %229 = getelementptr i64, ptr addrspace(1) %21, i64 %222, !dbg !20
  %230 = getelementptr i64, ptr addrspace(1) %22, i64 %222, !dbg !20
  %231 = getelementptr i64, ptr addrspace(1) %23, i64 %222, !dbg !20
  %232 = getelementptr i64, ptr addrspace(1) %24, i64 %222, !dbg !20
  %233 = getelementptr i64, ptr addrspace(1) %25, i64 %222, !dbg !20
  %234 = getelementptr i64, ptr addrspace(1) %26, i64 %222, !dbg !20
  %235 = getelementptr i64, ptr addrspace(1) %27, i64 %222, !dbg !20
  %236 = getelementptr i64, ptr addrspace(1) %28, i64 %222, !dbg !20
  %237 = getelementptr i64, ptr addrspace(1) %29, i64 %222, !dbg !20
  %238 = getelementptr i64, ptr addrspace(1) %30, i64 %222, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %206, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %207, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %208, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %209, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %210, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %211, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %212, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %213, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %214, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %215, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %216, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %217, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %218, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %219, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %220, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %221, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %223, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %224, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %225, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %226, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %227, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %228, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %229, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %230, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %231, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %232, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %233, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %234, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %235, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %236, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %237, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %238, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %239 = load i64, ptr %37, align 8, !dbg !9
  %240 = load i64, ptr %38, align 8, !dbg !9
  %241 = load i64, ptr %53, align 8, !dbg !9
  %242 = load i64, ptr %54, align 8, !dbg !9
  %243 = sitofp i64 %239 to float, !dbg !21
  %244 = sitofp i64 %240 to float, !dbg !21
  %245 = sitofp i64 %241 to float, !dbg !21
  %246 = sitofp i64 %242 to float, !dbg !21
  %247 = load bfloat, ptr %69, align 2, !dbg !10
  %248 = fpext bfloat %247 to float, !dbg !10
  %249 = load bfloat, ptr %70, align 2, !dbg !10
  %250 = fpext bfloat %249 to float, !dbg !10
  %251 = load bfloat, ptr %85, align 2, !dbg !10
  %252 = fpext bfloat %251 to float, !dbg !10
  %253 = load bfloat, ptr %86, align 2, !dbg !10
  %254 = fpext bfloat %253 to float, !dbg !10
  %255 = fmul float %243, %248, !dbg !22
  %256 = fmul float %244, %250, !dbg !22
  %257 = fmul float %245, %252, !dbg !22
  %258 = fmul float %246, %254, !dbg !22
  %259 = select i1 %105, float %257, float 0.000000e+00, !dbg !23
  %260 = select i1 %105, float %258, float 0.000000e+00, !dbg !23
  br label %261, !dbg !24

261:                                              ; preds = %202, %261
  %.pn626 = phi float [ %260, %202 ], [ %297, %261 ]
  %.pn825 = phi float [ %259, %202 ], [ %296, %261 ]
  %.pn1024 = phi float [ %256, %202 ], [ %295, %261 ]
  %.pn1223 = phi float [ %255, %202 ], [ %294, %261 ]
  %262 = phi i32 [ 1, %202 ], [ %298, %261 ]
  %263 = shl nuw nsw i32 %262, 1, !dbg !7
  %264 = getelementptr i64, ptr %37, i32 %263, !dbg !9
  %265 = load i64, ptr %264, align 8, !dbg !9
  %266 = getelementptr i8, ptr %264, i32 8, !dbg !9
  %267 = load i64, ptr %266, align 8, !dbg !9
  %268 = getelementptr i8, ptr %264, i32 128, !dbg !9
  %269 = load i64, ptr %268, align 8, !dbg !9
  %270 = getelementptr i8, ptr %264, i32 136, !dbg !9
  %271 = load i64, ptr %270, align 8, !dbg !9
  %272 = sitofp i64 %265 to float, !dbg !21
  %273 = sitofp i64 %267 to float, !dbg !21
  %274 = sitofp i64 %269 to float, !dbg !21
  %275 = sitofp i64 %271 to float, !dbg !21
  %276 = getelementptr bfloat, ptr %69, i32 %263, !dbg !10
  %277 = load bfloat, ptr %276, align 2, !dbg !10
  %278 = fpext bfloat %277 to float, !dbg !10
  %279 = getelementptr i8, ptr %276, i32 2, !dbg !10
  %280 = load bfloat, ptr %279, align 2, !dbg !10
  %281 = fpext bfloat %280 to float, !dbg !10
  %282 = getelementptr i8, ptr %276, i32 32, !dbg !10
  %283 = load bfloat, ptr %282, align 2, !dbg !10
  %284 = fpext bfloat %283 to float, !dbg !10
  %285 = getelementptr i8, ptr %276, i32 34, !dbg !10
  %286 = load bfloat, ptr %285, align 2, !dbg !10
  %287 = fpext bfloat %286 to float, !dbg !10
  %288 = fmul float %272, %278, !dbg !22
  %289 = fmul float %273, %281, !dbg !22
  %290 = fmul float %274, %284, !dbg !22
  %291 = fmul float %275, %287, !dbg !22
  %292 = select i1 %105, float %290, float 0.000000e+00, !dbg !23
  %293 = select i1 %105, float %291, float 0.000000e+00, !dbg !23
  %294 = fadd float %.pn1223, %288, !dbg !29
  %295 = fadd float %.pn1024, %289, !dbg !29
  %296 = fadd float %.pn825, %292, !dbg !29
  %297 = fadd float %.pn626, %293, !dbg !29
  %298 = add nuw nsw i32 %262, 1, !dbg !24
  %exitcond39.not = icmp eq i32 %298, 8, !dbg !24
  br i1 %exitcond39.not, label %299, label %261, !dbg !24

299:                                              ; preds = %261
  %300 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %301 = select i1 %105, float %245, float 0.000000e+00, !dbg !30
  %302 = select i1 %105, float %246, float 0.000000e+00, !dbg !30
  br label %303, !dbg !31

303:                                              ; preds = %299, %303
  %.pn1430 = phi float [ %302, %299 ], [ %322, %303 ]
  %.pn1629 = phi float [ %301, %299 ], [ %321, %303 ]
  %.pn1828 = phi float [ %244, %299 ], [ %320, %303 ]
  %.pn2027 = phi float [ %243, %299 ], [ %319, %303 ]
  %304 = phi i32 [ 1, %299 ], [ %323, %303 ]
  %.idx = shl nuw nsw i32 %304, 4, !dbg !9
  %305 = getelementptr i8, ptr %37, i32 %.idx, !dbg !9
  %306 = load i64, ptr %305, align 8, !dbg !9
  %307 = getelementptr i8, ptr %305, i32 8, !dbg !9
  %308 = load i64, ptr %307, align 8, !dbg !9
  %309 = getelementptr i8, ptr %305, i32 128, !dbg !9
  %310 = load i64, ptr %309, align 8, !dbg !9
  %311 = getelementptr i8, ptr %305, i32 136, !dbg !9
  %312 = load i64, ptr %311, align 8, !dbg !9
  %313 = sitofp i64 %306 to float, !dbg !21
  %314 = sitofp i64 %308 to float, !dbg !21
  %315 = sitofp i64 %310 to float, !dbg !21
  %316 = sitofp i64 %312 to float, !dbg !21
  %317 = select i1 %105, float %315, float 0.000000e+00, !dbg !30
  %318 = select i1 %105, float %316, float 0.000000e+00, !dbg !30
  %319 = fadd float %.pn2027, %313, !dbg !33
  %320 = fadd float %.pn1828, %314, !dbg !33
  %321 = fadd float %.pn1629, %317, !dbg !33
  %322 = fadd float %.pn1430, %318, !dbg !33
  %323 = add nuw nsw i32 %304, 1, !dbg !31
  %exitcond40.not = icmp eq i32 %323, 8, !dbg !31
  br i1 %exitcond40.not, label %324, label %303, !dbg !31

324:                                              ; preds = %303
  br i1 %31, label %325, label %.critedge, !dbg !8

325:                                              ; preds = %324
  %326 = fadd float %296, %297, !dbg !29
  %327 = fadd float %294, %295, !dbg !29
  %328 = sext i32 %102 to i64, !dbg !34
  %329 = getelementptr float, ptr addrspace(1) %2, i64 %328, !dbg !34
  %330 = fadd float %321, %322, !dbg !33
  %331 = fadd float %319, %320, !dbg !33
  store float %327, ptr %36, align 4, !dbg !8
  %332 = getelementptr inbounds i8, ptr %36, i32 4, !dbg !8
  store float %326, ptr %332, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %329, ptr nonnull %36, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %333 = getelementptr float, ptr addrspace(1) %3, i64 %328, !dbg !35
  store float %331, ptr %36, align 4, !dbg !36
  store float %330, ptr %332, align 4, !dbg !36
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !36
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %333, ptr nonnull %36, i32 0, i32 8), !dbg !36
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !36
  br label %.critedge, !dbg !36

.critedge:                                        ; preds = %324, %32, %325
  %334 = add i32 %33, %9
  %335 = icmp slt i32 %334, %11
  br i1 %335, label %32, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge, %7
  ret void, !dbg !37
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

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly nocapture, i8, i64, i1 immarg) #4

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind memory(argmem: readwrite) }
attributes #3 = { nounwind }
attributes #4 = { nocallback nofree nounwind willreturn memory(argmem: write) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-complete/poolTest")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 7, type: !5, scopeLine: 7, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 9, column: 18, scope: !4)
!8 = !DILocation(line: 19, column: 25, scope: !4)
!9 = !DILocation(line: 12, column: 34, scope: !4)
!10 = !DILocation(line: 11, column: 47, scope: !4)
!11 = !DILocation(line: 8, column: 25, scope: !4)
!12 = !DILocation(line: 8, column: 27, scope: !4)
!13 = !DILocation(line: 10, column: 20, scope: !4)
!14 = !DILocation(line: 11, column: 20, scope: !4)
!15 = !DILocation(line: 11, column: 16, scope: !4)
!16 = !DILocation(line: 11, column: 42, scope: !4)
!17 = !DILocation(line: 11, column: 37, scope: !4)
!18 = !DILocation(line: 11, column: 30, scope: !4)
!19 = !DILocation(line: 12, column: 24, scope: !4)
!20 = !DILocation(line: 12, column: 21, scope: !4)
!21 = !DILocation(line: 12, column: 80, scope: !4)
!22 = !DILocation(line: 13, column: 29, scope: !4)
!23 = !DILocation(line: 13, column: 31, scope: !4)
!24 = !DILocation(line: 296, column: 36, scope: !25, inlinedAt: !27)
!25 = distinct !DILexicalBlockFile(scope: !4, file: !26, discriminator: 0)
!26 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/builds/poolTest/site/triton/language")
!27 = !DILocation(line: 13, column: 35, scope: !28)
!28 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!29 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !24)
!30 = !DILocation(line: 14, column: 29, scope: !4)
!31 = !DILocation(line: 296, column: 36, scope: !25, inlinedAt: !32)
!32 = !DILocation(line: 14, column: 33, scope: !28)
!33 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !31)
!34 = !DILocation(line: 19, column: 21, scope: !4)
!35 = !DILocation(line: 20, column: 21, scope: !4)
!36 = !DILocation(line: 20, column: 25, scope: !4)
!37 = !DILocation(line: 15, column: 4, scope: !4)
