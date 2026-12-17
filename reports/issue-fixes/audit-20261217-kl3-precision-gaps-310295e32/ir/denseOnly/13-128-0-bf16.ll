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
  %30 = phi i32 [ %8, %.lr.ph ], [ %339, %.critedge ]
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
  %47 = getelementptr inbounds i8, ptr %34, i32 104, !dbg !9
  %48 = getelementptr inbounds i8, ptr %34, i32 112, !dbg !9
  %49 = getelementptr inbounds i8, ptr %34, i32 120, !dbg !9
  %50 = getelementptr inbounds i8, ptr %34, i32 128, !dbg !9
  %51 = getelementptr inbounds i8, ptr %34, i32 136, !dbg !9
  %52 = getelementptr inbounds i8, ptr %34, i32 144, !dbg !9
  %53 = getelementptr inbounds i8, ptr %34, i32 152, !dbg !9
  %54 = getelementptr inbounds i8, ptr %34, i32 160, !dbg !9
  %55 = getelementptr inbounds i8, ptr %34, i32 168, !dbg !9
  %56 = getelementptr inbounds i8, ptr %34, i32 176, !dbg !9
  %57 = getelementptr inbounds i8, ptr %34, i32 184, !dbg !9
  %58 = getelementptr inbounds i8, ptr %34, i32 192, !dbg !9
  %59 = getelementptr inbounds i8, ptr %34, i32 200, !dbg !9
  %60 = getelementptr inbounds i8, ptr %34, i32 208, !dbg !9
  %61 = getelementptr inbounds i8, ptr %34, i32 216, !dbg !9
  %62 = getelementptr inbounds i8, ptr %34, i32 224, !dbg !9
  %63 = getelementptr inbounds i8, ptr %34, i32 232, !dbg !9
  %64 = getelementptr inbounds i8, ptr %34, i32 240, !dbg !9
  %65 = getelementptr inbounds i8, ptr %34, i32 248, !dbg !9
  %66 = alloca [32 x bfloat], align 2, !dbg !10
  %67 = getelementptr inbounds i8, ptr %66, i32 2, !dbg !10
  %68 = getelementptr inbounds i8, ptr %66, i32 4, !dbg !10
  %69 = getelementptr inbounds i8, ptr %66, i32 6, !dbg !10
  %70 = getelementptr inbounds i8, ptr %66, i32 8, !dbg !10
  %71 = getelementptr inbounds i8, ptr %66, i32 10, !dbg !10
  %72 = getelementptr inbounds i8, ptr %66, i32 12, !dbg !10
  %73 = getelementptr inbounds i8, ptr %66, i32 14, !dbg !10
  %74 = getelementptr inbounds i8, ptr %66, i32 16, !dbg !10
  %75 = getelementptr inbounds i8, ptr %66, i32 18, !dbg !10
  %76 = getelementptr inbounds i8, ptr %66, i32 20, !dbg !10
  %77 = getelementptr inbounds i8, ptr %66, i32 22, !dbg !10
  %78 = getelementptr inbounds i8, ptr %66, i32 24, !dbg !10
  %79 = getelementptr inbounds i8, ptr %66, i32 26, !dbg !10
  %80 = getelementptr inbounds i8, ptr %66, i32 28, !dbg !10
  %81 = getelementptr inbounds i8, ptr %66, i32 30, !dbg !10
  %82 = getelementptr inbounds i8, ptr %66, i32 32, !dbg !10
  %83 = getelementptr inbounds i8, ptr %66, i32 34, !dbg !10
  %84 = getelementptr inbounds i8, ptr %66, i32 36, !dbg !10
  %85 = getelementptr inbounds i8, ptr %66, i32 38, !dbg !10
  %86 = getelementptr inbounds i8, ptr %66, i32 40, !dbg !10
  %87 = getelementptr inbounds i8, ptr %66, i32 42, !dbg !10
  %88 = getelementptr inbounds i8, ptr %66, i32 44, !dbg !10
  %89 = getelementptr inbounds i8, ptr %66, i32 46, !dbg !10
  %90 = getelementptr inbounds i8, ptr %66, i32 48, !dbg !10
  %91 = getelementptr inbounds i8, ptr %66, i32 50, !dbg !10
  %92 = getelementptr inbounds i8, ptr %66, i32 52, !dbg !10
  %93 = getelementptr inbounds i8, ptr %66, i32 54, !dbg !10
  %94 = getelementptr inbounds i8, ptr %66, i32 56, !dbg !10
  %95 = getelementptr inbounds i8, ptr %66, i32 58, !dbg !10
  %96 = getelementptr inbounds i8, ptr %66, i32 60, !dbg !10
  %97 = getelementptr inbounds i8, ptr %66, i32 62, !dbg !10
  %98 = shl i32 %32, 7, !dbg !11
  %99 = add i32 %98, %14, !dbg !12
  %100 = add i32 %98, %15, !dbg !12
  %101 = icmp slt i32 %99, 6144, !dbg !13
  %102 = icmp slt i32 %100, 6144, !dbg !13
  br i1 %101, label %.preheader, label %.critedge

.preheader:                                       ; preds = %29, %.preheader
  %103 = phi i32 [ %106, %.preheader ], [ 0, %29 ]
  %.idx21 = shl nuw nsw i32 %103, 2, !dbg !10
  %104 = getelementptr i8, ptr %66, i32 %.idx21, !dbg !10
  store bfloat 0xR0000, ptr %104, align 2, !dbg !10
  %105 = getelementptr i8, ptr %104, i32 2, !dbg !10
  store bfloat 0xR0000, ptr %105, align 2, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %106 = add nuw nsw i32 %103, 1, !dbg !10
  %exitcond.not = icmp eq i32 %106, 16, !dbg !10
  br i1 %exitcond.not, label %107, label %.preheader, !dbg !10

107:                                              ; preds = %.preheader
  %108 = srem i32 %99, 384, !dbg !14
  %109 = srem i32 %100, 384, !dbg !14
  %110 = sext i32 %108 to i64, !dbg !15
  %111 = getelementptr bfloat, ptr addrspace(1) %0, i64 %110, !dbg !15
  %112 = sext i32 %109 to i64, !dbg !15
  %113 = getelementptr bfloat, ptr addrspace(1) %0, i64 %112, !dbg !15
  %114 = sdiv i32 %99, 384, !dbg !16
  %115 = sdiv i32 %100, 384, !dbg !16
  %116 = mul i32 %114, 4992, !dbg !17
  %117 = mul i32 %115, 4992, !dbg !17
  %118 = add i32 %116, 384, !dbg !18
  %119 = add i32 %116, 768, !dbg !18
  %120 = add i32 %116, 1152, !dbg !18
  %121 = add i32 %116, 1536, !dbg !18
  %122 = add i32 %116, 1920, !dbg !18
  %123 = add i32 %116, 2304, !dbg !18
  %124 = add i32 %116, 2688, !dbg !18
  %125 = add i32 %116, 3072, !dbg !18
  %126 = add i32 %116, 3456, !dbg !18
  %127 = add i32 %116, 3840, !dbg !18
  %128 = add i32 %116, 4224, !dbg !18
  %129 = add i32 %116, 4608, !dbg !18
  %130 = add i32 %117, 384, !dbg !18
  %131 = add i32 %117, 768, !dbg !18
  %132 = add i32 %117, 1152, !dbg !18
  %133 = add i32 %117, 1536, !dbg !18
  %134 = add i32 %117, 1920, !dbg !18
  %135 = add i32 %117, 2304, !dbg !18
  %136 = add i32 %117, 2688, !dbg !18
  %137 = add i32 %117, 3072, !dbg !18
  %138 = add i32 %117, 3456, !dbg !18
  %139 = add i32 %117, 3840, !dbg !18
  %140 = add i32 %117, 4224, !dbg !18
  %141 = add i32 %117, 4608, !dbg !18
  %142 = sext i32 %116 to i64, !dbg !18
  %143 = getelementptr bfloat, ptr addrspace(1) %111, i64 %142, !dbg !18
  %144 = sext i32 %118 to i64, !dbg !18
  %145 = getelementptr bfloat, ptr addrspace(1) %111, i64 %144, !dbg !18
  %146 = sext i32 %119 to i64, !dbg !18
  %147 = getelementptr bfloat, ptr addrspace(1) %111, i64 %146, !dbg !18
  %148 = sext i32 %120 to i64, !dbg !18
  %149 = getelementptr bfloat, ptr addrspace(1) %111, i64 %148, !dbg !18
  %150 = sext i32 %121 to i64, !dbg !18
  %151 = getelementptr bfloat, ptr addrspace(1) %111, i64 %150, !dbg !18
  %152 = sext i32 %122 to i64, !dbg !18
  %153 = getelementptr bfloat, ptr addrspace(1) %111, i64 %152, !dbg !18
  %154 = sext i32 %123 to i64, !dbg !18
  %155 = getelementptr bfloat, ptr addrspace(1) %111, i64 %154, !dbg !18
  %156 = sext i32 %124 to i64, !dbg !18
  %157 = getelementptr bfloat, ptr addrspace(1) %111, i64 %156, !dbg !18
  %158 = sext i32 %125 to i64, !dbg !18
  %159 = getelementptr bfloat, ptr addrspace(1) %111, i64 %158, !dbg !18
  %160 = sext i32 %126 to i64, !dbg !18
  %161 = getelementptr bfloat, ptr addrspace(1) %111, i64 %160, !dbg !18
  %162 = sext i32 %127 to i64, !dbg !18
  %163 = getelementptr bfloat, ptr addrspace(1) %111, i64 %162, !dbg !18
  %164 = sext i32 %128 to i64, !dbg !18
  %165 = getelementptr bfloat, ptr addrspace(1) %111, i64 %164, !dbg !18
  %166 = sext i32 %129 to i64, !dbg !18
  %167 = getelementptr bfloat, ptr addrspace(1) %111, i64 %166, !dbg !18
  %168 = sext i32 %117 to i64, !dbg !18
  %169 = getelementptr bfloat, ptr addrspace(1) %113, i64 %168, !dbg !18
  %170 = sext i32 %130 to i64, !dbg !18
  %171 = getelementptr bfloat, ptr addrspace(1) %113, i64 %170, !dbg !18
  %172 = sext i32 %131 to i64, !dbg !18
  %173 = getelementptr bfloat, ptr addrspace(1) %113, i64 %172, !dbg !18
  %174 = sext i32 %132 to i64, !dbg !18
  %175 = getelementptr bfloat, ptr addrspace(1) %113, i64 %174, !dbg !18
  %176 = sext i32 %133 to i64, !dbg !18
  %177 = getelementptr bfloat, ptr addrspace(1) %113, i64 %176, !dbg !18
  %178 = sext i32 %134 to i64, !dbg !18
  %179 = getelementptr bfloat, ptr addrspace(1) %113, i64 %178, !dbg !18
  %180 = sext i32 %135 to i64, !dbg !18
  %181 = getelementptr bfloat, ptr addrspace(1) %113, i64 %180, !dbg !18
  %182 = sext i32 %136 to i64, !dbg !18
  %183 = getelementptr bfloat, ptr addrspace(1) %113, i64 %182, !dbg !18
  %184 = sext i32 %137 to i64, !dbg !18
  %185 = getelementptr bfloat, ptr addrspace(1) %113, i64 %184, !dbg !18
  %186 = sext i32 %138 to i64, !dbg !18
  %187 = getelementptr bfloat, ptr addrspace(1) %113, i64 %186, !dbg !18
  %188 = sext i32 %139 to i64, !dbg !18
  %189 = getelementptr bfloat, ptr addrspace(1) %113, i64 %188, !dbg !18
  %190 = sext i32 %140 to i64, !dbg !18
  %191 = getelementptr bfloat, ptr addrspace(1) %113, i64 %190, !dbg !18
  %192 = sext i32 %141 to i64, !dbg !18
  %193 = getelementptr bfloat, ptr addrspace(1) %113, i64 %192, !dbg !18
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
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %169, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %171, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %173, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %175, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %86, ptr addrspace(1) %177, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %87, ptr addrspace(1) %179, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %88, ptr addrspace(1) %181, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %89, ptr addrspace(1) %183, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %90, ptr addrspace(1) %185, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %91, ptr addrspace(1) %187, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %92, ptr addrspace(1) %189, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %93, ptr addrspace(1) %191, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %94, ptr addrspace(1) %193, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %95, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %96, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %97, ptr addrspace(1) %143, i32 0, i32 2), !dbg !10
  br label %194, !dbg !9

194:                                              ; preds = %107, %194
  %195 = phi i32 [ 0, %107 ], [ %200, %194 ]
  %.idx = shl nuw nsw i32 %195, 4, !dbg !9
  %196 = getelementptr i8, ptr %34, i32 %.idx, !dbg !9
  store i32 0, ptr %196, align 8, !dbg !9
  %197 = getelementptr inbounds i32, ptr %196, i32 1, !dbg !9
  store i32 0, ptr %197, align 8, !dbg !9
  %198 = getelementptr inbounds i32, ptr %196, i32 2, !dbg !9
  store i32 0, ptr %198, align 8, !dbg !9
  %199 = getelementptr inbounds i32, ptr %196, i32 3, !dbg !9
  store i32 0, ptr %199, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %200 = add nuw nsw i32 %195, 1, !dbg !9
  %exitcond37.not = icmp eq i32 %200, 16, !dbg !9
  br i1 %exitcond37.not, label %201, label %194, !dbg !9

201:                                              ; preds = %194
  %202 = mul nsw i32 %114, 13, !dbg !19
  %203 = mul nsw i32 %115, 13, !dbg !19
  %204 = sext i32 %202 to i64, !dbg !20
  %205 = getelementptr i64, ptr addrspace(1) %1, i64 %204, !dbg !20
  %206 = getelementptr i64, ptr addrspace(1) %16, i64 %204, !dbg !20
  %207 = getelementptr i64, ptr addrspace(1) %17, i64 %204, !dbg !20
  %208 = getelementptr i64, ptr addrspace(1) %18, i64 %204, !dbg !20
  %209 = getelementptr i64, ptr addrspace(1) %19, i64 %204, !dbg !20
  %210 = getelementptr i64, ptr addrspace(1) %20, i64 %204, !dbg !20
  %211 = getelementptr i64, ptr addrspace(1) %21, i64 %204, !dbg !20
  %212 = getelementptr i64, ptr addrspace(1) %22, i64 %204, !dbg !20
  %213 = getelementptr i64, ptr addrspace(1) %23, i64 %204, !dbg !20
  %214 = getelementptr i64, ptr addrspace(1) %24, i64 %204, !dbg !20
  %215 = getelementptr i64, ptr addrspace(1) %25, i64 %204, !dbg !20
  %216 = getelementptr i64, ptr addrspace(1) %26, i64 %204, !dbg !20
  %217 = getelementptr i64, ptr addrspace(1) %27, i64 %204, !dbg !20
  %218 = sext i32 %203 to i64, !dbg !20
  %219 = getelementptr i64, ptr addrspace(1) %1, i64 %218, !dbg !20
  %220 = getelementptr i64, ptr addrspace(1) %16, i64 %218, !dbg !20
  %221 = getelementptr i64, ptr addrspace(1) %17, i64 %218, !dbg !20
  %222 = getelementptr i64, ptr addrspace(1) %18, i64 %218, !dbg !20
  %223 = getelementptr i64, ptr addrspace(1) %19, i64 %218, !dbg !20
  %224 = getelementptr i64, ptr addrspace(1) %20, i64 %218, !dbg !20
  %225 = getelementptr i64, ptr addrspace(1) %21, i64 %218, !dbg !20
  %226 = getelementptr i64, ptr addrspace(1) %22, i64 %218, !dbg !20
  %227 = getelementptr i64, ptr addrspace(1) %23, i64 %218, !dbg !20
  %228 = getelementptr i64, ptr addrspace(1) %24, i64 %218, !dbg !20
  %229 = getelementptr i64, ptr addrspace(1) %25, i64 %218, !dbg !20
  %230 = getelementptr i64, ptr addrspace(1) %26, i64 %218, !dbg !20
  %231 = getelementptr i64, ptr addrspace(1) %27, i64 %218, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %206, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %207, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %208, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %209, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %210, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %211, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %212, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %213, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %214, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %215, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %216, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %217, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %219, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %220, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %221, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %222, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %223, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %224, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %225, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %226, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %227, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %228, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %229, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %230, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %231, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %205, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %232 = load i64, ptr %34, align 8, !dbg !9
  %233 = load i64, ptr %35, align 8, !dbg !9
  %234 = load i64, ptr %50, align 8, !dbg !9
  %235 = load i64, ptr %51, align 8, !dbg !9
  %236 = sitofp i64 %232 to float, !dbg !21
  %237 = sitofp i64 %233 to float, !dbg !21
  %238 = sitofp i64 %234 to float, !dbg !21
  %239 = sitofp i64 %235 to float, !dbg !21
  %240 = load bfloat, ptr %66, align 2, !dbg !10
  %241 = fpext bfloat %240 to float, !dbg !10
  %242 = load bfloat, ptr %67, align 2, !dbg !10
  %243 = fpext bfloat %242 to float, !dbg !10
  %244 = load bfloat, ptr %82, align 2, !dbg !10
  %245 = fpext bfloat %244 to float, !dbg !10
  %246 = load bfloat, ptr %83, align 2, !dbg !10
  %247 = fpext bfloat %246 to float, !dbg !10
  %248 = fmul float %236, %241, !dbg !22
  %249 = fmul float %237, %243, !dbg !22
  %250 = fmul float %238, %245, !dbg !22
  %251 = fmul float %239, %247, !dbg !22
  %252 = select i1 %102, float %250, float 0.000000e+00, !dbg !23
  %253 = select i1 %102, float %251, float 0.000000e+00, !dbg !23
  br label %254, !dbg !24

254:                                              ; preds = %201, %254
  %.pn625 = phi float [ %253, %201 ], [ %296, %254 ]
  %.pn824 = phi float [ %252, %201 ], [ %295, %254 ]
  %.pn1023 = phi float [ %249, %201 ], [ %294, %254 ]
  %.pn1222 = phi float [ %248, %201 ], [ %293, %254 ]
  %255 = phi i32 [ 1, %201 ], [ %297, %254 ]
  %256 = shl nuw nsw i32 %255, 1, !dbg !7
  %257 = icmp ne i32 %255, 7, !dbg !29
  %258 = icmp ult i32 %255, 6, !dbg !29
  %259 = and i1 %102, %257, !dbg !30
  %260 = and i1 %102, %258, !dbg !30
  %261 = getelementptr i64, ptr %34, i32 %256, !dbg !9
  %262 = load i64, ptr %261, align 8, !dbg !9
  %263 = getelementptr i8, ptr %261, i32 8, !dbg !9
  %264 = load i64, ptr %263, align 8, !dbg !9
  %265 = getelementptr i8, ptr %261, i32 128, !dbg !9
  %266 = load i64, ptr %265, align 8, !dbg !9
  %267 = getelementptr i8, ptr %261, i32 136, !dbg !9
  %268 = load i64, ptr %267, align 8, !dbg !9
  %269 = sitofp i64 %262 to float, !dbg !21
  %270 = sitofp i64 %264 to float, !dbg !21
  %271 = sitofp i64 %266 to float, !dbg !21
  %272 = sitofp i64 %268 to float, !dbg !21
  %273 = getelementptr bfloat, ptr %66, i32 %256, !dbg !10
  %274 = load bfloat, ptr %273, align 2, !dbg !10
  %275 = fpext bfloat %274 to float, !dbg !10
  %276 = getelementptr i8, ptr %273, i32 2, !dbg !10
  %277 = load bfloat, ptr %276, align 2, !dbg !10
  %278 = fpext bfloat %277 to float, !dbg !10
  %279 = getelementptr i8, ptr %273, i32 32, !dbg !10
  %280 = load bfloat, ptr %279, align 2, !dbg !10
  %281 = fpext bfloat %280 to float, !dbg !10
  %282 = getelementptr i8, ptr %273, i32 34, !dbg !10
  %283 = load bfloat, ptr %282, align 2, !dbg !10
  %284 = fpext bfloat %283 to float, !dbg !10
  %285 = fmul float %269, %275, !dbg !22
  %286 = fmul float %270, %278, !dbg !22
  %287 = fmul float %271, %281, !dbg !22
  %288 = fmul float %272, %284, !dbg !22
  %289 = select i1 %257, float %285, float 0.000000e+00, !dbg !23
  %290 = select i1 %258, float %286, float 0.000000e+00, !dbg !23
  %291 = select i1 %259, float %287, float 0.000000e+00, !dbg !23
  %292 = select i1 %260, float %288, float 0.000000e+00, !dbg !23
  %293 = fadd float %.pn1222, %289, !dbg !31
  %294 = fadd float %.pn1023, %290, !dbg !31
  %295 = fadd float %.pn824, %291, !dbg !31
  %296 = fadd float %.pn625, %292, !dbg !31
  %297 = add nuw nsw i32 %255, 1, !dbg !24
  %exitcond38.not = icmp eq i32 %297, 8, !dbg !24
  br i1 %exitcond38.not, label %298, label %254, !dbg !24

298:                                              ; preds = %254
  %299 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %300 = select i1 %102, float %238, float 0.000000e+00, !dbg !32
  %301 = select i1 %102, float %239, float 0.000000e+00, !dbg !32
  br label %302, !dbg !33

302:                                              ; preds = %298, %302
  %.pn1429 = phi float [ %301, %298 ], [ %327, %302 ]
  %.pn1628 = phi float [ %300, %298 ], [ %326, %302 ]
  %.pn1827 = phi float [ %237, %298 ], [ %325, %302 ]
  %.pn2026 = phi float [ %236, %298 ], [ %324, %302 ]
  %303 = phi i32 [ 1, %298 ], [ %328, %302 ]
  %304 = icmp ne i32 %303, 7, !dbg !29
  %305 = icmp ult i32 %303, 6, !dbg !29
  %306 = and i1 %102, %304, !dbg !30
  %307 = and i1 %102, %305, !dbg !30
  %.idx43 = shl i32 %303, 4, !dbg !9
  %308 = getelementptr i8, ptr %34, i32 %.idx43, !dbg !9
  %309 = load i64, ptr %308, align 8, !dbg !9
  %310 = getelementptr i8, ptr %308, i32 8, !dbg !9
  %311 = load i64, ptr %310, align 8, !dbg !9
  %312 = getelementptr i8, ptr %308, i32 128, !dbg !9
  %313 = load i64, ptr %312, align 8, !dbg !9
  %314 = getelementptr i8, ptr %308, i32 136, !dbg !9
  %315 = load i64, ptr %314, align 8, !dbg !9
  %316 = sitofp i64 %309 to float, !dbg !21
  %317 = sitofp i64 %311 to float, !dbg !21
  %318 = sitofp i64 %313 to float, !dbg !21
  %319 = sitofp i64 %315 to float, !dbg !21
  %320 = select i1 %304, float %316, float 0.000000e+00, !dbg !32
  %321 = select i1 %305, float %317, float 0.000000e+00, !dbg !32
  %322 = select i1 %306, float %318, float 0.000000e+00, !dbg !32
  %323 = select i1 %307, float %319, float 0.000000e+00, !dbg !32
  %324 = fadd float %.pn2026, %320, !dbg !35
  %325 = fadd float %.pn1827, %321, !dbg !35
  %326 = fadd float %.pn1628, %322, !dbg !35
  %327 = fadd float %.pn1429, %323, !dbg !35
  %328 = add nuw nsw i32 %303, 1, !dbg !33
  %exitcond39.not = icmp eq i32 %328, 8, !dbg !33
  br i1 %exitcond39.not, label %329, label %302, !dbg !33

329:                                              ; preds = %302
  br i1 %28, label %330, label %.critedge, !dbg !8

330:                                              ; preds = %329
  %331 = fadd float %295, %296, !dbg !31
  %332 = fadd float %293, %294, !dbg !31
  %333 = sext i32 %99 to i64, !dbg !36
  %334 = getelementptr float, ptr addrspace(1) %2, i64 %333, !dbg !36
  %335 = fadd float %326, %327, !dbg !35
  %336 = fadd float %324, %325, !dbg !35
  store float %332, ptr %33, align 4, !dbg !8
  %337 = getelementptr inbounds i8, ptr %33, i32 4, !dbg !8
  store float %331, ptr %337, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %334, ptr nonnull %33, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %338 = getelementptr float, ptr addrspace(1) %3, i64 %333, !dbg !37
  store float %336, ptr %33, align 4, !dbg !38
  store float %335, ptr %337, align 4, !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %338, ptr nonnull %33, i32 0, i32 8), !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  br label %.critedge, !dbg !38

.critedge:                                        ; preds = %329, %29, %330
  %339 = add i32 %30, %9
  %340 = icmp slt i32 %339, %11
  br i1 %340, label %29, label %._crit_edge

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
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-complete/denseOnly")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 5, type: !5, scopeLine: 5, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 7, column: 18, scope: !4)
!8 = !DILocation(line: 17, column: 25, scope: !4)
!9 = !DILocation(line: 10, column: 34, scope: !4)
!10 = !DILocation(line: 9, column: 47, scope: !4)
!11 = !DILocation(line: 6, column: 25, scope: !4)
!12 = !DILocation(line: 6, column: 27, scope: !4)
!13 = !DILocation(line: 8, column: 20, scope: !4)
!14 = !DILocation(line: 9, column: 20, scope: !4)
!15 = !DILocation(line: 9, column: 16, scope: !4)
!16 = !DILocation(line: 9, column: 42, scope: !4)
!17 = !DILocation(line: 9, column: 37, scope: !4)
!18 = !DILocation(line: 9, column: 30, scope: !4)
!19 = !DILocation(line: 10, column: 24, scope: !4)
!20 = !DILocation(line: 10, column: 21, scope: !4)
!21 = !DILocation(line: 10, column: 80, scope: !4)
!22 = !DILocation(line: 11, column: 29, scope: !4)
!23 = !DILocation(line: 11, column: 31, scope: !4)
!24 = !DILocation(line: 296, column: 36, scope: !25, inlinedAt: !27)
!25 = distinct !DILexicalBlockFile(scope: !4, file: !26, discriminator: 0)
!26 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/builds/denseOnly/site/triton/language")
!27 = !DILocation(line: 11, column: 35, scope: !28)
!28 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!29 = !DILocation(line: 8, column: 12, scope: !4)
!30 = !DILocation(line: 8, column: 16, scope: !4)
!31 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !24)
!32 = !DILocation(line: 12, column: 29, scope: !4)
!33 = !DILocation(line: 296, column: 36, scope: !25, inlinedAt: !34)
!34 = !DILocation(line: 12, column: 33, scope: !28)
!35 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !33)
!36 = !DILocation(line: 17, column: 21, scope: !4)
!37 = !DILocation(line: 18, column: 21, scope: !4)
!38 = !DILocation(line: 18, column: 25, scope: !4)
!39 = !DILocation(line: 13, column: 4, scope: !4)
