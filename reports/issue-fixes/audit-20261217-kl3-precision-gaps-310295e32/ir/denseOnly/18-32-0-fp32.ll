; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

@global_smem = internal unnamed_addr addrspace(2) global [0 x i8] undef, align 8

; Function Attrs: nounwind
define dso_local xpu_kernel void @_pool2(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, ptr addrspace(1) %3, i32 %4, i32 %5, i32 %6) local_unnamed_addr #0 !dbg !4 {
  %8 = tail call i32 @llvm.xpu.core_id(), !dbg !7
  %9 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %8, !dbg !7
  store float 0.000000e+00, ptr addrspace(2) %9, align 4, !dbg !7
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  %10 = getelementptr float, ptr addrspace(2) @global_smem, i32 %8, !dbg !12
  store float 0.000000e+00, ptr addrspace(2) %10, align 4, !dbg !12
  tail call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  tail call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %11 = tail call i32 @llvm.xpu.load_param(i32 0)
  %12 = tail call i32 @llvm.xpu.load_param(i32 1)
  %13 = mul i32 %5, %4
  %14 = mul i32 %13, %6
  %15 = srem i32 %8, 2, !dbg !14
  %16 = sdiv i32 %8, 2
  %17 = shl nsw i32 %15, 4, !dbg !14
  %18 = icmp slt i32 %11, %14
  br i1 %18, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %7
  %19 = or disjoint i32 %17, 15, !dbg !14
  %20 = or disjoint i32 %17, 14, !dbg !14
  %21 = or disjoint i32 %17, 13, !dbg !14
  %22 = or disjoint i32 %17, 12, !dbg !14
  %23 = or disjoint i32 %17, 11, !dbg !14
  %24 = or disjoint i32 %17, 10, !dbg !14
  %25 = or disjoint i32 %17, 9, !dbg !14
  %26 = or disjoint i32 %17, 8, !dbg !14
  %27 = or disjoint i32 %17, 7, !dbg !14
  %28 = or disjoint i32 %17, 6, !dbg !14
  %29 = or disjoint i32 %17, 5, !dbg !14
  %30 = or disjoint i32 %17, 4, !dbg !14
  %31 = or disjoint i32 %17, 3, !dbg !14
  %32 = or disjoint i32 %17, 2, !dbg !14
  %33 = or disjoint i32 %17, 1, !dbg !14
  %34 = mul nsw i32 %15, 6144
  %35 = mul nsw i32 %33, 384
  %36 = mul nsw i32 %32, 384
  %37 = mul nsw i32 %31, 384
  %38 = mul nsw i32 %30, 384
  %39 = mul nsw i32 %29, 384
  %40 = mul nsw i32 %28, 384
  %41 = mul nsw i32 %27, 384
  %42 = mul nsw i32 %26, 384
  %43 = mul nsw i32 %25, 384
  %44 = mul nsw i32 %24, 384
  %45 = mul nsw i32 %23, 384
  %46 = mul nsw i32 %22, 384
  %47 = mul nsw i32 %21, 384
  %48 = mul nsw i32 %20, 384
  %49 = mul nsw i32 %19, 384
  %50 = icmp slt i32 %15, 1
  %51 = sext i32 %17 to i64
  %52 = getelementptr i64, ptr addrspace(1) %1, i64 %51
  %53 = sext i32 %33 to i64
  %54 = getelementptr i64, ptr addrspace(1) %1, i64 %53
  %55 = sext i32 %32 to i64
  %56 = getelementptr i64, ptr addrspace(1) %1, i64 %55
  %57 = sext i32 %31 to i64
  %58 = getelementptr i64, ptr addrspace(1) %1, i64 %57
  %59 = sext i32 %30 to i64
  %60 = getelementptr i64, ptr addrspace(1) %1, i64 %59
  %61 = sext i32 %29 to i64
  %62 = getelementptr i64, ptr addrspace(1) %1, i64 %61
  %63 = sext i32 %28 to i64
  %64 = getelementptr i64, ptr addrspace(1) %1, i64 %63
  %65 = sext i32 %27 to i64
  %66 = getelementptr i64, ptr addrspace(1) %1, i64 %65
  %67 = sext i32 %26 to i64
  %68 = getelementptr i64, ptr addrspace(1) %1, i64 %67
  %69 = sext i32 %25 to i64
  %70 = getelementptr i64, ptr addrspace(1) %1, i64 %69
  %71 = sext i32 %24 to i64
  %72 = getelementptr i64, ptr addrspace(1) %1, i64 %71
  %73 = sext i32 %23 to i64
  %74 = getelementptr i64, ptr addrspace(1) %1, i64 %73
  %75 = sext i32 %22 to i64
  %76 = getelementptr i64, ptr addrspace(1) %1, i64 %75
  %77 = sext i32 %21 to i64
  %78 = getelementptr i64, ptr addrspace(1) %1, i64 %77
  %79 = sext i32 %20 to i64
  %80 = getelementptr i64, ptr addrspace(1) %1, i64 %79
  %81 = sext i32 %19 to i64
  %82 = getelementptr i64, ptr addrspace(1) %1, i64 %81
  %83 = and i32 %8, 1
  %84 = and i32 %8, -2
  %85 = icmp eq i32 %83, 0
  %86 = getelementptr float, ptr addrspace(2) @global_smem, i32 %84
  %87 = getelementptr i8, ptr addrspace(2) %86, i32 4
  %88 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %84
  %89 = getelementptr i8, ptr addrspace(2) %88, i32 4
  %90 = icmp eq i32 %15, 0
  %91 = icmp slt i32 %8, 64
  %92 = and i1 %91, %90
  br label %93

93:                                               ; preds = %.lr.ph, %.critedge
  %94 = phi i32 [ %11, %.lr.ph ], [ %316, %.critedge ]
  %95 = sdiv i32 %94, %6
  %96 = sdiv i32 %95, %5
  %97 = alloca [16 x float], align 4, !dbg !15
  %98 = alloca [16 x i64], align 8, !dbg !16
  %99 = getelementptr inbounds i8, ptr %98, i32 8, !dbg !16
  %100 = getelementptr inbounds i8, ptr %98, i32 16, !dbg !16
  %101 = getelementptr inbounds i8, ptr %98, i32 24, !dbg !16
  %102 = getelementptr inbounds i8, ptr %98, i32 32, !dbg !16
  %103 = getelementptr inbounds i8, ptr %98, i32 40, !dbg !16
  %104 = getelementptr inbounds i8, ptr %98, i32 48, !dbg !16
  %105 = getelementptr inbounds i8, ptr %98, i32 56, !dbg !16
  %106 = getelementptr inbounds i8, ptr %98, i32 64, !dbg !16
  %107 = getelementptr inbounds i8, ptr %98, i32 72, !dbg !16
  %108 = getelementptr inbounds i8, ptr %98, i32 80, !dbg !16
  %109 = getelementptr inbounds i8, ptr %98, i32 88, !dbg !16
  %110 = getelementptr inbounds i8, ptr %98, i32 96, !dbg !16
  %111 = getelementptr inbounds i8, ptr %98, i32 104, !dbg !16
  %112 = getelementptr inbounds i8, ptr %98, i32 112, !dbg !16
  %113 = getelementptr inbounds i8, ptr %98, i32 120, !dbg !16
  %114 = alloca [16 x float], align 4, !dbg !17
  %115 = getelementptr inbounds i8, ptr %114, i32 4, !dbg !17
  %116 = getelementptr inbounds i8, ptr %114, i32 8, !dbg !17
  %117 = getelementptr inbounds i8, ptr %114, i32 12, !dbg !17
  %118 = getelementptr inbounds i8, ptr %114, i32 16, !dbg !17
  %119 = getelementptr inbounds i8, ptr %114, i32 20, !dbg !17
  %120 = getelementptr inbounds i8, ptr %114, i32 24, !dbg !17
  %121 = getelementptr inbounds i8, ptr %114, i32 28, !dbg !17
  %122 = getelementptr inbounds i8, ptr %114, i32 32, !dbg !17
  %123 = getelementptr inbounds i8, ptr %114, i32 36, !dbg !17
  %124 = getelementptr inbounds i8, ptr %114, i32 40, !dbg !17
  %125 = getelementptr inbounds i8, ptr %114, i32 44, !dbg !17
  %126 = getelementptr inbounds i8, ptr %114, i32 48, !dbg !17
  %127 = getelementptr inbounds i8, ptr %114, i32 52, !dbg !17
  %128 = getelementptr inbounds i8, ptr %114, i32 56, !dbg !17
  %129 = getelementptr inbounds i8, ptr %114, i32 60, !dbg !17
  %130 = shl i32 %96, 5, !dbg !18
  %131 = add i32 %130, %16, !dbg !19
  %132 = icmp slt i32 %131, 6144, !dbg !20
  br i1 %132, label %.preheader, label %.critedge

.preheader:                                       ; preds = %93, %.preheader
  %133 = phi i32 [ %136, %.preheader ], [ 0, %93 ]
  %.idx14 = shl nuw nsw i32 %133, 3, !dbg !17
  %134 = getelementptr i8, ptr %114, i32 %.idx14, !dbg !17
  store float 0.000000e+00, ptr %134, align 4, !dbg !17
  %135 = getelementptr i8, ptr %134, i32 4, !dbg !17
  store float 0.000000e+00, ptr %135, align 4, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %136 = add nuw nsw i32 %133, 1, !dbg !17
  %exitcond.not = icmp eq i32 %136, 8, !dbg !17
  br i1 %exitcond.not, label %137, label %.preheader, !dbg !17

137:                                              ; preds = %.preheader
  %138 = srem i32 %131, 384, !dbg !21
  %139 = sext i32 %138 to i64, !dbg !22
  %140 = getelementptr float, ptr addrspace(1) %0, i64 %139, !dbg !22
  %141 = sdiv i32 %131, 384, !dbg !23
  %142 = mul i32 %141, 6912, !dbg !24
  %143 = add i32 %142, %34, !dbg !25
  %144 = add i32 %142, %35, !dbg !25
  %145 = add i32 %142, %36, !dbg !25
  %146 = add i32 %142, %37, !dbg !25
  %147 = add i32 %142, %38, !dbg !25
  %148 = add i32 %142, %39, !dbg !25
  %149 = add i32 %142, %40, !dbg !25
  %150 = add i32 %142, %41, !dbg !25
  %151 = add i32 %142, %42, !dbg !25
  %152 = add i32 %142, %43, !dbg !25
  %153 = add i32 %142, %44, !dbg !25
  %154 = add i32 %142, %45, !dbg !25
  %155 = add i32 %142, %46, !dbg !25
  %156 = add i32 %142, %47, !dbg !25
  %157 = add i32 %142, %48, !dbg !25
  %158 = add i32 %142, %49, !dbg !25
  %159 = sext i32 %143 to i64, !dbg !25
  %160 = getelementptr float, ptr addrspace(1) %140, i64 %159, !dbg !25
  %161 = sext i32 %144 to i64, !dbg !25
  %162 = getelementptr float, ptr addrspace(1) %140, i64 %161, !dbg !25
  %163 = sext i32 %145 to i64, !dbg !25
  %164 = getelementptr float, ptr addrspace(1) %140, i64 %163, !dbg !25
  %165 = sext i32 %146 to i64, !dbg !25
  %166 = getelementptr float, ptr addrspace(1) %140, i64 %165, !dbg !25
  %167 = sext i32 %147 to i64, !dbg !25
  %168 = getelementptr float, ptr addrspace(1) %140, i64 %167, !dbg !25
  %169 = sext i32 %148 to i64, !dbg !25
  %170 = getelementptr float, ptr addrspace(1) %140, i64 %169, !dbg !25
  %171 = sext i32 %149 to i64, !dbg !25
  %172 = getelementptr float, ptr addrspace(1) %140, i64 %171, !dbg !25
  %173 = sext i32 %150 to i64, !dbg !25
  %174 = getelementptr float, ptr addrspace(1) %140, i64 %173, !dbg !25
  %175 = sext i32 %151 to i64, !dbg !25
  %176 = getelementptr float, ptr addrspace(1) %140, i64 %175, !dbg !25
  %177 = sext i32 %152 to i64, !dbg !25
  %178 = getelementptr float, ptr addrspace(1) %140, i64 %177, !dbg !25
  %179 = sext i32 %153 to i64, !dbg !25
  %180 = getelementptr float, ptr addrspace(1) %140, i64 %179, !dbg !25
  %181 = sext i32 %154 to i64, !dbg !25
  %182 = getelementptr float, ptr addrspace(1) %140, i64 %181, !dbg !25
  %183 = sext i32 %155 to i64, !dbg !25
  %184 = getelementptr float, ptr addrspace(1) %140, i64 %183, !dbg !25
  %185 = sext i32 %156 to i64, !dbg !25
  %186 = getelementptr float, ptr addrspace(1) %140, i64 %185, !dbg !25
  %187 = sext i32 %157 to i64, !dbg !25
  %188 = getelementptr float, ptr addrspace(1) %140, i64 %187, !dbg !25
  %189 = sext i32 %158 to i64, !dbg !25
  %190 = getelementptr float, ptr addrspace(1) %140, i64 %189, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %114, ptr addrspace(1) %160, i32 0, i32 4), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %115, ptr addrspace(1) %162, i32 0, i32 4), !dbg !17
  %191 = select i1 %50, ptr addrspace(1) %164, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %116, ptr addrspace(1) %191, i32 0, i32 4), !dbg !17
  %192 = select i1 %50, ptr addrspace(1) %166, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %117, ptr addrspace(1) %192, i32 0, i32 4), !dbg !17
  %193 = select i1 %50, ptr addrspace(1) %168, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %118, ptr addrspace(1) %193, i32 0, i32 4), !dbg !17
  %194 = select i1 %50, ptr addrspace(1) %170, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %119, ptr addrspace(1) %194, i32 0, i32 4), !dbg !17
  %195 = select i1 %50, ptr addrspace(1) %172, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %120, ptr addrspace(1) %195, i32 0, i32 4), !dbg !17
  %196 = select i1 %50, ptr addrspace(1) %174, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %121, ptr addrspace(1) %196, i32 0, i32 4), !dbg !17
  %197 = select i1 %50, ptr addrspace(1) %176, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %122, ptr addrspace(1) %197, i32 0, i32 4), !dbg !17
  %198 = select i1 %50, ptr addrspace(1) %178, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %123, ptr addrspace(1) %198, i32 0, i32 4), !dbg !17
  %199 = select i1 %50, ptr addrspace(1) %180, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %124, ptr addrspace(1) %199, i32 0, i32 4), !dbg !17
  %200 = select i1 %50, ptr addrspace(1) %182, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %125, ptr addrspace(1) %200, i32 0, i32 4), !dbg !17
  %201 = select i1 %50, ptr addrspace(1) %184, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %126, ptr addrspace(1) %201, i32 0, i32 4), !dbg !17
  %202 = select i1 %50, ptr addrspace(1) %186, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %127, ptr addrspace(1) %202, i32 0, i32 4), !dbg !17
  %203 = select i1 %50, ptr addrspace(1) %188, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %128, ptr addrspace(1) %203, i32 0, i32 4), !dbg !17
  %204 = select i1 %50, ptr addrspace(1) %190, ptr addrspace(1) %160, !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %129, ptr addrspace(1) %204, i32 0, i32 4), !dbg !17
  br label %205, !dbg !16

205:                                              ; preds = %137, %205
  %206 = phi i32 [ 0, %137 ], [ %211, %205 ]
  %.idx = shl nuw nsw i32 %206, 4, !dbg !16
  %207 = getelementptr i8, ptr %98, i32 %.idx, !dbg !16
  store i32 0, ptr %207, align 8, !dbg !16
  %208 = getelementptr inbounds i32, ptr %207, i32 1, !dbg !16
  store i32 0, ptr %208, align 8, !dbg !16
  %209 = getelementptr inbounds i32, ptr %207, i32 2, !dbg !16
  store i32 0, ptr %209, align 8, !dbg !16
  %210 = getelementptr inbounds i32, ptr %207, i32 3, !dbg !16
  store i32 0, ptr %210, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %211 = add nuw nsw i32 %206, 1, !dbg !16
  %exitcond22.not = icmp eq i32 %211, 8, !dbg !16
  br i1 %exitcond22.not, label %212, label %205, !dbg !16

212:                                              ; preds = %205
  %213 = mul nsw i32 %141, 18, !dbg !26
  %214 = sext i32 %213 to i64, !dbg !27
  %215 = getelementptr i64, ptr addrspace(1) %52, i64 %214, !dbg !27
  %216 = getelementptr i64, ptr addrspace(1) %54, i64 %214, !dbg !27
  %217 = getelementptr i64, ptr addrspace(1) %56, i64 %214, !dbg !27
  %218 = getelementptr i64, ptr addrspace(1) %58, i64 %214, !dbg !27
  %219 = getelementptr i64, ptr addrspace(1) %60, i64 %214, !dbg !27
  %220 = getelementptr i64, ptr addrspace(1) %62, i64 %214, !dbg !27
  %221 = getelementptr i64, ptr addrspace(1) %64, i64 %214, !dbg !27
  %222 = getelementptr i64, ptr addrspace(1) %66, i64 %214, !dbg !27
  %223 = getelementptr i64, ptr addrspace(1) %68, i64 %214, !dbg !27
  %224 = getelementptr i64, ptr addrspace(1) %70, i64 %214, !dbg !27
  %225 = getelementptr i64, ptr addrspace(1) %72, i64 %214, !dbg !27
  %226 = getelementptr i64, ptr addrspace(1) %74, i64 %214, !dbg !27
  %227 = getelementptr i64, ptr addrspace(1) %76, i64 %214, !dbg !27
  %228 = getelementptr i64, ptr addrspace(1) %78, i64 %214, !dbg !27
  %229 = getelementptr i64, ptr addrspace(1) %80, i64 %214, !dbg !27
  %230 = getelementptr i64, ptr addrspace(1) %82, i64 %214, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %98, ptr addrspace(1) %215, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %99, ptr addrspace(1) %216, i32 0, i32 8), !dbg !16
  %231 = select i1 %50, ptr addrspace(1) %217, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %100, ptr addrspace(1) %231, i32 0, i32 8), !dbg !16
  %232 = select i1 %50, ptr addrspace(1) %218, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %101, ptr addrspace(1) %232, i32 0, i32 8), !dbg !16
  %233 = select i1 %50, ptr addrspace(1) %219, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %102, ptr addrspace(1) %233, i32 0, i32 8), !dbg !16
  %234 = select i1 %50, ptr addrspace(1) %220, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %103, ptr addrspace(1) %234, i32 0, i32 8), !dbg !16
  %235 = select i1 %50, ptr addrspace(1) %221, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %104, ptr addrspace(1) %235, i32 0, i32 8), !dbg !16
  %236 = select i1 %50, ptr addrspace(1) %222, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %105, ptr addrspace(1) %236, i32 0, i32 8), !dbg !16
  %237 = select i1 %50, ptr addrspace(1) %223, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %106, ptr addrspace(1) %237, i32 0, i32 8), !dbg !16
  %238 = select i1 %50, ptr addrspace(1) %224, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %107, ptr addrspace(1) %238, i32 0, i32 8), !dbg !16
  %239 = select i1 %50, ptr addrspace(1) %225, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %108, ptr addrspace(1) %239, i32 0, i32 8), !dbg !16
  %240 = select i1 %50, ptr addrspace(1) %226, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %109, ptr addrspace(1) %240, i32 0, i32 8), !dbg !16
  %241 = select i1 %50, ptr addrspace(1) %227, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %110, ptr addrspace(1) %241, i32 0, i32 8), !dbg !16
  %242 = select i1 %50, ptr addrspace(1) %228, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %111, ptr addrspace(1) %242, i32 0, i32 8), !dbg !16
  %243 = select i1 %50, ptr addrspace(1) %229, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %112, ptr addrspace(1) %243, i32 0, i32 8), !dbg !16
  %244 = select i1 %50, ptr addrspace(1) %230, ptr addrspace(1) %215, !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %113, ptr addrspace(1) %244, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %245 = load i64, ptr %98, align 8, !dbg !16
  %246 = load i64, ptr %99, align 8, !dbg !16
  %247 = sitofp i64 %245 to float, !dbg !28
  %248 = sitofp i64 %246 to float, !dbg !28
  %249 = load float, ptr %114, align 4, !dbg !17
  %250 = load float, ptr %115, align 4, !dbg !17
  %251 = fmul float %249, %247, !dbg !29
  %252 = fmul float %250, %248, !dbg !29
  br label %253, !dbg !12

253:                                              ; preds = %212, %253
  %.pn716 = phi float [ %252, %212 ], [ %275, %253 ]
  %.pn915 = phi float [ %251, %212 ], [ %274, %253 ]
  %254 = phi i32 [ 1, %212 ], [ %276, %253 ]
  %255 = shl nuw nsw i32 %254, 1, !dbg !14
  %256 = or disjoint i32 %255, %17, !dbg !14
  %257 = or disjoint i32 %256, 1, !dbg !14
  %258 = icmp slt i32 %256, 18, !dbg !30
  %259 = icmp slt i32 %257, 18, !dbg !30
  %260 = getelementptr i64, ptr %98, i32 %255, !dbg !16
  %261 = load i64, ptr %260, align 8, !dbg !16
  %262 = getelementptr i8, ptr %260, i32 8, !dbg !16
  %263 = load i64, ptr %262, align 8, !dbg !16
  %264 = sitofp i64 %261 to float, !dbg !28
  %265 = sitofp i64 %263 to float, !dbg !28
  %266 = getelementptr float, ptr %114, i32 %255, !dbg !17
  %267 = load float, ptr %266, align 4, !dbg !17
  %268 = getelementptr i8, ptr %266, i32 4, !dbg !17
  %269 = load float, ptr %268, align 4, !dbg !17
  %270 = fmul float %267, %264, !dbg !29
  %271 = fmul float %269, %265, !dbg !29
  %272 = select i1 %258, float %270, float 0.000000e+00, !dbg !31
  %273 = select i1 %259, float %271, float 0.000000e+00, !dbg !31
  %274 = fadd float %.pn915, %272, !dbg !32
  %275 = fadd float %.pn716, %273, !dbg !32
  %276 = add nuw nsw i32 %254, 1, !dbg !12
  %exitcond23.not = icmp eq i32 %276, 8, !dbg !12
  br i1 %exitcond23.not, label %277, label %253, !dbg !12

277:                                              ; preds = %253
  %278 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %279 = fadd float %274, %275, !dbg !32
  store float %279, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %85, label %280, label %284, !dbg !12

280:                                              ; preds = %277
  %281 = load float, ptr addrspace(2) %86, align 8, !dbg !12
  %282 = load float, ptr addrspace(2) %87, align 4, !dbg !12
  %283 = fadd float %281, %282, !dbg !32
  store float %283, ptr addrspace(2) %86, align 8, !dbg !12
  br label %284, !dbg !12

284:                                              ; preds = %280, %277
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %285 = load float, ptr addrspace(2) %86, align 8, !dbg !12
  br label %286, !dbg !7

286:                                              ; preds = %284, %286
  %.pn1118 = phi float [ %248, %284 ], [ %302, %286 ]
  %.pn1317 = phi float [ %247, %284 ], [ %301, %286 ]
  %287 = phi i32 [ 1, %284 ], [ %303, %286 ]
  %288 = shl nuw nsw i32 %287, 1, !dbg !14
  %289 = or disjoint i32 %288, %17, !dbg !14
  %290 = or disjoint i32 %289, 1, !dbg !14
  %291 = icmp slt i32 %289, 18, !dbg !30
  %292 = icmp slt i32 %290, 18, !dbg !30
  %293 = getelementptr i64, ptr %98, i32 %288, !dbg !16
  %294 = load i64, ptr %293, align 8, !dbg !16
  %295 = getelementptr i8, ptr %293, i32 8, !dbg !16
  %296 = load i64, ptr %295, align 8, !dbg !16
  %297 = sitofp i64 %294 to float, !dbg !28
  %298 = sitofp i64 %296 to float, !dbg !28
  %299 = select i1 %291, float %297, float 0.000000e+00, !dbg !33
  %300 = select i1 %292, float %298, float 0.000000e+00, !dbg !33
  %301 = fadd float %.pn1317, %299, !dbg !34
  %302 = fadd float %.pn1118, %300, !dbg !34
  %303 = add nuw nsw i32 %287, 1, !dbg !7
  %exitcond24.not = icmp eq i32 %303, 8, !dbg !7
  br i1 %exitcond24.not, label %304, label %286, !dbg !7

304:                                              ; preds = %286
  %305 = fadd float %301, %302, !dbg !34
  store float %305, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %85, label %306, label %310, !dbg !7

306:                                              ; preds = %304
  %307 = load float, ptr addrspace(2) %88, align 8, !dbg !7
  %308 = load float, ptr addrspace(2) %89, align 4, !dbg !7
  %309 = fadd float %307, %308, !dbg !34
  store float %309, ptr addrspace(2) %88, align 8, !dbg !7
  br label %310, !dbg !7

310:                                              ; preds = %306, %304
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %92, label %311, label %.critedge, !dbg !15

311:                                              ; preds = %310
  %312 = sext i32 %131 to i64, !dbg !35
  %313 = getelementptr float, ptr addrspace(1) %2, i64 %312, !dbg !35
  %314 = load float, ptr addrspace(2) %88, align 8, !dbg !7
  store float %285, ptr %97, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %313, ptr nonnull %97, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %315 = getelementptr float, ptr addrspace(1) %3, i64 %312, !dbg !36
  store float %314, ptr %97, align 4, !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %315, ptr nonnull %97, i32 0, i32 4), !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  br label %.critedge, !dbg !37

.critedge:                                        ; preds = %310, %93, %311
  %316 = add i32 %94, %12
  %317 = icmp slt i32 %316, %14
  br i1 %317, label %93, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge, %7
  ret void, !dbg !38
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

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #3

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly nocapture, i8, i64, i1 immarg) #4

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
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
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/builds/denseOnly/site/triton/language")
!10 = !DILocation(line: 12, column: 33, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !13)
!13 = !DILocation(line: 11, column: 35, scope: !11)
!14 = !DILocation(line: 6, column: 39, scope: !4)
!15 = !DILocation(line: 17, column: 25, scope: !4)
!16 = !DILocation(line: 10, column: 34, scope: !4)
!17 = !DILocation(line: 9, column: 47, scope: !4)
!18 = !DILocation(line: 6, column: 25, scope: !4)
!19 = !DILocation(line: 6, column: 27, scope: !4)
!20 = !DILocation(line: 8, column: 20, scope: !4)
!21 = !DILocation(line: 9, column: 20, scope: !4)
!22 = !DILocation(line: 9, column: 16, scope: !4)
!23 = !DILocation(line: 9, column: 42, scope: !4)
!24 = !DILocation(line: 9, column: 37, scope: !4)
!25 = !DILocation(line: 9, column: 30, scope: !4)
!26 = !DILocation(line: 10, column: 24, scope: !4)
!27 = !DILocation(line: 10, column: 21, scope: !4)
!28 = !DILocation(line: 10, column: 80, scope: !4)
!29 = !DILocation(line: 11, column: 29, scope: !4)
!30 = !DILocation(line: 8, column: 12, scope: !4)
!31 = !DILocation(line: 11, column: 31, scope: !4)
!32 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !12)
!33 = !DILocation(line: 12, column: 29, scope: !4)
!34 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!35 = !DILocation(line: 17, column: 21, scope: !4)
!36 = !DILocation(line: 18, column: 21, scope: !4)
!37 = !DILocation(line: 18, column: 25, scope: !4)
!38 = !DILocation(line: 13, column: 4, scope: !4)
