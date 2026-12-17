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
  %50 = icmp slt i32 %32, 18
  %51 = icmp slt i32 %31, 18
  %52 = icmp slt i32 %30, 18
  %53 = icmp slt i32 %29, 18
  %54 = icmp slt i32 %28, 18
  %55 = icmp slt i32 %27, 18
  %56 = icmp slt i32 %26, 18
  %57 = icmp slt i32 %25, 18
  %58 = icmp slt i32 %24, 18
  %59 = icmp slt i32 %23, 18
  %60 = icmp slt i32 %22, 18
  %61 = icmp slt i32 %21, 18
  %62 = icmp slt i32 %20, 18
  %63 = icmp slt i32 %19, 18
  %64 = sext i32 %17 to i64
  %65 = getelementptr i64, ptr addrspace(1) %1, i64 %64
  %66 = sext i32 %33 to i64
  %67 = getelementptr i64, ptr addrspace(1) %1, i64 %66
  %68 = sext i32 %32 to i64
  %69 = getelementptr i64, ptr addrspace(1) %1, i64 %68
  %70 = sext i32 %31 to i64
  %71 = getelementptr i64, ptr addrspace(1) %1, i64 %70
  %72 = sext i32 %30 to i64
  %73 = getelementptr i64, ptr addrspace(1) %1, i64 %72
  %74 = sext i32 %29 to i64
  %75 = getelementptr i64, ptr addrspace(1) %1, i64 %74
  %76 = sext i32 %28 to i64
  %77 = getelementptr i64, ptr addrspace(1) %1, i64 %76
  %78 = sext i32 %27 to i64
  %79 = getelementptr i64, ptr addrspace(1) %1, i64 %78
  %80 = sext i32 %26 to i64
  %81 = getelementptr i64, ptr addrspace(1) %1, i64 %80
  %82 = sext i32 %25 to i64
  %83 = getelementptr i64, ptr addrspace(1) %1, i64 %82
  %84 = sext i32 %24 to i64
  %85 = getelementptr i64, ptr addrspace(1) %1, i64 %84
  %86 = sext i32 %23 to i64
  %87 = getelementptr i64, ptr addrspace(1) %1, i64 %86
  %88 = sext i32 %22 to i64
  %89 = getelementptr i64, ptr addrspace(1) %1, i64 %88
  %90 = sext i32 %21 to i64
  %91 = getelementptr i64, ptr addrspace(1) %1, i64 %90
  %92 = sext i32 %20 to i64
  %93 = getelementptr i64, ptr addrspace(1) %1, i64 %92
  %94 = sext i32 %19 to i64
  %95 = getelementptr i64, ptr addrspace(1) %1, i64 %94
  %96 = and i32 %8, 1
  %97 = and i32 %8, -2
  %98 = icmp eq i32 %96, 0
  %99 = getelementptr float, ptr addrspace(2) @global_smem, i32 %97
  %100 = getelementptr i8, ptr addrspace(2) %99, i32 4
  %101 = getelementptr float, ptr addrspace(2) getelementptr (i8, ptr addrspace(2) @global_smem, i32 32784), i32 %97
  %102 = getelementptr i8, ptr addrspace(2) %101, i32 4
  %103 = icmp eq i32 %15, 0
  %104 = icmp slt i32 %8, 64
  %105 = and i1 %104, %103
  br label %106

106:                                              ; preds = %.lr.ph, %.critedge
  %107 = phi i32 [ %11, %.lr.ph ], [ %360, %.critedge ]
  %108 = sdiv i32 %107, %6
  %109 = sdiv i32 %108, %5
  %110 = alloca [16 x float], align 4, !dbg !15
  %111 = alloca [16 x i64], align 8, !dbg !16
  %112 = getelementptr inbounds i8, ptr %111, i32 8, !dbg !16
  %113 = getelementptr inbounds i8, ptr %111, i32 16, !dbg !16
  %114 = getelementptr inbounds i8, ptr %111, i32 24, !dbg !16
  %115 = getelementptr inbounds i8, ptr %111, i32 32, !dbg !16
  %116 = getelementptr inbounds i8, ptr %111, i32 40, !dbg !16
  %117 = getelementptr inbounds i8, ptr %111, i32 48, !dbg !16
  %118 = getelementptr inbounds i8, ptr %111, i32 56, !dbg !16
  %119 = getelementptr inbounds i8, ptr %111, i32 64, !dbg !16
  %120 = getelementptr inbounds i8, ptr %111, i32 72, !dbg !16
  %121 = getelementptr inbounds i8, ptr %111, i32 80, !dbg !16
  %122 = getelementptr inbounds i8, ptr %111, i32 88, !dbg !16
  %123 = getelementptr inbounds i8, ptr %111, i32 96, !dbg !16
  %124 = getelementptr inbounds i8, ptr %111, i32 104, !dbg !16
  %125 = getelementptr inbounds i8, ptr %111, i32 112, !dbg !16
  %126 = getelementptr inbounds i8, ptr %111, i32 120, !dbg !16
  %127 = alloca [32 x bfloat], align 2, !dbg !17
  %128 = getelementptr inbounds i8, ptr %127, i32 2, !dbg !17
  %129 = getelementptr inbounds i8, ptr %127, i32 4, !dbg !17
  %130 = getelementptr inbounds i8, ptr %127, i32 6, !dbg !17
  %131 = getelementptr inbounds i8, ptr %127, i32 8, !dbg !17
  %132 = getelementptr inbounds i8, ptr %127, i32 10, !dbg !17
  %133 = getelementptr inbounds i8, ptr %127, i32 12, !dbg !17
  %134 = getelementptr inbounds i8, ptr %127, i32 14, !dbg !17
  %135 = getelementptr inbounds i8, ptr %127, i32 16, !dbg !17
  %136 = getelementptr inbounds i8, ptr %127, i32 18, !dbg !17
  %137 = getelementptr inbounds i8, ptr %127, i32 20, !dbg !17
  %138 = getelementptr inbounds i8, ptr %127, i32 22, !dbg !17
  %139 = getelementptr inbounds i8, ptr %127, i32 24, !dbg !17
  %140 = getelementptr inbounds i8, ptr %127, i32 26, !dbg !17
  %141 = getelementptr inbounds i8, ptr %127, i32 28, !dbg !17
  %142 = getelementptr inbounds i8, ptr %127, i32 30, !dbg !17
  %143 = shl i32 %109, 5, !dbg !18
  %144 = add i32 %143, %16, !dbg !19
  %145 = icmp slt i32 %144, 6144, !dbg !20
  br i1 %145, label %.preheader, label %.critedge

.preheader:                                       ; preds = %106, %.preheader
  %146 = phi i32 [ %149, %.preheader ], [ 0, %106 ]
  %.idx14 = shl nuw nsw i32 %146, 2, !dbg !17
  %147 = getelementptr i8, ptr %127, i32 %.idx14, !dbg !17
  store bfloat 0xR0000, ptr %147, align 2, !dbg !17
  %148 = getelementptr i8, ptr %147, i32 2, !dbg !17
  store bfloat 0xR0000, ptr %148, align 2, !dbg !17
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !17
  %149 = add nuw nsw i32 %146, 1, !dbg !17
  %exitcond.not = icmp eq i32 %149, 8, !dbg !17
  br i1 %exitcond.not, label %150, label %.preheader, !dbg !17

150:                                              ; preds = %.preheader
  %151 = srem i32 %144, 384, !dbg !21
  %152 = sext i32 %151 to i64, !dbg !22
  %153 = getelementptr bfloat, ptr addrspace(1) %0, i64 %152, !dbg !22
  %154 = sdiv i32 %144, 384, !dbg !23
  %155 = mul i32 %154, 6912, !dbg !24
  %156 = add i32 %155, %34, !dbg !25
  %157 = add i32 %155, %35, !dbg !25
  %158 = add i32 %155, %37, !dbg !25
  %159 = add i32 %155, %38, !dbg !25
  %160 = add i32 %155, %39, !dbg !25
  %161 = add i32 %155, %40, !dbg !25
  %162 = add i32 %155, %41, !dbg !25
  %163 = add i32 %155, %42, !dbg !25
  %164 = add i32 %155, %43, !dbg !25
  %165 = add i32 %155, %44, !dbg !25
  %166 = add i32 %155, %45, !dbg !25
  %167 = add i32 %155, %46, !dbg !25
  %168 = add i32 %155, %47, !dbg !25
  %169 = add i32 %155, %48, !dbg !25
  %170 = add i32 %155, %49, !dbg !25
  %171 = sext i32 %156 to i64, !dbg !25
  %172 = getelementptr bfloat, ptr addrspace(1) %153, i64 %171, !dbg !25
  %173 = sext i32 %157 to i64, !dbg !25
  %174 = getelementptr bfloat, ptr addrspace(1) %153, i64 %173, !dbg !25
  %175 = sext i32 %158 to i64, !dbg !25
  %176 = getelementptr bfloat, ptr addrspace(1) %153, i64 %175, !dbg !25
  %177 = sext i32 %159 to i64, !dbg !25
  %178 = getelementptr bfloat, ptr addrspace(1) %153, i64 %177, !dbg !25
  %179 = sext i32 %160 to i64, !dbg !25
  %180 = getelementptr bfloat, ptr addrspace(1) %153, i64 %179, !dbg !25
  %181 = sext i32 %161 to i64, !dbg !25
  %182 = getelementptr bfloat, ptr addrspace(1) %153, i64 %181, !dbg !25
  %183 = sext i32 %162 to i64, !dbg !25
  %184 = getelementptr bfloat, ptr addrspace(1) %153, i64 %183, !dbg !25
  %185 = sext i32 %163 to i64, !dbg !25
  %186 = getelementptr bfloat, ptr addrspace(1) %153, i64 %185, !dbg !25
  %187 = sext i32 %164 to i64, !dbg !25
  %188 = getelementptr bfloat, ptr addrspace(1) %153, i64 %187, !dbg !25
  %189 = sext i32 %165 to i64, !dbg !25
  %190 = getelementptr bfloat, ptr addrspace(1) %153, i64 %189, !dbg !25
  %191 = sext i32 %166 to i64, !dbg !25
  %192 = getelementptr bfloat, ptr addrspace(1) %153, i64 %191, !dbg !25
  %193 = sext i32 %167 to i64, !dbg !25
  %194 = getelementptr bfloat, ptr addrspace(1) %153, i64 %193, !dbg !25
  %195 = sext i32 %168 to i64, !dbg !25
  %196 = getelementptr bfloat, ptr addrspace(1) %153, i64 %195, !dbg !25
  %197 = sext i32 %169 to i64, !dbg !25
  %198 = getelementptr bfloat, ptr addrspace(1) %153, i64 %197, !dbg !25
  %199 = sext i32 %170 to i64, !dbg !25
  %200 = getelementptr bfloat, ptr addrspace(1) %153, i64 %199, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %127, ptr addrspace(1) %172, i32 0, i32 2), !dbg !17
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %128, ptr addrspace(1) %174, i32 0, i32 2), !dbg !17
  br i1 %50, label %201, label %205, !dbg !17

201:                                              ; preds = %150
  %202 = add i32 %155, %36, !dbg !25
  %203 = sext i32 %202 to i64, !dbg !25
  %204 = getelementptr bfloat, ptr addrspace(1) %153, i64 %203, !dbg !25
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %129, ptr addrspace(1) %204, i32 0, i32 2), !dbg !17
  br label %205, !dbg !17

205:                                              ; preds = %201, %150
  br i1 %51, label %206, label %207, !dbg !17

206:                                              ; preds = %205
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %130, ptr addrspace(1) %176, i32 0, i32 2), !dbg !17
  br label %207, !dbg !17

207:                                              ; preds = %206, %205
  br i1 %52, label %208, label %209, !dbg !17

208:                                              ; preds = %207
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %131, ptr addrspace(1) %178, i32 0, i32 2), !dbg !17
  br label %209, !dbg !17

209:                                              ; preds = %208, %207
  br i1 %53, label %210, label %211, !dbg !17

210:                                              ; preds = %209
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %132, ptr addrspace(1) %180, i32 0, i32 2), !dbg !17
  br label %211, !dbg !17

211:                                              ; preds = %210, %209
  br i1 %54, label %212, label %213, !dbg !17

212:                                              ; preds = %211
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %133, ptr addrspace(1) %182, i32 0, i32 2), !dbg !17
  br label %213, !dbg !17

213:                                              ; preds = %212, %211
  br i1 %55, label %214, label %215, !dbg !17

214:                                              ; preds = %213
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %134, ptr addrspace(1) %184, i32 0, i32 2), !dbg !17
  br label %215, !dbg !17

215:                                              ; preds = %214, %213
  br i1 %56, label %216, label %217, !dbg !17

216:                                              ; preds = %215
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %135, ptr addrspace(1) %186, i32 0, i32 2), !dbg !17
  br label %217, !dbg !17

217:                                              ; preds = %216, %215
  br i1 %57, label %218, label %219, !dbg !17

218:                                              ; preds = %217
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %136, ptr addrspace(1) %188, i32 0, i32 2), !dbg !17
  br label %219, !dbg !17

219:                                              ; preds = %218, %217
  br i1 %58, label %220, label %221, !dbg !17

220:                                              ; preds = %219
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %137, ptr addrspace(1) %190, i32 0, i32 2), !dbg !17
  br label %221, !dbg !17

221:                                              ; preds = %220, %219
  br i1 %59, label %222, label %223, !dbg !17

222:                                              ; preds = %221
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %138, ptr addrspace(1) %192, i32 0, i32 2), !dbg !17
  br label %223, !dbg !17

223:                                              ; preds = %222, %221
  br i1 %60, label %224, label %225, !dbg !17

224:                                              ; preds = %223
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %139, ptr addrspace(1) %194, i32 0, i32 2), !dbg !17
  br label %225, !dbg !17

225:                                              ; preds = %224, %223
  br i1 %61, label %226, label %227, !dbg !17

226:                                              ; preds = %225
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %140, ptr addrspace(1) %196, i32 0, i32 2), !dbg !17
  br label %227, !dbg !17

227:                                              ; preds = %226, %225
  br i1 %62, label %228, label %229, !dbg !17

228:                                              ; preds = %227
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %141, ptr addrspace(1) %198, i32 0, i32 2), !dbg !17
  br label %229, !dbg !17

229:                                              ; preds = %228, %227
  br i1 %63, label %230, label %.preheader34, !dbg !17

230:                                              ; preds = %229
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %142, ptr addrspace(1) %200, i32 0, i32 2), !dbg !17
  br label %.preheader34, !dbg !17

.preheader34:                                     ; preds = %230, %229
  br label %231, !dbg !16

231:                                              ; preds = %.preheader34, %231
  %232 = phi i32 [ %237, %231 ], [ 0, %.preheader34 ]
  %.idx = shl nuw nsw i32 %232, 4, !dbg !16
  %233 = getelementptr i8, ptr %111, i32 %.idx, !dbg !16
  store i32 0, ptr %233, align 8, !dbg !16
  %234 = getelementptr inbounds i32, ptr %233, i32 1, !dbg !16
  store i32 0, ptr %234, align 8, !dbg !16
  %235 = getelementptr inbounds i32, ptr %233, i32 2, !dbg !16
  store i32 0, ptr %235, align 8, !dbg !16
  %236 = getelementptr inbounds i32, ptr %233, i32 3, !dbg !16
  store i32 0, ptr %236, align 8, !dbg !16
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %237 = add nuw nsw i32 %232, 1, !dbg !16
  %exitcond22.not = icmp eq i32 %237, 8, !dbg !16
  br i1 %exitcond22.not, label %238, label %231, !dbg !16

238:                                              ; preds = %231
  %239 = mul nsw i32 %154, 18, !dbg !26
  %240 = sext i32 %239 to i64, !dbg !27
  %241 = getelementptr i64, ptr addrspace(1) %65, i64 %240, !dbg !27
  %242 = getelementptr i64, ptr addrspace(1) %67, i64 %240, !dbg !27
  %243 = getelementptr i64, ptr addrspace(1) %71, i64 %240, !dbg !27
  %244 = getelementptr i64, ptr addrspace(1) %73, i64 %240, !dbg !27
  %245 = getelementptr i64, ptr addrspace(1) %75, i64 %240, !dbg !27
  %246 = getelementptr i64, ptr addrspace(1) %77, i64 %240, !dbg !27
  %247 = getelementptr i64, ptr addrspace(1) %79, i64 %240, !dbg !27
  %248 = getelementptr i64, ptr addrspace(1) %81, i64 %240, !dbg !27
  %249 = getelementptr i64, ptr addrspace(1) %83, i64 %240, !dbg !27
  %250 = getelementptr i64, ptr addrspace(1) %85, i64 %240, !dbg !27
  %251 = getelementptr i64, ptr addrspace(1) %87, i64 %240, !dbg !27
  %252 = getelementptr i64, ptr addrspace(1) %89, i64 %240, !dbg !27
  %253 = getelementptr i64, ptr addrspace(1) %91, i64 %240, !dbg !27
  %254 = getelementptr i64, ptr addrspace(1) %93, i64 %240, !dbg !27
  %255 = getelementptr i64, ptr addrspace(1) %95, i64 %240, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %111, ptr addrspace(1) %241, i32 0, i32 8), !dbg !16
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %112, ptr addrspace(1) %242, i32 0, i32 8), !dbg !16
  br i1 %50, label %256, label %258, !dbg !16

256:                                              ; preds = %238
  %257 = getelementptr i64, ptr addrspace(1) %69, i64 %240, !dbg !27
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %113, ptr addrspace(1) %257, i32 0, i32 8), !dbg !16
  br label %258, !dbg !16

258:                                              ; preds = %256, %238
  br i1 %51, label %259, label %260, !dbg !16

259:                                              ; preds = %258
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %114, ptr addrspace(1) %243, i32 0, i32 8), !dbg !16
  br label %260, !dbg !16

260:                                              ; preds = %259, %258
  br i1 %52, label %261, label %262, !dbg !16

261:                                              ; preds = %260
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %115, ptr addrspace(1) %244, i32 0, i32 8), !dbg !16
  br label %262, !dbg !16

262:                                              ; preds = %261, %260
  br i1 %53, label %263, label %264, !dbg !16

263:                                              ; preds = %262
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %116, ptr addrspace(1) %245, i32 0, i32 8), !dbg !16
  br label %264, !dbg !16

264:                                              ; preds = %263, %262
  br i1 %54, label %265, label %266, !dbg !16

265:                                              ; preds = %264
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %117, ptr addrspace(1) %246, i32 0, i32 8), !dbg !16
  br label %266, !dbg !16

266:                                              ; preds = %265, %264
  br i1 %55, label %267, label %268, !dbg !16

267:                                              ; preds = %266
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %118, ptr addrspace(1) %247, i32 0, i32 8), !dbg !16
  br label %268, !dbg !16

268:                                              ; preds = %267, %266
  br i1 %56, label %269, label %270, !dbg !16

269:                                              ; preds = %268
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %119, ptr addrspace(1) %248, i32 0, i32 8), !dbg !16
  br label %270, !dbg !16

270:                                              ; preds = %269, %268
  br i1 %57, label %271, label %272, !dbg !16

271:                                              ; preds = %270
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %120, ptr addrspace(1) %249, i32 0, i32 8), !dbg !16
  br label %272, !dbg !16

272:                                              ; preds = %271, %270
  br i1 %58, label %273, label %274, !dbg !16

273:                                              ; preds = %272
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %121, ptr addrspace(1) %250, i32 0, i32 8), !dbg !16
  br label %274, !dbg !16

274:                                              ; preds = %273, %272
  br i1 %59, label %275, label %276, !dbg !16

275:                                              ; preds = %274
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %122, ptr addrspace(1) %251, i32 0, i32 8), !dbg !16
  br label %276, !dbg !16

276:                                              ; preds = %275, %274
  br i1 %60, label %277, label %278, !dbg !16

277:                                              ; preds = %276
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %123, ptr addrspace(1) %252, i32 0, i32 8), !dbg !16
  br label %278, !dbg !16

278:                                              ; preds = %277, %276
  br i1 %61, label %279, label %280, !dbg !16

279:                                              ; preds = %278
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %124, ptr addrspace(1) %253, i32 0, i32 8), !dbg !16
  br label %280, !dbg !16

280:                                              ; preds = %279, %278
  br i1 %62, label %281, label %282, !dbg !16

281:                                              ; preds = %280
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %125, ptr addrspace(1) %254, i32 0, i32 8), !dbg !16
  br label %282, !dbg !16

282:                                              ; preds = %281, %280
  br i1 %63, label %283, label %284, !dbg !16

283:                                              ; preds = %282
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %126, ptr addrspace(1) %255, i32 0, i32 8), !dbg !16
  br label %284, !dbg !16

284:                                              ; preds = %283, %282
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !16
  %285 = load i64, ptr %111, align 8, !dbg !16
  %286 = load i64, ptr %112, align 8, !dbg !16
  %287 = sitofp i64 %285 to float, !dbg !28
  %288 = sitofp i64 %286 to float, !dbg !28
  %289 = load bfloat, ptr %127, align 2, !dbg !17
  %290 = fpext bfloat %289 to float, !dbg !17
  %291 = load bfloat, ptr %128, align 2, !dbg !17
  %292 = fpext bfloat %291 to float, !dbg !17
  %293 = fmul float %287, %290, !dbg !29
  %294 = fmul float %288, %292, !dbg !29
  br label %295, !dbg !12

295:                                              ; preds = %284, %295
  %.pn716 = phi float [ %294, %284 ], [ %319, %295 ]
  %.pn915 = phi float [ %293, %284 ], [ %318, %295 ]
  %296 = phi i32 [ 1, %284 ], [ %320, %295 ]
  %297 = shl nuw nsw i32 %296, 1, !dbg !14
  %298 = or disjoint i32 %297, %17, !dbg !14
  %299 = or disjoint i32 %298, 1, !dbg !14
  %300 = icmp slt i32 %298, 18, !dbg !30
  %301 = icmp slt i32 %299, 18, !dbg !30
  %302 = getelementptr i64, ptr %111, i32 %297, !dbg !16
  %303 = load i64, ptr %302, align 8, !dbg !16
  %304 = getelementptr i8, ptr %302, i32 8, !dbg !16
  %305 = load i64, ptr %304, align 8, !dbg !16
  %306 = sitofp i64 %303 to float, !dbg !28
  %307 = sitofp i64 %305 to float, !dbg !28
  %308 = getelementptr bfloat, ptr %127, i32 %297, !dbg !17
  %309 = load bfloat, ptr %308, align 2, !dbg !17
  %310 = fpext bfloat %309 to float, !dbg !17
  %311 = getelementptr i8, ptr %308, i32 2, !dbg !17
  %312 = load bfloat, ptr %311, align 2, !dbg !17
  %313 = fpext bfloat %312 to float, !dbg !17
  %314 = fmul float %306, %310, !dbg !29
  %315 = fmul float %307, %313, !dbg !29
  %316 = select i1 %300, float %314, float 0.000000e+00, !dbg !31
  %317 = select i1 %301, float %315, float 0.000000e+00, !dbg !31
  %318 = fadd float %.pn915, %316, !dbg !32
  %319 = fadd float %.pn716, %317, !dbg !32
  %320 = add nuw nsw i32 %296, 1, !dbg !12
  %exitcond23.not = icmp eq i32 %320, 8, !dbg !12
  br i1 %exitcond23.not, label %321, label %295, !dbg !12

321:                                              ; preds = %295
  %322 = call i32 @llvm.xpu.load_param(i32 2), !dbg !12
  %323 = fadd float %318, %319, !dbg !32
  store float %323, ptr addrspace(2) %10, align 4, !dbg !12
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  br i1 %98, label %324, label %328, !dbg !12

324:                                              ; preds = %321
  %325 = load float, ptr addrspace(2) %99, align 8, !dbg !12
  %326 = load float, ptr addrspace(2) %100, align 4, !dbg !12
  %327 = fadd float %325, %326, !dbg !32
  store float %327, ptr addrspace(2) %99, align 8, !dbg !12
  br label %328, !dbg !12

328:                                              ; preds = %324, %321
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !12
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !12
  %329 = load float, ptr addrspace(2) %99, align 8, !dbg !12
  br label %330, !dbg !7

330:                                              ; preds = %328, %330
  %.pn1118 = phi float [ %288, %328 ], [ %346, %330 ]
  %.pn1317 = phi float [ %287, %328 ], [ %345, %330 ]
  %331 = phi i32 [ 1, %328 ], [ %347, %330 ]
  %332 = shl nuw nsw i32 %331, 1, !dbg !14
  %333 = or disjoint i32 %332, %17, !dbg !14
  %334 = or disjoint i32 %333, 1, !dbg !14
  %335 = icmp slt i32 %333, 18, !dbg !30
  %336 = icmp slt i32 %334, 18, !dbg !30
  %337 = getelementptr i64, ptr %111, i32 %332, !dbg !16
  %338 = load i64, ptr %337, align 8, !dbg !16
  %339 = getelementptr i8, ptr %337, i32 8, !dbg !16
  %340 = load i64, ptr %339, align 8, !dbg !16
  %341 = sitofp i64 %338 to float, !dbg !28
  %342 = sitofp i64 %340 to float, !dbg !28
  %343 = select i1 %335, float %341, float 0.000000e+00, !dbg !33
  %344 = select i1 %336, float %342, float 0.000000e+00, !dbg !33
  %345 = fadd float %.pn1317, %343, !dbg !34
  %346 = fadd float %.pn1118, %344, !dbg !34
  %347 = add nuw nsw i32 %331, 1, !dbg !7
  %exitcond24.not = icmp eq i32 %347, 8, !dbg !7
  br i1 %exitcond24.not, label %348, label %330, !dbg !7

348:                                              ; preds = %330
  %349 = fadd float %345, %346, !dbg !34
  store float %349, ptr addrspace(2) %9, align 4, !dbg !7
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %98, label %350, label %354, !dbg !7

350:                                              ; preds = %348
  %351 = load float, ptr addrspace(2) %101, align 8, !dbg !7
  %352 = load float, ptr addrspace(2) %102, align 4, !dbg !7
  %353 = fadd float %351, %352, !dbg !34
  store float %353, ptr addrspace(2) %101, align 8, !dbg !7
  br label %354, !dbg !7

354:                                              ; preds = %350, %348
  call void @llvm.xpu.mfence.v2(i32 7), !dbg !7
  call void @llvm.xpu.csr_set_sync_group(i32 65535), !dbg !7
  br i1 %105, label %355, label %.critedge, !dbg !15

355:                                              ; preds = %354
  %356 = sext i32 %144 to i64, !dbg !35
  %357 = getelementptr float, ptr addrspace(1) %2, i64 %356, !dbg !35
  %358 = load float, ptr addrspace(2) %101, align 8, !dbg !7
  store float %329, ptr %110, align 4, !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %357, ptr nonnull %110, i32 0, i32 4), !dbg !15
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !15
  %359 = getelementptr float, ptr addrspace(1) %3, i64 %356, !dbg !36
  store float %358, ptr %110, align 4, !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %359, ptr nonnull %110, i32 0, i32 4), !dbg !37
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !37
  br label %.critedge, !dbg !37

.critedge:                                        ; preds = %354, %106, %355
  %360 = add i32 %107, %12
  %361 = icmp slt i32 %360, %14
  br i1 %361, label %106, label %._crit_edge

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
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-complete/poolTest")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 7, type: !5, scopeLine: 7, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !10)
!8 = distinct !DILexicalBlockFile(scope: !4, file: !9, discriminator: 0)
!9 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/builds/poolTest/site/triton/language")
!10 = !DILocation(line: 14, column: 33, scope: !11)
!11 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!12 = !DILocation(line: 296, column: 36, scope: !8, inlinedAt: !13)
!13 = !DILocation(line: 13, column: 35, scope: !11)
!14 = !DILocation(line: 8, column: 39, scope: !4)
!15 = !DILocation(line: 16, column: 27, scope: !4)
!16 = !DILocation(line: 12, column: 34, scope: !4)
!17 = !DILocation(line: 11, column: 47, scope: !4)
!18 = !DILocation(line: 8, column: 25, scope: !4)
!19 = !DILocation(line: 8, column: 27, scope: !4)
!20 = !DILocation(line: 10, column: 20, scope: !4)
!21 = !DILocation(line: 11, column: 20, scope: !4)
!22 = !DILocation(line: 11, column: 16, scope: !4)
!23 = !DILocation(line: 11, column: 42, scope: !4)
!24 = !DILocation(line: 11, column: 37, scope: !4)
!25 = !DILocation(line: 11, column: 30, scope: !4)
!26 = !DILocation(line: 12, column: 24, scope: !4)
!27 = !DILocation(line: 12, column: 21, scope: !4)
!28 = !DILocation(line: 12, column: 80, scope: !4)
!29 = !DILocation(line: 13, column: 29, scope: !4)
!30 = !DILocation(line: 10, column: 12, scope: !4)
!31 = !DILocation(line: 13, column: 31, scope: !4)
!32 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !12)
!33 = !DILocation(line: 14, column: 29, scope: !4)
!34 = !DILocation(line: 263, column: 15, scope: !8, inlinedAt: !7)
!35 = !DILocation(line: 16, column: 21, scope: !4)
!36 = !DILocation(line: 17, column: 21, scope: !4)
!37 = !DILocation(line: 17, column: 27, scope: !4)
!38 = !DILocation(line: 15, column: 4, scope: !4)
