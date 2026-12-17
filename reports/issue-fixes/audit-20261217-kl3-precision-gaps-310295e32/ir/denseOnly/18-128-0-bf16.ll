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
  %35 = phi i32 [ %8, %.lr.ph ], [ %444, %.critedge ]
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
  %57 = getelementptr inbounds i8, ptr %39, i32 144, !dbg !9
  %58 = getelementptr inbounds i8, ptr %39, i32 152, !dbg !9
  %59 = getelementptr inbounds i8, ptr %39, i32 160, !dbg !9
  %60 = getelementptr inbounds i8, ptr %39, i32 168, !dbg !9
  %61 = getelementptr inbounds i8, ptr %39, i32 176, !dbg !9
  %62 = getelementptr inbounds i8, ptr %39, i32 184, !dbg !9
  %63 = getelementptr inbounds i8, ptr %39, i32 192, !dbg !9
  %64 = getelementptr inbounds i8, ptr %39, i32 200, !dbg !9
  %65 = getelementptr inbounds i8, ptr %39, i32 208, !dbg !9
  %66 = getelementptr inbounds i8, ptr %39, i32 216, !dbg !9
  %67 = getelementptr inbounds i8, ptr %39, i32 224, !dbg !9
  %68 = getelementptr inbounds i8, ptr %39, i32 232, !dbg !9
  %69 = getelementptr inbounds i8, ptr %39, i32 240, !dbg !9
  %70 = getelementptr inbounds i8, ptr %39, i32 248, !dbg !9
  %71 = getelementptr inbounds i8, ptr %39, i32 256, !dbg !9
  %72 = getelementptr inbounds i8, ptr %39, i32 264, !dbg !9
  %73 = getelementptr inbounds i8, ptr %39, i32 272, !dbg !9
  %74 = getelementptr inbounds i8, ptr %39, i32 280, !dbg !9
  %75 = getelementptr inbounds i8, ptr %39, i32 288, !dbg !9
  %76 = getelementptr inbounds i8, ptr %39, i32 296, !dbg !9
  %77 = getelementptr inbounds i8, ptr %39, i32 304, !dbg !9
  %78 = getelementptr inbounds i8, ptr %39, i32 312, !dbg !9
  %79 = getelementptr inbounds i8, ptr %39, i32 320, !dbg !9
  %80 = getelementptr inbounds i8, ptr %39, i32 328, !dbg !9
  %81 = getelementptr inbounds i8, ptr %39, i32 336, !dbg !9
  %82 = getelementptr inbounds i8, ptr %39, i32 344, !dbg !9
  %83 = getelementptr inbounds i8, ptr %39, i32 352, !dbg !9
  %84 = getelementptr inbounds i8, ptr %39, i32 360, !dbg !9
  %85 = getelementptr inbounds i8, ptr %39, i32 368, !dbg !9
  %86 = getelementptr inbounds i8, ptr %39, i32 376, !dbg !9
  %87 = getelementptr inbounds i8, ptr %39, i32 384, !dbg !9
  %88 = getelementptr inbounds i8, ptr %39, i32 392, !dbg !9
  %89 = getelementptr inbounds i8, ptr %39, i32 400, !dbg !9
  %90 = getelementptr inbounds i8, ptr %39, i32 408, !dbg !9
  %91 = getelementptr inbounds i8, ptr %39, i32 416, !dbg !9
  %92 = getelementptr inbounds i8, ptr %39, i32 424, !dbg !9
  %93 = getelementptr inbounds i8, ptr %39, i32 432, !dbg !9
  %94 = getelementptr inbounds i8, ptr %39, i32 440, !dbg !9
  %95 = getelementptr inbounds i8, ptr %39, i32 448, !dbg !9
  %96 = getelementptr inbounds i8, ptr %39, i32 456, !dbg !9
  %97 = getelementptr inbounds i8, ptr %39, i32 464, !dbg !9
  %98 = getelementptr inbounds i8, ptr %39, i32 472, !dbg !9
  %99 = getelementptr inbounds i8, ptr %39, i32 480, !dbg !9
  %100 = getelementptr inbounds i8, ptr %39, i32 488, !dbg !9
  %101 = getelementptr inbounds i8, ptr %39, i32 496, !dbg !9
  %102 = getelementptr inbounds i8, ptr %39, i32 504, !dbg !9
  %103 = alloca [64 x bfloat], align 2, !dbg !10
  %104 = getelementptr inbounds i8, ptr %103, i32 2, !dbg !10
  %105 = getelementptr inbounds i8, ptr %103, i32 4, !dbg !10
  %106 = getelementptr inbounds i8, ptr %103, i32 6, !dbg !10
  %107 = getelementptr inbounds i8, ptr %103, i32 8, !dbg !10
  %108 = getelementptr inbounds i8, ptr %103, i32 10, !dbg !10
  %109 = getelementptr inbounds i8, ptr %103, i32 12, !dbg !10
  %110 = getelementptr inbounds i8, ptr %103, i32 14, !dbg !10
  %111 = getelementptr inbounds i8, ptr %103, i32 16, !dbg !10
  %112 = getelementptr inbounds i8, ptr %103, i32 18, !dbg !10
  %113 = getelementptr inbounds i8, ptr %103, i32 20, !dbg !10
  %114 = getelementptr inbounds i8, ptr %103, i32 22, !dbg !10
  %115 = getelementptr inbounds i8, ptr %103, i32 24, !dbg !10
  %116 = getelementptr inbounds i8, ptr %103, i32 26, !dbg !10
  %117 = getelementptr inbounds i8, ptr %103, i32 28, !dbg !10
  %118 = getelementptr inbounds i8, ptr %103, i32 30, !dbg !10
  %119 = getelementptr inbounds i8, ptr %103, i32 32, !dbg !10
  %120 = getelementptr inbounds i8, ptr %103, i32 34, !dbg !10
  %121 = getelementptr inbounds i8, ptr %103, i32 36, !dbg !10
  %122 = getelementptr inbounds i8, ptr %103, i32 38, !dbg !10
  %123 = getelementptr inbounds i8, ptr %103, i32 40, !dbg !10
  %124 = getelementptr inbounds i8, ptr %103, i32 42, !dbg !10
  %125 = getelementptr inbounds i8, ptr %103, i32 44, !dbg !10
  %126 = getelementptr inbounds i8, ptr %103, i32 46, !dbg !10
  %127 = getelementptr inbounds i8, ptr %103, i32 48, !dbg !10
  %128 = getelementptr inbounds i8, ptr %103, i32 50, !dbg !10
  %129 = getelementptr inbounds i8, ptr %103, i32 52, !dbg !10
  %130 = getelementptr inbounds i8, ptr %103, i32 54, !dbg !10
  %131 = getelementptr inbounds i8, ptr %103, i32 56, !dbg !10
  %132 = getelementptr inbounds i8, ptr %103, i32 58, !dbg !10
  %133 = getelementptr inbounds i8, ptr %103, i32 60, !dbg !10
  %134 = getelementptr inbounds i8, ptr %103, i32 62, !dbg !10
  %135 = getelementptr inbounds i8, ptr %103, i32 64, !dbg !10
  %136 = getelementptr inbounds i8, ptr %103, i32 66, !dbg !10
  %137 = getelementptr inbounds i8, ptr %103, i32 68, !dbg !10
  %138 = getelementptr inbounds i8, ptr %103, i32 70, !dbg !10
  %139 = getelementptr inbounds i8, ptr %103, i32 72, !dbg !10
  %140 = getelementptr inbounds i8, ptr %103, i32 74, !dbg !10
  %141 = getelementptr inbounds i8, ptr %103, i32 76, !dbg !10
  %142 = getelementptr inbounds i8, ptr %103, i32 78, !dbg !10
  %143 = getelementptr inbounds i8, ptr %103, i32 80, !dbg !10
  %144 = getelementptr inbounds i8, ptr %103, i32 82, !dbg !10
  %145 = getelementptr inbounds i8, ptr %103, i32 84, !dbg !10
  %146 = getelementptr inbounds i8, ptr %103, i32 86, !dbg !10
  %147 = getelementptr inbounds i8, ptr %103, i32 88, !dbg !10
  %148 = getelementptr inbounds i8, ptr %103, i32 90, !dbg !10
  %149 = getelementptr inbounds i8, ptr %103, i32 92, !dbg !10
  %150 = getelementptr inbounds i8, ptr %103, i32 94, !dbg !10
  %151 = getelementptr inbounds i8, ptr %103, i32 96, !dbg !10
  %152 = getelementptr inbounds i8, ptr %103, i32 98, !dbg !10
  %153 = getelementptr inbounds i8, ptr %103, i32 100, !dbg !10
  %154 = getelementptr inbounds i8, ptr %103, i32 102, !dbg !10
  %155 = getelementptr inbounds i8, ptr %103, i32 104, !dbg !10
  %156 = getelementptr inbounds i8, ptr %103, i32 106, !dbg !10
  %157 = getelementptr inbounds i8, ptr %103, i32 108, !dbg !10
  %158 = getelementptr inbounds i8, ptr %103, i32 110, !dbg !10
  %159 = getelementptr inbounds i8, ptr %103, i32 112, !dbg !10
  %160 = getelementptr inbounds i8, ptr %103, i32 114, !dbg !10
  %161 = getelementptr inbounds i8, ptr %103, i32 116, !dbg !10
  %162 = getelementptr inbounds i8, ptr %103, i32 118, !dbg !10
  %163 = getelementptr inbounds i8, ptr %103, i32 120, !dbg !10
  %164 = getelementptr inbounds i8, ptr %103, i32 122, !dbg !10
  %165 = getelementptr inbounds i8, ptr %103, i32 124, !dbg !10
  %166 = getelementptr inbounds i8, ptr %103, i32 126, !dbg !10
  %167 = shl i32 %37, 7, !dbg !11
  %168 = add i32 %167, %14, !dbg !12
  %169 = add i32 %167, %15, !dbg !12
  %170 = icmp slt i32 %168, 6144, !dbg !13
  %171 = icmp slt i32 %169, 6144, !dbg !13
  br i1 %170, label %.preheader, label %.critedge

.preheader:                                       ; preds = %34, %.preheader
  %172 = phi i32 [ %175, %.preheader ], [ 0, %34 ]
  %.idx22 = shl nuw nsw i32 %172, 2, !dbg !10
  %173 = getelementptr i8, ptr %103, i32 %.idx22, !dbg !10
  store bfloat 0xR0000, ptr %173, align 2, !dbg !10
  %174 = getelementptr i8, ptr %173, i32 2, !dbg !10
  store bfloat 0xR0000, ptr %174, align 2, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !10
  %175 = add nuw nsw i32 %172, 1, !dbg !10
  %exitcond.not = icmp eq i32 %175, 32, !dbg !10
  br i1 %exitcond.not, label %176, label %.preheader, !dbg !10

176:                                              ; preds = %.preheader
  %177 = srem i32 %168, 384, !dbg !14
  %178 = srem i32 %169, 384, !dbg !14
  %179 = sext i32 %177 to i64, !dbg !15
  %180 = getelementptr bfloat, ptr addrspace(1) %0, i64 %179, !dbg !15
  %181 = sext i32 %178 to i64, !dbg !15
  %182 = getelementptr bfloat, ptr addrspace(1) %0, i64 %181, !dbg !15
  %183 = sdiv i32 %168, 384, !dbg !16
  %184 = sdiv i32 %169, 384, !dbg !16
  %185 = mul i32 %183, 6912, !dbg !17
  %186 = mul i32 %184, 6912, !dbg !17
  %187 = add i32 %185, 384, !dbg !18
  %188 = add i32 %185, 768, !dbg !18
  %189 = add i32 %185, 1152, !dbg !18
  %190 = add i32 %185, 1536, !dbg !18
  %191 = add i32 %185, 1920, !dbg !18
  %192 = add i32 %185, 2304, !dbg !18
  %193 = add i32 %185, 2688, !dbg !18
  %194 = add i32 %185, 3072, !dbg !18
  %195 = add i32 %185, 3456, !dbg !18
  %196 = add i32 %185, 3840, !dbg !18
  %197 = add i32 %185, 4224, !dbg !18
  %198 = add i32 %185, 4608, !dbg !18
  %199 = add i32 %185, 4992, !dbg !18
  %200 = add i32 %185, 5376, !dbg !18
  %201 = add i32 %185, 5760, !dbg !18
  %202 = add i32 %185, 6144, !dbg !18
  %203 = add i32 %185, 6528, !dbg !18
  %204 = add i32 %186, 384, !dbg !18
  %205 = add i32 %186, 768, !dbg !18
  %206 = add i32 %186, 1152, !dbg !18
  %207 = add i32 %186, 1536, !dbg !18
  %208 = add i32 %186, 1920, !dbg !18
  %209 = add i32 %186, 2304, !dbg !18
  %210 = add i32 %186, 2688, !dbg !18
  %211 = add i32 %186, 3072, !dbg !18
  %212 = add i32 %186, 3456, !dbg !18
  %213 = add i32 %186, 3840, !dbg !18
  %214 = add i32 %186, 4224, !dbg !18
  %215 = add i32 %186, 4608, !dbg !18
  %216 = add i32 %186, 4992, !dbg !18
  %217 = add i32 %186, 5376, !dbg !18
  %218 = add i32 %186, 5760, !dbg !18
  %219 = add i32 %186, 6144, !dbg !18
  %220 = add i32 %186, 6528, !dbg !18
  %221 = sext i32 %185 to i64, !dbg !18
  %222 = getelementptr bfloat, ptr addrspace(1) %180, i64 %221, !dbg !18
  %223 = sext i32 %187 to i64, !dbg !18
  %224 = getelementptr bfloat, ptr addrspace(1) %180, i64 %223, !dbg !18
  %225 = sext i32 %188 to i64, !dbg !18
  %226 = getelementptr bfloat, ptr addrspace(1) %180, i64 %225, !dbg !18
  %227 = sext i32 %189 to i64, !dbg !18
  %228 = getelementptr bfloat, ptr addrspace(1) %180, i64 %227, !dbg !18
  %229 = sext i32 %190 to i64, !dbg !18
  %230 = getelementptr bfloat, ptr addrspace(1) %180, i64 %229, !dbg !18
  %231 = sext i32 %191 to i64, !dbg !18
  %232 = getelementptr bfloat, ptr addrspace(1) %180, i64 %231, !dbg !18
  %233 = sext i32 %192 to i64, !dbg !18
  %234 = getelementptr bfloat, ptr addrspace(1) %180, i64 %233, !dbg !18
  %235 = sext i32 %193 to i64, !dbg !18
  %236 = getelementptr bfloat, ptr addrspace(1) %180, i64 %235, !dbg !18
  %237 = sext i32 %194 to i64, !dbg !18
  %238 = getelementptr bfloat, ptr addrspace(1) %180, i64 %237, !dbg !18
  %239 = sext i32 %195 to i64, !dbg !18
  %240 = getelementptr bfloat, ptr addrspace(1) %180, i64 %239, !dbg !18
  %241 = sext i32 %196 to i64, !dbg !18
  %242 = getelementptr bfloat, ptr addrspace(1) %180, i64 %241, !dbg !18
  %243 = sext i32 %197 to i64, !dbg !18
  %244 = getelementptr bfloat, ptr addrspace(1) %180, i64 %243, !dbg !18
  %245 = sext i32 %198 to i64, !dbg !18
  %246 = getelementptr bfloat, ptr addrspace(1) %180, i64 %245, !dbg !18
  %247 = sext i32 %199 to i64, !dbg !18
  %248 = getelementptr bfloat, ptr addrspace(1) %180, i64 %247, !dbg !18
  %249 = sext i32 %200 to i64, !dbg !18
  %250 = getelementptr bfloat, ptr addrspace(1) %180, i64 %249, !dbg !18
  %251 = sext i32 %201 to i64, !dbg !18
  %252 = getelementptr bfloat, ptr addrspace(1) %180, i64 %251, !dbg !18
  %253 = sext i32 %202 to i64, !dbg !18
  %254 = getelementptr bfloat, ptr addrspace(1) %180, i64 %253, !dbg !18
  %255 = sext i32 %203 to i64, !dbg !18
  %256 = getelementptr bfloat, ptr addrspace(1) %180, i64 %255, !dbg !18
  %257 = sext i32 %186 to i64, !dbg !18
  %258 = getelementptr bfloat, ptr addrspace(1) %182, i64 %257, !dbg !18
  %259 = sext i32 %204 to i64, !dbg !18
  %260 = getelementptr bfloat, ptr addrspace(1) %182, i64 %259, !dbg !18
  %261 = sext i32 %205 to i64, !dbg !18
  %262 = getelementptr bfloat, ptr addrspace(1) %182, i64 %261, !dbg !18
  %263 = sext i32 %206 to i64, !dbg !18
  %264 = getelementptr bfloat, ptr addrspace(1) %182, i64 %263, !dbg !18
  %265 = sext i32 %207 to i64, !dbg !18
  %266 = getelementptr bfloat, ptr addrspace(1) %182, i64 %265, !dbg !18
  %267 = sext i32 %208 to i64, !dbg !18
  %268 = getelementptr bfloat, ptr addrspace(1) %182, i64 %267, !dbg !18
  %269 = sext i32 %209 to i64, !dbg !18
  %270 = getelementptr bfloat, ptr addrspace(1) %182, i64 %269, !dbg !18
  %271 = sext i32 %210 to i64, !dbg !18
  %272 = getelementptr bfloat, ptr addrspace(1) %182, i64 %271, !dbg !18
  %273 = sext i32 %211 to i64, !dbg !18
  %274 = getelementptr bfloat, ptr addrspace(1) %182, i64 %273, !dbg !18
  %275 = sext i32 %212 to i64, !dbg !18
  %276 = getelementptr bfloat, ptr addrspace(1) %182, i64 %275, !dbg !18
  %277 = sext i32 %213 to i64, !dbg !18
  %278 = getelementptr bfloat, ptr addrspace(1) %182, i64 %277, !dbg !18
  %279 = sext i32 %214 to i64, !dbg !18
  %280 = getelementptr bfloat, ptr addrspace(1) %182, i64 %279, !dbg !18
  %281 = sext i32 %215 to i64, !dbg !18
  %282 = getelementptr bfloat, ptr addrspace(1) %182, i64 %281, !dbg !18
  %283 = sext i32 %216 to i64, !dbg !18
  %284 = getelementptr bfloat, ptr addrspace(1) %182, i64 %283, !dbg !18
  %285 = sext i32 %217 to i64, !dbg !18
  %286 = getelementptr bfloat, ptr addrspace(1) %182, i64 %285, !dbg !18
  %287 = sext i32 %218 to i64, !dbg !18
  %288 = getelementptr bfloat, ptr addrspace(1) %182, i64 %287, !dbg !18
  %289 = sext i32 %219 to i64, !dbg !18
  %290 = getelementptr bfloat, ptr addrspace(1) %182, i64 %289, !dbg !18
  %291 = sext i32 %220 to i64, !dbg !18
  %292 = getelementptr bfloat, ptr addrspace(1) %182, i64 %291, !dbg !18
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %103, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %104, ptr addrspace(1) %224, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %105, ptr addrspace(1) %226, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %106, ptr addrspace(1) %228, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %107, ptr addrspace(1) %230, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %108, ptr addrspace(1) %232, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %109, ptr addrspace(1) %234, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %110, ptr addrspace(1) %236, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %111, ptr addrspace(1) %238, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %112, ptr addrspace(1) %240, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %113, ptr addrspace(1) %242, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %114, ptr addrspace(1) %244, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %115, ptr addrspace(1) %246, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %116, ptr addrspace(1) %248, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %117, ptr addrspace(1) %250, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %118, ptr addrspace(1) %252, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %119, ptr addrspace(1) %254, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %120, ptr addrspace(1) %256, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %121, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %122, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %123, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %124, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %125, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %126, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %127, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %128, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %129, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %130, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %131, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %132, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %133, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %134, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %135, ptr addrspace(1) %258, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %136, ptr addrspace(1) %260, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %137, ptr addrspace(1) %262, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %138, ptr addrspace(1) %264, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %139, ptr addrspace(1) %266, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %140, ptr addrspace(1) %268, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %141, ptr addrspace(1) %270, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %142, ptr addrspace(1) %272, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %143, ptr addrspace(1) %274, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %144, ptr addrspace(1) %276, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %145, ptr addrspace(1) %278, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %146, ptr addrspace(1) %280, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %147, ptr addrspace(1) %282, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %148, ptr addrspace(1) %284, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %149, ptr addrspace(1) %286, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %150, ptr addrspace(1) %288, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %151, ptr addrspace(1) %290, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %152, ptr addrspace(1) %292, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %153, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %154, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %155, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %156, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %157, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %158, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %159, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %160, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %161, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %162, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %163, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %164, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %165, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %166, ptr addrspace(1) %222, i32 0, i32 2), !dbg !10
  br label %293, !dbg !9

293:                                              ; preds = %176, %293
  %294 = phi i32 [ 0, %176 ], [ %299, %293 ]
  %.idx21 = shl nuw nsw i32 %294, 4, !dbg !9
  %295 = getelementptr i8, ptr %39, i32 %.idx21, !dbg !9
  store i32 0, ptr %295, align 8, !dbg !9
  %296 = getelementptr inbounds i32, ptr %295, i32 1, !dbg !9
  store i32 0, ptr %296, align 8, !dbg !9
  %297 = getelementptr inbounds i32, ptr %295, i32 2, !dbg !9
  store i32 0, ptr %297, align 8, !dbg !9
  %298 = getelementptr inbounds i32, ptr %295, i32 3, !dbg !9
  store i32 0, ptr %298, align 8, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %299 = add nuw nsw i32 %294, 1, !dbg !9
  %exitcond38.not = icmp eq i32 %299, 32, !dbg !9
  br i1 %exitcond38.not, label %300, label %293, !dbg !9

300:                                              ; preds = %293
  %301 = mul nsw i32 %183, 18, !dbg !19
  %302 = mul nsw i32 %184, 18, !dbg !19
  %303 = sext i32 %301 to i64, !dbg !20
  %304 = getelementptr i64, ptr addrspace(1) %1, i64 %303, !dbg !20
  %305 = getelementptr i64, ptr addrspace(1) %16, i64 %303, !dbg !20
  %306 = getelementptr i64, ptr addrspace(1) %17, i64 %303, !dbg !20
  %307 = getelementptr i64, ptr addrspace(1) %18, i64 %303, !dbg !20
  %308 = getelementptr i64, ptr addrspace(1) %19, i64 %303, !dbg !20
  %309 = getelementptr i64, ptr addrspace(1) %20, i64 %303, !dbg !20
  %310 = getelementptr i64, ptr addrspace(1) %21, i64 %303, !dbg !20
  %311 = getelementptr i64, ptr addrspace(1) %22, i64 %303, !dbg !20
  %312 = getelementptr i64, ptr addrspace(1) %23, i64 %303, !dbg !20
  %313 = getelementptr i64, ptr addrspace(1) %24, i64 %303, !dbg !20
  %314 = getelementptr i64, ptr addrspace(1) %25, i64 %303, !dbg !20
  %315 = getelementptr i64, ptr addrspace(1) %26, i64 %303, !dbg !20
  %316 = getelementptr i64, ptr addrspace(1) %27, i64 %303, !dbg !20
  %317 = getelementptr i64, ptr addrspace(1) %28, i64 %303, !dbg !20
  %318 = getelementptr i64, ptr addrspace(1) %29, i64 %303, !dbg !20
  %319 = getelementptr i64, ptr addrspace(1) %30, i64 %303, !dbg !20
  %320 = getelementptr i64, ptr addrspace(1) %31, i64 %303, !dbg !20
  %321 = getelementptr i64, ptr addrspace(1) %32, i64 %303, !dbg !20
  %322 = sext i32 %302 to i64, !dbg !20
  %323 = getelementptr i64, ptr addrspace(1) %1, i64 %322, !dbg !20
  %324 = getelementptr i64, ptr addrspace(1) %16, i64 %322, !dbg !20
  %325 = getelementptr i64, ptr addrspace(1) %17, i64 %322, !dbg !20
  %326 = getelementptr i64, ptr addrspace(1) %18, i64 %322, !dbg !20
  %327 = getelementptr i64, ptr addrspace(1) %19, i64 %322, !dbg !20
  %328 = getelementptr i64, ptr addrspace(1) %20, i64 %322, !dbg !20
  %329 = getelementptr i64, ptr addrspace(1) %21, i64 %322, !dbg !20
  %330 = getelementptr i64, ptr addrspace(1) %22, i64 %322, !dbg !20
  %331 = getelementptr i64, ptr addrspace(1) %23, i64 %322, !dbg !20
  %332 = getelementptr i64, ptr addrspace(1) %24, i64 %322, !dbg !20
  %333 = getelementptr i64, ptr addrspace(1) %25, i64 %322, !dbg !20
  %334 = getelementptr i64, ptr addrspace(1) %26, i64 %322, !dbg !20
  %335 = getelementptr i64, ptr addrspace(1) %27, i64 %322, !dbg !20
  %336 = getelementptr i64, ptr addrspace(1) %28, i64 %322, !dbg !20
  %337 = getelementptr i64, ptr addrspace(1) %29, i64 %322, !dbg !20
  %338 = getelementptr i64, ptr addrspace(1) %30, i64 %322, !dbg !20
  %339 = getelementptr i64, ptr addrspace(1) %31, i64 %322, !dbg !20
  %340 = getelementptr i64, ptr addrspace(1) %32, i64 %322, !dbg !20
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %39, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %40, ptr addrspace(1) %305, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %41, ptr addrspace(1) %306, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %42, ptr addrspace(1) %307, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %43, ptr addrspace(1) %308, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %44, ptr addrspace(1) %309, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %45, ptr addrspace(1) %310, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %46, ptr addrspace(1) %311, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %47, ptr addrspace(1) %312, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %48, ptr addrspace(1) %313, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %49, ptr addrspace(1) %314, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %50, ptr addrspace(1) %315, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %51, ptr addrspace(1) %316, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %52, ptr addrspace(1) %317, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %53, ptr addrspace(1) %318, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %54, ptr addrspace(1) %319, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %55, ptr addrspace(1) %320, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %56, ptr addrspace(1) %321, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %57, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %58, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %59, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %60, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %61, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %62, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %63, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %64, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %65, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %66, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %67, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %68, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %69, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %70, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %71, ptr addrspace(1) %323, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %72, ptr addrspace(1) %324, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %73, ptr addrspace(1) %325, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %74, ptr addrspace(1) %326, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %75, ptr addrspace(1) %327, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %76, ptr addrspace(1) %328, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %77, ptr addrspace(1) %329, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %78, ptr addrspace(1) %330, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %79, ptr addrspace(1) %331, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %80, ptr addrspace(1) %332, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %81, ptr addrspace(1) %333, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %82, ptr addrspace(1) %334, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %83, ptr addrspace(1) %335, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %84, ptr addrspace(1) %336, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %85, ptr addrspace(1) %337, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %86, ptr addrspace(1) %338, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %87, ptr addrspace(1) %339, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %88, ptr addrspace(1) %340, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %89, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %90, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %91, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %92, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %93, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %94, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %95, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %96, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %97, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %98, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %99, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %100, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %101, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %102, ptr addrspace(1) %304, i32 0, i32 8), !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !9
  %341 = load i64, ptr %39, align 8, !dbg !9
  %342 = load i64, ptr %40, align 8, !dbg !9
  %343 = load i64, ptr %71, align 8, !dbg !9
  %344 = load i64, ptr %72, align 8, !dbg !9
  %345 = sitofp i64 %341 to float, !dbg !21
  %346 = sitofp i64 %342 to float, !dbg !21
  %347 = sitofp i64 %343 to float, !dbg !21
  %348 = sitofp i64 %344 to float, !dbg !21
  %349 = load bfloat, ptr %103, align 2, !dbg !10
  %350 = fpext bfloat %349 to float, !dbg !10
  %351 = load bfloat, ptr %104, align 2, !dbg !10
  %352 = fpext bfloat %351 to float, !dbg !10
  %353 = load bfloat, ptr %135, align 2, !dbg !10
  %354 = fpext bfloat %353 to float, !dbg !10
  %355 = load bfloat, ptr %136, align 2, !dbg !10
  %356 = fpext bfloat %355 to float, !dbg !10
  %357 = fmul float %345, %350, !dbg !22
  %358 = fmul float %346, %352, !dbg !22
  %359 = fmul float %347, %354, !dbg !22
  %360 = fmul float %348, %356, !dbg !22
  %361 = select i1 %171, float %359, float 0.000000e+00, !dbg !23
  %362 = select i1 %171, float %360, float 0.000000e+00, !dbg !23
  br label %363, !dbg !24

363:                                              ; preds = %300, %363
  %.pn626 = phi float [ %362, %300 ], [ %403, %363 ]
  %.pn825 = phi float [ %361, %300 ], [ %402, %363 ]
  %.pn1024 = phi float [ %358, %300 ], [ %401, %363 ]
  %.pn1223 = phi float [ %357, %300 ], [ %400, %363 ]
  %364 = phi i32 [ 1, %300 ], [ %404, %363 ]
  %365 = shl nuw nsw i32 %364, 1, !dbg !7
  %366 = icmp ult i32 %364, 9, !dbg !29
  %367 = and i1 %171, %366, !dbg !30
  %368 = getelementptr i64, ptr %39, i32 %365, !dbg !9
  %369 = load i64, ptr %368, align 8, !dbg !9
  %370 = getelementptr i8, ptr %368, i32 8, !dbg !9
  %371 = load i64, ptr %370, align 8, !dbg !9
  %372 = getelementptr i8, ptr %368, i32 256, !dbg !9
  %373 = load i64, ptr %372, align 8, !dbg !9
  %374 = getelementptr i8, ptr %368, i32 264, !dbg !9
  %375 = load i64, ptr %374, align 8, !dbg !9
  %376 = sitofp i64 %369 to float, !dbg !21
  %377 = sitofp i64 %371 to float, !dbg !21
  %378 = sitofp i64 %373 to float, !dbg !21
  %379 = sitofp i64 %375 to float, !dbg !21
  %380 = getelementptr bfloat, ptr %103, i32 %365, !dbg !10
  %381 = load bfloat, ptr %380, align 2, !dbg !10
  %382 = fpext bfloat %381 to float, !dbg !10
  %383 = getelementptr i8, ptr %380, i32 2, !dbg !10
  %384 = load bfloat, ptr %383, align 2, !dbg !10
  %385 = fpext bfloat %384 to float, !dbg !10
  %386 = getelementptr i8, ptr %380, i32 64, !dbg !10
  %387 = load bfloat, ptr %386, align 2, !dbg !10
  %388 = fpext bfloat %387 to float, !dbg !10
  %389 = getelementptr i8, ptr %380, i32 66, !dbg !10
  %390 = load bfloat, ptr %389, align 2, !dbg !10
  %391 = fpext bfloat %390 to float, !dbg !10
  %392 = fmul float %376, %382, !dbg !22
  %393 = fmul float %377, %385, !dbg !22
  %394 = fmul float %378, %388, !dbg !22
  %395 = fmul float %379, %391, !dbg !22
  %396 = select i1 %366, float %392, float 0.000000e+00, !dbg !23
  %397 = select i1 %366, float %393, float 0.000000e+00, !dbg !23
  %398 = select i1 %367, float %394, float 0.000000e+00, !dbg !23
  %399 = select i1 %367, float %395, float 0.000000e+00, !dbg !23
  %400 = fadd float %.pn1223, %396, !dbg !31
  %401 = fadd float %.pn1024, %397, !dbg !31
  %402 = fadd float %.pn825, %398, !dbg !31
  %403 = fadd float %.pn626, %399, !dbg !31
  %404 = add nuw nsw i32 %364, 1, !dbg !24
  %exitcond39.not = icmp eq i32 %404, 16, !dbg !24
  br i1 %exitcond39.not, label %405, label %363, !dbg !24

405:                                              ; preds = %363
  %406 = call i32 @llvm.xpu.load_param(i32 2), !dbg !24
  %407 = select i1 %171, float %347, float 0.000000e+00, !dbg !32
  %408 = select i1 %171, float %348, float 0.000000e+00, !dbg !32
  br label %409, !dbg !33

409:                                              ; preds = %405, %409
  %.pn1430 = phi float [ %408, %405 ], [ %432, %409 ]
  %.pn1629 = phi float [ %407, %405 ], [ %431, %409 ]
  %.pn1828 = phi float [ %346, %405 ], [ %430, %409 ]
  %.pn2027 = phi float [ %345, %405 ], [ %429, %409 ]
  %410 = phi i32 [ 1, %405 ], [ %433, %409 ]
  %411 = icmp ult i32 %410, 9, !dbg !29
  %412 = and i1 %171, %411, !dbg !30
  %.idx = shl nuw nsw i32 %410, 4, !dbg !9
  %413 = getelementptr i8, ptr %39, i32 %.idx, !dbg !9
  %414 = load i64, ptr %413, align 8, !dbg !9
  %415 = getelementptr i8, ptr %413, i32 8, !dbg !9
  %416 = load i64, ptr %415, align 8, !dbg !9
  %417 = getelementptr i8, ptr %413, i32 256, !dbg !9
  %418 = load i64, ptr %417, align 8, !dbg !9
  %419 = getelementptr i8, ptr %413, i32 264, !dbg !9
  %420 = load i64, ptr %419, align 8, !dbg !9
  %421 = sitofp i64 %414 to float, !dbg !21
  %422 = sitofp i64 %416 to float, !dbg !21
  %423 = sitofp i64 %418 to float, !dbg !21
  %424 = sitofp i64 %420 to float, !dbg !21
  %425 = select i1 %411, float %421, float 0.000000e+00, !dbg !32
  %426 = select i1 %411, float %422, float 0.000000e+00, !dbg !32
  %427 = select i1 %412, float %423, float 0.000000e+00, !dbg !32
  %428 = select i1 %412, float %424, float 0.000000e+00, !dbg !32
  %429 = fadd float %.pn2027, %425, !dbg !35
  %430 = fadd float %.pn1828, %426, !dbg !35
  %431 = fadd float %.pn1629, %427, !dbg !35
  %432 = fadd float %.pn1430, %428, !dbg !35
  %433 = add nuw nsw i32 %410, 1, !dbg !33
  %exitcond40.not = icmp eq i32 %433, 16, !dbg !33
  br i1 %exitcond40.not, label %434, label %409, !dbg !33

434:                                              ; preds = %409
  br i1 %33, label %435, label %.critedge, !dbg !8

435:                                              ; preds = %434
  %436 = fadd float %402, %403, !dbg !31
  %437 = fadd float %400, %401, !dbg !31
  %438 = sext i32 %168 to i64, !dbg !36
  %439 = getelementptr float, ptr addrspace(1) %2, i64 %438, !dbg !36
  %440 = fadd float %431, %432, !dbg !35
  %441 = fadd float %429, %430, !dbg !35
  store float %437, ptr %38, align 4, !dbg !8
  %442 = getelementptr inbounds i8, ptr %38, i32 4, !dbg !8
  store float %436, ptr %442, align 4, !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %439, ptr nonnull %38, i32 0, i32 8), !dbg !8
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !8
  %443 = getelementptr float, ptr addrspace(1) %3, i64 %438, !dbg !37
  store float %441, ptr %38, align 4, !dbg !38
  store float %440, ptr %442, align 4, !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %443, ptr nonnull %38, i32 0, i32 8), !dbg !38
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !38
  br label %.critedge, !dbg !38

.critedge:                                        ; preds = %434, %34, %435
  %444 = add i32 %35, %9
  %445 = icmp slt i32 %444, %11
  br i1 %445, label %34, label %._crit_edge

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
