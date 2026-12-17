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
  %16 = getelementptr i8, ptr addrspace(1) %1, i64 144
  %17 = icmp slt i32 %12, 64
  br label %18

18:                                               ; preds = %.lr.ph, %.critedge
  %19 = phi i32 [ %8, %.lr.ph ], [ %295, %.critedge ]
  %20 = sdiv i32 %19, %6
  %21 = sdiv i32 %20, %5
  %22 = alloca [16 x float], align 4, !dbg !8
  %23 = alloca [64 x i64], align 8, !dbg !9
  %24 = getelementptr inbounds i8, ptr %23, i32 256, !dbg !9
  %25 = alloca [64 x float], align 4, !dbg !10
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
  %57 = getelementptr inbounds i8, ptr %25, i32 128, !dbg !10
  %58 = getelementptr inbounds i8, ptr %25, i32 132, !dbg !10
  %59 = getelementptr inbounds i8, ptr %25, i32 136, !dbg !10
  %60 = getelementptr inbounds i8, ptr %25, i32 140, !dbg !10
  %61 = getelementptr inbounds i8, ptr %25, i32 144, !dbg !10
  %62 = getelementptr inbounds i8, ptr %25, i32 148, !dbg !10
  %63 = getelementptr inbounds i8, ptr %25, i32 152, !dbg !10
  %64 = getelementptr inbounds i8, ptr %25, i32 156, !dbg !10
  %65 = getelementptr inbounds i8, ptr %25, i32 160, !dbg !10
  %66 = getelementptr inbounds i8, ptr %25, i32 164, !dbg !10
  %67 = getelementptr inbounds i8, ptr %25, i32 168, !dbg !10
  %68 = getelementptr inbounds i8, ptr %25, i32 172, !dbg !10
  %69 = getelementptr inbounds i8, ptr %25, i32 176, !dbg !10
  %70 = getelementptr inbounds i8, ptr %25, i32 180, !dbg !10
  %71 = getelementptr inbounds i8, ptr %25, i32 184, !dbg !10
  %72 = getelementptr inbounds i8, ptr %25, i32 188, !dbg !10
  %73 = getelementptr inbounds i8, ptr %25, i32 192, !dbg !10
  %74 = getelementptr inbounds i8, ptr %25, i32 196, !dbg !10
  %75 = getelementptr inbounds i8, ptr %25, i32 200, !dbg !10
  %76 = getelementptr inbounds i8, ptr %25, i32 204, !dbg !10
  %77 = getelementptr inbounds i8, ptr %25, i32 208, !dbg !10
  %78 = getelementptr inbounds i8, ptr %25, i32 212, !dbg !10
  %79 = getelementptr inbounds i8, ptr %25, i32 216, !dbg !10
  %80 = getelementptr inbounds i8, ptr %25, i32 220, !dbg !10
  %81 = getelementptr inbounds i8, ptr %25, i32 224, !dbg !10
  %82 = getelementptr inbounds i8, ptr %25, i32 228, !dbg !10
  %83 = getelementptr inbounds i8, ptr %25, i32 232, !dbg !10
  %84 = getelementptr inbounds i8, ptr %25, i32 236, !dbg !10
  %85 = getelementptr inbounds i8, ptr %25, i32 240, !dbg !10
  %86 = getelementptr inbounds i8, ptr %25, i32 244, !dbg !10
  %87 = getelementptr inbounds i8, ptr %25, i32 248, !dbg !10
  %88 = getelementptr inbounds i8, ptr %25, i32 252, !dbg !10
  %89 = shl i32 %21, 7, !dbg !11
  %90 = add i32 %89, %14, !dbg !12
  %91 = add i32 %89, %15, !dbg !12
  %92 = icmp slt i32 %90, 6144, !dbg !13
  %93 = icmp slt i32 %91, 6144, !dbg !13
  br i1 %92, label %.preheader, label %.critedge

.preheader:                                       ; preds = %18, %.preheader
  %94 = phi i32 [ %97, %.preheader ], [ 0, %18 ]
  %.idx22 = shl nuw nsw i32 %94, 3, !dbg !10
  %95 = getelementptr i8, ptr %25, i32 %.idx22, !dbg !10
  store float 0.000000e+00, ptr %95, align 4, !dbg !10
  %96 = getelementptr i8, ptr %95, i32 4, !dbg !10
  store float 0.000000e+00, ptr %96, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %97 = add nuw nsw i32 %94, 1, !dbg !10
  %exitcond.not = icmp eq i32 %97, 32, !dbg !10
  br i1 %exitcond.not, label %98, label %.preheader, !dbg !10

98:                                               ; preds = %.preheader
  %99 = srem i32 %90, 384, !dbg !14
  %100 = srem i32 %91, 384, !dbg !14
  %101 = sext i32 %99 to i64, !dbg !15
  %102 = getelementptr float, ptr addrspace(1) %0, i64 %101, !dbg !15
  %103 = sext i32 %100 to i64, !dbg !15
  %104 = getelementptr float, ptr addrspace(1) %0, i64 %103, !dbg !15
  %105 = sdiv i32 %90, 384, !dbg !16
  %106 = sdiv i32 %91, 384, !dbg !16
  %107 = mul i32 %105, 6912, !dbg !17
  %108 = mul i32 %106, 6912, !dbg !17
  %109 = add i32 %107, 384, !dbg !18
  %110 = add i32 %107, 768, !dbg !18
  %111 = add i32 %107, 1152, !dbg !18
  %112 = add i32 %107, 1536, !dbg !18
  %113 = add i32 %107, 1920, !dbg !18
  %114 = add i32 %107, 2304, !dbg !18
  %115 = add i32 %107, 2688, !dbg !18
  %116 = add i32 %107, 3072, !dbg !18
  %117 = add i32 %107, 3456, !dbg !18
  %118 = add i32 %107, 3840, !dbg !18
  %119 = add i32 %107, 4224, !dbg !18
  %120 = add i32 %107, 4608, !dbg !18
  %121 = add i32 %107, 4992, !dbg !18
  %122 = add i32 %107, 5376, !dbg !18
  %123 = add i32 %107, 5760, !dbg !18
  %124 = add i32 %107, 6144, !dbg !18
  %125 = add i32 %107, 6528, !dbg !18
  %126 = add i32 %108, 384, !dbg !18
  %127 = add i32 %108, 768, !dbg !18
  %128 = add i32 %108, 1152, !dbg !18
  %129 = add i32 %108, 1536, !dbg !18
  %130 = add i32 %108, 1920, !dbg !18
  %131 = add i32 %108, 2304, !dbg !18
  %132 = add i32 %108, 2688, !dbg !18
  %133 = add i32 %108, 3072, !dbg !18
  %134 = add i32 %108, 3456, !dbg !18
  %135 = add i32 %108, 3840, !dbg !18
  %136 = add i32 %108, 4224, !dbg !18
  %137 = add i32 %108, 4608, !dbg !18
  %138 = add i32 %108, 4992, !dbg !18
  %139 = add i32 %108, 5376, !dbg !18
  %140 = add i32 %108, 5760, !dbg !18
  %141 = add i32 %108, 6144, !dbg !18
  %142 = add i32 %108, 6528, !dbg !18
  %143 = sext i32 %107 to i64, !dbg !18
  %144 = getelementptr float, ptr addrspace(1) %102, i64 %143, !dbg !18
  %145 = sext i32 %109 to i64, !dbg !18
  %146 = getelementptr float, ptr addrspace(1) %102, i64 %145, !dbg !18
  %147 = sext i32 %110 to i64, !dbg !18
  %148 = getelementptr float, ptr addrspace(1) %102, i64 %147, !dbg !18
  %149 = sext i32 %111 to i64, !dbg !18
  %150 = getelementptr float, ptr addrspace(1) %102, i64 %149, !dbg !18
  %151 = sext i32 %112 to i64, !dbg !18
  %152 = getelementptr float, ptr addrspace(1) %102, i64 %151, !dbg !18
  %153 = sext i32 %113 to i64, !dbg !18
  %154 = getelementptr float, ptr addrspace(1) %102, i64 %153, !dbg !18
  %155 = sext i32 %114 to i64, !dbg !18
  %156 = getelementptr float, ptr addrspace(1) %102, i64 %155, !dbg !18
  %157 = sext i32 %115 to i64, !dbg !18
  %158 = getelementptr float, ptr addrspace(1) %102, i64 %157, !dbg !18
  %159 = sext i32 %116 to i64, !dbg !18
  %160 = getelementptr float, ptr addrspace(1) %102, i64 %159, !dbg !18
  %161 = sext i32 %117 to i64, !dbg !18
  %162 = getelementptr float, ptr addrspace(1) %102, i64 %161, !dbg !18
  %163 = sext i32 %118 to i64, !dbg !18
  %164 = getelementptr float, ptr addrspace(1) %102, i64 %163, !dbg !18
  %165 = sext i32 %119 to i64, !dbg !18
  %166 = getelementptr float, ptr addrspace(1) %102, i64 %165, !dbg !18
  %167 = sext i32 %120 to i64, !dbg !18
  %168 = getelementptr float, ptr addrspace(1) %102, i64 %167, !dbg !18
  %169 = sext i32 %121 to i64, !dbg !18
  %170 = getelementptr float, ptr addrspace(1) %102, i64 %169, !dbg !18
  %171 = sext i32 %122 to i64, !dbg !18
  %172 = getelementptr float, ptr addrspace(1) %102, i64 %171, !dbg !18
  %173 = sext i32 %123 to i64, !dbg !18
  %174 = getelementptr float, ptr addrspace(1) %102, i64 %173, !dbg !18
  %175 = sext i32 %124 to i64, !dbg !18
  %176 = getelementptr float, ptr addrspace(1) %102, i64 %175, !dbg !18
  %177 = sext i32 %125 to i64, !dbg !18
  %178 = getelementptr float, ptr addrspace(1) %102, i64 %177, !dbg !18
  %179 = sext i32 %108 to i64, !dbg !18
  %180 = getelementptr float, ptr addrspace(1) %104, i64 %179, !dbg !18
  %181 = sext i32 %126 to i64, !dbg !18
  %182 = getelementptr float, ptr addrspace(1) %104, i64 %181, !dbg !18
  %183 = sext i32 %127 to i64, !dbg !18
  %184 = getelementptr float, ptr addrspace(1) %104, i64 %183, !dbg !18
  %185 = sext i32 %128 to i64, !dbg !18
  %186 = getelementptr float, ptr addrspace(1) %104, i64 %185, !dbg !18
  %187 = sext i32 %129 to i64, !dbg !18
  %188 = getelementptr float, ptr addrspace(1) %104, i64 %187, !dbg !18
  %189 = sext i32 %130 to i64, !dbg !18
  %190 = getelementptr float, ptr addrspace(1) %104, i64 %189, !dbg !18
  %191 = sext i32 %131 to i64, !dbg !18
  %192 = getelementptr float, ptr addrspace(1) %104, i64 %191, !dbg !18
  %193 = sext i32 %132 to i64, !dbg !18
  %194 = getelementptr float, ptr addrspace(1) %104, i64 %193, !dbg !18
  %195 = sext i32 %133 to i64, !dbg !18
  %196 = getelementptr float, ptr addrspace(1) %104, i64 %195, !dbg !18
  %197 = sext i32 %134 to i64, !dbg !18
  %198 = getelementptr float, ptr addrspace(1) %104, i64 %197, !dbg !18
  %199 = sext i32 %135 to i64, !dbg !18
  %200 = getelementptr float, ptr addrspace(1) %104, i64 %199, !dbg !18
  %201 = sext i32 %136 to i64, !dbg !18
  %202 = getelementptr float, ptr addrspace(1) %104, i64 %201, !dbg !18
  %203 = sext i32 %137 to i64, !dbg !18
  %204 = getelementptr float, ptr addrspace(1) %104, i64 %203, !dbg !18
  %205 = sext i32 %138 to i64, !dbg !18
  %206 = getelementptr float, ptr addrspace(1) %104, i64 %205, !dbg !18
  %207 = sext i32 %139 to i64, !dbg !18
  %208 = getelementptr float, ptr addrspace(1) %104, i64 %207, !dbg !18
  %209 = sext i32 %140 to i64, !dbg !18
  %210 = getelementptr float, ptr addrspace(1) %104, i64 %209, !dbg !18
  %211 = sext i32 %141 to i64, !dbg !18
  %212 = getelementptr float, ptr addrspace(1) %104, i64 %211, !dbg !18
  %213 = sext i32 %142 to i64, !dbg !18
  %214 = getelementptr float, ptr addrspace(1) %104, i64 %213, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %25, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %26, ptr addrspace(1) %146, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %27, ptr addrspace(1) %148, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %28, ptr addrspace(1) %150, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %29, ptr addrspace(1) %152, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %30, ptr addrspace(1) %154, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %31, ptr addrspace(1) %156, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %32, ptr addrspace(1) %158, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %33, ptr addrspace(1) %160, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %162, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %164, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %166, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %168, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %170, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %172, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %174, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %176, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %178, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %180, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %182, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %184, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %186, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %188, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %190, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %192, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %194, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %196, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %198, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %200, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %202, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %204, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %206, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %208, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %210, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %212, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %214, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %86, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %87, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %88, ptr addrspace(1) %144, i32 0, i32 4), !dbg !10
  br label %215, !dbg !9

215:                                              ; preds = %98, %215
  %216 = phi i32 [ 0, %98 ], [ %221, %215 ]
  %.idx21 = shl nuw nsw i32 %216, 4, !dbg !9
  %217 = getelementptr i8, ptr %23, i32 %.idx21, !dbg !9
  store i32 0, ptr %217, align 8, !dbg !9
  %218 = getelementptr inbounds i32, ptr %217, i32 1, !dbg !9
  store i32 0, ptr %218, align 8, !dbg !9
  %219 = getelementptr inbounds i32, ptr %217, i32 2, !dbg !9
  store i32 0, ptr %219, align 8, !dbg !9
  %220 = getelementptr inbounds i32, ptr %217, i32 3, !dbg !9
  store i32 0, ptr %220, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %221 = add nuw nsw i32 %216, 1, !dbg !9
  %exitcond38.not = icmp eq i32 %221, 32, !dbg !9
  br i1 %exitcond38.not, label %222, label %215, !dbg !9

222:                                              ; preds = %215
  %223 = mul nsw i32 %105, 18, !dbg !19
  %224 = sext i32 %223 to i64, !dbg !20
  %225 = getelementptr i64, ptr addrspace(1) %1, i64 %224, !dbg !20
  %226 = getelementptr i64, ptr addrspace(1) %16, i64 %224, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %23, ptr addrspace(1) %225, i32 0, i32 144), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %24, ptr addrspace(1) %226, i32 0, i32 144), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %227 = load i64, ptr %23, align 8, !dbg !9
  %228 = sitofp i64 %227 to float, !dbg !21
  %229 = load float, ptr %25, align 4, !dbg !10
  %230 = load float, ptr %26, align 4, !dbg !10
  %231 = load float, ptr %57, align 4, !dbg !10
  %232 = load float, ptr %58, align 4, !dbg !10
  %233 = fmul float %229, %228, !dbg !22
  %234 = fmul float %230, %228, !dbg !22
  %235 = fmul float %231, %228, !dbg !22
  %236 = fmul float %232, %228, !dbg !22
  %237 = select i1 %93, float %235, float 0.000000e+00, !dbg !23
  %238 = select i1 %93, float %236, float 0.000000e+00, !dbg !23
  br label %239, !dbg !24

239:                                              ; preds = %222, %239
  %.pn626 = phi float [ %238, %222 ], [ %266, %239 ]
  %.pn825 = phi float [ %237, %222 ], [ %265, %239 ]
  %.pn1024 = phi float [ %234, %222 ], [ %264, %239 ]
  %.pn1223 = phi float [ %233, %222 ], [ %263, %239 ]
  %240 = phi i32 [ 1, %222 ], [ %267, %239 ]
  %241 = shl nuw nsw i32 %240, 1, !dbg !7
  %242 = icmp ult i32 %240, 9, !dbg !29
  %243 = and i1 %93, %242, !dbg !30
  %244 = getelementptr i64, ptr %23, i32 %241, !dbg !9
  %245 = load i64, ptr %244, align 8, !dbg !9
  %246 = sitofp i64 %245 to float, !dbg !21
  %247 = getelementptr float, ptr %25, i32 %241, !dbg !10
  %248 = load float, ptr %247, align 4, !dbg !10
  %249 = getelementptr i8, ptr %247, i32 4, !dbg !10
  %250 = load float, ptr %249, align 4, !dbg !10
  %251 = getelementptr i8, ptr %247, i32 128, !dbg !10
  %252 = load float, ptr %251, align 4, !dbg !10
  %253 = getelementptr i8, ptr %247, i32 132, !dbg !10
  %254 = load float, ptr %253, align 4, !dbg !10
  %255 = fmul float %248, %246, !dbg !22
  %256 = fmul float %250, %246, !dbg !22
  %257 = fmul float %252, %246, !dbg !22
  %258 = fmul float %254, %246, !dbg !22
  %259 = select i1 %242, float %255, float 0.000000e+00, !dbg !23
  %260 = select i1 %242, float %256, float 0.000000e+00, !dbg !23
  %261 = select i1 %243, float %257, float 0.000000e+00, !dbg !23
  %262 = select i1 %243, float %258, float 0.000000e+00, !dbg !23
  %263 = fadd float %.pn1223, %259, !dbg !31
  %264 = fadd float %.pn1024, %260, !dbg !31
  %265 = fadd float %.pn825, %261, !dbg !31
  %266 = fadd float %.pn626, %262, !dbg !31
  %267 = add nuw nsw i32 %240, 1, !dbg !24
  %exitcond39.not = icmp eq i32 %267, 16, !dbg !24
  br i1 %exitcond39.not, label %268, label %239, !dbg !24

268:                                              ; preds = %239
  %269 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %270 = select i1 %93, float %228, float 0.000000e+00, !dbg !32
  br label %271, !dbg !33

271:                                              ; preds = %268, %271
  %.pn1430 = phi float [ %270, %268 ], [ %283, %271 ]
  %.pn1629 = phi float [ %270, %268 ], [ %282, %271 ]
  %.pn1828 = phi float [ %228, %268 ], [ %281, %271 ]
  %.pn2027 = phi float [ %228, %268 ], [ %280, %271 ]
  %272 = phi i32 [ 1, %268 ], [ %284, %271 ]
  %273 = icmp ult i32 %272, 9, !dbg !29
  %274 = and i1 %93, %273, !dbg !30
  %.idx = shl nuw nsw i32 %272, 4, !dbg !9
  %275 = getelementptr i8, ptr %23, i32 %.idx, !dbg !9
  %276 = load i64, ptr %275, align 8, !dbg !9
  %277 = sitofp i64 %276 to float, !dbg !21
  %278 = select i1 %273, float %277, float 0.000000e+00, !dbg !32
  %279 = select i1 %274, float %277, float 0.000000e+00, !dbg !32
  %280 = fadd float %.pn2027, %278, !dbg !35
  %281 = fadd float %.pn1828, %278, !dbg !35
  %282 = fadd float %.pn1629, %279, !dbg !35
  %283 = fadd float %.pn1430, %279, !dbg !35
  %284 = add nuw nsw i32 %272, 1, !dbg !33
  %exitcond40.not = icmp eq i32 %284, 16, !dbg !33
  br i1 %exitcond40.not, label %285, label %271, !dbg !33

285:                                              ; preds = %271
  br i1 %17, label %286, label %.critedge, !dbg !8

286:                                              ; preds = %285
  %287 = fadd float %265, %266, !dbg !31
  %288 = fadd float %263, %264, !dbg !31
  %289 = sext i32 %90 to i64, !dbg !36
  %290 = getelementptr float, ptr addrspace(1) %2, i64 %289, !dbg !36
  %291 = fadd float %282, %283, !dbg !35
  %292 = fadd float %280, %281, !dbg !35
  store float %288, ptr %22, align 4, !dbg !8
  %293 = getelementptr inbounds i8, ptr %22, i32 4, !dbg !8
  store float %287, ptr %293, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %290, ptr nonnull %22, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %294 = getelementptr float, ptr addrspace(1) %3, i64 %289, !dbg !37
  store float %292, ptr %22, align 4, !dbg !38
  store float %291, ptr %293, align 4, !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %294, ptr nonnull %22, i32 0, i32 8), !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  br label %.critedge, !dbg !38

.critedge:                                        ; preds = %285, %18, %286
  %295 = add i32 %19, %9
  %296 = icmp slt i32 %295, %11
  br i1 %296, label %18, label %._crit_edge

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
