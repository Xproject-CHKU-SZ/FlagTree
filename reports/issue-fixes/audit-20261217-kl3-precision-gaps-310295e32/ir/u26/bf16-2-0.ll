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
  %25 = shl nuw nsw i32 %24, 1
  %26 = shl i64 %3, 1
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

207:                                              ; preds = %.lr.ph, %680
  %208 = phi i32 [ %15, %.lr.ph ], [ %681, %680 ]
  %209 = alloca [128 x bfloat], align 2, !dbg !7
  %210 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %212, label %211, !dbg !7

211:                                              ; preds = %207
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %209, ptr addrspace(1) %28, i32 0, i32 %25), !dbg !7
  br label %212, !dbg !7

212:                                              ; preds = %211, %207
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %213 = getelementptr inbounds i8, ptr %209, i32 4, !dbg !7
  %214 = getelementptr inbounds i8, ptr %209, i32 6, !dbg !7
  %215 = getelementptr inbounds i8, ptr %209, i32 10, !dbg !7
  %216 = getelementptr inbounds i8, ptr %209, i32 12, !dbg !7
  %217 = getelementptr inbounds i8, ptr %209, i32 16, !dbg !7
  %218 = getelementptr inbounds i8, ptr %209, i32 18, !dbg !7
  %219 = getelementptr inbounds i8, ptr %209, i32 22, !dbg !7
  %220 = getelementptr inbounds i8, ptr %209, i32 24, !dbg !7
  %221 = getelementptr inbounds i8, ptr %209, i32 28, !dbg !7
  %222 = getelementptr inbounds i8, ptr %209, i32 30, !dbg !7
  %223 = getelementptr inbounds i8, ptr %209, i32 34, !dbg !7
  %224 = getelementptr inbounds i8, ptr %209, i32 36, !dbg !7
  %225 = getelementptr inbounds i8, ptr %209, i32 40, !dbg !7
  %226 = getelementptr inbounds i8, ptr %209, i32 42, !dbg !7
  %227 = getelementptr inbounds i8, ptr %209, i32 46, !dbg !7
  %228 = getelementptr inbounds i8, ptr %209, i32 48, !dbg !7
  %229 = getelementptr inbounds i8, ptr %209, i32 52, !dbg !7
  %230 = getelementptr inbounds i8, ptr %209, i32 54, !dbg !7
  %231 = getelementptr inbounds i8, ptr %209, i32 58, !dbg !7
  %232 = getelementptr inbounds i8, ptr %209, i32 60, !dbg !7
  %233 = getelementptr inbounds i8, ptr %209, i32 64, !dbg !7
  %234 = getelementptr inbounds i8, ptr %209, i32 66, !dbg !7
  %235 = getelementptr inbounds i8, ptr %209, i32 70, !dbg !7
  %236 = getelementptr inbounds i8, ptr %209, i32 72, !dbg !7
  %237 = getelementptr inbounds i8, ptr %209, i32 76, !dbg !7
  %238 = getelementptr inbounds i8, ptr %209, i32 78, !dbg !7
  %239 = getelementptr inbounds i8, ptr %209, i32 82, !dbg !7
  %240 = getelementptr inbounds i8, ptr %209, i32 84, !dbg !7
  %241 = getelementptr inbounds i8, ptr %209, i32 88, !dbg !7
  %242 = getelementptr inbounds i8, ptr %209, i32 90, !dbg !7
  %243 = getelementptr inbounds i8, ptr %209, i32 94, !dbg !7
  %244 = getelementptr inbounds i8, ptr %209, i32 96, !dbg !7
  %245 = getelementptr inbounds i8, ptr %209, i32 100, !dbg !7
  %246 = getelementptr inbounds i8, ptr %209, i32 102, !dbg !7
  %247 = getelementptr inbounds i8, ptr %209, i32 106, !dbg !7
  %248 = getelementptr inbounds i8, ptr %209, i32 108, !dbg !7
  %249 = getelementptr inbounds i8, ptr %209, i32 112, !dbg !7
  %250 = getelementptr inbounds i8, ptr %209, i32 114, !dbg !7
  %251 = getelementptr inbounds i8, ptr %209, i32 118, !dbg !7
  %252 = getelementptr inbounds i8, ptr %209, i32 120, !dbg !7
  %253 = getelementptr inbounds i8, ptr %209, i32 124, !dbg !7
  %254 = getelementptr inbounds i8, ptr %209, i32 126, !dbg !7
  %255 = getelementptr inbounds i8, ptr %209, i32 130, !dbg !7
  %256 = getelementptr inbounds i8, ptr %209, i32 132, !dbg !7
  %257 = getelementptr inbounds i8, ptr %209, i32 136, !dbg !7
  %258 = getelementptr inbounds i8, ptr %209, i32 138, !dbg !7
  %259 = getelementptr inbounds i8, ptr %209, i32 142, !dbg !7
  %260 = getelementptr inbounds i8, ptr %209, i32 144, !dbg !7
  %261 = getelementptr inbounds i8, ptr %209, i32 148, !dbg !7
  %262 = getelementptr inbounds i8, ptr %209, i32 150, !dbg !7
  %263 = getelementptr inbounds i8, ptr %209, i32 154, !dbg !7
  %264 = getelementptr inbounds i8, ptr %209, i32 156, !dbg !7
  %265 = getelementptr inbounds i8, ptr %209, i32 160, !dbg !7
  %266 = getelementptr inbounds i8, ptr %209, i32 162, !dbg !7
  %267 = getelementptr inbounds i8, ptr %209, i32 166, !dbg !7
  %268 = getelementptr inbounds i8, ptr %209, i32 168, !dbg !7
  %269 = getelementptr inbounds i8, ptr %209, i32 172, !dbg !7
  %270 = getelementptr inbounds i8, ptr %209, i32 174, !dbg !7
  %271 = getelementptr inbounds i8, ptr %209, i32 178, !dbg !7
  %272 = getelementptr inbounds i8, ptr %209, i32 180, !dbg !7
  %273 = getelementptr inbounds i8, ptr %209, i32 184, !dbg !7
  %274 = getelementptr inbounds i8, ptr %209, i32 186, !dbg !7
  %275 = getelementptr inbounds i8, ptr %209, i32 190, !dbg !7
  %276 = getelementptr inbounds i8, ptr %209, i32 192, !dbg !7
  %277 = getelementptr inbounds i8, ptr %209, i32 196, !dbg !7
  %278 = getelementptr inbounds i8, ptr %209, i32 198, !dbg !7
  %279 = getelementptr inbounds i8, ptr %209, i32 202, !dbg !7
  %280 = getelementptr inbounds i8, ptr %209, i32 204, !dbg !7
  %281 = getelementptr inbounds i8, ptr %209, i32 208, !dbg !7
  %282 = getelementptr inbounds i8, ptr %209, i32 210, !dbg !7
  %283 = getelementptr inbounds i8, ptr %209, i32 214, !dbg !7
  %284 = getelementptr inbounds i8, ptr %209, i32 216, !dbg !7
  %285 = getelementptr inbounds i8, ptr %209, i32 220, !dbg !7
  %286 = getelementptr inbounds i8, ptr %209, i32 222, !dbg !7
  %287 = getelementptr inbounds i8, ptr %209, i32 226, !dbg !7
  %288 = getelementptr inbounds i8, ptr %209, i32 228, !dbg !7
  %289 = getelementptr inbounds i8, ptr %209, i32 232, !dbg !7
  %290 = getelementptr inbounds i8, ptr %209, i32 234, !dbg !7
  %291 = getelementptr inbounds i8, ptr %209, i32 238, !dbg !7
  %292 = getelementptr inbounds i8, ptr %209, i32 240, !dbg !7
  %293 = getelementptr inbounds i8, ptr %209, i32 244, !dbg !7
  %294 = getelementptr inbounds i8, ptr %209, i32 246, !dbg !7
  %295 = getelementptr inbounds i8, ptr %209, i32 250, !dbg !7
  %296 = getelementptr inbounds i8, ptr %209, i32 252, !dbg !7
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
  %424 = load bfloat, ptr %209, align 2, !dbg !8
  %425 = fpext bfloat %424 to float, !dbg !8
  %426 = select i1 %116, float %425, float -7.000000e+00, !dbg !8
  %427 = load bfloat, ptr %213, align 2, !dbg !8
  %428 = fpext bfloat %427 to float, !dbg !8
  %429 = select i1 %117, float %428, float -7.000000e+00, !dbg !8
  %430 = load bfloat, ptr %214, align 2, !dbg !8
  %431 = fpext bfloat %430 to float, !dbg !8
  %432 = select i1 %118, float %431, float -7.000000e+00, !dbg !8
  %433 = load bfloat, ptr %215, align 2, !dbg !8
  %434 = fpext bfloat %433 to float, !dbg !8
  %435 = select i1 %119, float %434, float -7.000000e+00, !dbg !8
  %436 = load bfloat, ptr %216, align 2, !dbg !8
  %437 = fpext bfloat %436 to float, !dbg !8
  %438 = select i1 %120, float %437, float -7.000000e+00, !dbg !8
  %439 = load bfloat, ptr %217, align 2, !dbg !8
  %440 = fpext bfloat %439 to float, !dbg !8
  %441 = select i1 %121, float %440, float -7.000000e+00, !dbg !8
  %442 = load bfloat, ptr %218, align 2, !dbg !8
  %443 = fpext bfloat %442 to float, !dbg !8
  %444 = select i1 %122, float %443, float -7.000000e+00, !dbg !8
  %445 = load bfloat, ptr %219, align 2, !dbg !8
  %446 = fpext bfloat %445 to float, !dbg !8
  %447 = select i1 %123, float %446, float -7.000000e+00, !dbg !8
  %448 = load bfloat, ptr %220, align 2, !dbg !8
  %449 = fpext bfloat %448 to float, !dbg !8
  %450 = select i1 %124, float %449, float -7.000000e+00, !dbg !8
  %451 = load bfloat, ptr %221, align 2, !dbg !8
  %452 = fpext bfloat %451 to float, !dbg !8
  %453 = select i1 %125, float %452, float -7.000000e+00, !dbg !8
  %454 = load bfloat, ptr %222, align 2, !dbg !8
  %455 = fpext bfloat %454 to float, !dbg !8
  %456 = select i1 %126, float %455, float -7.000000e+00, !dbg !8
  %457 = load bfloat, ptr %223, align 2, !dbg !8
  %458 = fpext bfloat %457 to float, !dbg !8
  %459 = select i1 %127, float %458, float -7.000000e+00, !dbg !8
  %460 = load bfloat, ptr %224, align 2, !dbg !8
  %461 = fpext bfloat %460 to float, !dbg !8
  %462 = select i1 %128, float %461, float -7.000000e+00, !dbg !8
  %463 = load bfloat, ptr %225, align 2, !dbg !8
  %464 = fpext bfloat %463 to float, !dbg !8
  %465 = select i1 %129, float %464, float -7.000000e+00, !dbg !8
  %466 = load bfloat, ptr %226, align 2, !dbg !8
  %467 = fpext bfloat %466 to float, !dbg !8
  %468 = select i1 %130, float %467, float -7.000000e+00, !dbg !8
  %469 = load bfloat, ptr %227, align 2, !dbg !8
  %470 = fpext bfloat %469 to float, !dbg !8
  %471 = select i1 %131, float %470, float -7.000000e+00, !dbg !8
  %472 = load bfloat, ptr %228, align 2, !dbg !8
  %473 = fpext bfloat %472 to float, !dbg !8
  %474 = select i1 %132, float %473, float -7.000000e+00, !dbg !8
  %475 = load bfloat, ptr %229, align 2, !dbg !8
  %476 = fpext bfloat %475 to float, !dbg !8
  %477 = select i1 %133, float %476, float -7.000000e+00, !dbg !8
  %478 = load bfloat, ptr %230, align 2, !dbg !8
  %479 = fpext bfloat %478 to float, !dbg !8
  %480 = select i1 %134, float %479, float -7.000000e+00, !dbg !8
  %481 = load bfloat, ptr %231, align 2, !dbg !8
  %482 = fpext bfloat %481 to float, !dbg !8
  %483 = select i1 %135, float %482, float -7.000000e+00, !dbg !8
  %484 = load bfloat, ptr %232, align 2, !dbg !8
  %485 = fpext bfloat %484 to float, !dbg !8
  %486 = select i1 %136, float %485, float -7.000000e+00, !dbg !8
  %487 = load bfloat, ptr %233, align 2, !dbg !8
  %488 = fpext bfloat %487 to float, !dbg !8
  %489 = select i1 %137, float %488, float -7.000000e+00, !dbg !8
  %490 = load bfloat, ptr %234, align 2, !dbg !8
  %491 = fpext bfloat %490 to float, !dbg !8
  %492 = select i1 %138, float %491, float -7.000000e+00, !dbg !8
  %493 = load bfloat, ptr %235, align 2, !dbg !8
  %494 = fpext bfloat %493 to float, !dbg !8
  %495 = select i1 %139, float %494, float -7.000000e+00, !dbg !8
  %496 = load bfloat, ptr %236, align 2, !dbg !8
  %497 = fpext bfloat %496 to float, !dbg !8
  %498 = select i1 %140, float %497, float -7.000000e+00, !dbg !8
  %499 = load bfloat, ptr %237, align 2, !dbg !8
  %500 = fpext bfloat %499 to float, !dbg !8
  %501 = select i1 %141, float %500, float -7.000000e+00, !dbg !8
  %502 = load bfloat, ptr %238, align 2, !dbg !8
  %503 = fpext bfloat %502 to float, !dbg !8
  %504 = select i1 %142, float %503, float -7.000000e+00, !dbg !8
  %505 = load bfloat, ptr %239, align 2, !dbg !8
  %506 = fpext bfloat %505 to float, !dbg !8
  %507 = select i1 %143, float %506, float -7.000000e+00, !dbg !8
  %508 = load bfloat, ptr %240, align 2, !dbg !8
  %509 = fpext bfloat %508 to float, !dbg !8
  %510 = select i1 %144, float %509, float -7.000000e+00, !dbg !8
  %511 = load bfloat, ptr %241, align 2, !dbg !8
  %512 = fpext bfloat %511 to float, !dbg !8
  %513 = select i1 %145, float %512, float -7.000000e+00, !dbg !8
  %514 = load bfloat, ptr %242, align 2, !dbg !8
  %515 = fpext bfloat %514 to float, !dbg !8
  %516 = select i1 %146, float %515, float -7.000000e+00, !dbg !8
  %517 = load bfloat, ptr %243, align 2, !dbg !8
  %518 = fpext bfloat %517 to float, !dbg !8
  %519 = select i1 %147, float %518, float -7.000000e+00, !dbg !8
  %520 = load bfloat, ptr %244, align 2, !dbg !8
  %521 = fpext bfloat %520 to float, !dbg !8
  %522 = select i1 %148, float %521, float -7.000000e+00, !dbg !8
  %523 = load bfloat, ptr %245, align 2, !dbg !8
  %524 = fpext bfloat %523 to float, !dbg !8
  %525 = select i1 %149, float %524, float -7.000000e+00, !dbg !8
  %526 = load bfloat, ptr %246, align 2, !dbg !8
  %527 = fpext bfloat %526 to float, !dbg !8
  %528 = select i1 %150, float %527, float -7.000000e+00, !dbg !8
  %529 = load bfloat, ptr %247, align 2, !dbg !8
  %530 = fpext bfloat %529 to float, !dbg !8
  %531 = select i1 %151, float %530, float -7.000000e+00, !dbg !8
  %532 = load bfloat, ptr %248, align 2, !dbg !8
  %533 = fpext bfloat %532 to float, !dbg !8
  %534 = select i1 %152, float %533, float -7.000000e+00, !dbg !8
  %535 = load bfloat, ptr %249, align 2, !dbg !8
  %536 = fpext bfloat %535 to float, !dbg !8
  %537 = select i1 %153, float %536, float -7.000000e+00, !dbg !8
  %538 = load bfloat, ptr %250, align 2, !dbg !8
  %539 = fpext bfloat %538 to float, !dbg !8
  %540 = select i1 %154, float %539, float -7.000000e+00, !dbg !8
  %541 = load bfloat, ptr %251, align 2, !dbg !8
  %542 = fpext bfloat %541 to float, !dbg !8
  %543 = select i1 %155, float %542, float -7.000000e+00, !dbg !8
  %544 = load bfloat, ptr %252, align 2, !dbg !8
  %545 = fpext bfloat %544 to float, !dbg !8
  %546 = select i1 %156, float %545, float -7.000000e+00, !dbg !8
  %547 = load bfloat, ptr %253, align 2, !dbg !8
  %548 = fpext bfloat %547 to float, !dbg !8
  %549 = select i1 %157, float %548, float -7.000000e+00, !dbg !8
  %550 = load bfloat, ptr %254, align 2, !dbg !8
  %551 = fpext bfloat %550 to float, !dbg !8
  %552 = select i1 %158, float %551, float -7.000000e+00, !dbg !8
  %553 = load bfloat, ptr %255, align 2, !dbg !8
  %554 = fpext bfloat %553 to float, !dbg !8
  %555 = select i1 %159, float %554, float -7.000000e+00, !dbg !8
  %556 = load bfloat, ptr %256, align 2, !dbg !8
  %557 = fpext bfloat %556 to float, !dbg !8
  %558 = select i1 %160, float %557, float -7.000000e+00, !dbg !8
  %559 = load bfloat, ptr %257, align 2, !dbg !8
  %560 = fpext bfloat %559 to float, !dbg !8
  %561 = select i1 %161, float %560, float -7.000000e+00, !dbg !8
  %562 = load bfloat, ptr %258, align 2, !dbg !8
  %563 = fpext bfloat %562 to float, !dbg !8
  %564 = select i1 %162, float %563, float -7.000000e+00, !dbg !8
  %565 = load bfloat, ptr %259, align 2, !dbg !8
  %566 = fpext bfloat %565 to float, !dbg !8
  %567 = select i1 %163, float %566, float -7.000000e+00, !dbg !8
  %568 = load bfloat, ptr %260, align 2, !dbg !8
  %569 = fpext bfloat %568 to float, !dbg !8
  %570 = select i1 %164, float %569, float -7.000000e+00, !dbg !8
  %571 = load bfloat, ptr %261, align 2, !dbg !8
  %572 = fpext bfloat %571 to float, !dbg !8
  %573 = select i1 %165, float %572, float -7.000000e+00, !dbg !8
  %574 = load bfloat, ptr %262, align 2, !dbg !8
  %575 = fpext bfloat %574 to float, !dbg !8
  %576 = select i1 %166, float %575, float -7.000000e+00, !dbg !8
  %577 = load bfloat, ptr %263, align 2, !dbg !8
  %578 = fpext bfloat %577 to float, !dbg !8
  %579 = select i1 %167, float %578, float -7.000000e+00, !dbg !8
  %580 = load bfloat, ptr %264, align 2, !dbg !8
  %581 = fpext bfloat %580 to float, !dbg !8
  %582 = select i1 %168, float %581, float -7.000000e+00, !dbg !8
  %583 = load bfloat, ptr %265, align 2, !dbg !8
  %584 = fpext bfloat %583 to float, !dbg !8
  %585 = select i1 %169, float %584, float -7.000000e+00, !dbg !8
  %586 = load bfloat, ptr %266, align 2, !dbg !8
  %587 = fpext bfloat %586 to float, !dbg !8
  %588 = select i1 %170, float %587, float -7.000000e+00, !dbg !8
  %589 = load bfloat, ptr %267, align 2, !dbg !8
  %590 = fpext bfloat %589 to float, !dbg !8
  %591 = select i1 %171, float %590, float -7.000000e+00, !dbg !8
  %592 = load bfloat, ptr %268, align 2, !dbg !8
  %593 = fpext bfloat %592 to float, !dbg !8
  %594 = select i1 %172, float %593, float -7.000000e+00, !dbg !8
  %595 = load bfloat, ptr %269, align 2, !dbg !8
  %596 = fpext bfloat %595 to float, !dbg !8
  %597 = select i1 %173, float %596, float -7.000000e+00, !dbg !8
  %598 = load bfloat, ptr %270, align 2, !dbg !8
  %599 = fpext bfloat %598 to float, !dbg !8
  %600 = select i1 %174, float %599, float -7.000000e+00, !dbg !8
  %601 = load bfloat, ptr %271, align 2, !dbg !8
  %602 = fpext bfloat %601 to float, !dbg !8
  %603 = select i1 %175, float %602, float -7.000000e+00, !dbg !8
  %604 = load bfloat, ptr %272, align 2, !dbg !8
  %605 = fpext bfloat %604 to float, !dbg !8
  %606 = select i1 %176, float %605, float -7.000000e+00, !dbg !8
  %607 = load bfloat, ptr %273, align 2, !dbg !8
  %608 = fpext bfloat %607 to float, !dbg !8
  %609 = select i1 %177, float %608, float -7.000000e+00, !dbg !8
  %610 = load bfloat, ptr %274, align 2, !dbg !8
  %611 = fpext bfloat %610 to float, !dbg !8
  %612 = select i1 %178, float %611, float -7.000000e+00, !dbg !8
  %613 = load bfloat, ptr %275, align 2, !dbg !8
  %614 = fpext bfloat %613 to float, !dbg !8
  %615 = select i1 %179, float %614, float -7.000000e+00, !dbg !8
  %616 = load bfloat, ptr %276, align 2, !dbg !8
  %617 = fpext bfloat %616 to float, !dbg !8
  %618 = select i1 %180, float %617, float -7.000000e+00, !dbg !8
  %619 = load bfloat, ptr %277, align 2, !dbg !8
  %620 = fpext bfloat %619 to float, !dbg !8
  %621 = select i1 %181, float %620, float -7.000000e+00, !dbg !8
  %622 = load bfloat, ptr %278, align 2, !dbg !8
  %623 = fpext bfloat %622 to float, !dbg !8
  %624 = select i1 %182, float %623, float -7.000000e+00, !dbg !8
  %625 = load bfloat, ptr %279, align 2, !dbg !8
  %626 = fpext bfloat %625 to float, !dbg !8
  %627 = select i1 %183, float %626, float -7.000000e+00, !dbg !8
  %628 = load bfloat, ptr %280, align 2, !dbg !8
  %629 = fpext bfloat %628 to float, !dbg !8
  %630 = select i1 %184, float %629, float -7.000000e+00, !dbg !8
  %631 = load bfloat, ptr %281, align 2, !dbg !8
  %632 = fpext bfloat %631 to float, !dbg !8
  %633 = select i1 %185, float %632, float -7.000000e+00, !dbg !8
  %634 = load bfloat, ptr %282, align 2, !dbg !8
  %635 = fpext bfloat %634 to float, !dbg !8
  %636 = select i1 %186, float %635, float -7.000000e+00, !dbg !8
  %637 = load bfloat, ptr %283, align 2, !dbg !8
  %638 = fpext bfloat %637 to float, !dbg !8
  %639 = select i1 %187, float %638, float -7.000000e+00, !dbg !8
  %640 = load bfloat, ptr %284, align 2, !dbg !8
  %641 = fpext bfloat %640 to float, !dbg !8
  %642 = select i1 %188, float %641, float -7.000000e+00, !dbg !8
  %643 = load bfloat, ptr %285, align 2, !dbg !8
  %644 = fpext bfloat %643 to float, !dbg !8
  %645 = select i1 %189, float %644, float -7.000000e+00, !dbg !8
  %646 = load bfloat, ptr %286, align 2, !dbg !8
  %647 = fpext bfloat %646 to float, !dbg !8
  %648 = select i1 %190, float %647, float -7.000000e+00, !dbg !8
  %649 = load bfloat, ptr %287, align 2, !dbg !8
  %650 = fpext bfloat %649 to float, !dbg !8
  %651 = select i1 %191, float %650, float -7.000000e+00, !dbg !8
  %652 = load bfloat, ptr %288, align 2, !dbg !8
  %653 = fpext bfloat %652 to float, !dbg !8
  %654 = select i1 %192, float %653, float -7.000000e+00, !dbg !8
  %655 = load bfloat, ptr %289, align 2, !dbg !8
  %656 = fpext bfloat %655 to float, !dbg !8
  %657 = select i1 %193, float %656, float -7.000000e+00, !dbg !8
  %658 = load bfloat, ptr %290, align 2, !dbg !8
  %659 = fpext bfloat %658 to float, !dbg !8
  %660 = select i1 %194, float %659, float -7.000000e+00, !dbg !8
  %661 = load bfloat, ptr %291, align 2, !dbg !8
  %662 = fpext bfloat %661 to float, !dbg !8
  %663 = select i1 %195, float %662, float -7.000000e+00, !dbg !8
  %664 = load bfloat, ptr %292, align 2, !dbg !8
  %665 = fpext bfloat %664 to float, !dbg !8
  %666 = select i1 %196, float %665, float -7.000000e+00, !dbg !8
  %667 = load bfloat, ptr %293, align 2, !dbg !8
  %668 = fpext bfloat %667 to float, !dbg !8
  %669 = select i1 %197, float %668, float -7.000000e+00, !dbg !8
  %670 = load bfloat, ptr %294, align 2, !dbg !8
  %671 = fpext bfloat %670 to float, !dbg !8
  %672 = select i1 %198, float %671, float -7.000000e+00, !dbg !8
  %673 = load bfloat, ptr %295, align 2, !dbg !8
  %674 = fpext bfloat %673 to float, !dbg !8
  %675 = select i1 %199, float %674, float -7.000000e+00, !dbg !8
  %676 = load bfloat, ptr %296, align 2, !dbg !8
  %677 = fpext bfloat %676 to float, !dbg !8
  %678 = select i1 %200, float %677, float -7.000000e+00, !dbg !8
  store float %426, ptr %210, align 4, !dbg !9
  store float -7.000000e+00, ptr %297, align 4, !dbg !9
  store float %429, ptr %298, align 4, !dbg !9
  store float %432, ptr %299, align 4, !dbg !9
  store float -7.000000e+00, ptr %300, align 4, !dbg !9
  store float %435, ptr %301, align 4, !dbg !9
  store float %438, ptr %302, align 4, !dbg !9
  store float -7.000000e+00, ptr %303, align 4, !dbg !9
  store float %441, ptr %304, align 4, !dbg !9
  store float %444, ptr %305, align 4, !dbg !9
  store float -7.000000e+00, ptr %306, align 4, !dbg !9
  store float %447, ptr %307, align 4, !dbg !9
  store float %450, ptr %308, align 4, !dbg !9
  store float -7.000000e+00, ptr %309, align 4, !dbg !9
  store float %453, ptr %310, align 4, !dbg !9
  store float %456, ptr %311, align 4, !dbg !9
  store float -7.000000e+00, ptr %312, align 4, !dbg !9
  store float %459, ptr %313, align 4, !dbg !9
  store float %462, ptr %314, align 4, !dbg !9
  store float -7.000000e+00, ptr %315, align 4, !dbg !9
  store float %465, ptr %316, align 4, !dbg !9
  store float %468, ptr %317, align 4, !dbg !9
  store float -7.000000e+00, ptr %318, align 4, !dbg !9
  store float %471, ptr %319, align 4, !dbg !9
  store float %474, ptr %320, align 4, !dbg !9
  store float -7.000000e+00, ptr %321, align 4, !dbg !9
  store float %477, ptr %322, align 4, !dbg !9
  store float %480, ptr %323, align 4, !dbg !9
  store float -7.000000e+00, ptr %324, align 4, !dbg !9
  store float %483, ptr %325, align 4, !dbg !9
  store float %486, ptr %326, align 4, !dbg !9
  store float -7.000000e+00, ptr %327, align 4, !dbg !9
  store float %489, ptr %328, align 4, !dbg !9
  store float %492, ptr %329, align 4, !dbg !9
  store float -7.000000e+00, ptr %330, align 4, !dbg !9
  store float %495, ptr %331, align 4, !dbg !9
  store float %498, ptr %332, align 4, !dbg !9
  store float -7.000000e+00, ptr %333, align 4, !dbg !9
  store float %501, ptr %334, align 4, !dbg !9
  store float %504, ptr %335, align 4, !dbg !9
  store float -7.000000e+00, ptr %336, align 4, !dbg !9
  store float %507, ptr %337, align 4, !dbg !9
  store float %510, ptr %338, align 4, !dbg !9
  store float -7.000000e+00, ptr %339, align 4, !dbg !9
  store float %513, ptr %340, align 4, !dbg !9
  store float %516, ptr %341, align 4, !dbg !9
  store float -7.000000e+00, ptr %342, align 4, !dbg !9
  store float %519, ptr %343, align 4, !dbg !9
  store float %522, ptr %344, align 4, !dbg !9
  store float -7.000000e+00, ptr %345, align 4, !dbg !9
  store float %525, ptr %346, align 4, !dbg !9
  store float %528, ptr %347, align 4, !dbg !9
  store float -7.000000e+00, ptr %348, align 4, !dbg !9
  store float %531, ptr %349, align 4, !dbg !9
  store float %534, ptr %350, align 4, !dbg !9
  store float -7.000000e+00, ptr %351, align 4, !dbg !9
  store float %537, ptr %352, align 4, !dbg !9
  store float %540, ptr %353, align 4, !dbg !9
  store float -7.000000e+00, ptr %354, align 4, !dbg !9
  store float %543, ptr %355, align 4, !dbg !9
  store float %546, ptr %356, align 4, !dbg !9
  store float -7.000000e+00, ptr %357, align 4, !dbg !9
  store float %549, ptr %358, align 4, !dbg !9
  store float %552, ptr %359, align 4, !dbg !9
  store float -7.000000e+00, ptr %360, align 4, !dbg !9
  store float %555, ptr %361, align 4, !dbg !9
  store float %558, ptr %362, align 4, !dbg !9
  store float -7.000000e+00, ptr %363, align 4, !dbg !9
  store float %561, ptr %364, align 4, !dbg !9
  store float %564, ptr %365, align 4, !dbg !9
  store float -7.000000e+00, ptr %366, align 4, !dbg !9
  store float %567, ptr %367, align 4, !dbg !9
  store float %570, ptr %368, align 4, !dbg !9
  store float -7.000000e+00, ptr %369, align 4, !dbg !9
  store float %573, ptr %370, align 4, !dbg !9
  store float %576, ptr %371, align 4, !dbg !9
  store float -7.000000e+00, ptr %372, align 4, !dbg !9
  store float %579, ptr %373, align 4, !dbg !9
  store float %582, ptr %374, align 4, !dbg !9
  store float -7.000000e+00, ptr %375, align 4, !dbg !9
  store float %585, ptr %376, align 4, !dbg !9
  store float %588, ptr %377, align 4, !dbg !9
  store float -7.000000e+00, ptr %378, align 4, !dbg !9
  store float %591, ptr %379, align 4, !dbg !9
  store float %594, ptr %380, align 4, !dbg !9
  store float -7.000000e+00, ptr %381, align 4, !dbg !9
  store float %597, ptr %382, align 4, !dbg !9
  store float %600, ptr %383, align 4, !dbg !9
  store float -7.000000e+00, ptr %384, align 4, !dbg !9
  store float %603, ptr %385, align 4, !dbg !9
  store float %606, ptr %386, align 4, !dbg !9
  store float -7.000000e+00, ptr %387, align 4, !dbg !9
  store float %609, ptr %388, align 4, !dbg !9
  store float %612, ptr %389, align 4, !dbg !9
  store float -7.000000e+00, ptr %390, align 4, !dbg !9
  store float %615, ptr %391, align 4, !dbg !9
  store float %618, ptr %392, align 4, !dbg !9
  store float -7.000000e+00, ptr %393, align 4, !dbg !9
  store float %621, ptr %394, align 4, !dbg !9
  store float %624, ptr %395, align 4, !dbg !9
  store float -7.000000e+00, ptr %396, align 4, !dbg !9
  store float %627, ptr %397, align 4, !dbg !9
  store float %630, ptr %398, align 4, !dbg !9
  store float -7.000000e+00, ptr %399, align 4, !dbg !9
  store float %633, ptr %400, align 4, !dbg !9
  store float %636, ptr %401, align 4, !dbg !9
  store float -7.000000e+00, ptr %402, align 4, !dbg !9
  store float %639, ptr %403, align 4, !dbg !9
  store float %642, ptr %404, align 4, !dbg !9
  store float -7.000000e+00, ptr %405, align 4, !dbg !9
  store float %645, ptr %406, align 4, !dbg !9
  store float %648, ptr %407, align 4, !dbg !9
  store float -7.000000e+00, ptr %408, align 4, !dbg !9
  store float %651, ptr %409, align 4, !dbg !9
  store float %654, ptr %410, align 4, !dbg !9
  store float -7.000000e+00, ptr %411, align 4, !dbg !9
  store float %657, ptr %412, align 4, !dbg !9
  store float %660, ptr %413, align 4, !dbg !9
  store float -7.000000e+00, ptr %414, align 4, !dbg !9
  store float %663, ptr %415, align 4, !dbg !9
  store float %666, ptr %416, align 4, !dbg !9
  store float -7.000000e+00, ptr %417, align 4, !dbg !9
  store float %669, ptr %418, align 4, !dbg !9
  store float %672, ptr %419, align 4, !dbg !9
  store float -7.000000e+00, ptr %420, align 4, !dbg !9
  store float %675, ptr %421, align 4, !dbg !9
  store float %678, ptr %422, align 4, !dbg !9
  store float -7.000000e+00, ptr %423, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %680, label %679, !dbg !7

679:                                              ; preds = %212
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %206, ptr nonnull %210, i32 0, i32 %203), !dbg !7
  br label %680, !dbg !7

680:                                              ; preds = %679, %212
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %681 = add i32 %208, %16
  %682 = icmp slt i32 %681, %18
  br i1 %682, label %207, label %._crit_edge

._crit_edge:                                      ; preds = %680, %14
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
