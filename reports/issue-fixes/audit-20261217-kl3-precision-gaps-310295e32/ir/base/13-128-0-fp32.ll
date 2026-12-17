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
  %16 = getelementptr i8, ptr addrspace(1) %1, i64 104
  %17 = icmp slt i32 %12, 64
  br label %18

18:                                               ; preds = %.lr.ph, %.critedge
  %19 = phi i32 [ %8, %.lr.ph ], [ %239, %.critedge ]
  %20 = sdiv i32 %19, %6
  %21 = sdiv i32 %20, %5
  %22 = alloca [16 x float], align 4, !dbg !8
  %23 = alloca [32 x i64], align 8, !dbg !9
  %24 = getelementptr inbounds i8, ptr %23, i32 128, !dbg !9
  %25 = alloca [32 x float], align 4, !dbg !10
  %26 = getelementptr inbounds i8, ptr %25, i32 4, !dbg !10
  %27 = getelementptr inbounds i8, ptr %25, i32 8, !dbg !10
  %28 = getelementptr inbounds i8, ptr %25, i32 12, !dbg !10
  %29 = getelementptr inbounds i8, ptr %25, i32 16, !dbg !10
  %30 = getelementptr inbounds i8, ptr %25, i32 20, !dbg !10
  %31 = getelementptr inbounds i8, ptr %25, i32 24, !dbg !10
  %32 = getelementptr inbounds i8, ptr %25, i32 28, !dbg !10
  %33 = getelementptr inbounds i8, ptr %25, i32 32, !dbg !10
  %34 = getelementptr inbounds i8, ptr %25, i32 36, !dbg !10
  %35 = getelementptr inbounds i8, ptr %25, i32 40, !dbg !10
  %36 = getelementptr inbounds i8, ptr %25, i32 44, !dbg !10
  %37 = getelementptr inbounds i8, ptr %25, i32 48, !dbg !10
  %38 = getelementptr inbounds i8, ptr %25, i32 52, !dbg !10
  %39 = getelementptr inbounds i8, ptr %25, i32 56, !dbg !10
  %40 = getelementptr inbounds i8, ptr %25, i32 60, !dbg !10
  %41 = getelementptr inbounds i8, ptr %25, i32 64, !dbg !10
  %42 = getelementptr inbounds i8, ptr %25, i32 68, !dbg !10
  %43 = getelementptr inbounds i8, ptr %25, i32 72, !dbg !10
  %44 = getelementptr inbounds i8, ptr %25, i32 76, !dbg !10
  %45 = getelementptr inbounds i8, ptr %25, i32 80, !dbg !10
  %46 = getelementptr inbounds i8, ptr %25, i32 84, !dbg !10
  %47 = getelementptr inbounds i8, ptr %25, i32 88, !dbg !10
  %48 = getelementptr inbounds i8, ptr %25, i32 92, !dbg !10
  %49 = getelementptr inbounds i8, ptr %25, i32 96, !dbg !10
  %50 = getelementptr inbounds i8, ptr %25, i32 100, !dbg !10
  %51 = getelementptr inbounds i8, ptr %25, i32 104, !dbg !10
  %52 = getelementptr inbounds i8, ptr %25, i32 108, !dbg !10
  %53 = getelementptr inbounds i8, ptr %25, i32 112, !dbg !10
  %54 = getelementptr inbounds i8, ptr %25, i32 116, !dbg !10
  %55 = getelementptr inbounds i8, ptr %25, i32 120, !dbg !10
  %56 = getelementptr inbounds i8, ptr %25, i32 124, !dbg !10
  %57 = shl i32 %21, 7, !dbg !11
  %58 = add i32 %57, %14, !dbg !12
  %59 = add i32 %57, %15, !dbg !12
  %60 = icmp slt i32 %58, 6144, !dbg !13
  %61 = icmp slt i32 %59, 6144, !dbg !13
  br i1 %60, label %.preheader, label %.critedge

.preheader:                                       ; preds = %18, %.preheader
  %62 = phi i32 [ %65, %.preheader ], [ 0, %18 ]
  %.idx21 = shl nuw nsw i32 %62, 3, !dbg !10
  %63 = getelementptr i8, ptr %25, i32 %.idx21, !dbg !10
  store float 0.000000e+00, ptr %63, align 4, !dbg !10
  %64 = getelementptr i8, ptr %63, i32 4, !dbg !10
  store float 0.000000e+00, ptr %64, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %65 = add nuw nsw i32 %62, 1, !dbg !10
  %exitcond.not = icmp eq i32 %65, 16, !dbg !10
  br i1 %exitcond.not, label %66, label %.preheader, !dbg !10

66:                                               ; preds = %.preheader
  %67 = srem i32 %58, 384, !dbg !14
  %68 = srem i32 %59, 384, !dbg !14
  %69 = sext i32 %67 to i64, !dbg !15
  %70 = getelementptr float, ptr addrspace(1) %0, i64 %69, !dbg !15
  %71 = sext i32 %68 to i64, !dbg !15
  %72 = getelementptr float, ptr addrspace(1) %0, i64 %71, !dbg !15
  %73 = sdiv i32 %58, 384, !dbg !16
  %74 = sdiv i32 %59, 384, !dbg !16
  %75 = mul i32 %73, 4992, !dbg !17
  %76 = mul i32 %74, 4992, !dbg !17
  %77 = add i32 %75, 384, !dbg !18
  %78 = add i32 %75, 768, !dbg !18
  %79 = add i32 %75, 1152, !dbg !18
  %80 = add i32 %75, 1536, !dbg !18
  %81 = add i32 %75, 1920, !dbg !18
  %82 = add i32 %75, 2304, !dbg !18
  %83 = add i32 %75, 2688, !dbg !18
  %84 = add i32 %75, 3072, !dbg !18
  %85 = add i32 %75, 3456, !dbg !18
  %86 = add i32 %75, 3840, !dbg !18
  %87 = add i32 %75, 4224, !dbg !18
  %88 = add i32 %75, 4608, !dbg !18
  %89 = add i32 %76, 384, !dbg !18
  %90 = add i32 %76, 768, !dbg !18
  %91 = add i32 %76, 1152, !dbg !18
  %92 = add i32 %76, 1536, !dbg !18
  %93 = add i32 %76, 1920, !dbg !18
  %94 = add i32 %76, 2304, !dbg !18
  %95 = add i32 %76, 2688, !dbg !18
  %96 = add i32 %76, 3072, !dbg !18
  %97 = add i32 %76, 3456, !dbg !18
  %98 = add i32 %76, 3840, !dbg !18
  %99 = add i32 %76, 4224, !dbg !18
  %100 = add i32 %76, 4608, !dbg !18
  %101 = sext i32 %75 to i64, !dbg !18
  %102 = getelementptr float, ptr addrspace(1) %70, i64 %101, !dbg !18
  %103 = sext i32 %77 to i64, !dbg !18
  %104 = getelementptr float, ptr addrspace(1) %70, i64 %103, !dbg !18
  %105 = sext i32 %78 to i64, !dbg !18
  %106 = getelementptr float, ptr addrspace(1) %70, i64 %105, !dbg !18
  %107 = sext i32 %79 to i64, !dbg !18
  %108 = getelementptr float, ptr addrspace(1) %70, i64 %107, !dbg !18
  %109 = sext i32 %80 to i64, !dbg !18
  %110 = getelementptr float, ptr addrspace(1) %70, i64 %109, !dbg !18
  %111 = sext i32 %81 to i64, !dbg !18
  %112 = getelementptr float, ptr addrspace(1) %70, i64 %111, !dbg !18
  %113 = sext i32 %82 to i64, !dbg !18
  %114 = getelementptr float, ptr addrspace(1) %70, i64 %113, !dbg !18
  %115 = sext i32 %83 to i64, !dbg !18
  %116 = getelementptr float, ptr addrspace(1) %70, i64 %115, !dbg !18
  %117 = sext i32 %84 to i64, !dbg !18
  %118 = getelementptr float, ptr addrspace(1) %70, i64 %117, !dbg !18
  %119 = sext i32 %85 to i64, !dbg !18
  %120 = getelementptr float, ptr addrspace(1) %70, i64 %119, !dbg !18
  %121 = sext i32 %86 to i64, !dbg !18
  %122 = getelementptr float, ptr addrspace(1) %70, i64 %121, !dbg !18
  %123 = sext i32 %87 to i64, !dbg !18
  %124 = getelementptr float, ptr addrspace(1) %70, i64 %123, !dbg !18
  %125 = sext i32 %88 to i64, !dbg !18
  %126 = getelementptr float, ptr addrspace(1) %70, i64 %125, !dbg !18
  %127 = sext i32 %76 to i64, !dbg !18
  %128 = getelementptr float, ptr addrspace(1) %72, i64 %127, !dbg !18
  %129 = sext i32 %89 to i64, !dbg !18
  %130 = getelementptr float, ptr addrspace(1) %72, i64 %129, !dbg !18
  %131 = sext i32 %90 to i64, !dbg !18
  %132 = getelementptr float, ptr addrspace(1) %72, i64 %131, !dbg !18
  %133 = sext i32 %91 to i64, !dbg !18
  %134 = getelementptr float, ptr addrspace(1) %72, i64 %133, !dbg !18
  %135 = sext i32 %92 to i64, !dbg !18
  %136 = getelementptr float, ptr addrspace(1) %72, i64 %135, !dbg !18
  %137 = sext i32 %93 to i64, !dbg !18
  %138 = getelementptr float, ptr addrspace(1) %72, i64 %137, !dbg !18
  %139 = sext i32 %94 to i64, !dbg !18
  %140 = getelementptr float, ptr addrspace(1) %72, i64 %139, !dbg !18
  %141 = sext i32 %95 to i64, !dbg !18
  %142 = getelementptr float, ptr addrspace(1) %72, i64 %141, !dbg !18
  %143 = sext i32 %96 to i64, !dbg !18
  %144 = getelementptr float, ptr addrspace(1) %72, i64 %143, !dbg !18
  %145 = sext i32 %97 to i64, !dbg !18
  %146 = getelementptr float, ptr addrspace(1) %72, i64 %145, !dbg !18
  %147 = sext i32 %98 to i64, !dbg !18
  %148 = getelementptr float, ptr addrspace(1) %72, i64 %147, !dbg !18
  %149 = sext i32 %99 to i64, !dbg !18
  %150 = getelementptr float, ptr addrspace(1) %72, i64 %149, !dbg !18
  %151 = sext i32 %100 to i64, !dbg !18
  %152 = getelementptr float, ptr addrspace(1) %72, i64 %151, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %25, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %26, ptr addrspace(1) %104, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %27, ptr addrspace(1) %106, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %28, ptr addrspace(1) %108, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %29, ptr addrspace(1) %110, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %30, ptr addrspace(1) %112, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %31, ptr addrspace(1) %114, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %32, ptr addrspace(1) %116, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %33, ptr addrspace(1) %118, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %120, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %122, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %124, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %126, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %128, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %130, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %132, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %134, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %138, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %140, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %142, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %146, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %148, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %150, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %152, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %102, i32 0, i32 4), !dbg !10
  br label %153, !dbg !9

153:                                              ; preds = %66, %153
  %154 = phi i32 [ 0, %66 ], [ %159, %153 ]
  %.idx = shl nuw nsw i32 %154, 4, !dbg !9
  %155 = getelementptr i8, ptr %23, i32 %.idx, !dbg !9
  store i32 0, ptr %155, align 8, !dbg !9
  %156 = getelementptr inbounds i32, ptr %155, i32 1, !dbg !9
  store i32 0, ptr %156, align 8, !dbg !9
  %157 = getelementptr inbounds i32, ptr %155, i32 2, !dbg !9
  store i32 0, ptr %157, align 8, !dbg !9
  %158 = getelementptr inbounds i32, ptr %155, i32 3, !dbg !9
  store i32 0, ptr %158, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %159 = add nuw nsw i32 %154, 1, !dbg !9
  %exitcond37.not = icmp eq i32 %159, 16, !dbg !9
  br i1 %exitcond37.not, label %160, label %153, !dbg !9

160:                                              ; preds = %153
  %161 = mul nsw i32 %73, 13, !dbg !19
  %162 = sext i32 %161 to i64, !dbg !20
  %163 = getelementptr i64, ptr addrspace(1) %1, i64 %162, !dbg !20
  %164 = getelementptr i64, ptr addrspace(1) %16, i64 %162, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %163, i32 0, i32 104), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %24, ptr addrspace(1) %164, i32 0, i32 104), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %165 = load i64, ptr %23, align 8, !dbg !9
  %166 = sitofp i64 %165 to float, !dbg !21
  %167 = load float, ptr %25, align 4, !dbg !10
  %168 = load float, ptr %26, align 4, !dbg !10
  %169 = load float, ptr %41, align 4, !dbg !10
  %170 = load float, ptr %42, align 4, !dbg !10
  %171 = fmul float %167, %166, !dbg !22
  %172 = fmul float %168, %166, !dbg !22
  %173 = fmul float %169, %166, !dbg !22
  %174 = fmul float %170, %166, !dbg !22
  %175 = select i1 %61, float %173, float 0.000000e+00, !dbg !23
  %176 = select i1 %61, float %174, float 0.000000e+00, !dbg !23
  br label %177, !dbg !24

177:                                              ; preds = %160, %177
  %.pn625 = phi float [ %176, %160 ], [ %206, %177 ]
  %.pn824 = phi float [ %175, %160 ], [ %205, %177 ]
  %.pn1023 = phi float [ %172, %160 ], [ %204, %177 ]
  %.pn1222 = phi float [ %171, %160 ], [ %203, %177 ]
  %178 = phi i32 [ 1, %160 ], [ %207, %177 ]
  %179 = shl nuw nsw i32 %178, 1, !dbg !7
  %180 = icmp ne i32 %178, 7, !dbg !29
  %181 = icmp ult i32 %178, 6, !dbg !29
  %182 = and i1 %61, %180, !dbg !30
  %183 = and i1 %61, %181, !dbg !30
  %184 = getelementptr i64, ptr %23, i32 %179, !dbg !9
  %185 = load i64, ptr %184, align 8, !dbg !9
  %186 = sitofp i64 %185 to float, !dbg !21
  %187 = getelementptr float, ptr %25, i32 %179, !dbg !10
  %188 = load float, ptr %187, align 4, !dbg !10
  %189 = getelementptr i8, ptr %187, i32 4, !dbg !10
  %190 = load float, ptr %189, align 4, !dbg !10
  %191 = getelementptr i8, ptr %187, i32 64, !dbg !10
  %192 = load float, ptr %191, align 4, !dbg !10
  %193 = getelementptr i8, ptr %187, i32 68, !dbg !10
  %194 = load float, ptr %193, align 4, !dbg !10
  %195 = fmul float %188, %186, !dbg !22
  %196 = fmul float %190, %186, !dbg !22
  %197 = fmul float %192, %186, !dbg !22
  %198 = fmul float %194, %186, !dbg !22
  %199 = select i1 %180, float %195, float 0.000000e+00, !dbg !23
  %200 = select i1 %181, float %196, float 0.000000e+00, !dbg !23
  %201 = select i1 %182, float %197, float 0.000000e+00, !dbg !23
  %202 = select i1 %183, float %198, float 0.000000e+00, !dbg !23
  %203 = fadd float %.pn1222, %199, !dbg !31
  %204 = fadd float %.pn1023, %200, !dbg !31
  %205 = fadd float %.pn824, %201, !dbg !31
  %206 = fadd float %.pn625, %202, !dbg !31
  %207 = add nuw nsw i32 %178, 1, !dbg !24
  %exitcond38.not = icmp eq i32 %207, 8, !dbg !24
  br i1 %exitcond38.not, label %208, label %177, !dbg !24

208:                                              ; preds = %177
  %209 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %210 = select i1 %61, float %166, float 0.000000e+00, !dbg !32
  br label %211, !dbg !33

211:                                              ; preds = %208, %211
  %.pn1429 = phi float [ %210, %208 ], [ %227, %211 ]
  %.pn1628 = phi float [ %210, %208 ], [ %226, %211 ]
  %.pn1827 = phi float [ %166, %208 ], [ %225, %211 ]
  %.pn2026 = phi float [ %166, %208 ], [ %224, %211 ]
  %212 = phi i32 [ 1, %208 ], [ %228, %211 ]
  %213 = icmp ne i32 %212, 7, !dbg !29
  %214 = icmp ult i32 %212, 6, !dbg !29
  %215 = and i1 %61, %213, !dbg !30
  %216 = and i1 %61, %214, !dbg !30
  %.idx43 = shl i32 %212, 4, !dbg !9
  %217 = getelementptr i8, ptr %23, i32 %.idx43, !dbg !9
  %218 = load i64, ptr %217, align 8, !dbg !9
  %219 = sitofp i64 %218 to float, !dbg !21
  %220 = select i1 %213, float %219, float 0.000000e+00, !dbg !32
  %221 = select i1 %214, float %219, float 0.000000e+00, !dbg !32
  %222 = select i1 %215, float %219, float 0.000000e+00, !dbg !32
  %223 = select i1 %216, float %219, float 0.000000e+00, !dbg !32
  %224 = fadd float %.pn2026, %220, !dbg !35
  %225 = fadd float %.pn1827, %221, !dbg !35
  %226 = fadd float %.pn1628, %222, !dbg !35
  %227 = fadd float %.pn1429, %223, !dbg !35
  %228 = add nuw nsw i32 %212, 1, !dbg !33
  %exitcond39.not = icmp eq i32 %228, 8, !dbg !33
  br i1 %exitcond39.not, label %229, label %211, !dbg !33

229:                                              ; preds = %211
  br i1 %17, label %230, label %.critedge, !dbg !8

230:                                              ; preds = %229
  %231 = fadd float %205, %206, !dbg !31
  %232 = fadd float %203, %204, !dbg !31
  %233 = sext i32 %58 to i64, !dbg !36
  %234 = getelementptr float, ptr addrspace(1) %2, i64 %233, !dbg !36
  %235 = fadd float %226, %227, !dbg !35
  %236 = fadd float %224, %225, !dbg !35
  store float %232, ptr %22, align 4, !dbg !8
  %237 = getelementptr inbounds i8, ptr %22, i32 4, !dbg !8
  store float %231, ptr %237, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %234, ptr nonnull %22, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %238 = getelementptr float, ptr addrspace(1) %3, i64 %233, !dbg !37
  store float %236, ptr %22, align 4, !dbg !38
  store float %235, ptr %237, align 4, !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %238, ptr nonnull %22, i32 0, i32 8), !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  br label %.critedge, !dbg !38

.critedge:                                        ; preds = %229, %18, %230
  %239 = add i32 %19, %9
  %240 = icmp slt i32 %239, %11
  br i1 %240, label %18, label %._crit_edge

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
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-isolate/base")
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
!26 = !DIFile(filename: "standard.py", directory: "/home/f/Documents/FlagTree/work/2026-12-16/issue-pr-summary/concise/grouped/official-final/builds/base/site/triton/language")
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
