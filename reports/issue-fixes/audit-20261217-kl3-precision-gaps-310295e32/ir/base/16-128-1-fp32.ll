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
  %16 = icmp slt i32 %12, 64
  br label %17

17:                                               ; preds = %.lr.ph, %.critedge
  %18 = phi i32 [ %8, %.lr.ph ], [ %221, %.critedge ]
  %19 = sdiv i32 %18, %6
  %20 = sdiv i32 %19, %5
  %21 = alloca [16 x float], align 4, !dbg !8
  %22 = alloca [32 x i64], align 8, !dbg !9
  %23 = alloca [32 x float], align 4, !dbg !10
  %24 = getelementptr inbounds i8, ptr %23, i32 4, !dbg !10
  %25 = getelementptr inbounds i8, ptr %23, i32 8, !dbg !10
  %26 = getelementptr inbounds i8, ptr %23, i32 12, !dbg !10
  %27 = getelementptr inbounds i8, ptr %23, i32 16, !dbg !10
  %28 = getelementptr inbounds i8, ptr %23, i32 20, !dbg !10
  %29 = getelementptr inbounds i8, ptr %23, i32 24, !dbg !10
  %30 = getelementptr inbounds i8, ptr %23, i32 28, !dbg !10
  %31 = getelementptr inbounds i8, ptr %23, i32 32, !dbg !10
  %32 = getelementptr inbounds i8, ptr %23, i32 36, !dbg !10
  %33 = getelementptr inbounds i8, ptr %23, i32 40, !dbg !10
  %34 = getelementptr inbounds i8, ptr %23, i32 44, !dbg !10
  %35 = getelementptr inbounds i8, ptr %23, i32 48, !dbg !10
  %36 = getelementptr inbounds i8, ptr %23, i32 52, !dbg !10
  %37 = getelementptr inbounds i8, ptr %23, i32 56, !dbg !10
  %38 = getelementptr inbounds i8, ptr %23, i32 60, !dbg !10
  %39 = getelementptr inbounds i8, ptr %23, i32 64, !dbg !10
  %40 = getelementptr inbounds i8, ptr %23, i32 68, !dbg !10
  %41 = getelementptr inbounds i8, ptr %23, i32 72, !dbg !10
  %42 = getelementptr inbounds i8, ptr %23, i32 76, !dbg !10
  %43 = getelementptr inbounds i8, ptr %23, i32 80, !dbg !10
  %44 = getelementptr inbounds i8, ptr %23, i32 84, !dbg !10
  %45 = getelementptr inbounds i8, ptr %23, i32 88, !dbg !10
  %46 = getelementptr inbounds i8, ptr %23, i32 92, !dbg !10
  %47 = getelementptr inbounds i8, ptr %23, i32 96, !dbg !10
  %48 = getelementptr inbounds i8, ptr %23, i32 100, !dbg !10
  %49 = getelementptr inbounds i8, ptr %23, i32 104, !dbg !10
  %50 = getelementptr inbounds i8, ptr %23, i32 108, !dbg !10
  %51 = getelementptr inbounds i8, ptr %23, i32 112, !dbg !10
  %52 = getelementptr inbounds i8, ptr %23, i32 116, !dbg !10
  %53 = getelementptr inbounds i8, ptr %23, i32 120, !dbg !10
  %54 = getelementptr inbounds i8, ptr %23, i32 124, !dbg !10
  %55 = shl i32 %20, 7, !dbg !11
  %56 = add i32 %55, %14, !dbg !12
  %57 = add i32 %55, %15, !dbg !12
  %58 = icmp slt i32 %56, 6144, !dbg !13
  %59 = icmp slt i32 %57, 6144, !dbg !13
  br i1 %58, label %.preheader, label %.critedge

.preheader:                                       ; preds = %17, %.preheader
  %60 = phi i32 [ %63, %.preheader ], [ 0, %17 ]
  %.idx22 = shl nuw nsw i32 %60, 3, !dbg !10
  %61 = getelementptr i8, ptr %23, i32 %.idx22, !dbg !10
  store float 0.000000e+00, ptr %61, align 4, !dbg !10
  %62 = getelementptr i8, ptr %61, i32 4, !dbg !10
  store float 0.000000e+00, ptr %62, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %63 = add nuw nsw i32 %60, 1, !dbg !10
  %exitcond.not = icmp eq i32 %63, 16, !dbg !10
  br i1 %exitcond.not, label %64, label %.preheader, !dbg !10

64:                                               ; preds = %.preheader
  %65 = srem i32 %56, 384, !dbg !14
  %66 = srem i32 %57, 384, !dbg !14
  %67 = sext i32 %65 to i64, !dbg !15
  %68 = getelementptr float, ptr addrspace(1) %0, i64 %67, !dbg !15
  %69 = sext i32 %66 to i64, !dbg !15
  %70 = getelementptr float, ptr addrspace(1) %0, i64 %69, !dbg !15
  %71 = sdiv i32 %56, 384, !dbg !16
  %72 = sdiv i32 %57, 384, !dbg !16
  %73 = mul i32 %71, 6144, !dbg !17
  %74 = mul i32 %72, 6144, !dbg !17
  %75 = add i32 %73, 2304, !dbg !18
  %76 = add i32 %73, 2688, !dbg !18
  %77 = add i32 %73, 3072, !dbg !18
  %78 = add i32 %73, 3456, !dbg !18
  %79 = add i32 %73, 3840, !dbg !18
  %80 = add i32 %73, 4224, !dbg !18
  %81 = add i32 %73, 4608, !dbg !18
  %82 = add i32 %73, 4992, !dbg !18
  %83 = add i32 %73, 5376, !dbg !18
  %84 = add i32 %73, 5760, !dbg !18
  %85 = add i32 %74, 2304, !dbg !18
  %86 = add i32 %74, 2688, !dbg !18
  %87 = add i32 %74, 3072, !dbg !18
  %88 = add i32 %74, 3456, !dbg !18
  %89 = add i32 %74, 3840, !dbg !18
  %90 = add i32 %74, 4224, !dbg !18
  %91 = add i32 %74, 4608, !dbg !18
  %92 = add i32 %74, 4992, !dbg !18
  %93 = add i32 %74, 5376, !dbg !18
  %94 = add i32 %74, 5760, !dbg !18
  %95 = sext i32 %73 to i64, !dbg !18
  %96 = getelementptr float, ptr addrspace(1) %68, i64 %95, !dbg !18
  %97 = getelementptr i8, ptr addrspace(1) %96, i64 1536, !dbg !18
  %98 = getelementptr i8, ptr addrspace(1) %96, i64 3072, !dbg !18
  %99 = getelementptr i8, ptr addrspace(1) %96, i64 4608, !dbg !18
  %100 = getelementptr i8, ptr addrspace(1) %96, i64 6144, !dbg !18
  %101 = getelementptr i8, ptr addrspace(1) %96, i64 7680, !dbg !18
  %102 = sext i32 %75 to i64, !dbg !18
  %103 = getelementptr float, ptr addrspace(1) %68, i64 %102, !dbg !18
  %104 = sext i32 %76 to i64, !dbg !18
  %105 = getelementptr float, ptr addrspace(1) %68, i64 %104, !dbg !18
  %106 = sext i32 %77 to i64, !dbg !18
  %107 = getelementptr float, ptr addrspace(1) %68, i64 %106, !dbg !18
  %108 = sext i32 %78 to i64, !dbg !18
  %109 = getelementptr float, ptr addrspace(1) %68, i64 %108, !dbg !18
  %110 = sext i32 %79 to i64, !dbg !18
  %111 = getelementptr float, ptr addrspace(1) %68, i64 %110, !dbg !18
  %112 = sext i32 %80 to i64, !dbg !18
  %113 = getelementptr float, ptr addrspace(1) %68, i64 %112, !dbg !18
  %114 = sext i32 %81 to i64, !dbg !18
  %115 = getelementptr float, ptr addrspace(1) %68, i64 %114, !dbg !18
  %116 = sext i32 %82 to i64, !dbg !18
  %117 = getelementptr float, ptr addrspace(1) %68, i64 %116, !dbg !18
  %118 = sext i32 %83 to i64, !dbg !18
  %119 = getelementptr float, ptr addrspace(1) %68, i64 %118, !dbg !18
  %120 = sext i32 %84 to i64, !dbg !18
  %121 = getelementptr float, ptr addrspace(1) %68, i64 %120, !dbg !18
  %122 = sext i32 %74 to i64, !dbg !18
  %123 = getelementptr float, ptr addrspace(1) %70, i64 %122, !dbg !18
  %124 = getelementptr i8, ptr addrspace(1) %123, i64 1536, !dbg !18
  %125 = getelementptr i8, ptr addrspace(1) %123, i64 3072, !dbg !18
  %126 = getelementptr i8, ptr addrspace(1) %123, i64 4608, !dbg !18
  %127 = getelementptr i8, ptr addrspace(1) %123, i64 6144, !dbg !18
  %128 = getelementptr i8, ptr addrspace(1) %123, i64 7680, !dbg !18
  %129 = sext i32 %85 to i64, !dbg !18
  %130 = getelementptr float, ptr addrspace(1) %70, i64 %129, !dbg !18
  %131 = sext i32 %86 to i64, !dbg !18
  %132 = getelementptr float, ptr addrspace(1) %70, i64 %131, !dbg !18
  %133 = sext i32 %87 to i64, !dbg !18
  %134 = getelementptr float, ptr addrspace(1) %70, i64 %133, !dbg !18
  %135 = sext i32 %88 to i64, !dbg !18
  %136 = getelementptr float, ptr addrspace(1) %70, i64 %135, !dbg !18
  %137 = sext i32 %89 to i64, !dbg !18
  %138 = getelementptr float, ptr addrspace(1) %70, i64 %137, !dbg !18
  %139 = sext i32 %90 to i64, !dbg !18
  %140 = getelementptr float, ptr addrspace(1) %70, i64 %139, !dbg !18
  %141 = sext i32 %91 to i64, !dbg !18
  %142 = getelementptr float, ptr addrspace(1) %70, i64 %141, !dbg !18
  %143 = sext i32 %92 to i64, !dbg !18
  %144 = getelementptr float, ptr addrspace(1) %70, i64 %143, !dbg !18
  %145 = sext i32 %93 to i64, !dbg !18
  %146 = getelementptr float, ptr addrspace(1) %70, i64 %145, !dbg !18
  %147 = sext i32 %94 to i64, !dbg !18
  %148 = getelementptr float, ptr addrspace(1) %70, i64 %147, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %96, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %24, ptr addrspace(1) %97, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %25, ptr addrspace(1) %98, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %26, ptr addrspace(1) %99, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %27, ptr addrspace(1) %100, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %28, ptr addrspace(1) %101, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %29, ptr addrspace(1) %103, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %30, ptr addrspace(1) %105, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %31, ptr addrspace(1) %107, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %32, ptr addrspace(1) %109, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %33, ptr addrspace(1) %111, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %113, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %115, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %117, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %119, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %121, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %123, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %124, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %125, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %126, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %127, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %128, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %130, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %132, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %134, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %138, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %140, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %142, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %146, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %148, i32 0, i32 4), !dbg !10
  br label %149, !dbg !9

149:                                              ; preds = %64, %149
  %150 = phi i32 [ 0, %64 ], [ %155, %149 ]
  %.idx21 = shl nuw nsw i32 %150, 4, !dbg !9
  %151 = getelementptr i8, ptr %22, i32 %.idx21, !dbg !9
  store i32 0, ptr %151, align 8, !dbg !9
  %152 = getelementptr inbounds i32, ptr %151, i32 1, !dbg !9
  store i32 0, ptr %152, align 8, !dbg !9
  %153 = getelementptr inbounds i32, ptr %151, i32 2, !dbg !9
  store i32 0, ptr %153, align 8, !dbg !9
  %154 = getelementptr inbounds i32, ptr %151, i32 3, !dbg !9
  store i32 0, ptr %154, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %155 = add nuw nsw i32 %150, 1, !dbg !9
  %exitcond38.not = icmp eq i32 %155, 16, !dbg !9
  br i1 %exitcond38.not, label %156, label %149, !dbg !9

156:                                              ; preds = %149
  %157 = shl nsw i32 %71, 4, !dbg !19
  %158 = sext i32 %157 to i64, !dbg !20
  %159 = getelementptr i64, ptr addrspace(1) %1, i64 %158, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %22, ptr addrspace(1) %159, i32 0, i32 256), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %160 = load i64, ptr %22, align 8, !dbg !9
  %161 = sitofp i64 %160 to float, !dbg !21
  %162 = load float, ptr %23, align 4, !dbg !10
  %163 = load float, ptr %24, align 4, !dbg !10
  %164 = load float, ptr %39, align 4, !dbg !10
  %165 = load float, ptr %40, align 4, !dbg !10
  %166 = fmul float %162, %161, !dbg !22
  %167 = fmul float %163, %161, !dbg !22
  %168 = fmul float %164, %161, !dbg !22
  %169 = fmul float %165, %161, !dbg !22
  %170 = select i1 %59, float %168, float 0.000000e+00, !dbg !23
  %171 = select i1 %59, float %169, float 0.000000e+00, !dbg !23
  br label %172, !dbg !24

172:                                              ; preds = %156, %172
  %.pn626 = phi float [ %171, %156 ], [ %195, %172 ]
  %.pn825 = phi float [ %170, %156 ], [ %194, %172 ]
  %.pn1024 = phi float [ %167, %156 ], [ %193, %172 ]
  %.pn1223 = phi float [ %166, %156 ], [ %192, %172 ]
  %173 = phi i32 [ 1, %156 ], [ %196, %172 ]
  %174 = shl nuw nsw i32 %173, 1, !dbg !7
  %175 = getelementptr i64, ptr %22, i32 %174, !dbg !9
  %176 = load i64, ptr %175, align 8, !dbg !9
  %177 = sitofp i64 %176 to float, !dbg !21
  %178 = getelementptr float, ptr %23, i32 %174, !dbg !10
  %179 = load float, ptr %178, align 4, !dbg !10
  %180 = getelementptr i8, ptr %178, i32 4, !dbg !10
  %181 = load float, ptr %180, align 4, !dbg !10
  %182 = getelementptr i8, ptr %178, i32 64, !dbg !10
  %183 = load float, ptr %182, align 4, !dbg !10
  %184 = getelementptr i8, ptr %178, i32 68, !dbg !10
  %185 = load float, ptr %184, align 4, !dbg !10
  %186 = fmul float %179, %177, !dbg !22
  %187 = fmul float %181, %177, !dbg !22
  %188 = fmul float %183, %177, !dbg !22
  %189 = fmul float %185, %177, !dbg !22
  %190 = select i1 %59, float %188, float 0.000000e+00, !dbg !23
  %191 = select i1 %59, float %189, float 0.000000e+00, !dbg !23
  %192 = fadd float %.pn1223, %186, !dbg !29
  %193 = fadd float %.pn1024, %187, !dbg !29
  %194 = fadd float %.pn825, %190, !dbg !29
  %195 = fadd float %.pn626, %191, !dbg !29
  %196 = add nuw nsw i32 %173, 1, !dbg !24
  %exitcond39.not = icmp eq i32 %196, 8, !dbg !24
  br i1 %exitcond39.not, label %197, label %172, !dbg !24

197:                                              ; preds = %172
  %198 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %199 = select i1 %59, float %161, float 0.000000e+00, !dbg !30
  br label %200, !dbg !31

200:                                              ; preds = %197, %200
  %.pn1430 = phi float [ %199, %197 ], [ %209, %200 ]
  %.pn1629 = phi float [ %199, %197 ], [ %208, %200 ]
  %.pn1828 = phi float [ %161, %197 ], [ %207, %200 ]
  %.pn2027 = phi float [ %161, %197 ], [ %206, %200 ]
  %201 = phi i32 [ 1, %197 ], [ %210, %200 ]
  %.idx = shl nuw nsw i32 %201, 4, !dbg !9
  %202 = getelementptr i8, ptr %22, i32 %.idx, !dbg !9
  %203 = load i64, ptr %202, align 8, !dbg !9
  %204 = sitofp i64 %203 to float, !dbg !21
  %205 = select i1 %59, float %204, float 0.000000e+00, !dbg !30
  %206 = fadd float %.pn2027, %204, !dbg !33
  %207 = fadd float %.pn1828, %204, !dbg !33
  %208 = fadd float %.pn1629, %205, !dbg !33
  %209 = fadd float %.pn1430, %205, !dbg !33
  %210 = add nuw nsw i32 %201, 1, !dbg !31
  %exitcond40.not = icmp eq i32 %210, 8, !dbg !31
  br i1 %exitcond40.not, label %211, label %200, !dbg !31

211:                                              ; preds = %200
  br i1 %16, label %212, label %.critedge, !dbg !8

212:                                              ; preds = %211
  %213 = fadd float %194, %195, !dbg !29
  %214 = fadd float %192, %193, !dbg !29
  %215 = sext i32 %56 to i64, !dbg !34
  %216 = getelementptr float, ptr addrspace(1) %2, i64 %215, !dbg !34
  %217 = fadd float %208, %209, !dbg !33
  %218 = fadd float %206, %207, !dbg !33
  store float %214, ptr %21, align 4, !dbg !8
  %219 = getelementptr inbounds i8, ptr %21, i32 4, !dbg !8
  store float %213, ptr %219, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %216, ptr nonnull %21, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %220 = getelementptr float, ptr addrspace(1) %3, i64 %215, !dbg !35
  store float %218, ptr %21, align 4, !dbg !36
  store float %217, ptr %219, align 4, !dbg !36
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !36
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %220, ptr nonnull %21, i32 0, i32 8), !dbg !36
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !36
  br label %.critedge, !dbg !36

.critedge:                                        ; preds = %211, %17, %212
  %221 = add i32 %18, %9
  %222 = icmp slt i32 %221, %11
  br i1 %222, label %17, label %._crit_edge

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
!1 = !DIFile(filename: "probe.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/pool-isolate/base")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_pool2, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_pool2", linkageName: "_pool2", scope: !1, file: !1, line: 5, type: !5, scopeLine: 5, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 7, column: 18, scope: !4)
!8 = !DILocation(line: 14, column: 27, scope: !4)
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
!29 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !24)
!30 = !DILocation(line: 12, column: 29, scope: !4)
!31 = !DILocation(line: 296, column: 36, scope: !25, inlinedAt: !32)
!32 = !DILocation(line: 12, column: 33, scope: !28)
!33 = !DILocation(line: 263, column: 15, scope: !25, inlinedAt: !31)
!34 = !DILocation(line: 14, column: 21, scope: !4)
!35 = !DILocation(line: 15, column: 21, scope: !4)
!36 = !DILocation(line: 15, column: 27, scope: !4)
!37 = !DILocation(line: 13, column: 4, scope: !4)
