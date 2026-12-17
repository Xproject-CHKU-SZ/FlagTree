; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @_masked_tile(ptr addrspace(1) %0, i32 %1, i32 %2, i64 %3, i64 %4, ptr addrspace(1) %5, i32 %6, i32 %7, i64 %8, i64 %9, i32 %10, i32 %11, i32 %12, i32 %13) local_unnamed_addr #0 !dbg !4 {
  %15 = tail call i32 @llvm.xpu.load_param(i32 0)
  %16 = tail call i32 @llvm.xpu.load_param(i32 1)
  %17 = mul i32 %12, %11
  %18 = mul i32 %17, %13
  %19 = icmp slt i32 %15, %18
  br i1 %19, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %14
  %20 = tail call i32 @llvm.xpu.core_id()
  %21 = and i32 %20, 63
  %22 = zext nneg i32 %21 to i64
  %23 = icmp sge i32 %21, %1
  %.not3 = icmp slt i32 %2, 1
  %.not = select i1 %23, i1 true, i1 %.not3
  %24 = tail call i32 @llvm.umin.i32(i32 %2, i32 128)
  %25 = shl nuw nsw i32 %24, 2
  %26 = shl i64 %3, 2
  %27 = mul i64 %26, %22
  %28 = getelementptr i8, ptr addrspace(1) %0, i64 %27
  %29 = icmp sgt i32 %10, 0
  %30 = icmp sgt i32 %10, 2
  %31 = icmp sgt i32 %10, 3
  %32 = icmp sgt i32 %10, 5
  %33 = icmp sgt i32 %10, 6
  %34 = icmp sgt i32 %10, 8
  %35 = icmp sgt i32 %10, 9
  %36 = icmp sgt i32 %10, 11
  %37 = icmp sgt i32 %10, 12
  %38 = icmp sgt i32 %10, 14
  %39 = icmp sgt i32 %10, 15
  %40 = icmp sgt i32 %10, 17
  %41 = icmp sgt i32 %10, 18
  %42 = icmp sgt i32 %10, 20
  %43 = icmp sgt i32 %10, 21
  %44 = icmp sgt i32 %10, 23
  %45 = icmp sgt i32 %10, 24
  %46 = icmp sgt i32 %10, 26
  %47 = icmp sgt i32 %10, 27
  %48 = icmp sgt i32 %10, 29
  %49 = icmp sgt i32 %10, 30
  %50 = icmp sgt i32 %10, 32
  %51 = icmp sgt i32 %10, 33
  %52 = icmp sgt i32 %10, 35
  %53 = icmp sgt i32 %10, 36
  %54 = icmp sgt i32 %10, 38
  %55 = icmp sgt i32 %10, 39
  %56 = icmp sgt i32 %10, 41
  %57 = icmp sgt i32 %10, 42
  %58 = icmp sgt i32 %10, 44
  %59 = icmp sgt i32 %10, 45
  %60 = icmp sgt i32 %10, 47
  %61 = icmp sgt i32 %10, 48
  %62 = icmp sgt i32 %10, 50
  %63 = icmp sgt i32 %10, 51
  %64 = icmp sgt i32 %10, 53
  %65 = icmp sgt i32 %10, 54
  %66 = icmp sgt i32 %10, 56
  %67 = icmp sgt i32 %10, 57
  %68 = icmp sgt i32 %10, 59
  %69 = icmp sgt i32 %10, 60
  %70 = icmp sgt i32 %10, 62
  %71 = icmp sgt i32 %10, 63
  %72 = icmp sgt i32 %10, 65
  %73 = icmp sgt i32 %10, 66
  %74 = icmp sgt i32 %10, 68
  %75 = icmp sgt i32 %10, 69
  %76 = icmp sgt i32 %10, 71
  %77 = icmp sgt i32 %10, 72
  %78 = icmp sgt i32 %10, 74
  %79 = icmp sgt i32 %10, 75
  %80 = icmp sgt i32 %10, 77
  %81 = icmp sgt i32 %10, 78
  %82 = icmp sgt i32 %10, 80
  %83 = icmp sgt i32 %10, 81
  %84 = icmp sgt i32 %10, 83
  %85 = icmp sgt i32 %10, 84
  %86 = icmp sgt i32 %10, 86
  %87 = icmp sgt i32 %10, 87
  %88 = icmp sgt i32 %10, 89
  %89 = icmp sgt i32 %10, 90
  %90 = icmp sgt i32 %10, 92
  %91 = icmp sgt i32 %10, 93
  %92 = icmp sgt i32 %10, 95
  %93 = icmp sgt i32 %10, 96
  %94 = icmp sgt i32 %10, 98
  %95 = icmp sgt i32 %10, 99
  %96 = icmp sgt i32 %10, 101
  %97 = icmp sgt i32 %10, 102
  %98 = icmp sgt i32 %10, 104
  %99 = icmp sgt i32 %10, 105
  %100 = icmp sgt i32 %10, 107
  %101 = icmp sgt i32 %10, 108
  %102 = icmp sgt i32 %10, 110
  %103 = icmp sgt i32 %10, 111
  %104 = icmp sgt i32 %10, 113
  %105 = icmp sgt i32 %10, 114
  %106 = icmp sgt i32 %10, 116
  %107 = icmp sgt i32 %10, 117
  %108 = icmp sgt i32 %10, 119
  %109 = icmp sgt i32 %10, 120
  %110 = icmp sgt i32 %10, 122
  %111 = icmp sgt i32 %10, 123
  %112 = icmp sgt i32 %10, 125
  %113 = icmp sgt i32 %10, 126
  %114 = and i32 %20, 1
  %115 = icmp eq i32 %114, 0
  %116 = and i1 %29, %115
  %117 = and i1 %30, %115
  %118 = and i1 %31, %115
  %119 = and i1 %32, %115
  %120 = and i1 %33, %115
  %121 = and i1 %34, %115
  %122 = and i1 %35, %115
  %123 = and i1 %36, %115
  %124 = and i1 %37, %115
  %125 = and i1 %38, %115
  %126 = and i1 %39, %115
  %127 = and i1 %40, %115
  %128 = and i1 %41, %115
  %129 = and i1 %42, %115
  %130 = and i1 %43, %115
  %131 = and i1 %44, %115
  %132 = and i1 %45, %115
  %133 = and i1 %46, %115
  %134 = and i1 %47, %115
  %135 = and i1 %48, %115
  %136 = and i1 %49, %115
  %137 = and i1 %50, %115
  %138 = and i1 %51, %115
  %139 = and i1 %52, %115
  %140 = and i1 %53, %115
  %141 = and i1 %54, %115
  %142 = and i1 %55, %115
  %143 = and i1 %56, %115
  %144 = and i1 %57, %115
  %145 = and i1 %58, %115
  %146 = and i1 %59, %115
  %147 = and i1 %60, %115
  %148 = and i1 %61, %115
  %149 = and i1 %62, %115
  %150 = and i1 %63, %115
  %151 = and i1 %64, %115
  %152 = and i1 %65, %115
  %153 = and i1 %66, %115
  %154 = and i1 %67, %115
  %155 = and i1 %68, %115
  %156 = and i1 %69, %115
  %157 = and i1 %70, %115
  %158 = and i1 %71, %115
  %159 = and i1 %72, %115
  %160 = and i1 %73, %115
  %161 = and i1 %74, %115
  %162 = and i1 %75, %115
  %163 = and i1 %76, %115
  %164 = and i1 %77, %115
  %165 = and i1 %78, %115
  %166 = and i1 %79, %115
  %167 = and i1 %80, %115
  %168 = and i1 %81, %115
  %169 = and i1 %82, %115
  %170 = and i1 %83, %115
  %171 = and i1 %84, %115
  %172 = and i1 %85, %115
  %173 = and i1 %86, %115
  %174 = and i1 %87, %115
  %175 = and i1 %88, %115
  %176 = and i1 %89, %115
  %177 = and i1 %90, %115
  %178 = and i1 %91, %115
  %179 = and i1 %92, %115
  %180 = and i1 %93, %115
  %181 = and i1 %94, %115
  %182 = and i1 %95, %115
  %183 = and i1 %96, %115
  %184 = and i1 %97, %115
  %185 = and i1 %98, %115
  %186 = and i1 %99, %115
  %187 = and i1 %100, %115
  %188 = and i1 %101, %115
  %189 = and i1 %102, %115
  %190 = and i1 %103, %115
  %191 = and i1 %104, %115
  %192 = and i1 %105, %115
  %193 = and i1 %106, %115
  %194 = and i1 %107, %115
  %195 = and i1 %108, %115
  %196 = and i1 %109, %115
  %197 = and i1 %110, %115
  %198 = and i1 %111, %115
  %199 = and i1 %112, %115
  %200 = and i1 %113, %115
  %201 = icmp sge i32 %21, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %201, i1 true, i1 %.not45
  %202 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %203 = shl nuw nsw i32 %202, 2
  %204 = shl i64 %8, 2
  %205 = mul i64 %204, %22
  %206 = getelementptr i8, ptr addrspace(1) %5, i64 %205
  br label %207

207:                                              ; preds = %.lr.ph, %595
  %208 = phi i32 [ %15, %.lr.ph ], [ %596, %595 ]
  %209 = alloca [128 x float], align 4, !dbg !7
  %210 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %212, label %211, !dbg !7

211:                                              ; preds = %207
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %209, ptr addrspace(1) %28, i32 0, i32 %25), !dbg !7
  br label %212, !dbg !7

212:                                              ; preds = %211, %207
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %213 = getelementptr inbounds i8, ptr %209, i32 8, !dbg !7
  %214 = getelementptr inbounds i8, ptr %209, i32 12, !dbg !7
  %215 = getelementptr inbounds i8, ptr %209, i32 20, !dbg !7
  %216 = getelementptr inbounds i8, ptr %209, i32 24, !dbg !7
  %217 = getelementptr inbounds i8, ptr %209, i32 32, !dbg !7
  %218 = getelementptr inbounds i8, ptr %209, i32 36, !dbg !7
  %219 = getelementptr inbounds i8, ptr %209, i32 44, !dbg !7
  %220 = getelementptr inbounds i8, ptr %209, i32 48, !dbg !7
  %221 = getelementptr inbounds i8, ptr %209, i32 56, !dbg !7
  %222 = getelementptr inbounds i8, ptr %209, i32 60, !dbg !7
  %223 = getelementptr inbounds i8, ptr %209, i32 68, !dbg !7
  %224 = getelementptr inbounds i8, ptr %209, i32 72, !dbg !7
  %225 = getelementptr inbounds i8, ptr %209, i32 80, !dbg !7
  %226 = getelementptr inbounds i8, ptr %209, i32 84, !dbg !7
  %227 = getelementptr inbounds i8, ptr %209, i32 92, !dbg !7
  %228 = getelementptr inbounds i8, ptr %209, i32 96, !dbg !7
  %229 = getelementptr inbounds i8, ptr %209, i32 104, !dbg !7
  %230 = getelementptr inbounds i8, ptr %209, i32 108, !dbg !7
  %231 = getelementptr inbounds i8, ptr %209, i32 116, !dbg !7
  %232 = getelementptr inbounds i8, ptr %209, i32 120, !dbg !7
  %233 = getelementptr inbounds i8, ptr %209, i32 128, !dbg !7
  %234 = getelementptr inbounds i8, ptr %209, i32 132, !dbg !7
  %235 = getelementptr inbounds i8, ptr %209, i32 140, !dbg !7
  %236 = getelementptr inbounds i8, ptr %209, i32 144, !dbg !7
  %237 = getelementptr inbounds i8, ptr %209, i32 152, !dbg !7
  %238 = getelementptr inbounds i8, ptr %209, i32 156, !dbg !7
  %239 = getelementptr inbounds i8, ptr %209, i32 164, !dbg !7
  %240 = getelementptr inbounds i8, ptr %209, i32 168, !dbg !7
  %241 = getelementptr inbounds i8, ptr %209, i32 176, !dbg !7
  %242 = getelementptr inbounds i8, ptr %209, i32 180, !dbg !7
  %243 = getelementptr inbounds i8, ptr %209, i32 188, !dbg !7
  %244 = getelementptr inbounds i8, ptr %209, i32 192, !dbg !7
  %245 = getelementptr inbounds i8, ptr %209, i32 200, !dbg !7
  %246 = getelementptr inbounds i8, ptr %209, i32 204, !dbg !7
  %247 = getelementptr inbounds i8, ptr %209, i32 212, !dbg !7
  %248 = getelementptr inbounds i8, ptr %209, i32 216, !dbg !7
  %249 = getelementptr inbounds i8, ptr %209, i32 224, !dbg !7
  %250 = getelementptr inbounds i8, ptr %209, i32 228, !dbg !7
  %251 = getelementptr inbounds i8, ptr %209, i32 236, !dbg !7
  %252 = getelementptr inbounds i8, ptr %209, i32 240, !dbg !7
  %253 = getelementptr inbounds i8, ptr %209, i32 248, !dbg !7
  %254 = getelementptr inbounds i8, ptr %209, i32 252, !dbg !7
  %255 = getelementptr inbounds i8, ptr %209, i32 260, !dbg !7
  %256 = getelementptr inbounds i8, ptr %209, i32 264, !dbg !7
  %257 = getelementptr inbounds i8, ptr %209, i32 272, !dbg !7
  %258 = getelementptr inbounds i8, ptr %209, i32 276, !dbg !7
  %259 = getelementptr inbounds i8, ptr %209, i32 284, !dbg !7
  %260 = getelementptr inbounds i8, ptr %209, i32 288, !dbg !7
  %261 = getelementptr inbounds i8, ptr %209, i32 296, !dbg !7
  %262 = getelementptr inbounds i8, ptr %209, i32 300, !dbg !7
  %263 = getelementptr inbounds i8, ptr %209, i32 308, !dbg !7
  %264 = getelementptr inbounds i8, ptr %209, i32 312, !dbg !7
  %265 = getelementptr inbounds i8, ptr %209, i32 320, !dbg !7
  %266 = getelementptr inbounds i8, ptr %209, i32 324, !dbg !7
  %267 = getelementptr inbounds i8, ptr %209, i32 332, !dbg !7
  %268 = getelementptr inbounds i8, ptr %209, i32 336, !dbg !7
  %269 = getelementptr inbounds i8, ptr %209, i32 344, !dbg !7
  %270 = getelementptr inbounds i8, ptr %209, i32 348, !dbg !7
  %271 = getelementptr inbounds i8, ptr %209, i32 356, !dbg !7
  %272 = getelementptr inbounds i8, ptr %209, i32 360, !dbg !7
  %273 = getelementptr inbounds i8, ptr %209, i32 368, !dbg !7
  %274 = getelementptr inbounds i8, ptr %209, i32 372, !dbg !7
  %275 = getelementptr inbounds i8, ptr %209, i32 380, !dbg !7
  %276 = getelementptr inbounds i8, ptr %209, i32 384, !dbg !7
  %277 = getelementptr inbounds i8, ptr %209, i32 392, !dbg !7
  %278 = getelementptr inbounds i8, ptr %209, i32 396, !dbg !7
  %279 = getelementptr inbounds i8, ptr %209, i32 404, !dbg !7
  %280 = getelementptr inbounds i8, ptr %209, i32 408, !dbg !7
  %281 = getelementptr inbounds i8, ptr %209, i32 416, !dbg !7
  %282 = getelementptr inbounds i8, ptr %209, i32 420, !dbg !7
  %283 = getelementptr inbounds i8, ptr %209, i32 428, !dbg !7
  %284 = getelementptr inbounds i8, ptr %209, i32 432, !dbg !7
  %285 = getelementptr inbounds i8, ptr %209, i32 440, !dbg !7
  %286 = getelementptr inbounds i8, ptr %209, i32 444, !dbg !7
  %287 = getelementptr inbounds i8, ptr %209, i32 452, !dbg !7
  %288 = getelementptr inbounds i8, ptr %209, i32 456, !dbg !7
  %289 = getelementptr inbounds i8, ptr %209, i32 464, !dbg !7
  %290 = getelementptr inbounds i8, ptr %209, i32 468, !dbg !7
  %291 = getelementptr inbounds i8, ptr %209, i32 476, !dbg !7
  %292 = getelementptr inbounds i8, ptr %209, i32 480, !dbg !7
  %293 = getelementptr inbounds i8, ptr %209, i32 488, !dbg !7
  %294 = getelementptr inbounds i8, ptr %209, i32 492, !dbg !7
  %295 = getelementptr inbounds i8, ptr %209, i32 500, !dbg !7
  %296 = getelementptr inbounds i8, ptr %209, i32 504, !dbg !7
  %297 = getelementptr inbounds i8, ptr %210, i32 4, !dbg !7
  %298 = getelementptr inbounds i8, ptr %210, i32 8, !dbg !7
  %299 = getelementptr inbounds i8, ptr %210, i32 12, !dbg !7
  %300 = getelementptr inbounds i8, ptr %210, i32 16, !dbg !7
  %301 = getelementptr inbounds i8, ptr %210, i32 20, !dbg !7
  %302 = getelementptr inbounds i8, ptr %210, i32 24, !dbg !7
  %303 = getelementptr inbounds i8, ptr %210, i32 28, !dbg !7
  %304 = getelementptr inbounds i8, ptr %210, i32 32, !dbg !7
  %305 = getelementptr inbounds i8, ptr %210, i32 36, !dbg !7
  %306 = getelementptr inbounds i8, ptr %210, i32 40, !dbg !7
  %307 = getelementptr inbounds i8, ptr %210, i32 44, !dbg !7
  %308 = getelementptr inbounds i8, ptr %210, i32 48, !dbg !7
  %309 = getelementptr inbounds i8, ptr %210, i32 52, !dbg !7
  %310 = getelementptr inbounds i8, ptr %210, i32 56, !dbg !7
  %311 = getelementptr inbounds i8, ptr %210, i32 60, !dbg !7
  %312 = getelementptr inbounds i8, ptr %210, i32 64, !dbg !7
  %313 = getelementptr inbounds i8, ptr %210, i32 68, !dbg !7
  %314 = getelementptr inbounds i8, ptr %210, i32 72, !dbg !7
  %315 = getelementptr inbounds i8, ptr %210, i32 76, !dbg !7
  %316 = getelementptr inbounds i8, ptr %210, i32 80, !dbg !7
  %317 = getelementptr inbounds i8, ptr %210, i32 84, !dbg !7
  %318 = getelementptr inbounds i8, ptr %210, i32 88, !dbg !7
  %319 = getelementptr inbounds i8, ptr %210, i32 92, !dbg !7
  %320 = getelementptr inbounds i8, ptr %210, i32 96, !dbg !7
  %321 = getelementptr inbounds i8, ptr %210, i32 100, !dbg !7
  %322 = getelementptr inbounds i8, ptr %210, i32 104, !dbg !7
  %323 = getelementptr inbounds i8, ptr %210, i32 108, !dbg !7
  %324 = getelementptr inbounds i8, ptr %210, i32 112, !dbg !7
  %325 = getelementptr inbounds i8, ptr %210, i32 116, !dbg !7
  %326 = getelementptr inbounds i8, ptr %210, i32 120, !dbg !7
  %327 = getelementptr inbounds i8, ptr %210, i32 124, !dbg !7
  %328 = getelementptr inbounds i8, ptr %210, i32 128, !dbg !7
  %329 = getelementptr inbounds i8, ptr %210, i32 132, !dbg !7
  %330 = getelementptr inbounds i8, ptr %210, i32 136, !dbg !7
  %331 = getelementptr inbounds i8, ptr %210, i32 140, !dbg !7
  %332 = getelementptr inbounds i8, ptr %210, i32 144, !dbg !7
  %333 = getelementptr inbounds i8, ptr %210, i32 148, !dbg !7
  %334 = getelementptr inbounds i8, ptr %210, i32 152, !dbg !7
  %335 = getelementptr inbounds i8, ptr %210, i32 156, !dbg !7
  %336 = getelementptr inbounds i8, ptr %210, i32 160, !dbg !7
  %337 = getelementptr inbounds i8, ptr %210, i32 164, !dbg !7
  %338 = getelementptr inbounds i8, ptr %210, i32 168, !dbg !7
  %339 = getelementptr inbounds i8, ptr %210, i32 172, !dbg !7
  %340 = getelementptr inbounds i8, ptr %210, i32 176, !dbg !7
  %341 = getelementptr inbounds i8, ptr %210, i32 180, !dbg !7
  %342 = getelementptr inbounds i8, ptr %210, i32 184, !dbg !7
  %343 = getelementptr inbounds i8, ptr %210, i32 188, !dbg !7
  %344 = getelementptr inbounds i8, ptr %210, i32 192, !dbg !7
  %345 = getelementptr inbounds i8, ptr %210, i32 196, !dbg !7
  %346 = getelementptr inbounds i8, ptr %210, i32 200, !dbg !7
  %347 = getelementptr inbounds i8, ptr %210, i32 204, !dbg !7
  %348 = getelementptr inbounds i8, ptr %210, i32 208, !dbg !7
  %349 = getelementptr inbounds i8, ptr %210, i32 212, !dbg !7
  %350 = getelementptr inbounds i8, ptr %210, i32 216, !dbg !7
  %351 = getelementptr inbounds i8, ptr %210, i32 220, !dbg !7
  %352 = getelementptr inbounds i8, ptr %210, i32 224, !dbg !7
  %353 = getelementptr inbounds i8, ptr %210, i32 228, !dbg !7
  %354 = getelementptr inbounds i8, ptr %210, i32 232, !dbg !7
  %355 = getelementptr inbounds i8, ptr %210, i32 236, !dbg !7
  %356 = getelementptr inbounds i8, ptr %210, i32 240, !dbg !7
  %357 = getelementptr inbounds i8, ptr %210, i32 244, !dbg !7
  %358 = getelementptr inbounds i8, ptr %210, i32 248, !dbg !7
  %359 = getelementptr inbounds i8, ptr %210, i32 252, !dbg !7
  %360 = getelementptr inbounds i8, ptr %210, i32 256, !dbg !7
  %361 = getelementptr inbounds i8, ptr %210, i32 260, !dbg !7
  %362 = getelementptr inbounds i8, ptr %210, i32 264, !dbg !7
  %363 = getelementptr inbounds i8, ptr %210, i32 268, !dbg !7
  %364 = getelementptr inbounds i8, ptr %210, i32 272, !dbg !7
  %365 = getelementptr inbounds i8, ptr %210, i32 276, !dbg !7
  %366 = getelementptr inbounds i8, ptr %210, i32 280, !dbg !7
  %367 = getelementptr inbounds i8, ptr %210, i32 284, !dbg !7
  %368 = getelementptr inbounds i8, ptr %210, i32 288, !dbg !7
  %369 = getelementptr inbounds i8, ptr %210, i32 292, !dbg !7
  %370 = getelementptr inbounds i8, ptr %210, i32 296, !dbg !7
  %371 = getelementptr inbounds i8, ptr %210, i32 300, !dbg !7
  %372 = getelementptr inbounds i8, ptr %210, i32 304, !dbg !7
  %373 = getelementptr inbounds i8, ptr %210, i32 308, !dbg !7
  %374 = getelementptr inbounds i8, ptr %210, i32 312, !dbg !7
  %375 = getelementptr inbounds i8, ptr %210, i32 316, !dbg !7
  %376 = getelementptr inbounds i8, ptr %210, i32 320, !dbg !7
  %377 = getelementptr inbounds i8, ptr %210, i32 324, !dbg !7
  %378 = getelementptr inbounds i8, ptr %210, i32 328, !dbg !7
  %379 = getelementptr inbounds i8, ptr %210, i32 332, !dbg !7
  %380 = getelementptr inbounds i8, ptr %210, i32 336, !dbg !7
  %381 = getelementptr inbounds i8, ptr %210, i32 340, !dbg !7
  %382 = getelementptr inbounds i8, ptr %210, i32 344, !dbg !7
  %383 = getelementptr inbounds i8, ptr %210, i32 348, !dbg !7
  %384 = getelementptr inbounds i8, ptr %210, i32 352, !dbg !7
  %385 = getelementptr inbounds i8, ptr %210, i32 356, !dbg !7
  %386 = getelementptr inbounds i8, ptr %210, i32 360, !dbg !7
  %387 = getelementptr inbounds i8, ptr %210, i32 364, !dbg !7
  %388 = getelementptr inbounds i8, ptr %210, i32 368, !dbg !7
  %389 = getelementptr inbounds i8, ptr %210, i32 372, !dbg !7
  %390 = getelementptr inbounds i8, ptr %210, i32 376, !dbg !7
  %391 = getelementptr inbounds i8, ptr %210, i32 380, !dbg !7
  %392 = getelementptr inbounds i8, ptr %210, i32 384, !dbg !7
  %393 = getelementptr inbounds i8, ptr %210, i32 388, !dbg !7
  %394 = getelementptr inbounds i8, ptr %210, i32 392, !dbg !7
  %395 = getelementptr inbounds i8, ptr %210, i32 396, !dbg !7
  %396 = getelementptr inbounds i8, ptr %210, i32 400, !dbg !7
  %397 = getelementptr inbounds i8, ptr %210, i32 404, !dbg !7
  %398 = getelementptr inbounds i8, ptr %210, i32 408, !dbg !7
  %399 = getelementptr inbounds i8, ptr %210, i32 412, !dbg !7
  %400 = getelementptr inbounds i8, ptr %210, i32 416, !dbg !7
  %401 = getelementptr inbounds i8, ptr %210, i32 420, !dbg !7
  %402 = getelementptr inbounds i8, ptr %210, i32 424, !dbg !7
  %403 = getelementptr inbounds i8, ptr %210, i32 428, !dbg !7
  %404 = getelementptr inbounds i8, ptr %210, i32 432, !dbg !7
  %405 = getelementptr inbounds i8, ptr %210, i32 436, !dbg !7
  %406 = getelementptr inbounds i8, ptr %210, i32 440, !dbg !7
  %407 = getelementptr inbounds i8, ptr %210, i32 444, !dbg !7
  %408 = getelementptr inbounds i8, ptr %210, i32 448, !dbg !7
  %409 = getelementptr inbounds i8, ptr %210, i32 452, !dbg !7
  %410 = getelementptr inbounds i8, ptr %210, i32 456, !dbg !7
  %411 = getelementptr inbounds i8, ptr %210, i32 460, !dbg !7
  %412 = getelementptr inbounds i8, ptr %210, i32 464, !dbg !7
  %413 = getelementptr inbounds i8, ptr %210, i32 468, !dbg !7
  %414 = getelementptr inbounds i8, ptr %210, i32 472, !dbg !7
  %415 = getelementptr inbounds i8, ptr %210, i32 476, !dbg !7
  %416 = getelementptr inbounds i8, ptr %210, i32 480, !dbg !7
  %417 = getelementptr inbounds i8, ptr %210, i32 484, !dbg !7
  %418 = getelementptr inbounds i8, ptr %210, i32 488, !dbg !7
  %419 = getelementptr inbounds i8, ptr %210, i32 492, !dbg !7
  %420 = getelementptr inbounds i8, ptr %210, i32 496, !dbg !7
  %421 = getelementptr inbounds i8, ptr %210, i32 500, !dbg !7
  %422 = getelementptr inbounds i8, ptr %210, i32 504, !dbg !7
  %423 = getelementptr inbounds i8, ptr %210, i32 508, !dbg !7
  %424 = load float, ptr %209, align 4, !dbg !8
  %425 = select i1 %116, float %424, float -7.000000e+00, !dbg !8
  %426 = load float, ptr %213, align 4, !dbg !8
  %427 = select i1 %117, float %426, float -7.000000e+00, !dbg !8
  %428 = load float, ptr %214, align 4, !dbg !8
  %429 = select i1 %118, float %428, float -7.000000e+00, !dbg !8
  %430 = load float, ptr %215, align 4, !dbg !8
  %431 = select i1 %119, float %430, float -7.000000e+00, !dbg !8
  %432 = load float, ptr %216, align 4, !dbg !8
  %433 = select i1 %120, float %432, float -7.000000e+00, !dbg !8
  %434 = load float, ptr %217, align 4, !dbg !8
  %435 = select i1 %121, float %434, float -7.000000e+00, !dbg !8
  %436 = load float, ptr %218, align 4, !dbg !8
  %437 = select i1 %122, float %436, float -7.000000e+00, !dbg !8
  %438 = load float, ptr %219, align 4, !dbg !8
  %439 = select i1 %123, float %438, float -7.000000e+00, !dbg !8
  %440 = load float, ptr %220, align 4, !dbg !8
  %441 = select i1 %124, float %440, float -7.000000e+00, !dbg !8
  %442 = load float, ptr %221, align 4, !dbg !8
  %443 = select i1 %125, float %442, float -7.000000e+00, !dbg !8
  %444 = load float, ptr %222, align 4, !dbg !8
  %445 = select i1 %126, float %444, float -7.000000e+00, !dbg !8
  %446 = load float, ptr %223, align 4, !dbg !8
  %447 = select i1 %127, float %446, float -7.000000e+00, !dbg !8
  %448 = load float, ptr %224, align 4, !dbg !8
  %449 = select i1 %128, float %448, float -7.000000e+00, !dbg !8
  %450 = load float, ptr %225, align 4, !dbg !8
  %451 = select i1 %129, float %450, float -7.000000e+00, !dbg !8
  %452 = load float, ptr %226, align 4, !dbg !8
  %453 = select i1 %130, float %452, float -7.000000e+00, !dbg !8
  %454 = load float, ptr %227, align 4, !dbg !8
  %455 = select i1 %131, float %454, float -7.000000e+00, !dbg !8
  %456 = load float, ptr %228, align 4, !dbg !8
  %457 = select i1 %132, float %456, float -7.000000e+00, !dbg !8
  %458 = load float, ptr %229, align 4, !dbg !8
  %459 = select i1 %133, float %458, float -7.000000e+00, !dbg !8
  %460 = load float, ptr %230, align 4, !dbg !8
  %461 = select i1 %134, float %460, float -7.000000e+00, !dbg !8
  %462 = load float, ptr %231, align 4, !dbg !8
  %463 = select i1 %135, float %462, float -7.000000e+00, !dbg !8
  %464 = load float, ptr %232, align 4, !dbg !8
  %465 = select i1 %136, float %464, float -7.000000e+00, !dbg !8
  %466 = load float, ptr %233, align 4, !dbg !8
  %467 = select i1 %137, float %466, float -7.000000e+00, !dbg !8
  %468 = load float, ptr %234, align 4, !dbg !8
  %469 = select i1 %138, float %468, float -7.000000e+00, !dbg !8
  %470 = load float, ptr %235, align 4, !dbg !8
  %471 = select i1 %139, float %470, float -7.000000e+00, !dbg !8
  %472 = load float, ptr %236, align 4, !dbg !8
  %473 = select i1 %140, float %472, float -7.000000e+00, !dbg !8
  %474 = load float, ptr %237, align 4, !dbg !8
  %475 = select i1 %141, float %474, float -7.000000e+00, !dbg !8
  %476 = load float, ptr %238, align 4, !dbg !8
  %477 = select i1 %142, float %476, float -7.000000e+00, !dbg !8
  %478 = load float, ptr %239, align 4, !dbg !8
  %479 = select i1 %143, float %478, float -7.000000e+00, !dbg !8
  %480 = load float, ptr %240, align 4, !dbg !8
  %481 = select i1 %144, float %480, float -7.000000e+00, !dbg !8
  %482 = load float, ptr %241, align 4, !dbg !8
  %483 = select i1 %145, float %482, float -7.000000e+00, !dbg !8
  %484 = load float, ptr %242, align 4, !dbg !8
  %485 = select i1 %146, float %484, float -7.000000e+00, !dbg !8
  %486 = load float, ptr %243, align 4, !dbg !8
  %487 = select i1 %147, float %486, float -7.000000e+00, !dbg !8
  %488 = load float, ptr %244, align 4, !dbg !8
  %489 = select i1 %148, float %488, float -7.000000e+00, !dbg !8
  %490 = load float, ptr %245, align 4, !dbg !8
  %491 = select i1 %149, float %490, float -7.000000e+00, !dbg !8
  %492 = load float, ptr %246, align 4, !dbg !8
  %493 = select i1 %150, float %492, float -7.000000e+00, !dbg !8
  %494 = load float, ptr %247, align 4, !dbg !8
  %495 = select i1 %151, float %494, float -7.000000e+00, !dbg !8
  %496 = load float, ptr %248, align 4, !dbg !8
  %497 = select i1 %152, float %496, float -7.000000e+00, !dbg !8
  %498 = load float, ptr %249, align 4, !dbg !8
  %499 = select i1 %153, float %498, float -7.000000e+00, !dbg !8
  %500 = load float, ptr %250, align 4, !dbg !8
  %501 = select i1 %154, float %500, float -7.000000e+00, !dbg !8
  %502 = load float, ptr %251, align 4, !dbg !8
  %503 = select i1 %155, float %502, float -7.000000e+00, !dbg !8
  %504 = load float, ptr %252, align 4, !dbg !8
  %505 = select i1 %156, float %504, float -7.000000e+00, !dbg !8
  %506 = load float, ptr %253, align 4, !dbg !8
  %507 = select i1 %157, float %506, float -7.000000e+00, !dbg !8
  %508 = load float, ptr %254, align 4, !dbg !8
  %509 = select i1 %158, float %508, float -7.000000e+00, !dbg !8
  %510 = load float, ptr %255, align 4, !dbg !8
  %511 = select i1 %159, float %510, float -7.000000e+00, !dbg !8
  %512 = load float, ptr %256, align 4, !dbg !8
  %513 = select i1 %160, float %512, float -7.000000e+00, !dbg !8
  %514 = load float, ptr %257, align 4, !dbg !8
  %515 = select i1 %161, float %514, float -7.000000e+00, !dbg !8
  %516 = load float, ptr %258, align 4, !dbg !8
  %517 = select i1 %162, float %516, float -7.000000e+00, !dbg !8
  %518 = load float, ptr %259, align 4, !dbg !8
  %519 = select i1 %163, float %518, float -7.000000e+00, !dbg !8
  %520 = load float, ptr %260, align 4, !dbg !8
  %521 = select i1 %164, float %520, float -7.000000e+00, !dbg !8
  %522 = load float, ptr %261, align 4, !dbg !8
  %523 = select i1 %165, float %522, float -7.000000e+00, !dbg !8
  %524 = load float, ptr %262, align 4, !dbg !8
  %525 = select i1 %166, float %524, float -7.000000e+00, !dbg !8
  %526 = load float, ptr %263, align 4, !dbg !8
  %527 = select i1 %167, float %526, float -7.000000e+00, !dbg !8
  %528 = load float, ptr %264, align 4, !dbg !8
  %529 = select i1 %168, float %528, float -7.000000e+00, !dbg !8
  %530 = load float, ptr %265, align 4, !dbg !8
  %531 = select i1 %169, float %530, float -7.000000e+00, !dbg !8
  %532 = load float, ptr %266, align 4, !dbg !8
  %533 = select i1 %170, float %532, float -7.000000e+00, !dbg !8
  %534 = load float, ptr %267, align 4, !dbg !8
  %535 = select i1 %171, float %534, float -7.000000e+00, !dbg !8
  %536 = load float, ptr %268, align 4, !dbg !8
  %537 = select i1 %172, float %536, float -7.000000e+00, !dbg !8
  %538 = load float, ptr %269, align 4, !dbg !8
  %539 = select i1 %173, float %538, float -7.000000e+00, !dbg !8
  %540 = load float, ptr %270, align 4, !dbg !8
  %541 = select i1 %174, float %540, float -7.000000e+00, !dbg !8
  %542 = load float, ptr %271, align 4, !dbg !8
  %543 = select i1 %175, float %542, float -7.000000e+00, !dbg !8
  %544 = load float, ptr %272, align 4, !dbg !8
  %545 = select i1 %176, float %544, float -7.000000e+00, !dbg !8
  %546 = load float, ptr %273, align 4, !dbg !8
  %547 = select i1 %177, float %546, float -7.000000e+00, !dbg !8
  %548 = load float, ptr %274, align 4, !dbg !8
  %549 = select i1 %178, float %548, float -7.000000e+00, !dbg !8
  %550 = load float, ptr %275, align 4, !dbg !8
  %551 = select i1 %179, float %550, float -7.000000e+00, !dbg !8
  %552 = load float, ptr %276, align 4, !dbg !8
  %553 = select i1 %180, float %552, float -7.000000e+00, !dbg !8
  %554 = load float, ptr %277, align 4, !dbg !8
  %555 = select i1 %181, float %554, float -7.000000e+00, !dbg !8
  %556 = load float, ptr %278, align 4, !dbg !8
  %557 = select i1 %182, float %556, float -7.000000e+00, !dbg !8
  %558 = load float, ptr %279, align 4, !dbg !8
  %559 = select i1 %183, float %558, float -7.000000e+00, !dbg !8
  %560 = load float, ptr %280, align 4, !dbg !8
  %561 = select i1 %184, float %560, float -7.000000e+00, !dbg !8
  %562 = load float, ptr %281, align 4, !dbg !8
  %563 = select i1 %185, float %562, float -7.000000e+00, !dbg !8
  %564 = load float, ptr %282, align 4, !dbg !8
  %565 = select i1 %186, float %564, float -7.000000e+00, !dbg !8
  %566 = load float, ptr %283, align 4, !dbg !8
  %567 = select i1 %187, float %566, float -7.000000e+00, !dbg !8
  %568 = load float, ptr %284, align 4, !dbg !8
  %569 = select i1 %188, float %568, float -7.000000e+00, !dbg !8
  %570 = load float, ptr %285, align 4, !dbg !8
  %571 = select i1 %189, float %570, float -7.000000e+00, !dbg !8
  %572 = load float, ptr %286, align 4, !dbg !8
  %573 = select i1 %190, float %572, float -7.000000e+00, !dbg !8
  %574 = load float, ptr %287, align 4, !dbg !8
  %575 = select i1 %191, float %574, float -7.000000e+00, !dbg !8
  %576 = load float, ptr %288, align 4, !dbg !8
  %577 = select i1 %192, float %576, float -7.000000e+00, !dbg !8
  %578 = load float, ptr %289, align 4, !dbg !8
  %579 = select i1 %193, float %578, float -7.000000e+00, !dbg !8
  %580 = load float, ptr %290, align 4, !dbg !8
  %581 = select i1 %194, float %580, float -7.000000e+00, !dbg !8
  %582 = load float, ptr %291, align 4, !dbg !8
  %583 = select i1 %195, float %582, float -7.000000e+00, !dbg !8
  %584 = load float, ptr %292, align 4, !dbg !8
  %585 = select i1 %196, float %584, float -7.000000e+00, !dbg !8
  %586 = load float, ptr %293, align 4, !dbg !8
  %587 = select i1 %197, float %586, float -7.000000e+00, !dbg !8
  %588 = load float, ptr %294, align 4, !dbg !8
  %589 = select i1 %198, float %588, float -7.000000e+00, !dbg !8
  %590 = load float, ptr %295, align 4, !dbg !8
  %591 = select i1 %199, float %590, float -7.000000e+00, !dbg !8
  %592 = load float, ptr %296, align 4, !dbg !8
  %593 = select i1 %200, float %592, float -7.000000e+00, !dbg !8
  store float %425, ptr %210, align 4, !dbg !9
  store float -7.000000e+00, ptr %297, align 4, !dbg !9
  store float %427, ptr %298, align 4, !dbg !9
  store float %429, ptr %299, align 4, !dbg !9
  store float -7.000000e+00, ptr %300, align 4, !dbg !9
  store float %431, ptr %301, align 4, !dbg !9
  store float %433, ptr %302, align 4, !dbg !9
  store float -7.000000e+00, ptr %303, align 4, !dbg !9
  store float %435, ptr %304, align 4, !dbg !9
  store float %437, ptr %305, align 4, !dbg !9
  store float -7.000000e+00, ptr %306, align 4, !dbg !9
  store float %439, ptr %307, align 4, !dbg !9
  store float %441, ptr %308, align 4, !dbg !9
  store float -7.000000e+00, ptr %309, align 4, !dbg !9
  store float %443, ptr %310, align 4, !dbg !9
  store float %445, ptr %311, align 4, !dbg !9
  store float -7.000000e+00, ptr %312, align 4, !dbg !9
  store float %447, ptr %313, align 4, !dbg !9
  store float %449, ptr %314, align 4, !dbg !9
  store float -7.000000e+00, ptr %315, align 4, !dbg !9
  store float %451, ptr %316, align 4, !dbg !9
  store float %453, ptr %317, align 4, !dbg !9
  store float -7.000000e+00, ptr %318, align 4, !dbg !9
  store float %455, ptr %319, align 4, !dbg !9
  store float %457, ptr %320, align 4, !dbg !9
  store float -7.000000e+00, ptr %321, align 4, !dbg !9
  store float %459, ptr %322, align 4, !dbg !9
  store float %461, ptr %323, align 4, !dbg !9
  store float -7.000000e+00, ptr %324, align 4, !dbg !9
  store float %463, ptr %325, align 4, !dbg !9
  store float %465, ptr %326, align 4, !dbg !9
  store float -7.000000e+00, ptr %327, align 4, !dbg !9
  store float %467, ptr %328, align 4, !dbg !9
  store float %469, ptr %329, align 4, !dbg !9
  store float -7.000000e+00, ptr %330, align 4, !dbg !9
  store float %471, ptr %331, align 4, !dbg !9
  store float %473, ptr %332, align 4, !dbg !9
  store float -7.000000e+00, ptr %333, align 4, !dbg !9
  store float %475, ptr %334, align 4, !dbg !9
  store float %477, ptr %335, align 4, !dbg !9
  store float -7.000000e+00, ptr %336, align 4, !dbg !9
  store float %479, ptr %337, align 4, !dbg !9
  store float %481, ptr %338, align 4, !dbg !9
  store float -7.000000e+00, ptr %339, align 4, !dbg !9
  store float %483, ptr %340, align 4, !dbg !9
  store float %485, ptr %341, align 4, !dbg !9
  store float -7.000000e+00, ptr %342, align 4, !dbg !9
  store float %487, ptr %343, align 4, !dbg !9
  store float %489, ptr %344, align 4, !dbg !9
  store float -7.000000e+00, ptr %345, align 4, !dbg !9
  store float %491, ptr %346, align 4, !dbg !9
  store float %493, ptr %347, align 4, !dbg !9
  store float -7.000000e+00, ptr %348, align 4, !dbg !9
  store float %495, ptr %349, align 4, !dbg !9
  store float %497, ptr %350, align 4, !dbg !9
  store float -7.000000e+00, ptr %351, align 4, !dbg !9
  store float %499, ptr %352, align 4, !dbg !9
  store float %501, ptr %353, align 4, !dbg !9
  store float -7.000000e+00, ptr %354, align 4, !dbg !9
  store float %503, ptr %355, align 4, !dbg !9
  store float %505, ptr %356, align 4, !dbg !9
  store float -7.000000e+00, ptr %357, align 4, !dbg !9
  store float %507, ptr %358, align 4, !dbg !9
  store float %509, ptr %359, align 4, !dbg !9
  store float -7.000000e+00, ptr %360, align 4, !dbg !9
  store float %511, ptr %361, align 4, !dbg !9
  store float %513, ptr %362, align 4, !dbg !9
  store float -7.000000e+00, ptr %363, align 4, !dbg !9
  store float %515, ptr %364, align 4, !dbg !9
  store float %517, ptr %365, align 4, !dbg !9
  store float -7.000000e+00, ptr %366, align 4, !dbg !9
  store float %519, ptr %367, align 4, !dbg !9
  store float %521, ptr %368, align 4, !dbg !9
  store float -7.000000e+00, ptr %369, align 4, !dbg !9
  store float %523, ptr %370, align 4, !dbg !9
  store float %525, ptr %371, align 4, !dbg !9
  store float -7.000000e+00, ptr %372, align 4, !dbg !9
  store float %527, ptr %373, align 4, !dbg !9
  store float %529, ptr %374, align 4, !dbg !9
  store float -7.000000e+00, ptr %375, align 4, !dbg !9
  store float %531, ptr %376, align 4, !dbg !9
  store float %533, ptr %377, align 4, !dbg !9
  store float -7.000000e+00, ptr %378, align 4, !dbg !9
  store float %535, ptr %379, align 4, !dbg !9
  store float %537, ptr %380, align 4, !dbg !9
  store float -7.000000e+00, ptr %381, align 4, !dbg !9
  store float %539, ptr %382, align 4, !dbg !9
  store float %541, ptr %383, align 4, !dbg !9
  store float -7.000000e+00, ptr %384, align 4, !dbg !9
  store float %543, ptr %385, align 4, !dbg !9
  store float %545, ptr %386, align 4, !dbg !9
  store float -7.000000e+00, ptr %387, align 4, !dbg !9
  store float %547, ptr %388, align 4, !dbg !9
  store float %549, ptr %389, align 4, !dbg !9
  store float -7.000000e+00, ptr %390, align 4, !dbg !9
  store float %551, ptr %391, align 4, !dbg !9
  store float %553, ptr %392, align 4, !dbg !9
  store float -7.000000e+00, ptr %393, align 4, !dbg !9
  store float %555, ptr %394, align 4, !dbg !9
  store float %557, ptr %395, align 4, !dbg !9
  store float -7.000000e+00, ptr %396, align 4, !dbg !9
  store float %559, ptr %397, align 4, !dbg !9
  store float %561, ptr %398, align 4, !dbg !9
  store float -7.000000e+00, ptr %399, align 4, !dbg !9
  store float %563, ptr %400, align 4, !dbg !9
  store float %565, ptr %401, align 4, !dbg !9
  store float -7.000000e+00, ptr %402, align 4, !dbg !9
  store float %567, ptr %403, align 4, !dbg !9
  store float %569, ptr %404, align 4, !dbg !9
  store float -7.000000e+00, ptr %405, align 4, !dbg !9
  store float %571, ptr %406, align 4, !dbg !9
  store float %573, ptr %407, align 4, !dbg !9
  store float -7.000000e+00, ptr %408, align 4, !dbg !9
  store float %575, ptr %409, align 4, !dbg !9
  store float %577, ptr %410, align 4, !dbg !9
  store float -7.000000e+00, ptr %411, align 4, !dbg !9
  store float %579, ptr %412, align 4, !dbg !9
  store float %581, ptr %413, align 4, !dbg !9
  store float -7.000000e+00, ptr %414, align 4, !dbg !9
  store float %583, ptr %415, align 4, !dbg !9
  store float %585, ptr %416, align 4, !dbg !9
  store float -7.000000e+00, ptr %417, align 4, !dbg !9
  store float %587, ptr %418, align 4, !dbg !9
  store float %589, ptr %419, align 4, !dbg !9
  store float -7.000000e+00, ptr %420, align 4, !dbg !9
  store float %591, ptr %421, align 4, !dbg !9
  store float %593, ptr %422, align 4, !dbg !9
  store float -7.000000e+00, ptr %423, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %595, label %594, !dbg !7

594:                                              ; preds = %212
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %206, ptr nonnull %210, i32 0, i32 %203), !dbg !7
  br label %595, !dbg !7

595:                                              ; preds = %594, %212
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %596 = add i32 %208, %16
  %597 = icmp slt i32 %596, %18
  br i1 %597, label %207, label %._crit_edge

._crit_edge:                                      ; preds = %595, %14
  ret void, !dbg !10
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

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i32 @llvm.umin.i32(i32, i32) #4

attributes #0 = { nounwind "correctly-rounded-divide-sqrt-fp-math"="false" "disable-tail-calls"="false" "frame-pointer"="all" "less-precise-fpmad"="false" "min-legal-vector-width"="0" "no-infs-fp-math"="false" "no-jump-tables"="false" "no-nans-fp-math"="false" "no-signed-zeros-fp-math"="false" "no-trapping-math"="false" "stack-protector-buffer-size"="8" "target-cpu"="xpu3" "unsafe-fp-math"="false" "use-soft-float"="false" }
attributes #1 = { nofree nosync nounwind memory(none) }
attributes #2 = { nounwind memory(argmem: readwrite) }
attributes #3 = { nounwind }
attributes #4 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }

!llvm.dbg.cu = !{!0}
!llvm.module.flags = !{!2}
!xpu.annotations = !{!3}

!0 = distinct !DICompileUnit(language: DW_LANG_C, file: !1, producer: "triton", isOptimized: true, runtimeVersion: 0, emissionKind: LineTablesOnly)
!1 = !DIFile(filename: "test_masked_local_load.py", directory: "/home/f/Documents/FlagTree/work/2026-12-17/issue-pr-summary/precision-all/contrast/u26-direct/U26both")
!2 = !{i32 2, !"Debug Info Version", i32 3}
!3 = !{ptr @_masked_tile, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_masked_tile", linkageName: "_masked_tile", scope: !1, file: !1, line: 10, type: !5, scopeLine: 10, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 10, scope: !4)
!8 = !DILocation(line: 23, column: 33, scope: !4)
!9 = !DILocation(line: 24, column: 25, scope: !4)
!10 = !DILocation(line: 25, column: 4, scope: !4)
