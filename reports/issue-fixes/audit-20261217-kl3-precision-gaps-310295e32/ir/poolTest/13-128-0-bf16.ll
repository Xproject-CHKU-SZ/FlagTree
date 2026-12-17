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
  %28 = icmp slt i32 %12, 64
  br label %29

29:                                               ; preds = %.lr.ph, %.critedge
  %30 = phi i32 [ %8, %.lr.ph ], [ %327, %.critedge ]
  %31 = sdiv i32 %30, %6
  %32 = sdiv i32 %31, %5
  %33 = alloca [16 x float], align 4, !dbg !8
  %34 = alloca [32 x i64], align 8, !dbg !9
  %35 = getelementptr inbounds i8, ptr %34, i32 8, !dbg !9
  %36 = getelementptr inbounds i8, ptr %34, i32 16, !dbg !9
  %37 = getelementptr inbounds i8, ptr %34, i32 24, !dbg !9
  %38 = getelementptr inbounds i8, ptr %34, i32 32, !dbg !9
  %39 = getelementptr inbounds i8, ptr %34, i32 40, !dbg !9
  %40 = getelementptr inbounds i8, ptr %34, i32 48, !dbg !9
  %41 = getelementptr inbounds i8, ptr %34, i32 56, !dbg !9
  %42 = getelementptr inbounds i8, ptr %34, i32 64, !dbg !9
  %43 = getelementptr inbounds i8, ptr %34, i32 72, !dbg !9
  %44 = getelementptr inbounds i8, ptr %34, i32 80, !dbg !9
  %45 = getelementptr inbounds i8, ptr %34, i32 88, !dbg !9
  %46 = getelementptr inbounds i8, ptr %34, i32 96, !dbg !9
  %47 = getelementptr inbounds i8, ptr %34, i32 128, !dbg !9
  %48 = getelementptr inbounds i8, ptr %34, i32 136, !dbg !9
  %49 = getelementptr inbounds i8, ptr %34, i32 144, !dbg !9
  %50 = getelementptr inbounds i8, ptr %34, i32 152, !dbg !9
  %51 = getelementptr inbounds i8, ptr %34, i32 160, !dbg !9
  %52 = getelementptr inbounds i8, ptr %34, i32 168, !dbg !9
  %53 = getelementptr inbounds i8, ptr %34, i32 176, !dbg !9
  %54 = getelementptr inbounds i8, ptr %34, i32 184, !dbg !9
  %55 = getelementptr inbounds i8, ptr %34, i32 192, !dbg !9
  %56 = getelementptr inbounds i8, ptr %34, i32 200, !dbg !9
  %57 = getelementptr inbounds i8, ptr %34, i32 208, !dbg !9
  %58 = getelementptr inbounds i8, ptr %34, i32 216, !dbg !9
  %59 = getelementptr inbounds i8, ptr %34, i32 224, !dbg !9
  %60 = alloca [32 x bfloat], align 2, !dbg !10
  %61 = getelementptr inbounds i8, ptr %60, i32 2, !dbg !10
  %62 = getelementptr inbounds i8, ptr %60, i32 4, !dbg !10
  %63 = getelementptr inbounds i8, ptr %60, i32 6, !dbg !10
  %64 = getelementptr inbounds i8, ptr %60, i32 8, !dbg !10
  %65 = getelementptr inbounds i8, ptr %60, i32 10, !dbg !10
  %66 = getelementptr inbounds i8, ptr %60, i32 12, !dbg !10
  %67 = getelementptr inbounds i8, ptr %60, i32 14, !dbg !10
  %68 = getelementptr inbounds i8, ptr %60, i32 16, !dbg !10
  %69 = getelementptr inbounds i8, ptr %60, i32 18, !dbg !10
  %70 = getelementptr inbounds i8, ptr %60, i32 20, !dbg !10
  %71 = getelementptr inbounds i8, ptr %60, i32 22, !dbg !10
  %72 = getelementptr inbounds i8, ptr %60, i32 24, !dbg !10
  %73 = getelementptr inbounds i8, ptr %60, i32 32, !dbg !10
  %74 = getelementptr inbounds i8, ptr %60, i32 34, !dbg !10
  %75 = getelementptr inbounds i8, ptr %60, i32 36, !dbg !10
  %76 = getelementptr inbounds i8, ptr %60, i32 38, !dbg !10
  %77 = getelementptr inbounds i8, ptr %60, i32 40, !dbg !10
  %78 = getelementptr inbounds i8, ptr %60, i32 42, !dbg !10
  %79 = getelementptr inbounds i8, ptr %60, i32 44, !dbg !10
  %80 = getelementptr inbounds i8, ptr %60, i32 46, !dbg !10
  %81 = getelementptr inbounds i8, ptr %60, i32 48, !dbg !10
  %82 = getelementptr inbounds i8, ptr %60, i32 50, !dbg !10
  %83 = getelementptr inbounds i8, ptr %60, i32 52, !dbg !10
  %84 = getelementptr inbounds i8, ptr %60, i32 54, !dbg !10
  %85 = getelementptr inbounds i8, ptr %60, i32 56, !dbg !10
  %86 = shl i32 %32, 7, !dbg !11
  %87 = add i32 %86, %14, !dbg !12
  %88 = add i32 %86, %15, !dbg !12
  %89 = icmp slt i32 %87, 6144, !dbg !13
  %90 = icmp slt i32 %88, 6144, !dbg !13
  br i1 %89, label %.preheader, label %.critedge

.preheader:                                       ; preds = %29, %.preheader
  %91 = phi i32 [ %94, %.preheader ], [ 0, %29 ]
  %.idx21 = shl nuw nsw i32 %91, 2, !dbg !10
  %92 = getelementptr i8, ptr %60, i32 %.idx21, !dbg !10
  store bfloat 0xR0000, ptr %92, align 2, !dbg !10
  %93 = getelementptr i8, ptr %92, i32 2, !dbg !10
  store bfloat 0xR0000, ptr %93, align 2, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %94 = add nuw nsw i32 %91, 1, !dbg !10
  %exitcond.not = icmp eq i32 %94, 16, !dbg !10
  br i1 %exitcond.not, label %95, label %.preheader, !dbg !10

95:                                               ; preds = %.preheader
  %96 = srem i32 %87, 384, !dbg !14
  %97 = srem i32 %88, 384, !dbg !14
  %98 = sext i32 %96 to i64, !dbg !15
  %99 = getelementptr bfloat, ptr addrspace(1) %0, i64 %98, !dbg !15
  %100 = sext i32 %97 to i64, !dbg !15
  %101 = getelementptr bfloat, ptr addrspace(1) %0, i64 %100, !dbg !15
  %102 = sdiv i32 %87, 384, !dbg !16
  %103 = sdiv i32 %88, 384, !dbg !16
  %104 = mul i32 %102, 4992, !dbg !17
  %105 = mul i32 %103, 4992, !dbg !17
  %106 = add i32 %104, 384, !dbg !18
  %107 = add i32 %104, 768, !dbg !18
  %108 = add i32 %104, 1152, !dbg !18
  %109 = add i32 %104, 1536, !dbg !18
  %110 = add i32 %104, 1920, !dbg !18
  %111 = add i32 %104, 2304, !dbg !18
  %112 = add i32 %104, 2688, !dbg !18
  %113 = add i32 %104, 3072, !dbg !18
  %114 = add i32 %104, 3456, !dbg !18
  %115 = add i32 %104, 3840, !dbg !18
  %116 = add i32 %104, 4224, !dbg !18
  %117 = add i32 %104, 4608, !dbg !18
  %118 = add i32 %105, 384, !dbg !18
  %119 = add i32 %105, 768, !dbg !18
  %120 = add i32 %105, 1152, !dbg !18
  %121 = add i32 %105, 1536, !dbg !18
  %122 = add i32 %105, 1920, !dbg !18
  %123 = add i32 %105, 2304, !dbg !18
  %124 = add i32 %105, 2688, !dbg !18
  %125 = add i32 %105, 3072, !dbg !18
  %126 = add i32 %105, 3456, !dbg !18
  %127 = add i32 %105, 3840, !dbg !18
  %128 = add i32 %105, 4224, !dbg !18
  %129 = add i32 %105, 4608, !dbg !18
  %130 = sext i32 %104 to i64, !dbg !18
  %131 = getelementptr bfloat, ptr addrspace(1) %99, i64 %130, !dbg !18
  %132 = sext i32 %106 to i64, !dbg !18
  %133 = getelementptr bfloat, ptr addrspace(1) %99, i64 %132, !dbg !18
  %134 = sext i32 %107 to i64, !dbg !18
  %135 = getelementptr bfloat, ptr addrspace(1) %99, i64 %134, !dbg !18
  %136 = sext i32 %108 to i64, !dbg !18
  %137 = getelementptr bfloat, ptr addrspace(1) %99, i64 %136, !dbg !18
  %138 = sext i32 %109 to i64, !dbg !18
  %139 = getelementptr bfloat, ptr addrspace(1) %99, i64 %138, !dbg !18
  %140 = sext i32 %110 to i64, !dbg !18
  %141 = getelementptr bfloat, ptr addrspace(1) %99, i64 %140, !dbg !18
  %142 = sext i32 %111 to i64, !dbg !18
  %143 = getelementptr bfloat, ptr addrspace(1) %99, i64 %142, !dbg !18
  %144 = sext i32 %112 to i64, !dbg !18
  %145 = getelementptr bfloat, ptr addrspace(1) %99, i64 %144, !dbg !18
  %146 = sext i32 %113 to i64, !dbg !18
  %147 = getelementptr bfloat, ptr addrspace(1) %99, i64 %146, !dbg !18
  %148 = sext i32 %114 to i64, !dbg !18
  %149 = getelementptr bfloat, ptr addrspace(1) %99, i64 %148, !dbg !18
  %150 = sext i32 %115 to i64, !dbg !18
  %151 = getelementptr bfloat, ptr addrspace(1) %99, i64 %150, !dbg !18
  %152 = sext i32 %116 to i64, !dbg !18
  %153 = getelementptr bfloat, ptr addrspace(1) %99, i64 %152, !dbg !18
  %154 = sext i32 %117 to i64, !dbg !18
  %155 = getelementptr bfloat, ptr addrspace(1) %99, i64 %154, !dbg !18
  %156 = sext i32 %105 to i64, !dbg !18
  %157 = getelementptr bfloat, ptr addrspace(1) %101, i64 %156, !dbg !18
  %158 = sext i32 %118 to i64, !dbg !18
  %159 = getelementptr bfloat, ptr addrspace(1) %101, i64 %158, !dbg !18
  %160 = sext i32 %119 to i64, !dbg !18
  %161 = getelementptr bfloat, ptr addrspace(1) %101, i64 %160, !dbg !18
  %162 = sext i32 %120 to i64, !dbg !18
  %163 = getelementptr bfloat, ptr addrspace(1) %101, i64 %162, !dbg !18
  %164 = sext i32 %121 to i64, !dbg !18
  %165 = getelementptr bfloat, ptr addrspace(1) %101, i64 %164, !dbg !18
  %166 = sext i32 %122 to i64, !dbg !18
  %167 = getelementptr bfloat, ptr addrspace(1) %101, i64 %166, !dbg !18
  %168 = sext i32 %123 to i64, !dbg !18
  %169 = getelementptr bfloat, ptr addrspace(1) %101, i64 %168, !dbg !18
  %170 = sext i32 %124 to i64, !dbg !18
  %171 = getelementptr bfloat, ptr addrspace(1) %101, i64 %170, !dbg !18
  %172 = sext i32 %125 to i64, !dbg !18
  %173 = getelementptr bfloat, ptr addrspace(1) %101, i64 %172, !dbg !18
  %174 = sext i32 %126 to i64, !dbg !18
  %175 = getelementptr bfloat, ptr addrspace(1) %101, i64 %174, !dbg !18
  %176 = sext i32 %127 to i64, !dbg !18
  %177 = getelementptr bfloat, ptr addrspace(1) %101, i64 %176, !dbg !18
  %178 = sext i32 %128 to i64, !dbg !18
  %179 = getelementptr bfloat, ptr addrspace(1) %101, i64 %178, !dbg !18
  %180 = sext i32 %129 to i64, !dbg !18
  %181 = getelementptr bfloat, ptr addrspace(1) %101, i64 %180, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %131, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %133, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %135, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %137, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %139, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %141, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %145, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %147, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %149, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %151, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %153, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %155, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %157, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %159, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %161, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %163, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %165, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %167, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %169, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %171, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %173, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %175, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %177, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %179, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %181, i32 0, i32 2), !dbg !10
  br label %182, !dbg !9

182:                                              ; preds = %95, %182
  %183 = phi i32 [ 0, %95 ], [ %188, %182 ]
  %.idx = shl nuw nsw i32 %183, 4, !dbg !9
  %184 = getelementptr i8, ptr %34, i32 %.idx, !dbg !9
  store i32 0, ptr %184, align 8, !dbg !9
  %185 = getelementptr inbounds i32, ptr %184, i32 1, !dbg !9
  store i32 0, ptr %185, align 8, !dbg !9
  %186 = getelementptr inbounds i32, ptr %184, i32 2, !dbg !9
  store i32 0, ptr %186, align 8, !dbg !9
  %187 = getelementptr inbounds i32, ptr %184, i32 3, !dbg !9
  store i32 0, ptr %187, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %188 = add nuw nsw i32 %183, 1, !dbg !9
  %exitcond37.not = icmp eq i32 %188, 16, !dbg !9
  br i1 %exitcond37.not, label %189, label %182, !dbg !9

189:                                              ; preds = %182
  %190 = mul nsw i32 %102, 13, !dbg !19
  %191 = mul nsw i32 %103, 13, !dbg !19
  %192 = sext i32 %190 to i64, !dbg !20
  %193 = getelementptr i64, ptr addrspace(1) %1, i64 %192, !dbg !20
  %194 = getelementptr i64, ptr addrspace(1) %16, i64 %192, !dbg !20
  %195 = getelementptr i64, ptr addrspace(1) %17, i64 %192, !dbg !20
  %196 = getelementptr i64, ptr addrspace(1) %18, i64 %192, !dbg !20
  %197 = getelementptr i64, ptr addrspace(1) %19, i64 %192, !dbg !20
  %198 = getelementptr i64, ptr addrspace(1) %20, i64 %192, !dbg !20
  %199 = getelementptr i64, ptr addrspace(1) %21, i64 %192, !dbg !20
  %200 = getelementptr i64, ptr addrspace(1) %22, i64 %192, !dbg !20
  %201 = getelementptr i64, ptr addrspace(1) %23, i64 %192, !dbg !20
  %202 = getelementptr i64, ptr addrspace(1) %24, i64 %192, !dbg !20
  %203 = getelementptr i64, ptr addrspace(1) %25, i64 %192, !dbg !20
  %204 = getelementptr i64, ptr addrspace(1) %26, i64 %192, !dbg !20
  %205 = getelementptr i64, ptr addrspace(1) %27, i64 %192, !dbg !20
  %206 = sext i32 %191 to i64, !dbg !20
  %207 = getelementptr i64, ptr addrspace(1) %1, i64 %206, !dbg !20
  %208 = getelementptr i64, ptr addrspace(1) %16, i64 %206, !dbg !20
  %209 = getelementptr i64, ptr addrspace(1) %17, i64 %206, !dbg !20
  %210 = getelementptr i64, ptr addrspace(1) %18, i64 %206, !dbg !20
  %211 = getelementptr i64, ptr addrspace(1) %19, i64 %206, !dbg !20
  %212 = getelementptr i64, ptr addrspace(1) %20, i64 %206, !dbg !20
  %213 = getelementptr i64, ptr addrspace(1) %21, i64 %206, !dbg !20
  %214 = getelementptr i64, ptr addrspace(1) %22, i64 %206, !dbg !20
  %215 = getelementptr i64, ptr addrspace(1) %23, i64 %206, !dbg !20
  %216 = getelementptr i64, ptr addrspace(1) %24, i64 %206, !dbg !20
  %217 = getelementptr i64, ptr addrspace(1) %25, i64 %206, !dbg !20
  %218 = getelementptr i64, ptr addrspace(1) %26, i64 %206, !dbg !20
  %219 = getelementptr i64, ptr addrspace(1) %27, i64 %206, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %193, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %194, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %195, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %196, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %197, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %198, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %199, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %200, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %201, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %202, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %203, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %204, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %207, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %208, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %209, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %210, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %211, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %212, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %213, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %214, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %215, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %216, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %217, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %218, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %219, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %220 = load i64, ptr %34, align 8, !dbg !9
  %221 = load i64, ptr %35, align 8, !dbg !9
  %222 = load i64, ptr %47, align 8, !dbg !9
  %223 = load i64, ptr %48, align 8, !dbg !9
  %224 = sitofp i64 %220 to float, !dbg !21
  %225 = sitofp i64 %221 to float, !dbg !21
  %226 = sitofp i64 %222 to float, !dbg !21
  %227 = sitofp i64 %223 to float, !dbg !21
  %228 = load bfloat, ptr %60, align 2, !dbg !10
  %229 = fpext bfloat %228 to float, !dbg !10
  %230 = load bfloat, ptr %61, align 2, !dbg !10
  %231 = fpext bfloat %230 to float, !dbg !10
  %232 = load bfloat, ptr %73, align 2, !dbg !10
  %233 = fpext bfloat %232 to float, !dbg !10
  %234 = load bfloat, ptr %74, align 2, !dbg !10
  %235 = fpext bfloat %234 to float, !dbg !10
  %236 = fmul float %224, %229, !dbg !22
  %237 = fmul float %225, %231, !dbg !22
  %238 = fmul float %226, %233, !dbg !22
  %239 = fmul float %227, %235, !dbg !22
  %240 = select i1 %90, float %238, float 0.000000e+00, !dbg !23
  %241 = select i1 %90, float %239, float 0.000000e+00, !dbg !23
  br label %242, !dbg !24

242:                                              ; preds = %189, %242
  %.pn625 = phi float [ %241, %189 ], [ %284, %242 ]
  %.pn824 = phi float [ %240, %189 ], [ %283, %242 ]
  %.pn1023 = phi float [ %237, %189 ], [ %282, %242 ]
  %.pn1222 = phi float [ %236, %189 ], [ %281, %242 ]
  %243 = phi i32 [ 1, %189 ], [ %285, %242 ]
  %244 = shl nuw nsw i32 %243, 1, !dbg !7
  %245 = icmp ne i32 %243, 7, !dbg !29
  %246 = icmp ult i32 %243, 6, !dbg !29
  %247 = and i1 %90, %245, !dbg !30
  %248 = and i1 %90, %246, !dbg !30
  %249 = getelementptr i64, ptr %34, i32 %244, !dbg !9
  %250 = load i64, ptr %249, align 8, !dbg !9
  %251 = getelementptr i8, ptr %249, i32 8, !dbg !9
  %252 = load i64, ptr %251, align 8, !dbg !9
  %253 = getelementptr i8, ptr %249, i32 128, !dbg !9
  %254 = load i64, ptr %253, align 8, !dbg !9
  %255 = getelementptr i8, ptr %249, i32 136, !dbg !9
  %256 = load i64, ptr %255, align 8, !dbg !9
  %257 = sitofp i64 %250 to float, !dbg !21
  %258 = sitofp i64 %252 to float, !dbg !21
  %259 = sitofp i64 %254 to float, !dbg !21
  %260 = sitofp i64 %256 to float, !dbg !21
  %261 = getelementptr bfloat, ptr %60, i32 %244, !dbg !10
  %262 = load bfloat, ptr %261, align 2, !dbg !10
  %263 = fpext bfloat %262 to float, !dbg !10
  %264 = getelementptr i8, ptr %261, i32 2, !dbg !10
  %265 = load bfloat, ptr %264, align 2, !dbg !10
  %266 = fpext bfloat %265 to float, !dbg !10
  %267 = getelementptr i8, ptr %261, i32 32, !dbg !10
  %268 = load bfloat, ptr %267, align 2, !dbg !10
  %269 = fpext bfloat %268 to float, !dbg !10
  %270 = getelementptr i8, ptr %261, i32 34, !dbg !10
  %271 = load bfloat, ptr %270, align 2, !dbg !10
  %272 = fpext bfloat %271 to float, !dbg !10
  %273 = fmul float %257, %263, !dbg !22
  %274 = fmul float %258, %266, !dbg !22
  %275 = fmul float %259, %269, !dbg !22
  %276 = fmul float %260, %272, !dbg !22
  %277 = select i1 %245, float %273, float 0.000000e+00, !dbg !23
  %278 = select i1 %246, float %274, float 0.000000e+00, !dbg !23
  %279 = select i1 %247, float %275, float 0.000000e+00, !dbg !23
  %280 = select i1 %248, float %276, float 0.000000e+00, !dbg !23
  %281 = fadd float %.pn1222, %277, !dbg !31
  %282 = fadd float %.pn1023, %278, !dbg !31
  %283 = fadd float %.pn824, %279, !dbg !31
  %284 = fadd float %.pn625, %280, !dbg !31
  %285 = add nuw nsw i32 %243, 1, !dbg !24
  %exitcond38.not = icmp eq i32 %285, 8, !dbg !24
  br i1 %exitcond38.not, label %286, label %242, !dbg !24

286:                                              ; preds = %242
  %287 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %288 = select i1 %90, float %226, float 0.000000e+00, !dbg !32
  %289 = select i1 %90, float %227, float 0.000000e+00, !dbg !32
  br label %290, !dbg !33

290:                                              ; preds = %286, %290
  %.pn1429 = phi float [ %289, %286 ], [ %315, %290 ]
  %.pn1628 = phi float [ %288, %286 ], [ %314, %290 ]
  %.pn1827 = phi float [ %225, %286 ], [ %313, %290 ]
  %.pn2026 = phi float [ %224, %286 ], [ %312, %290 ]
  %291 = phi i32 [ 1, %286 ], [ %316, %290 ]
  %292 = icmp ne i32 %291, 7, !dbg !29
  %293 = icmp ult i32 %291, 6, !dbg !29
  %294 = and i1 %90, %292, !dbg !30
  %295 = and i1 %90, %293, !dbg !30
  %.idx43 = shl i32 %291, 4, !dbg !9
  %296 = getelementptr i8, ptr %34, i32 %.idx43, !dbg !9
  %297 = load i64, ptr %296, align 8, !dbg !9
  %298 = getelementptr i8, ptr %296, i32 8, !dbg !9
  %299 = load i64, ptr %298, align 8, !dbg !9
  %300 = getelementptr i8, ptr %296, i32 128, !dbg !9
  %301 = load i64, ptr %300, align 8, !dbg !9
  %302 = getelementptr i8, ptr %296, i32 136, !dbg !9
  %303 = load i64, ptr %302, align 8, !dbg !9
  %304 = sitofp i64 %297 to float, !dbg !21
  %305 = sitofp i64 %299 to float, !dbg !21
  %306 = sitofp i64 %301 to float, !dbg !21
  %307 = sitofp i64 %303 to float, !dbg !21
  %308 = select i1 %292, float %304, float 0.000000e+00, !dbg !32
  %309 = select i1 %293, float %305, float 0.000000e+00, !dbg !32
  %310 = select i1 %294, float %306, float 0.000000e+00, !dbg !32
  %311 = select i1 %295, float %307, float 0.000000e+00, !dbg !32
  %312 = fadd float %.pn2026, %308, !dbg !35
  %313 = fadd float %.pn1827, %309, !dbg !35
  %314 = fadd float %.pn1628, %310, !dbg !35
  %315 = fadd float %.pn1429, %311, !dbg !35
  %316 = add nuw nsw i32 %291, 1, !dbg !33
  %exitcond39.not = icmp eq i32 %316, 8, !dbg !33
  br i1 %exitcond39.not, label %317, label %290, !dbg !33

317:                                              ; preds = %290
  br i1 %28, label %318, label %.critedge, !dbg !8

318:                                              ; preds = %317
  %319 = fadd float %283, %284, !dbg !31
  %320 = fadd float %281, %282, !dbg !31
  %321 = sext i32 %87 to i64, !dbg !36
  %322 = getelementptr float, ptr addrspace(1) %2, i64 %321, !dbg !36
  %323 = fadd float %314, %315, !dbg !35
  %324 = fadd float %312, %313, !dbg !35
  store float %320, ptr %33, align 4, !dbg !8
  %325 = getelementptr inbounds i8, ptr %33, i32 4, !dbg !8
  store float %319, ptr %325, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %322, ptr nonnull %33, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %326 = getelementptr float, ptr addrspace(1) %3, i64 %321, !dbg !37
  store float %324, ptr %33, align 4, !dbg !38
  store float %323, ptr %325, align 4, !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %326, ptr nonnull %33, i32 0, i32 8), !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  br label %.critedge, !dbg !38

.critedge:                                        ; preds = %317, %29, %318
  %327 = add i32 %30, %9
  %328 = icmp slt i32 %327, %11
  br i1 %328, label %29, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge, %7
  ret void, !dbg !39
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
!29 = !DILocation(line: 10, column: 12, scope: !4)
!30 = !DILocation(line: 10, column: 16, scope: !4)
!31 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !24)
!32 = !DILocation(line: 14, column: 29, scope: !4)
!33 = !DILocation(line: 296, column: 36, scope: !25, inlinedAt: !34)
!34 = !DILocation(line: 14, column: 33, scope: !28)
!35 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !33)
!36 = !DILocation(line: 19, column: 21, scope: !4)
!37 = !DILocation(line: 20, column: 21, scope: !4)
!38 = !DILocation(line: 20, column: 25, scope: !4)
!39 = !DILocation(line: 15, column: 4, scope: !4)
