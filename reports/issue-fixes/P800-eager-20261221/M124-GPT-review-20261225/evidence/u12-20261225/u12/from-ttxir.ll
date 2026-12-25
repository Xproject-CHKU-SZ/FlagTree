; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @triton_unk__1(ptr addrspace(1) %0, ptr addrspace(1) %1, ptr addrspace(1) %2, i32 %3, i32 %4, i32 %5, i32 %6, i32 %7) local_unnamed_addr #0 !dbg !4 {
  %9 = tail call i32 @llvm.xpu.load_param(i32 0)
  %10 = tail call i32 @llvm.xpu.load_param(i32 1)
  %11 = mul i32 %6, %5
  %12 = mul i32 %11, %7
  %13 = tail call i32 @llvm.xpu.core_id()
  %14 = getelementptr i8, ptr addrspace(1) %1, i64 8, !dbg !7
  %15 = getelementptr i8, ptr addrspace(1) %1, i64 16, !dbg !7
  %16 = getelementptr i8, ptr addrspace(1) %1, i64 24, !dbg !7
  %17 = getelementptr i8, ptr addrspace(1) %1, i64 32, !dbg !7
  %18 = getelementptr i8, ptr addrspace(1) %1, i64 40, !dbg !7
  %19 = getelementptr i8, ptr addrspace(1) %1, i64 48, !dbg !7
  %20 = getelementptr i8, ptr addrspace(1) %1, i64 56, !dbg !7
  %21 = getelementptr i8, ptr addrspace(1) %1, i64 64, !dbg !7
  %22 = getelementptr i8, ptr addrspace(1) %1, i64 72, !dbg !7
  %23 = getelementptr i8, ptr addrspace(1) %1, i64 80, !dbg !7
  %24 = getelementptr i8, ptr addrspace(1) %1, i64 88, !dbg !7
  %25 = icmp slt i32 %9, %12
  br i1 %25, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %8
  %26 = shl i32 %13, 1
  %27 = or disjoint i32 %26, 1
  br label %28

28:                                               ; preds = %.lr.ph, %.critedge40
  %29 = phi i32 [ %9, %.lr.ph ], [ %634, %.critedge40 ]
  %30 = sdiv i32 %29, %7
  %31 = sdiv i32 %30, %6
  %32 = alloca [32 x float], align 4, !dbg !8
  %33 = getelementptr inbounds i8, ptr %32, i32 4, !dbg !8
  %34 = getelementptr inbounds i8, ptr %32, i32 8, !dbg !8
  %35 = getelementptr inbounds i8, ptr %32, i32 12, !dbg !8
  %36 = getelementptr inbounds i8, ptr %32, i32 16, !dbg !8
  %37 = getelementptr inbounds i8, ptr %32, i32 20, !dbg !8
  %38 = getelementptr inbounds i8, ptr %32, i32 24, !dbg !8
  %39 = getelementptr inbounds i8, ptr %32, i32 28, !dbg !8
  %40 = getelementptr inbounds i8, ptr %32, i32 32, !dbg !8
  %41 = getelementptr inbounds i8, ptr %32, i32 36, !dbg !8
  %42 = getelementptr inbounds i8, ptr %32, i32 40, !dbg !8
  %43 = getelementptr inbounds i8, ptr %32, i32 44, !dbg !8
  %44 = getelementptr inbounds i8, ptr %32, i32 48, !dbg !8
  %45 = getelementptr inbounds i8, ptr %32, i32 52, !dbg !8
  %46 = getelementptr inbounds i8, ptr %32, i32 56, !dbg !8
  %47 = getelementptr inbounds i8, ptr %32, i32 60, !dbg !8
  %48 = getelementptr inbounds i8, ptr %32, i32 64, !dbg !8
  %49 = getelementptr inbounds i8, ptr %32, i32 68, !dbg !8
  %50 = getelementptr inbounds i8, ptr %32, i32 72, !dbg !8
  %51 = getelementptr inbounds i8, ptr %32, i32 76, !dbg !8
  %52 = getelementptr inbounds i8, ptr %32, i32 80, !dbg !8
  %53 = getelementptr inbounds i8, ptr %32, i32 84, !dbg !8
  %54 = getelementptr inbounds i8, ptr %32, i32 88, !dbg !8
  %55 = getelementptr inbounds i8, ptr %32, i32 92, !dbg !8
  %56 = getelementptr inbounds i8, ptr %32, i32 96, !dbg !8
  %57 = getelementptr inbounds i8, ptr %32, i32 100, !dbg !8
  %58 = getelementptr inbounds i8, ptr %32, i32 104, !dbg !8
  %59 = getelementptr inbounds i8, ptr %32, i32 108, !dbg !8
  %60 = getelementptr inbounds i8, ptr %32, i32 112, !dbg !8
  %61 = getelementptr inbounds i8, ptr %32, i32 116, !dbg !8
  %62 = getelementptr inbounds i8, ptr %32, i32 120, !dbg !8
  %63 = getelementptr inbounds i8, ptr %32, i32 124, !dbg !8
  %64 = alloca [16 x i64], align 8, !dbg !9
  %65 = getelementptr inbounds i8, ptr %64, i32 8, !dbg !9
  %66 = getelementptr inbounds i8, ptr %64, i32 16, !dbg !9
  %67 = getelementptr inbounds i8, ptr %64, i32 24, !dbg !9
  %68 = getelementptr inbounds i8, ptr %64, i32 32, !dbg !9
  %69 = getelementptr inbounds i8, ptr %64, i32 40, !dbg !9
  %70 = getelementptr inbounds i8, ptr %64, i32 48, !dbg !9
  %71 = getelementptr inbounds i8, ptr %64, i32 56, !dbg !9
  %72 = getelementptr inbounds i8, ptr %64, i32 64, !dbg !9
  %73 = getelementptr inbounds i8, ptr %64, i32 72, !dbg !9
  %74 = getelementptr inbounds i8, ptr %64, i32 80, !dbg !9
  %75 = getelementptr inbounds i8, ptr %64, i32 88, !dbg !9
  %76 = getelementptr inbounds i8, ptr %64, i32 96, !dbg !9
  %77 = getelementptr inbounds i8, ptr %64, i32 104, !dbg !9
  %78 = getelementptr inbounds i8, ptr %64, i32 112, !dbg !9
  %79 = getelementptr inbounds i8, ptr %64, i32 120, !dbg !9
  %80 = alloca [32 x float], align 4, !dbg !10
  %81 = getelementptr inbounds i8, ptr %80, i32 4, !dbg !10
  %82 = getelementptr inbounds i8, ptr %80, i32 8, !dbg !10
  %83 = getelementptr inbounds i8, ptr %80, i32 12, !dbg !10
  %84 = getelementptr inbounds i8, ptr %80, i32 16, !dbg !10
  %85 = getelementptr inbounds i8, ptr %80, i32 20, !dbg !10
  %86 = getelementptr inbounds i8, ptr %80, i32 24, !dbg !10
  %87 = getelementptr inbounds i8, ptr %80, i32 28, !dbg !10
  %88 = getelementptr inbounds i8, ptr %80, i32 32, !dbg !10
  %89 = getelementptr inbounds i8, ptr %80, i32 36, !dbg !10
  %90 = getelementptr inbounds i8, ptr %80, i32 40, !dbg !10
  %91 = getelementptr inbounds i8, ptr %80, i32 44, !dbg !10
  %92 = getelementptr inbounds i8, ptr %80, i32 48, !dbg !10
  %93 = getelementptr inbounds i8, ptr %80, i32 52, !dbg !10
  %94 = getelementptr inbounds i8, ptr %80, i32 56, !dbg !10
  %95 = getelementptr inbounds i8, ptr %80, i32 60, !dbg !10
  %96 = getelementptr inbounds i8, ptr %80, i32 64, !dbg !10
  %97 = getelementptr inbounds i8, ptr %80, i32 68, !dbg !10
  %98 = getelementptr inbounds i8, ptr %80, i32 72, !dbg !10
  %99 = getelementptr inbounds i8, ptr %80, i32 76, !dbg !10
  %100 = getelementptr inbounds i8, ptr %80, i32 80, !dbg !10
  %101 = getelementptr inbounds i8, ptr %80, i32 84, !dbg !10
  %102 = getelementptr inbounds i8, ptr %80, i32 88, !dbg !10
  %103 = getelementptr inbounds i8, ptr %80, i32 92, !dbg !10
  %104 = getelementptr inbounds i8, ptr %80, i32 96, !dbg !10
  %105 = getelementptr inbounds i8, ptr %80, i32 100, !dbg !10
  %106 = getelementptr inbounds i8, ptr %80, i32 104, !dbg !10
  %107 = getelementptr inbounds i8, ptr %80, i32 108, !dbg !10
  %108 = getelementptr inbounds i8, ptr %80, i32 112, !dbg !10
  %109 = getelementptr inbounds i8, ptr %80, i32 116, !dbg !10
  %110 = getelementptr inbounds i8, ptr %80, i32 120, !dbg !10
  %111 = getelementptr inbounds i8, ptr %80, i32 124, !dbg !10
  %112 = shl i32 %31, 7, !dbg !11
  %113 = add i32 %112, %26, !dbg !12
  %114 = add i32 %112, %27, !dbg !12
  %115 = icmp slt i32 %113, 144, !dbg !13
  %116 = icmp slt i32 %114, 144, !dbg !13
  %117 = srem i32 %113, 12, !dbg !14
  %118 = srem i32 %114, 12, !dbg !14
  %119 = sdiv i32 %113, 12, !dbg !15
  %120 = sdiv i32 %114, 12, !dbg !15
  %121 = mul i32 %113, 12, !dbg !16
  %122 = mul i32 %114, 12, !dbg !16
  %123 = add i32 %121, 8, !dbg !17
  %124 = add i32 %121, 9, !dbg !17
  %125 = add i32 %121, 10, !dbg !17
  %126 = add i32 %121, 11, !dbg !17
  %127 = add i32 %122, 4, !dbg !17
  %128 = add i32 %122, 5, !dbg !17
  %129 = add i32 %122, 6, !dbg !17
  %130 = add i32 %122, 7, !dbg !17
  %131 = add i32 %122, 8, !dbg !17
  %132 = add i32 %122, 9, !dbg !17
  %133 = add i32 %122, 10, !dbg !17
  %134 = add i32 %122, 11, !dbg !17
  %135 = sext i32 %121 to i64, !dbg !18
  %136 = getelementptr float, ptr addrspace(1) %0, i64 %135, !dbg !18
  %137 = getelementptr i8, ptr addrspace(1) %136, i64 4, !dbg !18
  %138 = getelementptr i8, ptr addrspace(1) %136, i64 8, !dbg !18
  %139 = getelementptr i8, ptr addrspace(1) %136, i64 12, !dbg !18
  %140 = getelementptr i8, ptr addrspace(1) %136, i64 16, !dbg !18
  %141 = getelementptr i8, ptr addrspace(1) %136, i64 20, !dbg !18
  %142 = getelementptr i8, ptr addrspace(1) %136, i64 24, !dbg !18
  %143 = getelementptr i8, ptr addrspace(1) %136, i64 28, !dbg !18
  %144 = sext i32 %123 to i64, !dbg !18
  %145 = getelementptr float, ptr addrspace(1) %0, i64 %144, !dbg !18
  %146 = sext i32 %124 to i64, !dbg !18
  %147 = getelementptr float, ptr addrspace(1) %0, i64 %146, !dbg !18
  %148 = sext i32 %125 to i64, !dbg !18
  %149 = getelementptr float, ptr addrspace(1) %0, i64 %148, !dbg !18
  %150 = sext i32 %126 to i64, !dbg !18
  %151 = getelementptr float, ptr addrspace(1) %0, i64 %150, !dbg !18
  %152 = sext i32 %122 to i64, !dbg !18
  %153 = getelementptr float, ptr addrspace(1) %0, i64 %152, !dbg !18
  %154 = getelementptr i8, ptr addrspace(1) %153, i64 4, !dbg !18
  %155 = getelementptr i8, ptr addrspace(1) %153, i64 8, !dbg !18
  %156 = getelementptr i8, ptr addrspace(1) %153, i64 12, !dbg !18
  %157 = sext i32 %127 to i64, !dbg !18
  %158 = getelementptr float, ptr addrspace(1) %0, i64 %157, !dbg !18
  %159 = sext i32 %128 to i64, !dbg !18
  %160 = getelementptr float, ptr addrspace(1) %0, i64 %159, !dbg !18
  %161 = sext i32 %129 to i64, !dbg !18
  %162 = getelementptr float, ptr addrspace(1) %0, i64 %161, !dbg !18
  %163 = sext i32 %130 to i64, !dbg !18
  %164 = getelementptr float, ptr addrspace(1) %0, i64 %163, !dbg !18
  %165 = sext i32 %131 to i64, !dbg !18
  %166 = getelementptr float, ptr addrspace(1) %0, i64 %165, !dbg !18
  %167 = sext i32 %132 to i64, !dbg !18
  %168 = getelementptr float, ptr addrspace(1) %0, i64 %167, !dbg !18
  %169 = sext i32 %133 to i64, !dbg !18
  %170 = getelementptr float, ptr addrspace(1) %0, i64 %169, !dbg !18
  %171 = sext i32 %134 to i64, !dbg !18
  %172 = getelementptr float, ptr addrspace(1) %0, i64 %171, !dbg !18
  store i32 0, ptr %80, align 4, !dbg !10
  %173 = getelementptr inbounds i32, ptr %80, i32 1, !dbg !10
  store i32 0, ptr %173, align 4, !dbg !10
  %174 = getelementptr inbounds i32, ptr %80, i32 2, !dbg !10
  store i32 0, ptr %174, align 4, !dbg !10
  %175 = getelementptr inbounds i32, ptr %80, i32 3, !dbg !10
  store i32 0, ptr %175, align 4, !dbg !10
  %176 = getelementptr inbounds i32, ptr %80, i32 4, !dbg !10
  store i32 0, ptr %176, align 4, !dbg !10
  %177 = getelementptr inbounds i32, ptr %80, i32 5, !dbg !10
  store i32 0, ptr %177, align 4, !dbg !10
  %178 = getelementptr inbounds i32, ptr %80, i32 6, !dbg !10
  store i32 0, ptr %178, align 4, !dbg !10
  %179 = getelementptr inbounds i32, ptr %80, i32 7, !dbg !10
  store i32 0, ptr %179, align 4, !dbg !10
  %180 = getelementptr inbounds i32, ptr %80, i32 8, !dbg !10
  store i32 0, ptr %180, align 4, !dbg !10
  %181 = getelementptr inbounds i32, ptr %80, i32 9, !dbg !10
  store i32 0, ptr %181, align 4, !dbg !10
  %182 = getelementptr inbounds i32, ptr %80, i32 10, !dbg !10
  store i32 0, ptr %182, align 4, !dbg !10
  %183 = getelementptr inbounds i32, ptr %80, i32 11, !dbg !10
  store i32 0, ptr %183, align 4, !dbg !10
  %184 = getelementptr inbounds i32, ptr %80, i32 12, !dbg !10
  store i32 0, ptr %184, align 4, !dbg !10
  %185 = getelementptr inbounds i32, ptr %80, i32 13, !dbg !10
  store i32 0, ptr %185, align 4, !dbg !10
  %186 = getelementptr inbounds i32, ptr %80, i32 14, !dbg !10
  store i32 0, ptr %186, align 4, !dbg !10
  %187 = getelementptr inbounds i32, ptr %80, i32 15, !dbg !10
  store i32 0, ptr %187, align 4, !dbg !10
  %188 = getelementptr inbounds i32, ptr %80, i32 16, !dbg !10
  store i32 0, ptr %188, align 4, !dbg !10
  %189 = getelementptr inbounds i32, ptr %80, i32 17, !dbg !10
  store i32 0, ptr %189, align 4, !dbg !10
  %190 = getelementptr inbounds i32, ptr %80, i32 18, !dbg !10
  store i32 0, ptr %190, align 4, !dbg !10
  %191 = getelementptr inbounds i32, ptr %80, i32 19, !dbg !10
  store i32 0, ptr %191, align 4, !dbg !10
  %192 = getelementptr inbounds i32, ptr %80, i32 20, !dbg !10
  store i32 0, ptr %192, align 4, !dbg !10
  %193 = getelementptr inbounds i32, ptr %80, i32 21, !dbg !10
  store i32 0, ptr %193, align 4, !dbg !10
  %194 = getelementptr inbounds i32, ptr %80, i32 22, !dbg !10
  store i32 0, ptr %194, align 4, !dbg !10
  %195 = getelementptr inbounds i32, ptr %80, i32 23, !dbg !10
  store i32 0, ptr %195, align 4, !dbg !10
  %196 = getelementptr inbounds i32, ptr %80, i32 24, !dbg !10
  store i32 0, ptr %196, align 4, !dbg !10
  %197 = getelementptr inbounds i32, ptr %80, i32 25, !dbg !10
  store i32 0, ptr %197, align 4, !dbg !10
  %198 = getelementptr inbounds i32, ptr %80, i32 26, !dbg !10
  store i32 0, ptr %198, align 4, !dbg !10
  %199 = getelementptr inbounds i32, ptr %80, i32 27, !dbg !10
  store i32 0, ptr %199, align 4, !dbg !10
  %200 = getelementptr inbounds i32, ptr %80, i32 28, !dbg !10
  store i32 0, ptr %200, align 4, !dbg !10
  %201 = getelementptr inbounds i32, ptr %80, i32 29, !dbg !10
  store i32 0, ptr %201, align 4, !dbg !10
  %202 = getelementptr inbounds i32, ptr %80, i32 30, !dbg !10
  store i32 0, ptr %202, align 4, !dbg !10
  %203 = getelementptr inbounds i32, ptr %80, i32 31, !dbg !10
  store i32 0, ptr %203, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  %204 = select i1 %115, ptr addrspace(1) %137, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %204, i32 0, i32 4), !dbg !10
  %205 = select i1 %115, ptr addrspace(1) %138, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %205, i32 0, i32 4), !dbg !10
  %206 = select i1 %115, ptr addrspace(1) %139, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %206, i32 0, i32 4), !dbg !10
  %207 = select i1 %115, ptr addrspace(1) %140, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %207, i32 0, i32 4), !dbg !10
  %208 = select i1 %115, ptr addrspace(1) %141, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %208, i32 0, i32 4), !dbg !10
  %209 = select i1 %115, ptr addrspace(1) %142, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %86, ptr addrspace(1) %209, i32 0, i32 4), !dbg !10
  %210 = select i1 %115, ptr addrspace(1) %143, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %87, ptr addrspace(1) %210, i32 0, i32 4), !dbg !10
  %211 = select i1 %115, ptr addrspace(1) %145, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %88, ptr addrspace(1) %211, i32 0, i32 4), !dbg !10
  %212 = select i1 %115, ptr addrspace(1) %147, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %89, ptr addrspace(1) %212, i32 0, i32 4), !dbg !10
  %213 = select i1 %115, ptr addrspace(1) %149, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %90, ptr addrspace(1) %213, i32 0, i32 4), !dbg !10
  %214 = select i1 %115, ptr addrspace(1) %151, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %91, ptr addrspace(1) %214, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %92, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %93, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %94, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %95, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  %215 = select i1 %116, ptr addrspace(1) %153, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %96, ptr addrspace(1) %215, i32 0, i32 4), !dbg !10
  %216 = select i1 %116, ptr addrspace(1) %154, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %97, ptr addrspace(1) %216, i32 0, i32 4), !dbg !10
  %217 = select i1 %116, ptr addrspace(1) %155, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %98, ptr addrspace(1) %217, i32 0, i32 4), !dbg !10
  %218 = select i1 %116, ptr addrspace(1) %156, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %99, ptr addrspace(1) %218, i32 0, i32 4), !dbg !10
  %219 = select i1 %116, ptr addrspace(1) %158, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %100, ptr addrspace(1) %219, i32 0, i32 4), !dbg !10
  %220 = select i1 %116, ptr addrspace(1) %160, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %101, ptr addrspace(1) %220, i32 0, i32 4), !dbg !10
  %221 = select i1 %116, ptr addrspace(1) %162, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %102, ptr addrspace(1) %221, i32 0, i32 4), !dbg !10
  %222 = select i1 %116, ptr addrspace(1) %164, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %103, ptr addrspace(1) %222, i32 0, i32 4), !dbg !10
  %223 = select i1 %116, ptr addrspace(1) %166, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %104, ptr addrspace(1) %223, i32 0, i32 4), !dbg !10
  %224 = select i1 %116, ptr addrspace(1) %168, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %105, ptr addrspace(1) %224, i32 0, i32 4), !dbg !10
  %225 = select i1 %116, ptr addrspace(1) %170, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %106, ptr addrspace(1) %225, i32 0, i32 4), !dbg !10
  %226 = select i1 %116, ptr addrspace(1) %172, ptr addrspace(1) %136, !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %107, ptr addrspace(1) %226, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %108, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %109, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %110, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %111, ptr addrspace(1) %136, i32 0, i32 4), !dbg !10
  store i32 0, ptr %64, align 8, !dbg !9
  %227 = getelementptr inbounds i32, ptr %64, i32 1, !dbg !9
  store i32 0, ptr %227, align 8, !dbg !9
  %228 = getelementptr inbounds i32, ptr %64, i32 2, !dbg !9
  store i32 0, ptr %228, align 8, !dbg !9
  %229 = getelementptr inbounds i32, ptr %64, i32 3, !dbg !9
  store i32 0, ptr %229, align 8, !dbg !9
  %230 = getelementptr inbounds i32, ptr %64, i32 4, !dbg !9
  store i32 0, ptr %230, align 8, !dbg !9
  %231 = getelementptr inbounds i32, ptr %64, i32 5, !dbg !9
  store i32 0, ptr %231, align 8, !dbg !9
  %232 = getelementptr inbounds i32, ptr %64, i32 6, !dbg !9
  store i32 0, ptr %232, align 8, !dbg !9
  %233 = getelementptr inbounds i32, ptr %64, i32 7, !dbg !9
  store i32 0, ptr %233, align 8, !dbg !9
  %234 = getelementptr inbounds i32, ptr %64, i32 8, !dbg !9
  store i32 0, ptr %234, align 8, !dbg !9
  %235 = getelementptr inbounds i32, ptr %64, i32 9, !dbg !9
  store i32 0, ptr %235, align 8, !dbg !9
  %236 = getelementptr inbounds i32, ptr %64, i32 10, !dbg !9
  store i32 0, ptr %236, align 8, !dbg !9
  %237 = getelementptr inbounds i32, ptr %64, i32 11, !dbg !9
  store i32 0, ptr %237, align 8, !dbg !9
  %238 = getelementptr inbounds i32, ptr %64, i32 12, !dbg !9
  store i32 0, ptr %238, align 8, !dbg !9
  %239 = getelementptr inbounds i32, ptr %64, i32 13, !dbg !9
  store i32 0, ptr %239, align 8, !dbg !9
  %240 = getelementptr inbounds i32, ptr %64, i32 14, !dbg !9
  store i32 0, ptr %240, align 8, !dbg !9
  %241 = getelementptr inbounds i32, ptr %64, i32 15, !dbg !9
  store i32 0, ptr %241, align 8, !dbg !9
  %242 = getelementptr inbounds i32, ptr %64, i32 16, !dbg !9
  store i32 0, ptr %242, align 8, !dbg !9
  %243 = getelementptr inbounds i32, ptr %64, i32 17, !dbg !9
  store i32 0, ptr %243, align 8, !dbg !9
  %244 = getelementptr inbounds i32, ptr %64, i32 18, !dbg !9
  store i32 0, ptr %244, align 8, !dbg !9
  %245 = getelementptr inbounds i32, ptr %64, i32 19, !dbg !9
  store i32 0, ptr %245, align 8, !dbg !9
  %246 = getelementptr inbounds i32, ptr %64, i32 20, !dbg !9
  store i32 0, ptr %246, align 8, !dbg !9
  %247 = getelementptr inbounds i32, ptr %64, i32 21, !dbg !9
  store i32 0, ptr %247, align 8, !dbg !9
  %248 = getelementptr inbounds i32, ptr %64, i32 22, !dbg !9
  store i32 0, ptr %248, align 8, !dbg !9
  %249 = getelementptr inbounds i32, ptr %64, i32 23, !dbg !9
  store i32 0, ptr %249, align 8, !dbg !9
  %250 = getelementptr inbounds i32, ptr %64, i32 24, !dbg !9
  store i32 0, ptr %250, align 8, !dbg !9
  %251 = getelementptr inbounds i32, ptr %64, i32 25, !dbg !9
  store i32 0, ptr %251, align 8, !dbg !9
  %252 = getelementptr inbounds i32, ptr %64, i32 26, !dbg !9
  store i32 0, ptr %252, align 8, !dbg !9
  %253 = getelementptr inbounds i32, ptr %64, i32 27, !dbg !9
  store i32 0, ptr %253, align 8, !dbg !9
  %254 = getelementptr inbounds i32, ptr %64, i32 28, !dbg !9
  store i32 0, ptr %254, align 8, !dbg !9
  %255 = getelementptr inbounds i32, ptr %64, i32 29, !dbg !9
  store i32 0, ptr %255, align 8, !dbg !9
  %256 = getelementptr inbounds i32, ptr %64, i32 30, !dbg !9
  store i32 0, ptr %256, align 8, !dbg !9
  %257 = getelementptr inbounds i32, ptr %64, i32 31, !dbg !9
  store i32 0, ptr %257, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %1, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %14, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %15, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %16, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %17, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %18, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %19, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %20, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %21, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %22, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %23, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %24, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %1, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %1, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %1, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %1, i32 0, i32 8), !dbg !9
  %258 = shl nsw i32 %117, 13, !dbg !19
  %259 = shl nsw i32 %118, 13, !dbg !19
  %260 = or disjoint i32 %258, 1, !dbg !20
  %261 = or disjoint i32 %258, 2, !dbg !20
  %262 = or disjoint i32 %258, 3, !dbg !20
  %263 = or disjoint i32 %258, 4, !dbg !20
  %264 = or disjoint i32 %258, 5, !dbg !20
  %265 = or disjoint i32 %258, 6, !dbg !20
  %266 = or disjoint i32 %258, 7, !dbg !20
  %267 = or disjoint i32 %258, 8, !dbg !20
  %268 = or disjoint i32 %258, 9, !dbg !20
  %269 = or disjoint i32 %258, 10, !dbg !20
  %270 = or disjoint i32 %258, 11, !dbg !20
  %271 = or disjoint i32 %259, 1, !dbg !20
  %272 = or disjoint i32 %259, 2, !dbg !20
  %273 = or disjoint i32 %259, 3, !dbg !20
  %274 = or disjoint i32 %259, 4, !dbg !20
  %275 = or disjoint i32 %259, 5, !dbg !20
  %276 = or disjoint i32 %259, 6, !dbg !20
  %277 = or disjoint i32 %259, 7, !dbg !20
  %278 = or disjoint i32 %259, 8, !dbg !20
  %279 = or disjoint i32 %259, 9, !dbg !20
  %280 = or disjoint i32 %259, 10, !dbg !20
  %281 = or disjoint i32 %259, 11, !dbg !20
  %282 = shl i32 %119, 26, !dbg !21
  %283 = shl i32 %120, 26, !dbg !21
  %284 = add i32 %258, %282, !dbg !22
  %285 = add i32 %260, %282, !dbg !22
  %286 = add i32 %261, %282, !dbg !22
  %287 = add i32 %262, %282, !dbg !22
  %288 = add i32 %263, %282, !dbg !22
  %289 = add i32 %264, %282, !dbg !22
  %290 = add i32 %265, %282, !dbg !22
  %291 = add i32 %266, %282, !dbg !22
  %292 = add i32 %267, %282, !dbg !22
  %293 = add i32 %268, %282, !dbg !22
  %294 = add i32 %269, %282, !dbg !22
  %295 = add i32 %270, %282, !dbg !22
  %296 = add i32 %259, %283, !dbg !22
  %297 = add i32 %271, %283, !dbg !22
  %298 = add i32 %272, %283, !dbg !22
  %299 = add i32 %273, %283, !dbg !22
  %300 = add i32 %274, %283, !dbg !22
  %301 = add i32 %275, %283, !dbg !22
  %302 = add i32 %276, %283, !dbg !22
  %303 = add i32 %277, %283, !dbg !22
  %304 = add i32 %278, %283, !dbg !22
  %305 = add i32 %279, %283, !dbg !22
  %306 = add i32 %280, %283, !dbg !22
  %307 = add i32 %281, %283, !dbg !22
  %308 = sext i32 %284 to i64, !dbg !23
  %309 = getelementptr float, ptr addrspace(1) %2, i64 %308, !dbg !23
  %310 = sext i32 %285 to i64, !dbg !23
  %311 = getelementptr float, ptr addrspace(1) %2, i64 %310, !dbg !23
  %312 = sext i32 %286 to i64, !dbg !23
  %313 = getelementptr float, ptr addrspace(1) %2, i64 %312, !dbg !23
  %314 = sext i32 %287 to i64, !dbg !23
  %315 = getelementptr float, ptr addrspace(1) %2, i64 %314, !dbg !23
  %316 = sext i32 %288 to i64, !dbg !23
  %317 = getelementptr float, ptr addrspace(1) %2, i64 %316, !dbg !23
  %318 = sext i32 %289 to i64, !dbg !23
  %319 = getelementptr float, ptr addrspace(1) %2, i64 %318, !dbg !23
  %320 = sext i32 %290 to i64, !dbg !23
  %321 = getelementptr float, ptr addrspace(1) %2, i64 %320, !dbg !23
  %322 = sext i32 %291 to i64, !dbg !23
  %323 = getelementptr float, ptr addrspace(1) %2, i64 %322, !dbg !23
  %324 = sext i32 %292 to i64, !dbg !23
  %325 = getelementptr float, ptr addrspace(1) %2, i64 %324, !dbg !23
  %326 = sext i32 %293 to i64, !dbg !23
  %327 = getelementptr float, ptr addrspace(1) %2, i64 %326, !dbg !23
  %328 = sext i32 %294 to i64, !dbg !23
  %329 = getelementptr float, ptr addrspace(1) %2, i64 %328, !dbg !23
  %330 = sext i32 %295 to i64, !dbg !23
  %331 = getelementptr float, ptr addrspace(1) %2, i64 %330, !dbg !23
  %332 = sext i32 %296 to i64, !dbg !23
  %333 = getelementptr float, ptr addrspace(1) %2, i64 %332, !dbg !23
  %334 = sext i32 %297 to i64, !dbg !23
  %335 = getelementptr float, ptr addrspace(1) %2, i64 %334, !dbg !23
  %336 = sext i32 %298 to i64, !dbg !23
  %337 = getelementptr float, ptr addrspace(1) %2, i64 %336, !dbg !23
  %338 = sext i32 %299 to i64, !dbg !23
  %339 = getelementptr float, ptr addrspace(1) %2, i64 %338, !dbg !23
  %340 = sext i32 %300 to i64, !dbg !23
  %341 = getelementptr float, ptr addrspace(1) %2, i64 %340, !dbg !23
  %342 = sext i32 %301 to i64, !dbg !23
  %343 = getelementptr float, ptr addrspace(1) %2, i64 %342, !dbg !23
  %344 = sext i32 %302 to i64, !dbg !23
  %345 = getelementptr float, ptr addrspace(1) %2, i64 %344, !dbg !23
  %346 = sext i32 %303 to i64, !dbg !23
  %347 = getelementptr float, ptr addrspace(1) %2, i64 %346, !dbg !23
  %348 = sext i32 %304 to i64, !dbg !23
  %349 = getelementptr float, ptr addrspace(1) %2, i64 %348, !dbg !23
  %350 = sext i32 %305 to i64, !dbg !23
  %351 = getelementptr float, ptr addrspace(1) %2, i64 %350, !dbg !23
  %352 = sext i32 %306 to i64, !dbg !23
  %353 = getelementptr float, ptr addrspace(1) %2, i64 %352, !dbg !23
  %354 = sext i32 %307 to i64, !dbg !23
  %355 = getelementptr float, ptr addrspace(1) %2, i64 %354, !dbg !23
  store i32 0, ptr %32, align 4, !dbg !8
  %356 = getelementptr inbounds i32, ptr %32, i32 1, !dbg !8
  store i32 0, ptr %356, align 4, !dbg !8
  %357 = getelementptr inbounds i32, ptr %32, i32 2, !dbg !8
  store i32 0, ptr %357, align 4, !dbg !8
  %358 = getelementptr inbounds i32, ptr %32, i32 3, !dbg !8
  store i32 0, ptr %358, align 4, !dbg !8
  %359 = getelementptr inbounds i32, ptr %32, i32 4, !dbg !8
  store i32 0, ptr %359, align 4, !dbg !8
  %360 = getelementptr inbounds i32, ptr %32, i32 5, !dbg !8
  store i32 0, ptr %360, align 4, !dbg !8
  %361 = getelementptr inbounds i32, ptr %32, i32 6, !dbg !8
  store i32 0, ptr %361, align 4, !dbg !8
  %362 = getelementptr inbounds i32, ptr %32, i32 7, !dbg !8
  store i32 0, ptr %362, align 4, !dbg !8
  %363 = getelementptr inbounds i32, ptr %32, i32 8, !dbg !8
  store i32 0, ptr %363, align 4, !dbg !8
  %364 = getelementptr inbounds i32, ptr %32, i32 9, !dbg !8
  store i32 0, ptr %364, align 4, !dbg !8
  %365 = getelementptr inbounds i32, ptr %32, i32 10, !dbg !8
  store i32 0, ptr %365, align 4, !dbg !8
  %366 = getelementptr inbounds i32, ptr %32, i32 11, !dbg !8
  store i32 0, ptr %366, align 4, !dbg !8
  %367 = getelementptr inbounds i32, ptr %32, i32 12, !dbg !8
  store i32 0, ptr %367, align 4, !dbg !8
  %368 = getelementptr inbounds i32, ptr %32, i32 13, !dbg !8
  store i32 0, ptr %368, align 4, !dbg !8
  %369 = getelementptr inbounds i32, ptr %32, i32 14, !dbg !8
  store i32 0, ptr %369, align 4, !dbg !8
  %370 = getelementptr inbounds i32, ptr %32, i32 15, !dbg !8
  store i32 0, ptr %370, align 4, !dbg !8
  %371 = getelementptr inbounds i32, ptr %32, i32 16, !dbg !8
  store i32 0, ptr %371, align 4, !dbg !8
  %372 = getelementptr inbounds i32, ptr %32, i32 17, !dbg !8
  store i32 0, ptr %372, align 4, !dbg !8
  %373 = getelementptr inbounds i32, ptr %32, i32 18, !dbg !8
  store i32 0, ptr %373, align 4, !dbg !8
  %374 = getelementptr inbounds i32, ptr %32, i32 19, !dbg !8
  store i32 0, ptr %374, align 4, !dbg !8
  %375 = getelementptr inbounds i32, ptr %32, i32 20, !dbg !8
  store i32 0, ptr %375, align 4, !dbg !8
  %376 = getelementptr inbounds i32, ptr %32, i32 21, !dbg !8
  store i32 0, ptr %376, align 4, !dbg !8
  %377 = getelementptr inbounds i32, ptr %32, i32 22, !dbg !8
  store i32 0, ptr %377, align 4, !dbg !8
  %378 = getelementptr inbounds i32, ptr %32, i32 23, !dbg !8
  store i32 0, ptr %378, align 4, !dbg !8
  %379 = getelementptr inbounds i32, ptr %32, i32 24, !dbg !8
  store i32 0, ptr %379, align 4, !dbg !8
  %380 = getelementptr inbounds i32, ptr %32, i32 25, !dbg !8
  store i32 0, ptr %380, align 4, !dbg !8
  %381 = getelementptr inbounds i32, ptr %32, i32 26, !dbg !8
  store i32 0, ptr %381, align 4, !dbg !8
  %382 = getelementptr inbounds i32, ptr %32, i32 27, !dbg !8
  store i32 0, ptr %382, align 4, !dbg !8
  %383 = getelementptr inbounds i32, ptr %32, i32 28, !dbg !8
  store i32 0, ptr %383, align 4, !dbg !8
  %384 = getelementptr inbounds i32, ptr %32, i32 29, !dbg !8
  store i32 0, ptr %384, align 4, !dbg !8
  %385 = getelementptr inbounds i32, ptr %32, i32 30, !dbg !8
  store i32 0, ptr %385, align 4, !dbg !8
  %386 = getelementptr inbounds i32, ptr %32, i32 31, !dbg !8
  store i32 0, ptr %386, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %32, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  %387 = select i1 %115, ptr addrspace(1) %311, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %33, ptr addrspace(1) %387, i32 0, i32 4), !dbg !8
  %388 = select i1 %115, ptr addrspace(1) %313, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %34, ptr addrspace(1) %388, i32 0, i32 4), !dbg !8
  %389 = select i1 %115, ptr addrspace(1) %315, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %35, ptr addrspace(1) %389, i32 0, i32 4), !dbg !8
  %390 = select i1 %115, ptr addrspace(1) %317, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %390, i32 0, i32 4), !dbg !8
  %391 = select i1 %115, ptr addrspace(1) %319, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %37, ptr addrspace(1) %391, i32 0, i32 4), !dbg !8
  %392 = select i1 %115, ptr addrspace(1) %321, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %38, ptr addrspace(1) %392, i32 0, i32 4), !dbg !8
  %393 = select i1 %115, ptr addrspace(1) %323, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %393, i32 0, i32 4), !dbg !8
  %394 = select i1 %115, ptr addrspace(1) %325, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %394, i32 0, i32 4), !dbg !8
  %395 = select i1 %115, ptr addrspace(1) %327, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %395, i32 0, i32 4), !dbg !8
  %396 = select i1 %115, ptr addrspace(1) %329, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %396, i32 0, i32 4), !dbg !8
  %397 = select i1 %115, ptr addrspace(1) %331, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %397, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  %398 = select i1 %116, ptr addrspace(1) %333, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %398, i32 0, i32 4), !dbg !8
  %399 = select i1 %116, ptr addrspace(1) %335, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %399, i32 0, i32 4), !dbg !8
  %400 = select i1 %116, ptr addrspace(1) %337, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %400, i32 0, i32 4), !dbg !8
  %401 = select i1 %116, ptr addrspace(1) %339, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %401, i32 0, i32 4), !dbg !8
  %402 = select i1 %116, ptr addrspace(1) %341, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %402, i32 0, i32 4), !dbg !8
  %403 = select i1 %116, ptr addrspace(1) %343, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %403, i32 0, i32 4), !dbg !8
  %404 = select i1 %116, ptr addrspace(1) %345, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %404, i32 0, i32 4), !dbg !8
  %405 = select i1 %116, ptr addrspace(1) %347, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %405, i32 0, i32 4), !dbg !8
  %406 = select i1 %116, ptr addrspace(1) %349, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %406, i32 0, i32 4), !dbg !8
  %407 = select i1 %116, ptr addrspace(1) %351, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %407, i32 0, i32 4), !dbg !8
  %408 = select i1 %116, ptr addrspace(1) %353, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %408, i32 0, i32 4), !dbg !8
  %409 = select i1 %116, ptr addrspace(1) %355, ptr addrspace(1) %309, !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %409, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %309, i32 0, i32 4), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %410 = load float, ptr %80, align 4, !dbg !10
  %411 = load float, ptr %81, align 4, !dbg !10
  %412 = load float, ptr %96, align 4, !dbg !10
  %413 = load float, ptr %97, align 4, !dbg !10
  %414 = fmul float %410, 0x3FC6A09E60000000, !dbg !24
  %415 = fmul float %411, 0x3FC6A09E60000000, !dbg !24
  %416 = fmul float %412, 0x3FC6A09E60000000, !dbg !24
  %417 = fmul float %413, 0x3FC6A09E60000000, !dbg !24
  %418 = load i64, ptr %64, align 8, !dbg !9
  %419 = load i64, ptr %65, align 8, !dbg !9
  %420 = sitofp i64 %418 to float, !dbg !25
  %421 = sitofp i64 %419 to float, !dbg !25
  %422 = fsub float 1.000000e+00, %420, !dbg !26
  %423 = fsub float 1.000000e+00, %421, !dbg !26
  %424 = fmul float %422, 0xC7EFFFFFE0000000, !dbg !27
  %425 = fmul float %423, 0xC7EFFFFFE0000000, !dbg !27
  %426 = fadd float %414, %424, !dbg !28
  %427 = fadd float %415, %425, !dbg !28
  %428 = fadd float %416, %424, !dbg !28
  %429 = fadd float %417, %425, !dbg !28
  %430 = load float, ptr %32, align 4, !dbg !8
  %431 = load float, ptr %33, align 4, !dbg !8
  %432 = load float, ptr %48, align 4, !dbg !8
  %433 = load float, ptr %49, align 4, !dbg !8
  %434 = fadd float %430, %426, !dbg !29
  %435 = fadd float %431, %427, !dbg !29
  %436 = fadd float %428, %432, !dbg !29
  %437 = fadd float %429, %433, !dbg !29
  %438 = select i1 %115, float %434, float 0xFFF0000000000000, !dbg !30
  %439 = select i1 %115, float %435, float 0xFFF0000000000000, !dbg !30
  %440 = select i1 %116, float %436, float 0xFFF0000000000000, !dbg !30
  %441 = select i1 %116, float %437, float 0xFFF0000000000000, !dbg !30
  %442 = call i32 @llvm.xpu.load_param(i32 2)
  br label %443

443:                                              ; preds = %28, %443
  %.pn444 = phi float [ %441, %28 ], [ %494, %443 ]
  %.pn643 = phi float [ %440, %28 ], [ %492, %443 ]
  %.pn842 = phi float [ %439, %28 ], [ %490, %443 ]
  %.pn1041 = phi float [ %438, %28 ], [ %488, %443 ]
  %444 = phi i32 [ 1, %28 ], [ %495, %443 ]
  %445 = shl nuw nsw i32 %444, 1, !dbg !10
  %446 = icmp ult i32 %444, 6, !dbg !31
  %447 = and i1 %115, %446, !dbg !32
  %448 = and i1 %116, %446, !dbg !32
  %449 = getelementptr float, ptr %80, i32 %445, !dbg !10
  %450 = load float, ptr %449, align 4, !dbg !10
  %451 = getelementptr i8, ptr %449, i32 4, !dbg !10
  %452 = load float, ptr %451, align 4, !dbg !10
  %453 = getelementptr i8, ptr %449, i32 64, !dbg !10
  %454 = load float, ptr %453, align 4, !dbg !10
  %455 = getelementptr i8, ptr %449, i32 68, !dbg !10
  %456 = load float, ptr %455, align 4, !dbg !10
  %457 = fmul float %450, 0x3FC6A09E60000000, !dbg !24
  %458 = fmul float %452, 0x3FC6A09E60000000, !dbg !24
  %459 = fmul float %454, 0x3FC6A09E60000000, !dbg !24
  %460 = fmul float %456, 0x3FC6A09E60000000, !dbg !24
  %461 = getelementptr i64, ptr %64, i32 %445, !dbg !9
  %462 = load i64, ptr %461, align 8, !dbg !9
  %463 = getelementptr i8, ptr %461, i32 8, !dbg !9
  %464 = load i64, ptr %463, align 8, !dbg !9
  %465 = sitofp i64 %462 to float, !dbg !25
  %466 = sitofp i64 %464 to float, !dbg !25
  %467 = fsub float 1.000000e+00, %465, !dbg !26
  %468 = fsub float 1.000000e+00, %466, !dbg !26
  %469 = fmul float %467, 0xC7EFFFFFE0000000, !dbg !27
  %470 = fmul float %468, 0xC7EFFFFFE0000000, !dbg !27
  %471 = fadd float %457, %469, !dbg !28
  %472 = fadd float %458, %470, !dbg !28
  %473 = fadd float %459, %469, !dbg !28
  %474 = fadd float %460, %470, !dbg !28
  %475 = getelementptr float, ptr %32, i32 %445, !dbg !8
  %476 = load float, ptr %475, align 4, !dbg !8
  %477 = getelementptr i8, ptr %475, i32 4, !dbg !8
  %478 = load float, ptr %477, align 4, !dbg !8
  %479 = getelementptr i8, ptr %475, i32 64, !dbg !8
  %480 = load float, ptr %479, align 4, !dbg !8
  %481 = getelementptr i8, ptr %475, i32 68, !dbg !8
  %482 = load float, ptr %481, align 4, !dbg !8
  %483 = fadd float %476, %471, !dbg !29
  %484 = fadd float %478, %472, !dbg !29
  %485 = fadd float %473, %480, !dbg !29
  %486 = fadd float %474, %482, !dbg !29
  %487 = call float @llvm.maximum.f32(float %.pn1041, float %483), !dbg !33
  %488 = select i1 %447, float %487, float %.pn1041, !dbg !30
  %489 = call float @llvm.maximum.f32(float %.pn842, float %484), !dbg !33
  %490 = select i1 %447, float %489, float %.pn842, !dbg !30
  %491 = call float @llvm.maximum.f32(float %.pn643, float %485), !dbg !33
  %492 = select i1 %448, float %491, float %.pn643, !dbg !30
  %493 = call float @llvm.maximum.f32(float %.pn444, float %486), !dbg !33
  %494 = select i1 %448, float %493, float %.pn444, !dbg !30
  %495 = add nuw nsw i32 %444, 1
  %exitcond.not = icmp eq i32 %495, 8
  br i1 %exitcond.not, label %496, label %443

496:                                              ; preds = %443
  %497 = call float @llvm.maximum.f32(float %488, float %490), !dbg !33
  %498 = call float @llvm.maximum.f32(float %492, float %494), !dbg !33
  %499 = fsub float %434, %497, !dbg !39
  %500 = fsub float %435, %497, !dbg !39
  %501 = fsub float %436, %498, !dbg !39
  %502 = fsub float %437, %498, !dbg !39
  %503 = call float @llvm.exp2.f32(float %499), !dbg !40
  %504 = call float @llvm.exp2.f32(float %500), !dbg !40
  %505 = call float @llvm.exp2.f32(float %501), !dbg !40
  %506 = call float @llvm.exp2.f32(float %502), !dbg !40
  %507 = select i1 %115, float %503, float 0.000000e+00, !dbg !41
  %508 = select i1 %115, float %504, float 0.000000e+00, !dbg !41
  %509 = select i1 %116, float %505, float 0.000000e+00, !dbg !41
  %510 = select i1 %116, float %506, float 0.000000e+00, !dbg !41
  br label %511

511:                                              ; preds = %496, %511
  %.pn1248 = phi float [ %510, %496 ], [ %570, %511 ]
  %.pn1447 = phi float [ %509, %496 ], [ %569, %511 ]
  %.pn1646 = phi float [ %508, %496 ], [ %568, %511 ]
  %.pn1845 = phi float [ %507, %496 ], [ %567, %511 ]
  %512 = phi i32 [ 1, %496 ], [ %571, %511 ]
  %513 = shl nuw nsw i32 %512, 1, !dbg !10
  %514 = icmp ult i32 %512, 6, !dbg !31
  %515 = and i1 %115, %514, !dbg !32
  %516 = and i1 %116, %514, !dbg !32
  %517 = getelementptr float, ptr %80, i32 %513, !dbg !10
  %518 = load float, ptr %517, align 4, !dbg !10
  %519 = getelementptr i8, ptr %517, i32 4, !dbg !10
  %520 = load float, ptr %519, align 4, !dbg !10
  %521 = getelementptr i8, ptr %517, i32 64, !dbg !10
  %522 = load float, ptr %521, align 4, !dbg !10
  %523 = getelementptr i8, ptr %517, i32 68, !dbg !10
  %524 = load float, ptr %523, align 4, !dbg !10
  %525 = fmul float %518, 0x3FC6A09E60000000, !dbg !24
  %526 = fmul float %520, 0x3FC6A09E60000000, !dbg !24
  %527 = fmul float %522, 0x3FC6A09E60000000, !dbg !24
  %528 = fmul float %524, 0x3FC6A09E60000000, !dbg !24
  %529 = getelementptr i64, ptr %64, i32 %513, !dbg !9
  %530 = load i64, ptr %529, align 8, !dbg !9
  %531 = getelementptr i8, ptr %529, i32 8, !dbg !9
  %532 = load i64, ptr %531, align 8, !dbg !9
  %533 = sitofp i64 %530 to float, !dbg !25
  %534 = sitofp i64 %532 to float, !dbg !25
  %535 = fsub float 1.000000e+00, %533, !dbg !26
  %536 = fsub float 1.000000e+00, %534, !dbg !26
  %537 = fmul float %535, 0xC7EFFFFFE0000000, !dbg !27
  %538 = fmul float %536, 0xC7EFFFFFE0000000, !dbg !27
  %539 = fadd float %525, %537, !dbg !28
  %540 = fadd float %526, %538, !dbg !28
  %541 = fadd float %527, %537, !dbg !28
  %542 = fadd float %528, %538, !dbg !28
  %543 = getelementptr float, ptr %32, i32 %513, !dbg !8
  %544 = load float, ptr %543, align 4, !dbg !8
  %545 = getelementptr i8, ptr %543, i32 4, !dbg !8
  %546 = load float, ptr %545, align 4, !dbg !8
  %547 = getelementptr i8, ptr %543, i32 64, !dbg !8
  %548 = load float, ptr %547, align 4, !dbg !8
  %549 = getelementptr i8, ptr %543, i32 68, !dbg !8
  %550 = load float, ptr %549, align 4, !dbg !8
  %551 = fadd float %544, %539, !dbg !29
  %552 = fadd float %546, %540, !dbg !29
  %553 = fadd float %541, %548, !dbg !29
  %554 = fadd float %542, %550, !dbg !29
  %555 = fsub float %551, %497, !dbg !39
  %556 = fsub float %552, %497, !dbg !39
  %557 = fsub float %553, %498, !dbg !39
  %558 = fsub float %554, %498, !dbg !39
  %559 = call float @llvm.exp2.f32(float %555), !dbg !40
  %560 = call float @llvm.exp2.f32(float %556), !dbg !40
  %561 = call float @llvm.exp2.f32(float %557), !dbg !40
  %562 = call float @llvm.exp2.f32(float %558), !dbg !40
  %563 = select i1 %515, float %559, float 0.000000e+00, !dbg !41
  %564 = select i1 %515, float %560, float 0.000000e+00, !dbg !41
  %565 = select i1 %516, float %561, float 0.000000e+00, !dbg !41
  %566 = select i1 %516, float %562, float 0.000000e+00, !dbg !41
  %567 = fadd float %.pn1845, %563, !dbg !42
  %568 = fadd float %.pn1646, %564, !dbg !42
  %569 = fadd float %.pn1447, %565, !dbg !42
  %570 = fadd float %.pn1248, %566, !dbg !42
  %571 = add nuw nsw i32 %512, 1
  %exitcond56.not = icmp eq i32 %571, 8
  br i1 %exitcond56.not, label %572, label %511

572:                                              ; preds = %511
  %573 = fadd float %567, %568, !dbg !42
  %574 = fadd float %569, %570, !dbg !42
  br label %575, !dbg !47

575:                                              ; preds = %572, %575
  %576 = phi i32 [ 0, %572 ], [ %632, %575 ]
  %577 = shl nuw nsw i32 %576, 1, !dbg !10
  %578 = getelementptr float, ptr %80, i32 %577, !dbg !10
  %579 = load float, ptr %578, align 4, !dbg !10
  %580 = getelementptr i8, ptr %578, i32 4, !dbg !10
  %581 = load float, ptr %580, align 4, !dbg !10
  %582 = getelementptr i8, ptr %578, i32 64, !dbg !10
  %583 = load float, ptr %582, align 4, !dbg !10
  %584 = getelementptr i8, ptr %578, i32 68, !dbg !10
  %585 = load float, ptr %584, align 4, !dbg !10
  %586 = fmul float %579, 0x3FC6A09E60000000, !dbg !24
  %587 = fmul float %581, 0x3FC6A09E60000000, !dbg !24
  %588 = fmul float %583, 0x3FC6A09E60000000, !dbg !24
  %589 = fmul float %585, 0x3FC6A09E60000000, !dbg !24
  %590 = getelementptr i64, ptr %64, i32 %577, !dbg !9
  %591 = load i64, ptr %590, align 8, !dbg !9
  %592 = getelementptr i8, ptr %590, i32 8, !dbg !9
  %593 = load i64, ptr %592, align 8, !dbg !9
  %594 = sitofp i64 %591 to float, !dbg !25
  %595 = sitofp i64 %593 to float, !dbg !25
  %596 = fsub float 1.000000e+00, %594, !dbg !26
  %597 = fsub float 1.000000e+00, %595, !dbg !26
  %598 = fmul float %596, 0xC7EFFFFFE0000000, !dbg !27
  %599 = fmul float %597, 0xC7EFFFFFE0000000, !dbg !27
  %600 = fadd float %586, %598, !dbg !28
  %601 = fadd float %587, %599, !dbg !28
  %602 = fadd float %588, %598, !dbg !28
  %603 = fadd float %589, %599, !dbg !28
  %604 = getelementptr float, ptr %32, i32 %577, !dbg !8
  %605 = load float, ptr %604, align 4, !dbg !8
  %606 = getelementptr i8, ptr %604, i32 4, !dbg !8
  %607 = load float, ptr %606, align 4, !dbg !8
  %608 = getelementptr i8, ptr %604, i32 64, !dbg !8
  %609 = load float, ptr %608, align 4, !dbg !8
  %610 = getelementptr i8, ptr %604, i32 68, !dbg !8
  %611 = load float, ptr %610, align 4, !dbg !8
  %612 = fadd float %605, %600, !dbg !29
  %613 = fadd float %607, %601, !dbg !29
  %614 = fadd float %602, %609, !dbg !29
  %615 = fadd float %603, %611, !dbg !29
  %616 = fsub float %612, %497, !dbg !39
  %617 = fsub float %613, %497, !dbg !39
  %618 = fsub float %614, %498, !dbg !39
  %619 = fsub float %615, %498, !dbg !39
  %620 = call float @llvm.exp2.f32(float %616), !dbg !40
  %621 = call float @llvm.exp2.f32(float %617), !dbg !40
  %622 = call float @llvm.exp2.f32(float %618), !dbg !40
  %623 = call float @llvm.exp2.f32(float %619), !dbg !40
  %624 = fdiv float %620, %573, !dbg !48
  %625 = fdiv float %621, %573, !dbg !48
  %626 = fdiv float %622, %574, !dbg !48
  %627 = fdiv float %623, %574, !dbg !48
  %628 = getelementptr float, ptr %32, i32 %576, !dbg !47
  store float %624, ptr %628, align 4, !dbg !47
  %629 = getelementptr i8, ptr %628, i32 64, !dbg !47
  store float %625, ptr %629, align 4, !dbg !47
  %630 = getelementptr i8, ptr %628, i32 128, !dbg !47
  store float %626, ptr %630, align 4, !dbg !47
  %631 = getelementptr i8, ptr %628, i32 192, !dbg !47
  store float %627, ptr %631, align 4, !dbg !47
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !47
  %632 = add nuw nsw i32 %576, 1, !dbg !47
  %exitcond57.not = icmp eq i32 %632, 8, !dbg !47
  br i1 %exitcond57.not, label %633, label %575, !dbg !47

633:                                              ; preds = %575
  br i1 %115, label %.critedge, label %.critedge28, !dbg !47

.critedge:                                        ; preds = %633
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %136, ptr nonnull %32, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %137, ptr nonnull %33, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %138, ptr nonnull %34, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %139, ptr nonnull %35, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %140, ptr nonnull %36, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %141, ptr nonnull %37, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %142, ptr nonnull %38, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %143, ptr nonnull %39, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %145, ptr nonnull %40, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %147, ptr nonnull %41, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %149, ptr nonnull %42, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %151, ptr nonnull %43, i32 0, i32 4), !dbg !47
  br label %.critedge28, !dbg !47

.critedge28:                                      ; preds = %633, %.critedge
  br i1 %116, label %.critedge30, label %.critedge40, !dbg !47

.critedge30:                                      ; preds = %.critedge28
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %153, ptr nonnull %48, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %154, ptr nonnull %49, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %155, ptr nonnull %50, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %156, ptr nonnull %51, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %158, ptr nonnull %52, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %160, ptr nonnull %53, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %162, ptr nonnull %54, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %164, ptr nonnull %55, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %166, ptr nonnull %56, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %168, ptr nonnull %57, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %170, ptr nonnull %58, i32 0, i32 4), !dbg !47
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %172, ptr nonnull %59, i32 0, i32 4), !dbg !47
  br label %.critedge40, !dbg !47

.critedge40:                                      ; preds = %.critedge28, %.critedge30
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !47
  %634 = add i32 %29, %10
  %635 = icmp slt i32 %634, %12
  br i1 %635, label %28, label %._crit_edge

._crit_edge:                                      ; preds = %.critedge40, %8
  ret void, !dbg !49
}

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.load_param(i32) #1

; Function Attrs: nofree nosync nounwind memory(none)
declare i32 @llvm.xpu.core_id() #1

; Function Attrs: nounwind
declare void @llvm.xpu.mfence.v2(i32) #2

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.gm2lm_v3(ptr, ptr addrspace(1), i32, i32) #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.maximum.f32(float, float) #4

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare float @llvm.exp2.f32(float) #4

; Function Attrs: nounwind memory(argmem: readwrite)
declare void @llvm.xpu.lm2gm_v3(ptr addrspace(1), ptr, i32, i32) #3

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr writeonly nocapture, i8, i64, i1 immarg) #5

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind }
attributes #3 = { nounwind memory(argmem: readwrite) }
attributes #4 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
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
!7 = !DILocation(line: 40, column: 30, scope: !4)
!8 = !DILocation(line: 41, column: 62, scope: !4)
!9 = !DILocation(line: 40, column: 37, scope: !4)
!10 = !DILocation(line: 39, column: 49, scope: !4)
!11 = !DILocation(line: 27, column: 33, scope: !4)
!12 = !DILocation(line: 28, column: 23, scope: !4)
!13 = !DILocation(line: 29, column: 21, scope: !4)
!14 = !DILocation(line: 37, column: 19, scope: !4)
!15 = !DILocation(line: 38, column: 19, scope: !4)
!16 = !DILocation(line: 39, column: 44, scope: !4)
!17 = !DILocation(line: 39, column: 41, scope: !4)
!18 = !DILocation(line: 39, column: 34, scope: !4)
!19 = !DILocation(line: 41, column: 43, scope: !4)
!20 = !DILocation(line: 41, column: 38, scope: !4)
!21 = !DILocation(line: 41, column: 57, scope: !4)
!22 = !DILocation(line: 41, column: 48, scope: !4)
!23 = !DILocation(line: 41, column: 31, scope: !4)
!24 = !DILocation(line: 43, column: 18, scope: !4)
!25 = !DILocation(line: 44, column: 19, scope: !4)
!26 = !DILocation(line: 46, column: 18, scope: !4)
!27 = !DILocation(line: 48, column: 18, scope: !4)
!28 = !DILocation(line: 49, column: 18, scope: !4)
!29 = !DILocation(line: 50, column: 19, scope: !4)
!30 = !DILocation(line: 53, column: 45, scope: !4)
!31 = !DILocation(line: 32, column: 25, scope: !4)
!32 = !DILocation(line: 39, column: 59, scope: !4)
!33 = !DILocation(line: 113, column: 29, scope: !34, inlinedAt: !36)
!34 = distinct !DILexicalBlockFile(scope: !4, file: !35, discriminator: 0)
!35 = !DIFile(filename: "triton_helpers.py", directory: "/root/miniconda/envs/python310_torch29_cuda/lib/python3.10/site-packages/torch/_inductor/runtime")
!36 = !DILocation(line: 123, column: 29, scope: !34, inlinedAt: !37)
!37 = !DILocation(line: 54, column: 39, scope: !38)
!38 = distinct !DILexicalBlockFile(scope: !4, file: !1, discriminator: 0)
!39 = !DILocation(line: 55, column: 20, scope: !4)
!40 = !DILocation(line: 56, column: 26, scope: !4)
!41 = !DILocation(line: 58, column: 45, scope: !4)
!42 = !DILocation(line: 263, column: 15, scope: !43, inlinedAt: !45)
!43 = distinct !DILexicalBlockFile(scope: !4, file: !44, discriminator: 0)
!44 = !DIFile(filename: "standard.py", directory: "/data2/zhaoweiming/f06-all-models-20261119/validation/resume-v64-c7011af2ad01e236/runtime/triton/language")
!45 = !DILocation(line: 296, column: 36, scope: !43, inlinedAt: !46)
!46 = !DILocation(line: 59, column: 26, scope: !38)
!47 = !DILocation(line: 63, column: 50, scope: !4)
!48 = !DILocation(line: 62, column: 21, scope: !4)
!49 = !DILocation(line: 63, column: 4, scope: !4)
