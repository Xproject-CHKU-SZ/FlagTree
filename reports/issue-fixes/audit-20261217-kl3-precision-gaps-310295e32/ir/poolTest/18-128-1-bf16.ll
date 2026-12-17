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
  %31 = getelementptr i8, ptr addrspace(1) %1, i64 128
  %32 = getelementptr i8, ptr addrspace(1) %1, i64 136
  %33 = icmp slt i32 %12, 64
  br label %34

34:                                               ; preds = %.lr.ph, %.critedge
  %35 = phi i32 [ %8, %.lr.ph ], [ %388, %.critedge ]
  %36 = sdiv i32 %35, %6
  %37 = sdiv i32 %36, %5
  %38 = alloca [16 x float], align 4, !dbg !8
  %39 = alloca [64 x i64], align 8, !dbg !9
  %40 = getelementptr inbounds i8, ptr %39, i32 8, !dbg !9
  %41 = getelementptr inbounds i8, ptr %39, i32 16, !dbg !9
  %42 = getelementptr inbounds i8, ptr %39, i32 24, !dbg !9
  %43 = getelementptr inbounds i8, ptr %39, i32 32, !dbg !9
  %44 = getelementptr inbounds i8, ptr %39, i32 40, !dbg !9
  %45 = getelementptr inbounds i8, ptr %39, i32 48, !dbg !9
  %46 = getelementptr inbounds i8, ptr %39, i32 56, !dbg !9
  %47 = getelementptr inbounds i8, ptr %39, i32 64, !dbg !9
  %48 = getelementptr inbounds i8, ptr %39, i32 72, !dbg !9
  %49 = getelementptr inbounds i8, ptr %39, i32 80, !dbg !9
  %50 = getelementptr inbounds i8, ptr %39, i32 88, !dbg !9
  %51 = getelementptr inbounds i8, ptr %39, i32 96, !dbg !9
  %52 = getelementptr inbounds i8, ptr %39, i32 104, !dbg !9
  %53 = getelementptr inbounds i8, ptr %39, i32 112, !dbg !9
  %54 = getelementptr inbounds i8, ptr %39, i32 120, !dbg !9
  %55 = getelementptr inbounds i8, ptr %39, i32 128, !dbg !9
  %56 = getelementptr inbounds i8, ptr %39, i32 136, !dbg !9
  %57 = getelementptr inbounds i8, ptr %39, i32 256, !dbg !9
  %58 = getelementptr inbounds i8, ptr %39, i32 264, !dbg !9
  %59 = getelementptr inbounds i8, ptr %39, i32 272, !dbg !9
  %60 = getelementptr inbounds i8, ptr %39, i32 280, !dbg !9
  %61 = getelementptr inbounds i8, ptr %39, i32 288, !dbg !9
  %62 = getelementptr inbounds i8, ptr %39, i32 296, !dbg !9
  %63 = getelementptr inbounds i8, ptr %39, i32 304, !dbg !9
  %64 = getelementptr inbounds i8, ptr %39, i32 312, !dbg !9
  %65 = getelementptr inbounds i8, ptr %39, i32 320, !dbg !9
  %66 = getelementptr inbounds i8, ptr %39, i32 328, !dbg !9
  %67 = getelementptr inbounds i8, ptr %39, i32 336, !dbg !9
  %68 = getelementptr inbounds i8, ptr %39, i32 344, !dbg !9
  %69 = getelementptr inbounds i8, ptr %39, i32 352, !dbg !9
  %70 = getelementptr inbounds i8, ptr %39, i32 360, !dbg !9
  %71 = getelementptr inbounds i8, ptr %39, i32 368, !dbg !9
  %72 = getelementptr inbounds i8, ptr %39, i32 376, !dbg !9
  %73 = getelementptr inbounds i8, ptr %39, i32 384, !dbg !9
  %74 = getelementptr inbounds i8, ptr %39, i32 392, !dbg !9
  %75 = alloca [64 x bfloat], align 2, !dbg !10
  %76 = getelementptr inbounds i8, ptr %75, i32 2, !dbg !10
  %77 = getelementptr inbounds i8, ptr %75, i32 4, !dbg !10
  %78 = getelementptr inbounds i8, ptr %75, i32 6, !dbg !10
  %79 = getelementptr inbounds i8, ptr %75, i32 8, !dbg !10
  %80 = getelementptr inbounds i8, ptr %75, i32 10, !dbg !10
  %81 = getelementptr inbounds i8, ptr %75, i32 12, !dbg !10
  %82 = getelementptr inbounds i8, ptr %75, i32 14, !dbg !10
  %83 = getelementptr inbounds i8, ptr %75, i32 16, !dbg !10
  %84 = getelementptr inbounds i8, ptr %75, i32 18, !dbg !10
  %85 = getelementptr inbounds i8, ptr %75, i32 20, !dbg !10
  %86 = getelementptr inbounds i8, ptr %75, i32 22, !dbg !10
  %87 = getelementptr inbounds i8, ptr %75, i32 24, !dbg !10
  %88 = getelementptr inbounds i8, ptr %75, i32 26, !dbg !10
  %89 = getelementptr inbounds i8, ptr %75, i32 28, !dbg !10
  %90 = getelementptr inbounds i8, ptr %75, i32 30, !dbg !10
  %91 = getelementptr inbounds i8, ptr %75, i32 32, !dbg !10
  %92 = getelementptr inbounds i8, ptr %75, i32 34, !dbg !10
  %93 = getelementptr inbounds i8, ptr %75, i32 64, !dbg !10
  %94 = getelementptr inbounds i8, ptr %75, i32 66, !dbg !10
  %95 = getelementptr inbounds i8, ptr %75, i32 68, !dbg !10
  %96 = getelementptr inbounds i8, ptr %75, i32 70, !dbg !10
  %97 = getelementptr inbounds i8, ptr %75, i32 72, !dbg !10
  %98 = getelementptr inbounds i8, ptr %75, i32 74, !dbg !10
  %99 = getelementptr inbounds i8, ptr %75, i32 76, !dbg !10
  %100 = getelementptr inbounds i8, ptr %75, i32 78, !dbg !10
  %101 = getelementptr inbounds i8, ptr %75, i32 80, !dbg !10
  %102 = getelementptr inbounds i8, ptr %75, i32 82, !dbg !10
  %103 = getelementptr inbounds i8, ptr %75, i32 84, !dbg !10
  %104 = getelementptr inbounds i8, ptr %75, i32 86, !dbg !10
  %105 = getelementptr inbounds i8, ptr %75, i32 88, !dbg !10
  %106 = getelementptr inbounds i8, ptr %75, i32 90, !dbg !10
  %107 = getelementptr inbounds i8, ptr %75, i32 92, !dbg !10
  %108 = getelementptr inbounds i8, ptr %75, i32 94, !dbg !10
  %109 = getelementptr inbounds i8, ptr %75, i32 96, !dbg !10
  %110 = getelementptr inbounds i8, ptr %75, i32 98, !dbg !10
  %111 = shl i32 %37, 7, !dbg !11
  %112 = add i32 %111, %14, !dbg !12
  %113 = add i32 %111, %15, !dbg !12
  %114 = icmp slt i32 %112, 6144, !dbg !13
  %115 = icmp slt i32 %113, 6144, !dbg !13
  br i1 %114, label %.preheader, label %.critedge

.preheader:                                       ; preds = %34, %.preheader
  %116 = phi i32 [ %119, %.preheader ], [ 0, %34 ]
  %.idx22 = shl nuw nsw i32 %116, 2, !dbg !10
  %117 = getelementptr i8, ptr %75, i32 %.idx22, !dbg !10
  store bfloat 0xR0000, ptr %117, align 2, !dbg !10
  %118 = getelementptr i8, ptr %117, i32 2, !dbg !10
  store bfloat 0xR0000, ptr %118, align 2, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %119 = add nuw nsw i32 %116, 1, !dbg !10
  %exitcond.not = icmp eq i32 %119, 32, !dbg !10
  br i1 %exitcond.not, label %120, label %.preheader, !dbg !10

120:                                              ; preds = %.preheader
  %121 = srem i32 %112, 384, !dbg !14
  %122 = srem i32 %113, 384, !dbg !14
  %123 = sext i32 %121 to i64, !dbg !15
  %124 = getelementptr bfloat, ptr addrspace(1) %0, i64 %123, !dbg !15
  %125 = sext i32 %122 to i64, !dbg !15
  %126 = getelementptr bfloat, ptr addrspace(1) %0, i64 %125, !dbg !15
  %127 = sdiv i32 %112, 384, !dbg !16
  %128 = sdiv i32 %113, 384, !dbg !16
  %129 = mul i32 %127, 6912, !dbg !17
  %130 = mul i32 %128, 6912, !dbg !17
  %131 = add i32 %129, 384, !dbg !18
  %132 = add i32 %129, 768, !dbg !18
  %133 = add i32 %129, 1152, !dbg !18
  %134 = add i32 %129, 1536, !dbg !18
  %135 = add i32 %129, 1920, !dbg !18
  %136 = add i32 %129, 2304, !dbg !18
  %137 = add i32 %129, 2688, !dbg !18
  %138 = add i32 %129, 3072, !dbg !18
  %139 = add i32 %129, 3456, !dbg !18
  %140 = add i32 %129, 3840, !dbg !18
  %141 = add i32 %129, 4224, !dbg !18
  %142 = add i32 %129, 4608, !dbg !18
  %143 = add i32 %129, 4992, !dbg !18
  %144 = add i32 %129, 5376, !dbg !18
  %145 = add i32 %129, 5760, !dbg !18
  %146 = add i32 %129, 6144, !dbg !18
  %147 = add i32 %129, 6528, !dbg !18
  %148 = add i32 %130, 384, !dbg !18
  %149 = add i32 %130, 768, !dbg !18
  %150 = add i32 %130, 1152, !dbg !18
  %151 = add i32 %130, 1536, !dbg !18
  %152 = add i32 %130, 1920, !dbg !18
  %153 = add i32 %130, 2304, !dbg !18
  %154 = add i32 %130, 2688, !dbg !18
  %155 = add i32 %130, 3072, !dbg !18
  %156 = add i32 %130, 3456, !dbg !18
  %157 = add i32 %130, 3840, !dbg !18
  %158 = add i32 %130, 4224, !dbg !18
  %159 = add i32 %130, 4608, !dbg !18
  %160 = add i32 %130, 4992, !dbg !18
  %161 = add i32 %130, 5376, !dbg !18
  %162 = add i32 %130, 5760, !dbg !18
  %163 = add i32 %130, 6144, !dbg !18
  %164 = add i32 %130, 6528, !dbg !18
  %165 = sext i32 %129 to i64, !dbg !18
  %166 = getelementptr bfloat, ptr addrspace(1) %124, i64 %165, !dbg !18
  %167 = sext i32 %131 to i64, !dbg !18
  %168 = getelementptr bfloat, ptr addrspace(1) %124, i64 %167, !dbg !18
  %169 = sext i32 %132 to i64, !dbg !18
  %170 = getelementptr bfloat, ptr addrspace(1) %124, i64 %169, !dbg !18
  %171 = sext i32 %133 to i64, !dbg !18
  %172 = getelementptr bfloat, ptr addrspace(1) %124, i64 %171, !dbg !18
  %173 = sext i32 %134 to i64, !dbg !18
  %174 = getelementptr bfloat, ptr addrspace(1) %124, i64 %173, !dbg !18
  %175 = sext i32 %135 to i64, !dbg !18
  %176 = getelementptr bfloat, ptr addrspace(1) %124, i64 %175, !dbg !18
  %177 = sext i32 %136 to i64, !dbg !18
  %178 = getelementptr bfloat, ptr addrspace(1) %124, i64 %177, !dbg !18
  %179 = sext i32 %137 to i64, !dbg !18
  %180 = getelementptr bfloat, ptr addrspace(1) %124, i64 %179, !dbg !18
  %181 = sext i32 %138 to i64, !dbg !18
  %182 = getelementptr bfloat, ptr addrspace(1) %124, i64 %181, !dbg !18
  %183 = sext i32 %139 to i64, !dbg !18
  %184 = getelementptr bfloat, ptr addrspace(1) %124, i64 %183, !dbg !18
  %185 = sext i32 %140 to i64, !dbg !18
  %186 = getelementptr bfloat, ptr addrspace(1) %124, i64 %185, !dbg !18
  %187 = sext i32 %141 to i64, !dbg !18
  %188 = getelementptr bfloat, ptr addrspace(1) %124, i64 %187, !dbg !18
  %189 = sext i32 %142 to i64, !dbg !18
  %190 = getelementptr bfloat, ptr addrspace(1) %124, i64 %189, !dbg !18
  %191 = sext i32 %143 to i64, !dbg !18
  %192 = getelementptr bfloat, ptr addrspace(1) %124, i64 %191, !dbg !18
  %193 = sext i32 %144 to i64, !dbg !18
  %194 = getelementptr bfloat, ptr addrspace(1) %124, i64 %193, !dbg !18
  %195 = sext i32 %145 to i64, !dbg !18
  %196 = getelementptr bfloat, ptr addrspace(1) %124, i64 %195, !dbg !18
  %197 = sext i32 %146 to i64, !dbg !18
  %198 = getelementptr bfloat, ptr addrspace(1) %124, i64 %197, !dbg !18
  %199 = sext i32 %147 to i64, !dbg !18
  %200 = getelementptr bfloat, ptr addrspace(1) %124, i64 %199, !dbg !18
  %201 = sext i32 %130 to i64, !dbg !18
  %202 = getelementptr bfloat, ptr addrspace(1) %126, i64 %201, !dbg !18
  %203 = sext i32 %148 to i64, !dbg !18
  %204 = getelementptr bfloat, ptr addrspace(1) %126, i64 %203, !dbg !18
  %205 = sext i32 %149 to i64, !dbg !18
  %206 = getelementptr bfloat, ptr addrspace(1) %126, i64 %205, !dbg !18
  %207 = sext i32 %150 to i64, !dbg !18
  %208 = getelementptr bfloat, ptr addrspace(1) %126, i64 %207, !dbg !18
  %209 = sext i32 %151 to i64, !dbg !18
  %210 = getelementptr bfloat, ptr addrspace(1) %126, i64 %209, !dbg !18
  %211 = sext i32 %152 to i64, !dbg !18
  %212 = getelementptr bfloat, ptr addrspace(1) %126, i64 %211, !dbg !18
  %213 = sext i32 %153 to i64, !dbg !18
  %214 = getelementptr bfloat, ptr addrspace(1) %126, i64 %213, !dbg !18
  %215 = sext i32 %154 to i64, !dbg !18
  %216 = getelementptr bfloat, ptr addrspace(1) %126, i64 %215, !dbg !18
  %217 = sext i32 %155 to i64, !dbg !18
  %218 = getelementptr bfloat, ptr addrspace(1) %126, i64 %217, !dbg !18
  %219 = sext i32 %156 to i64, !dbg !18
  %220 = getelementptr bfloat, ptr addrspace(1) %126, i64 %219, !dbg !18
  %221 = sext i32 %157 to i64, !dbg !18
  %222 = getelementptr bfloat, ptr addrspace(1) %126, i64 %221, !dbg !18
  %223 = sext i32 %158 to i64, !dbg !18
  %224 = getelementptr bfloat, ptr addrspace(1) %126, i64 %223, !dbg !18
  %225 = sext i32 %159 to i64, !dbg !18
  %226 = getelementptr bfloat, ptr addrspace(1) %126, i64 %225, !dbg !18
  %227 = sext i32 %160 to i64, !dbg !18
  %228 = getelementptr bfloat, ptr addrspace(1) %126, i64 %227, !dbg !18
  %229 = sext i32 %161 to i64, !dbg !18
  %230 = getelementptr bfloat, ptr addrspace(1) %126, i64 %229, !dbg !18
  %231 = sext i32 %162 to i64, !dbg !18
  %232 = getelementptr bfloat, ptr addrspace(1) %126, i64 %231, !dbg !18
  %233 = sext i32 %163 to i64, !dbg !18
  %234 = getelementptr bfloat, ptr addrspace(1) %126, i64 %233, !dbg !18
  %235 = sext i32 %164 to i64, !dbg !18
  %236 = getelementptr bfloat, ptr addrspace(1) %126, i64 %235, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %166, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %168, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %170, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %172, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %174, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %176, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %178, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %180, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %182, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %184, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %186, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %86, ptr addrspace(1) %188, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %87, ptr addrspace(1) %190, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %88, ptr addrspace(1) %192, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %89, ptr addrspace(1) %194, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %90, ptr addrspace(1) %196, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %91, ptr addrspace(1) %198, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %92, ptr addrspace(1) %200, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %93, ptr addrspace(1) %202, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %94, ptr addrspace(1) %204, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %95, ptr addrspace(1) %206, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %96, ptr addrspace(1) %208, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %97, ptr addrspace(1) %210, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %98, ptr addrspace(1) %212, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %99, ptr addrspace(1) %214, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %100, ptr addrspace(1) %216, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %101, ptr addrspace(1) %218, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %102, ptr addrspace(1) %220, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %103, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %104, ptr addrspace(1) %224, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %105, ptr addrspace(1) %226, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %106, ptr addrspace(1) %228, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %107, ptr addrspace(1) %230, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %108, ptr addrspace(1) %232, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %109, ptr addrspace(1) %234, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %110, ptr addrspace(1) %236, i32 0, i32 2), !dbg !10
  br label %237, !dbg !9

237:                                              ; preds = %120, %237
  %238 = phi i32 [ 0, %120 ], [ %243, %237 ]
  %.idx21 = shl nuw nsw i32 %238, 4, !dbg !9
  %239 = getelementptr i8, ptr %39, i32 %.idx21, !dbg !9
  store i32 0, ptr %239, align 8, !dbg !9
  %240 = getelementptr inbounds i32, ptr %239, i32 1, !dbg !9
  store i32 0, ptr %240, align 8, !dbg !9
  %241 = getelementptr inbounds i32, ptr %239, i32 2, !dbg !9
  store i32 0, ptr %241, align 8, !dbg !9
  %242 = getelementptr inbounds i32, ptr %239, i32 3, !dbg !9
  store i32 0, ptr %242, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %243 = add nuw nsw i32 %238, 1, !dbg !9
  %exitcond38.not = icmp eq i32 %243, 32, !dbg !9
  br i1 %exitcond38.not, label %244, label %237, !dbg !9

244:                                              ; preds = %237
  %245 = mul nsw i32 %127, 18, !dbg !19
  %246 = mul nsw i32 %128, 18, !dbg !19
  %247 = sext i32 %245 to i64, !dbg !20
  %248 = getelementptr i64, ptr addrspace(1) %1, i64 %247, !dbg !20
  %249 = getelementptr i64, ptr addrspace(1) %16, i64 %247, !dbg !20
  %250 = getelementptr i64, ptr addrspace(1) %17, i64 %247, !dbg !20
  %251 = getelementptr i64, ptr addrspace(1) %18, i64 %247, !dbg !20
  %252 = getelementptr i64, ptr addrspace(1) %19, i64 %247, !dbg !20
  %253 = getelementptr i64, ptr addrspace(1) %20, i64 %247, !dbg !20
  %254 = getelementptr i64, ptr addrspace(1) %21, i64 %247, !dbg !20
  %255 = getelementptr i64, ptr addrspace(1) %22, i64 %247, !dbg !20
  %256 = getelementptr i64, ptr addrspace(1) %23, i64 %247, !dbg !20
  %257 = getelementptr i64, ptr addrspace(1) %24, i64 %247, !dbg !20
  %258 = getelementptr i64, ptr addrspace(1) %25, i64 %247, !dbg !20
  %259 = getelementptr i64, ptr addrspace(1) %26, i64 %247, !dbg !20
  %260 = getelementptr i64, ptr addrspace(1) %27, i64 %247, !dbg !20
  %261 = getelementptr i64, ptr addrspace(1) %28, i64 %247, !dbg !20
  %262 = getelementptr i64, ptr addrspace(1) %29, i64 %247, !dbg !20
  %263 = getelementptr i64, ptr addrspace(1) %30, i64 %247, !dbg !20
  %264 = getelementptr i64, ptr addrspace(1) %31, i64 %247, !dbg !20
  %265 = getelementptr i64, ptr addrspace(1) %32, i64 %247, !dbg !20
  %266 = sext i32 %246 to i64, !dbg !20
  %267 = getelementptr i64, ptr addrspace(1) %1, i64 %266, !dbg !20
  %268 = getelementptr i64, ptr addrspace(1) %16, i64 %266, !dbg !20
  %269 = getelementptr i64, ptr addrspace(1) %17, i64 %266, !dbg !20
  %270 = getelementptr i64, ptr addrspace(1) %18, i64 %266, !dbg !20
  %271 = getelementptr i64, ptr addrspace(1) %19, i64 %266, !dbg !20
  %272 = getelementptr i64, ptr addrspace(1) %20, i64 %266, !dbg !20
  %273 = getelementptr i64, ptr addrspace(1) %21, i64 %266, !dbg !20
  %274 = getelementptr i64, ptr addrspace(1) %22, i64 %266, !dbg !20
  %275 = getelementptr i64, ptr addrspace(1) %23, i64 %266, !dbg !20
  %276 = getelementptr i64, ptr addrspace(1) %24, i64 %266, !dbg !20
  %277 = getelementptr i64, ptr addrspace(1) %25, i64 %266, !dbg !20
  %278 = getelementptr i64, ptr addrspace(1) %26, i64 %266, !dbg !20
  %279 = getelementptr i64, ptr addrspace(1) %27, i64 %266, !dbg !20
  %280 = getelementptr i64, ptr addrspace(1) %28, i64 %266, !dbg !20
  %281 = getelementptr i64, ptr addrspace(1) %29, i64 %266, !dbg !20
  %282 = getelementptr i64, ptr addrspace(1) %30, i64 %266, !dbg !20
  %283 = getelementptr i64, ptr addrspace(1) %31, i64 %266, !dbg !20
  %284 = getelementptr i64, ptr addrspace(1) %32, i64 %266, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %248, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %249, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %250, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %251, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %252, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %253, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %254, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %255, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %256, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %257, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %258, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %259, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %260, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %261, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %262, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %263, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %264, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %265, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %267, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %268, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %269, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %270, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %271, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %272, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %273, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %274, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %275, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %276, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %277, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %278, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %279, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %280, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %281, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %282, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %283, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %284, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %285 = load i64, ptr %39, align 8, !dbg !9
  %286 = load i64, ptr %40, align 8, !dbg !9
  %287 = load i64, ptr %57, align 8, !dbg !9
  %288 = load i64, ptr %58, align 8, !dbg !9
  %289 = sitofp i64 %285 to float, !dbg !21
  %290 = sitofp i64 %286 to float, !dbg !21
  %291 = sitofp i64 %287 to float, !dbg !21
  %292 = sitofp i64 %288 to float, !dbg !21
  %293 = load bfloat, ptr %75, align 2, !dbg !10
  %294 = fpext bfloat %293 to float, !dbg !10
  %295 = load bfloat, ptr %76, align 2, !dbg !10
  %296 = fpext bfloat %295 to float, !dbg !10
  %297 = load bfloat, ptr %93, align 2, !dbg !10
  %298 = fpext bfloat %297 to float, !dbg !10
  %299 = load bfloat, ptr %94, align 2, !dbg !10
  %300 = fpext bfloat %299 to float, !dbg !10
  %301 = fmul float %289, %294, !dbg !22
  %302 = fmul float %290, %296, !dbg !22
  %303 = fmul float %291, %298, !dbg !22
  %304 = fmul float %292, %300, !dbg !22
  %305 = select i1 %115, float %303, float 0.000000e+00, !dbg !23
  %306 = select i1 %115, float %304, float 0.000000e+00, !dbg !23
  br label %307, !dbg !24

307:                                              ; preds = %244, %307
  %.pn626 = phi float [ %306, %244 ], [ %347, %307 ]
  %.pn825 = phi float [ %305, %244 ], [ %346, %307 ]
  %.pn1024 = phi float [ %302, %244 ], [ %345, %307 ]
  %.pn1223 = phi float [ %301, %244 ], [ %344, %307 ]
  %308 = phi i32 [ 1, %244 ], [ %348, %307 ]
  %309 = shl nuw nsw i32 %308, 1, !dbg !7
  %310 = icmp ult i32 %308, 9, !dbg !29
  %311 = and i1 %115, %310, !dbg !30
  %312 = getelementptr i64, ptr %39, i32 %309, !dbg !9
  %313 = load i64, ptr %312, align 8, !dbg !9
  %314 = getelementptr i8, ptr %312, i32 8, !dbg !9
  %315 = load i64, ptr %314, align 8, !dbg !9
  %316 = getelementptr i8, ptr %312, i32 256, !dbg !9
  %317 = load i64, ptr %316, align 8, !dbg !9
  %318 = getelementptr i8, ptr %312, i32 264, !dbg !9
  %319 = load i64, ptr %318, align 8, !dbg !9
  %320 = sitofp i64 %313 to float, !dbg !21
  %321 = sitofp i64 %315 to float, !dbg !21
  %322 = sitofp i64 %317 to float, !dbg !21
  %323 = sitofp i64 %319 to float, !dbg !21
  %324 = getelementptr bfloat, ptr %75, i32 %309, !dbg !10
  %325 = load bfloat, ptr %324, align 2, !dbg !10
  %326 = fpext bfloat %325 to float, !dbg !10
  %327 = getelementptr i8, ptr %324, i32 2, !dbg !10
  %328 = load bfloat, ptr %327, align 2, !dbg !10
  %329 = fpext bfloat %328 to float, !dbg !10
  %330 = getelementptr i8, ptr %324, i32 64, !dbg !10
  %331 = load bfloat, ptr %330, align 2, !dbg !10
  %332 = fpext bfloat %331 to float, !dbg !10
  %333 = getelementptr i8, ptr %324, i32 66, !dbg !10
  %334 = load bfloat, ptr %333, align 2, !dbg !10
  %335 = fpext bfloat %334 to float, !dbg !10
  %336 = fmul float %320, %326, !dbg !22
  %337 = fmul float %321, %329, !dbg !22
  %338 = fmul float %322, %332, !dbg !22
  %339 = fmul float %323, %335, !dbg !22
  %340 = select i1 %310, float %336, float 0.000000e+00, !dbg !23
  %341 = select i1 %310, float %337, float 0.000000e+00, !dbg !23
  %342 = select i1 %311, float %338, float 0.000000e+00, !dbg !23
  %343 = select i1 %311, float %339, float 0.000000e+00, !dbg !23
  %344 = fadd float %.pn1223, %340, !dbg !31
  %345 = fadd float %.pn1024, %341, !dbg !31
  %346 = fadd float %.pn825, %342, !dbg !31
  %347 = fadd float %.pn626, %343, !dbg !31
  %348 = add nuw nsw i32 %308, 1, !dbg !24
  %exitcond39.not = icmp eq i32 %348, 16, !dbg !24
  br i1 %exitcond39.not, label %349, label %307, !dbg !24

349:                                              ; preds = %307
  %350 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %351 = select i1 %115, float %291, float 0.000000e+00, !dbg !32
  %352 = select i1 %115, float %292, float 0.000000e+00, !dbg !32
  br label %353, !dbg !33

353:                                              ; preds = %349, %353
  %.pn1430 = phi float [ %352, %349 ], [ %376, %353 ]
  %.pn1629 = phi float [ %351, %349 ], [ %375, %353 ]
  %.pn1828 = phi float [ %290, %349 ], [ %374, %353 ]
  %.pn2027 = phi float [ %289, %349 ], [ %373, %353 ]
  %354 = phi i32 [ 1, %349 ], [ %377, %353 ]
  %355 = icmp ult i32 %354, 9, !dbg !29
  %356 = and i1 %115, %355, !dbg !30
  %.idx = shl nuw nsw i32 %354, 4, !dbg !9
  %357 = getelementptr i8, ptr %39, i32 %.idx, !dbg !9
  %358 = load i64, ptr %357, align 8, !dbg !9
  %359 = getelementptr i8, ptr %357, i32 8, !dbg !9
  %360 = load i64, ptr %359, align 8, !dbg !9
  %361 = getelementptr i8, ptr %357, i32 256, !dbg !9
  %362 = load i64, ptr %361, align 8, !dbg !9
  %363 = getelementptr i8, ptr %357, i32 264, !dbg !9
  %364 = load i64, ptr %363, align 8, !dbg !9
  %365 = sitofp i64 %358 to float, !dbg !21
  %366 = sitofp i64 %360 to float, !dbg !21
  %367 = sitofp i64 %362 to float, !dbg !21
  %368 = sitofp i64 %364 to float, !dbg !21
  %369 = select i1 %355, float %365, float 0.000000e+00, !dbg !32
  %370 = select i1 %355, float %366, float 0.000000e+00, !dbg !32
  %371 = select i1 %356, float %367, float 0.000000e+00, !dbg !32
  %372 = select i1 %356, float %368, float 0.000000e+00, !dbg !32
  %373 = fadd float %.pn2027, %369, !dbg !35
  %374 = fadd float %.pn1828, %370, !dbg !35
  %375 = fadd float %.pn1629, %371, !dbg !35
  %376 = fadd float %.pn1430, %372, !dbg !35
  %377 = add nuw nsw i32 %354, 1, !dbg !33
  %exitcond40.not = icmp eq i32 %377, 16, !dbg !33
  br i1 %exitcond40.not, label %378, label %353, !dbg !33

378:                                              ; preds = %353
  br i1 %33, label %379, label %.critedge, !dbg !8

379:                                              ; preds = %378
  %380 = fadd float %346, %347, !dbg !31
  %381 = fadd float %344, %345, !dbg !31
  %382 = sext i32 %112 to i64, !dbg !36
  %383 = getelementptr float, ptr addrspace(1) %2, i64 %382, !dbg !36
  %384 = fadd float %375, %376, !dbg !35
  %385 = fadd float %373, %374, !dbg !35
  store float %381, ptr %38, align 4, !dbg !8
  %386 = getelementptr inbounds i8, ptr %38, i32 4, !dbg !8
  store float %380, ptr %386, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %383, ptr nonnull %38, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %387 = getelementptr float, ptr addrspace(1) %3, i64 %382, !dbg !37
  store float %385, ptr %38, align 4, !dbg !38
  store float %384, ptr %386, align 4, !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %387, ptr nonnull %38, i32 0, i32 8), !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  br label %.critedge, !dbg !38

.critedge:                                        ; preds = %378, %34, %379
  %388 = add i32 %35, %9
  %389 = icmp slt i32 %388, %11
  br i1 %389, label %34, label %._crit_edge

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
!8 = !DILocation(line: 16, column: 27, scope: !4)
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
!36 = !DILocation(line: 16, column: 21, scope: !4)
!37 = !DILocation(line: 17, column: 21, scope: !4)
!38 = !DILocation(line: 17, column: 27, scope: !4)
!39 = !DILocation(line: 15, column: 4, scope: !4)
