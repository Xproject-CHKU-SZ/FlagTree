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
  %30 = icmp sgt i32 %10, 1
  %31 = icmp sgt i32 %10, 2
  %32 = icmp sgt i32 %10, 3
  %33 = icmp sgt i32 %10, 4
  %34 = icmp sgt i32 %10, 5
  %35 = icmp sgt i32 %10, 6
  %36 = icmp sgt i32 %10, 7
  %37 = icmp sgt i32 %10, 8
  %38 = icmp sgt i32 %10, 9
  %39 = icmp sgt i32 %10, 10
  %40 = icmp sgt i32 %10, 11
  %41 = icmp sgt i32 %10, 12
  %42 = icmp sgt i32 %10, 13
  %43 = icmp sgt i32 %10, 14
  %44 = icmp sgt i32 %10, 15
  %45 = icmp sgt i32 %10, 16
  %46 = icmp sgt i32 %10, 17
  %47 = icmp sgt i32 %10, 18
  %48 = icmp sgt i32 %10, 19
  %49 = icmp sgt i32 %10, 20
  %50 = icmp sgt i32 %10, 21
  %51 = icmp sgt i32 %10, 22
  %52 = icmp sgt i32 %10, 23
  %53 = icmp sgt i32 %10, 24
  %54 = icmp sgt i32 %10, 25
  %55 = icmp sgt i32 %10, 26
  %56 = icmp sgt i32 %10, 27
  %57 = icmp sgt i32 %10, 28
  %58 = icmp sgt i32 %10, 29
  %59 = icmp sgt i32 %10, 30
  %60 = icmp sgt i32 %10, 31
  %61 = icmp sgt i32 %10, 32
  %62 = icmp sgt i32 %10, 33
  %63 = icmp sgt i32 %10, 34
  %64 = icmp sgt i32 %10, 35
  %65 = icmp sgt i32 %10, 36
  %66 = icmp sgt i32 %10, 37
  %67 = icmp sgt i32 %10, 38
  %68 = icmp sgt i32 %10, 39
  %69 = icmp sgt i32 %10, 40
  %70 = icmp sgt i32 %10, 41
  %71 = icmp sgt i32 %10, 42
  %72 = icmp sgt i32 %10, 43
  %73 = icmp sgt i32 %10, 44
  %74 = icmp sgt i32 %10, 45
  %75 = icmp sgt i32 %10, 46
  %76 = icmp sgt i32 %10, 47
  %77 = icmp sgt i32 %10, 48
  %78 = icmp sgt i32 %10, 49
  %79 = icmp sgt i32 %10, 50
  %80 = icmp sgt i32 %10, 51
  %81 = icmp sgt i32 %10, 52
  %82 = icmp sgt i32 %10, 53
  %83 = icmp sgt i32 %10, 54
  %84 = icmp sgt i32 %10, 55
  %85 = icmp sgt i32 %10, 56
  %86 = icmp sgt i32 %10, 57
  %87 = icmp sgt i32 %10, 58
  %88 = icmp sgt i32 %10, 59
  %89 = icmp sgt i32 %10, 60
  %90 = icmp sgt i32 %10, 61
  %91 = icmp sgt i32 %10, 62
  %92 = icmp sgt i32 %10, 63
  %93 = icmp sgt i32 %10, 64
  %94 = icmp sgt i32 %10, 65
  %95 = icmp sgt i32 %10, 66
  %96 = icmp sgt i32 %10, 67
  %97 = icmp sgt i32 %10, 68
  %98 = icmp sgt i32 %10, 69
  %99 = icmp sgt i32 %10, 70
  %100 = icmp sgt i32 %10, 71
  %101 = icmp sgt i32 %10, 72
  %102 = icmp sgt i32 %10, 73
  %103 = icmp sgt i32 %10, 74
  %104 = icmp sgt i32 %10, 75
  %105 = icmp sgt i32 %10, 76
  %106 = icmp sgt i32 %10, 77
  %107 = icmp sgt i32 %10, 78
  %108 = icmp sgt i32 %10, 79
  %109 = icmp sgt i32 %10, 80
  %110 = icmp sgt i32 %10, 81
  %111 = icmp sgt i32 %10, 82
  %112 = icmp sgt i32 %10, 83
  %113 = icmp sgt i32 %10, 84
  %114 = icmp sgt i32 %10, 85
  %115 = icmp sgt i32 %10, 86
  %116 = icmp sgt i32 %10, 87
  %117 = icmp sgt i32 %10, 88
  %118 = icmp sgt i32 %10, 89
  %119 = icmp sgt i32 %10, 90
  %120 = icmp sgt i32 %10, 91
  %121 = icmp sgt i32 %10, 92
  %122 = icmp sgt i32 %10, 93
  %123 = icmp sgt i32 %10, 94
  %124 = icmp sgt i32 %10, 95
  %125 = icmp sgt i32 %10, 96
  %126 = icmp sgt i32 %10, 97
  %127 = icmp sgt i32 %10, 98
  %128 = icmp sgt i32 %10, 99
  %129 = icmp sgt i32 %10, 100
  %130 = icmp sgt i32 %10, 101
  %131 = icmp sgt i32 %10, 102
  %132 = icmp sgt i32 %10, 103
  %133 = icmp sgt i32 %10, 104
  %134 = icmp sgt i32 %10, 105
  %135 = icmp sgt i32 %10, 106
  %136 = icmp sgt i32 %10, 107
  %137 = icmp sgt i32 %10, 108
  %138 = icmp sgt i32 %10, 109
  %139 = icmp sgt i32 %10, 110
  %140 = icmp sgt i32 %10, 111
  %141 = icmp sgt i32 %10, 112
  %142 = icmp sgt i32 %10, 113
  %143 = icmp sgt i32 %10, 114
  %144 = icmp sgt i32 %10, 115
  %145 = icmp sgt i32 %10, 116
  %146 = icmp sgt i32 %10, 117
  %147 = icmp sgt i32 %10, 118
  %148 = icmp sgt i32 %10, 119
  %149 = icmp sgt i32 %10, 120
  %150 = icmp sgt i32 %10, 121
  %151 = icmp sgt i32 %10, 122
  %152 = icmp sgt i32 %10, 123
  %153 = icmp sgt i32 %10, 124
  %154 = icmp sgt i32 %10, 125
  %155 = icmp sgt i32 %10, 126
  %156 = icmp sgt i32 %10, 127
  %157 = icmp sge i32 %21, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %157, i1 true, i1 %.not45
  %158 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %159 = shl nuw nsw i32 %158, 2
  %160 = shl i64 %8, 2
  %161 = mul i64 %160, %22
  %162 = getelementptr i8, ptr addrspace(1) %5, i64 %161
  br label %163

163:                                              ; preds = %.lr.ph, %680
  %164 = phi i32 [ %15, %.lr.ph ], [ %681, %680 ]
  %165 = alloca [128 x float], align 4, !dbg !7
  %166 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %168, label %167, !dbg !7

167:                                              ; preds = %163
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %165, ptr addrspace(1) %28, i32 0, i32 %25), !dbg !7
  br label %168, !dbg !7

168:                                              ; preds = %167, %163
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %169 = getelementptr inbounds i8, ptr %165, i32 4, !dbg !7
  %170 = getelementptr inbounds i8, ptr %165, i32 8, !dbg !7
  %171 = getelementptr inbounds i8, ptr %165, i32 12, !dbg !7
  %172 = getelementptr inbounds i8, ptr %165, i32 16, !dbg !7
  %173 = getelementptr inbounds i8, ptr %165, i32 20, !dbg !7
  %174 = getelementptr inbounds i8, ptr %165, i32 24, !dbg !7
  %175 = getelementptr inbounds i8, ptr %165, i32 28, !dbg !7
  %176 = getelementptr inbounds i8, ptr %165, i32 32, !dbg !7
  %177 = getelementptr inbounds i8, ptr %165, i32 36, !dbg !7
  %178 = getelementptr inbounds i8, ptr %165, i32 40, !dbg !7
  %179 = getelementptr inbounds i8, ptr %165, i32 44, !dbg !7
  %180 = getelementptr inbounds i8, ptr %165, i32 48, !dbg !7
  %181 = getelementptr inbounds i8, ptr %165, i32 52, !dbg !7
  %182 = getelementptr inbounds i8, ptr %165, i32 56, !dbg !7
  %183 = getelementptr inbounds i8, ptr %165, i32 60, !dbg !7
  %184 = getelementptr inbounds i8, ptr %165, i32 64, !dbg !7
  %185 = getelementptr inbounds i8, ptr %165, i32 68, !dbg !7
  %186 = getelementptr inbounds i8, ptr %165, i32 72, !dbg !7
  %187 = getelementptr inbounds i8, ptr %165, i32 76, !dbg !7
  %188 = getelementptr inbounds i8, ptr %165, i32 80, !dbg !7
  %189 = getelementptr inbounds i8, ptr %165, i32 84, !dbg !7
  %190 = getelementptr inbounds i8, ptr %165, i32 88, !dbg !7
  %191 = getelementptr inbounds i8, ptr %165, i32 92, !dbg !7
  %192 = getelementptr inbounds i8, ptr %165, i32 96, !dbg !7
  %193 = getelementptr inbounds i8, ptr %165, i32 100, !dbg !7
  %194 = getelementptr inbounds i8, ptr %165, i32 104, !dbg !7
  %195 = getelementptr inbounds i8, ptr %165, i32 108, !dbg !7
  %196 = getelementptr inbounds i8, ptr %165, i32 112, !dbg !7
  %197 = getelementptr inbounds i8, ptr %165, i32 116, !dbg !7
  %198 = getelementptr inbounds i8, ptr %165, i32 120, !dbg !7
  %199 = getelementptr inbounds i8, ptr %165, i32 124, !dbg !7
  %200 = getelementptr inbounds i8, ptr %165, i32 128, !dbg !7
  %201 = getelementptr inbounds i8, ptr %165, i32 132, !dbg !7
  %202 = getelementptr inbounds i8, ptr %165, i32 136, !dbg !7
  %203 = getelementptr inbounds i8, ptr %165, i32 140, !dbg !7
  %204 = getelementptr inbounds i8, ptr %165, i32 144, !dbg !7
  %205 = getelementptr inbounds i8, ptr %165, i32 148, !dbg !7
  %206 = getelementptr inbounds i8, ptr %165, i32 152, !dbg !7
  %207 = getelementptr inbounds i8, ptr %165, i32 156, !dbg !7
  %208 = getelementptr inbounds i8, ptr %165, i32 160, !dbg !7
  %209 = getelementptr inbounds i8, ptr %165, i32 164, !dbg !7
  %210 = getelementptr inbounds i8, ptr %165, i32 168, !dbg !7
  %211 = getelementptr inbounds i8, ptr %165, i32 172, !dbg !7
  %212 = getelementptr inbounds i8, ptr %165, i32 176, !dbg !7
  %213 = getelementptr inbounds i8, ptr %165, i32 180, !dbg !7
  %214 = getelementptr inbounds i8, ptr %165, i32 184, !dbg !7
  %215 = getelementptr inbounds i8, ptr %165, i32 188, !dbg !7
  %216 = getelementptr inbounds i8, ptr %165, i32 192, !dbg !7
  %217 = getelementptr inbounds i8, ptr %165, i32 196, !dbg !7
  %218 = getelementptr inbounds i8, ptr %165, i32 200, !dbg !7
  %219 = getelementptr inbounds i8, ptr %165, i32 204, !dbg !7
  %220 = getelementptr inbounds i8, ptr %165, i32 208, !dbg !7
  %221 = getelementptr inbounds i8, ptr %165, i32 212, !dbg !7
  %222 = getelementptr inbounds i8, ptr %165, i32 216, !dbg !7
  %223 = getelementptr inbounds i8, ptr %165, i32 220, !dbg !7
  %224 = getelementptr inbounds i8, ptr %165, i32 224, !dbg !7
  %225 = getelementptr inbounds i8, ptr %165, i32 228, !dbg !7
  %226 = getelementptr inbounds i8, ptr %165, i32 232, !dbg !7
  %227 = getelementptr inbounds i8, ptr %165, i32 236, !dbg !7
  %228 = getelementptr inbounds i8, ptr %165, i32 240, !dbg !7
  %229 = getelementptr inbounds i8, ptr %165, i32 244, !dbg !7
  %230 = getelementptr inbounds i8, ptr %165, i32 248, !dbg !7
  %231 = getelementptr inbounds i8, ptr %165, i32 252, !dbg !7
  %232 = getelementptr inbounds i8, ptr %165, i32 256, !dbg !7
  %233 = getelementptr inbounds i8, ptr %165, i32 260, !dbg !7
  %234 = getelementptr inbounds i8, ptr %165, i32 264, !dbg !7
  %235 = getelementptr inbounds i8, ptr %165, i32 268, !dbg !7
  %236 = getelementptr inbounds i8, ptr %165, i32 272, !dbg !7
  %237 = getelementptr inbounds i8, ptr %165, i32 276, !dbg !7
  %238 = getelementptr inbounds i8, ptr %165, i32 280, !dbg !7
  %239 = getelementptr inbounds i8, ptr %165, i32 284, !dbg !7
  %240 = getelementptr inbounds i8, ptr %165, i32 288, !dbg !7
  %241 = getelementptr inbounds i8, ptr %165, i32 292, !dbg !7
  %242 = getelementptr inbounds i8, ptr %165, i32 296, !dbg !7
  %243 = getelementptr inbounds i8, ptr %165, i32 300, !dbg !7
  %244 = getelementptr inbounds i8, ptr %165, i32 304, !dbg !7
  %245 = getelementptr inbounds i8, ptr %165, i32 308, !dbg !7
  %246 = getelementptr inbounds i8, ptr %165, i32 312, !dbg !7
  %247 = getelementptr inbounds i8, ptr %165, i32 316, !dbg !7
  %248 = getelementptr inbounds i8, ptr %165, i32 320, !dbg !7
  %249 = getelementptr inbounds i8, ptr %165, i32 324, !dbg !7
  %250 = getelementptr inbounds i8, ptr %165, i32 328, !dbg !7
  %251 = getelementptr inbounds i8, ptr %165, i32 332, !dbg !7
  %252 = getelementptr inbounds i8, ptr %165, i32 336, !dbg !7
  %253 = getelementptr inbounds i8, ptr %165, i32 340, !dbg !7
  %254 = getelementptr inbounds i8, ptr %165, i32 344, !dbg !7
  %255 = getelementptr inbounds i8, ptr %165, i32 348, !dbg !7
  %256 = getelementptr inbounds i8, ptr %165, i32 352, !dbg !7
  %257 = getelementptr inbounds i8, ptr %165, i32 356, !dbg !7
  %258 = getelementptr inbounds i8, ptr %165, i32 360, !dbg !7
  %259 = getelementptr inbounds i8, ptr %165, i32 364, !dbg !7
  %260 = getelementptr inbounds i8, ptr %165, i32 368, !dbg !7
  %261 = getelementptr inbounds i8, ptr %165, i32 372, !dbg !7
  %262 = getelementptr inbounds i8, ptr %165, i32 376, !dbg !7
  %263 = getelementptr inbounds i8, ptr %165, i32 380, !dbg !7
  %264 = getelementptr inbounds i8, ptr %165, i32 384, !dbg !7
  %265 = getelementptr inbounds i8, ptr %165, i32 388, !dbg !7
  %266 = getelementptr inbounds i8, ptr %165, i32 392, !dbg !7
  %267 = getelementptr inbounds i8, ptr %165, i32 396, !dbg !7
  %268 = getelementptr inbounds i8, ptr %165, i32 400, !dbg !7
  %269 = getelementptr inbounds i8, ptr %165, i32 404, !dbg !7
  %270 = getelementptr inbounds i8, ptr %165, i32 408, !dbg !7
  %271 = getelementptr inbounds i8, ptr %165, i32 412, !dbg !7
  %272 = getelementptr inbounds i8, ptr %165, i32 416, !dbg !7
  %273 = getelementptr inbounds i8, ptr %165, i32 420, !dbg !7
  %274 = getelementptr inbounds i8, ptr %165, i32 424, !dbg !7
  %275 = getelementptr inbounds i8, ptr %165, i32 428, !dbg !7
  %276 = getelementptr inbounds i8, ptr %165, i32 432, !dbg !7
  %277 = getelementptr inbounds i8, ptr %165, i32 436, !dbg !7
  %278 = getelementptr inbounds i8, ptr %165, i32 440, !dbg !7
  %279 = getelementptr inbounds i8, ptr %165, i32 444, !dbg !7
  %280 = getelementptr inbounds i8, ptr %165, i32 448, !dbg !7
  %281 = getelementptr inbounds i8, ptr %165, i32 452, !dbg !7
  %282 = getelementptr inbounds i8, ptr %165, i32 456, !dbg !7
  %283 = getelementptr inbounds i8, ptr %165, i32 460, !dbg !7
  %284 = getelementptr inbounds i8, ptr %165, i32 464, !dbg !7
  %285 = getelementptr inbounds i8, ptr %165, i32 468, !dbg !7
  %286 = getelementptr inbounds i8, ptr %165, i32 472, !dbg !7
  %287 = getelementptr inbounds i8, ptr %165, i32 476, !dbg !7
  %288 = getelementptr inbounds i8, ptr %165, i32 480, !dbg !7
  %289 = getelementptr inbounds i8, ptr %165, i32 484, !dbg !7
  %290 = getelementptr inbounds i8, ptr %165, i32 488, !dbg !7
  %291 = getelementptr inbounds i8, ptr %165, i32 492, !dbg !7
  %292 = getelementptr inbounds i8, ptr %165, i32 496, !dbg !7
  %293 = getelementptr inbounds i8, ptr %165, i32 500, !dbg !7
  %294 = getelementptr inbounds i8, ptr %165, i32 504, !dbg !7
  %295 = getelementptr inbounds i8, ptr %165, i32 508, !dbg !7
  %296 = getelementptr inbounds i8, ptr %166, i32 4, !dbg !7
  %297 = getelementptr inbounds i8, ptr %166, i32 8, !dbg !7
  %298 = getelementptr inbounds i8, ptr %166, i32 12, !dbg !7
  %299 = getelementptr inbounds i8, ptr %166, i32 16, !dbg !7
  %300 = getelementptr inbounds i8, ptr %166, i32 20, !dbg !7
  %301 = getelementptr inbounds i8, ptr %166, i32 24, !dbg !7
  %302 = getelementptr inbounds i8, ptr %166, i32 28, !dbg !7
  %303 = getelementptr inbounds i8, ptr %166, i32 32, !dbg !7
  %304 = getelementptr inbounds i8, ptr %166, i32 36, !dbg !7
  %305 = getelementptr inbounds i8, ptr %166, i32 40, !dbg !7
  %306 = getelementptr inbounds i8, ptr %166, i32 44, !dbg !7
  %307 = getelementptr inbounds i8, ptr %166, i32 48, !dbg !7
  %308 = getelementptr inbounds i8, ptr %166, i32 52, !dbg !7
  %309 = getelementptr inbounds i8, ptr %166, i32 56, !dbg !7
  %310 = getelementptr inbounds i8, ptr %166, i32 60, !dbg !7
  %311 = getelementptr inbounds i8, ptr %166, i32 64, !dbg !7
  %312 = getelementptr inbounds i8, ptr %166, i32 68, !dbg !7
  %313 = getelementptr inbounds i8, ptr %166, i32 72, !dbg !7
  %314 = getelementptr inbounds i8, ptr %166, i32 76, !dbg !7
  %315 = getelementptr inbounds i8, ptr %166, i32 80, !dbg !7
  %316 = getelementptr inbounds i8, ptr %166, i32 84, !dbg !7
  %317 = getelementptr inbounds i8, ptr %166, i32 88, !dbg !7
  %318 = getelementptr inbounds i8, ptr %166, i32 92, !dbg !7
  %319 = getelementptr inbounds i8, ptr %166, i32 96, !dbg !7
  %320 = getelementptr inbounds i8, ptr %166, i32 100, !dbg !7
  %321 = getelementptr inbounds i8, ptr %166, i32 104, !dbg !7
  %322 = getelementptr inbounds i8, ptr %166, i32 108, !dbg !7
  %323 = getelementptr inbounds i8, ptr %166, i32 112, !dbg !7
  %324 = getelementptr inbounds i8, ptr %166, i32 116, !dbg !7
  %325 = getelementptr inbounds i8, ptr %166, i32 120, !dbg !7
  %326 = getelementptr inbounds i8, ptr %166, i32 124, !dbg !7
  %327 = getelementptr inbounds i8, ptr %166, i32 128, !dbg !7
  %328 = getelementptr inbounds i8, ptr %166, i32 132, !dbg !7
  %329 = getelementptr inbounds i8, ptr %166, i32 136, !dbg !7
  %330 = getelementptr inbounds i8, ptr %166, i32 140, !dbg !7
  %331 = getelementptr inbounds i8, ptr %166, i32 144, !dbg !7
  %332 = getelementptr inbounds i8, ptr %166, i32 148, !dbg !7
  %333 = getelementptr inbounds i8, ptr %166, i32 152, !dbg !7
  %334 = getelementptr inbounds i8, ptr %166, i32 156, !dbg !7
  %335 = getelementptr inbounds i8, ptr %166, i32 160, !dbg !7
  %336 = getelementptr inbounds i8, ptr %166, i32 164, !dbg !7
  %337 = getelementptr inbounds i8, ptr %166, i32 168, !dbg !7
  %338 = getelementptr inbounds i8, ptr %166, i32 172, !dbg !7
  %339 = getelementptr inbounds i8, ptr %166, i32 176, !dbg !7
  %340 = getelementptr inbounds i8, ptr %166, i32 180, !dbg !7
  %341 = getelementptr inbounds i8, ptr %166, i32 184, !dbg !7
  %342 = getelementptr inbounds i8, ptr %166, i32 188, !dbg !7
  %343 = getelementptr inbounds i8, ptr %166, i32 192, !dbg !7
  %344 = getelementptr inbounds i8, ptr %166, i32 196, !dbg !7
  %345 = getelementptr inbounds i8, ptr %166, i32 200, !dbg !7
  %346 = getelementptr inbounds i8, ptr %166, i32 204, !dbg !7
  %347 = getelementptr inbounds i8, ptr %166, i32 208, !dbg !7
  %348 = getelementptr inbounds i8, ptr %166, i32 212, !dbg !7
  %349 = getelementptr inbounds i8, ptr %166, i32 216, !dbg !7
  %350 = getelementptr inbounds i8, ptr %166, i32 220, !dbg !7
  %351 = getelementptr inbounds i8, ptr %166, i32 224, !dbg !7
  %352 = getelementptr inbounds i8, ptr %166, i32 228, !dbg !7
  %353 = getelementptr inbounds i8, ptr %166, i32 232, !dbg !7
  %354 = getelementptr inbounds i8, ptr %166, i32 236, !dbg !7
  %355 = getelementptr inbounds i8, ptr %166, i32 240, !dbg !7
  %356 = getelementptr inbounds i8, ptr %166, i32 244, !dbg !7
  %357 = getelementptr inbounds i8, ptr %166, i32 248, !dbg !7
  %358 = getelementptr inbounds i8, ptr %166, i32 252, !dbg !7
  %359 = getelementptr inbounds i8, ptr %166, i32 256, !dbg !7
  %360 = getelementptr inbounds i8, ptr %166, i32 260, !dbg !7
  %361 = getelementptr inbounds i8, ptr %166, i32 264, !dbg !7
  %362 = getelementptr inbounds i8, ptr %166, i32 268, !dbg !7
  %363 = getelementptr inbounds i8, ptr %166, i32 272, !dbg !7
  %364 = getelementptr inbounds i8, ptr %166, i32 276, !dbg !7
  %365 = getelementptr inbounds i8, ptr %166, i32 280, !dbg !7
  %366 = getelementptr inbounds i8, ptr %166, i32 284, !dbg !7
  %367 = getelementptr inbounds i8, ptr %166, i32 288, !dbg !7
  %368 = getelementptr inbounds i8, ptr %166, i32 292, !dbg !7
  %369 = getelementptr inbounds i8, ptr %166, i32 296, !dbg !7
  %370 = getelementptr inbounds i8, ptr %166, i32 300, !dbg !7
  %371 = getelementptr inbounds i8, ptr %166, i32 304, !dbg !7
  %372 = getelementptr inbounds i8, ptr %166, i32 308, !dbg !7
  %373 = getelementptr inbounds i8, ptr %166, i32 312, !dbg !7
  %374 = getelementptr inbounds i8, ptr %166, i32 316, !dbg !7
  %375 = getelementptr inbounds i8, ptr %166, i32 320, !dbg !7
  %376 = getelementptr inbounds i8, ptr %166, i32 324, !dbg !7
  %377 = getelementptr inbounds i8, ptr %166, i32 328, !dbg !7
  %378 = getelementptr inbounds i8, ptr %166, i32 332, !dbg !7
  %379 = getelementptr inbounds i8, ptr %166, i32 336, !dbg !7
  %380 = getelementptr inbounds i8, ptr %166, i32 340, !dbg !7
  %381 = getelementptr inbounds i8, ptr %166, i32 344, !dbg !7
  %382 = getelementptr inbounds i8, ptr %166, i32 348, !dbg !7
  %383 = getelementptr inbounds i8, ptr %166, i32 352, !dbg !7
  %384 = getelementptr inbounds i8, ptr %166, i32 356, !dbg !7
  %385 = getelementptr inbounds i8, ptr %166, i32 360, !dbg !7
  %386 = getelementptr inbounds i8, ptr %166, i32 364, !dbg !7
  %387 = getelementptr inbounds i8, ptr %166, i32 368, !dbg !7
  %388 = getelementptr inbounds i8, ptr %166, i32 372, !dbg !7
  %389 = getelementptr inbounds i8, ptr %166, i32 376, !dbg !7
  %390 = getelementptr inbounds i8, ptr %166, i32 380, !dbg !7
  %391 = getelementptr inbounds i8, ptr %166, i32 384, !dbg !7
  %392 = getelementptr inbounds i8, ptr %166, i32 388, !dbg !7
  %393 = getelementptr inbounds i8, ptr %166, i32 392, !dbg !7
  %394 = getelementptr inbounds i8, ptr %166, i32 396, !dbg !7
  %395 = getelementptr inbounds i8, ptr %166, i32 400, !dbg !7
  %396 = getelementptr inbounds i8, ptr %166, i32 404, !dbg !7
  %397 = getelementptr inbounds i8, ptr %166, i32 408, !dbg !7
  %398 = getelementptr inbounds i8, ptr %166, i32 412, !dbg !7
  %399 = getelementptr inbounds i8, ptr %166, i32 416, !dbg !7
  %400 = getelementptr inbounds i8, ptr %166, i32 420, !dbg !7
  %401 = getelementptr inbounds i8, ptr %166, i32 424, !dbg !7
  %402 = getelementptr inbounds i8, ptr %166, i32 428, !dbg !7
  %403 = getelementptr inbounds i8, ptr %166, i32 432, !dbg !7
  %404 = getelementptr inbounds i8, ptr %166, i32 436, !dbg !7
  %405 = getelementptr inbounds i8, ptr %166, i32 440, !dbg !7
  %406 = getelementptr inbounds i8, ptr %166, i32 444, !dbg !7
  %407 = getelementptr inbounds i8, ptr %166, i32 448, !dbg !7
  %408 = getelementptr inbounds i8, ptr %166, i32 452, !dbg !7
  %409 = getelementptr inbounds i8, ptr %166, i32 456, !dbg !7
  %410 = getelementptr inbounds i8, ptr %166, i32 460, !dbg !7
  %411 = getelementptr inbounds i8, ptr %166, i32 464, !dbg !7
  %412 = getelementptr inbounds i8, ptr %166, i32 468, !dbg !7
  %413 = getelementptr inbounds i8, ptr %166, i32 472, !dbg !7
  %414 = getelementptr inbounds i8, ptr %166, i32 476, !dbg !7
  %415 = getelementptr inbounds i8, ptr %166, i32 480, !dbg !7
  %416 = getelementptr inbounds i8, ptr %166, i32 484, !dbg !7
  %417 = getelementptr inbounds i8, ptr %166, i32 488, !dbg !7
  %418 = getelementptr inbounds i8, ptr %166, i32 492, !dbg !7
  %419 = getelementptr inbounds i8, ptr %166, i32 496, !dbg !7
  %420 = getelementptr inbounds i8, ptr %166, i32 500, !dbg !7
  %421 = getelementptr inbounds i8, ptr %166, i32 504, !dbg !7
  %422 = getelementptr inbounds i8, ptr %166, i32 508, !dbg !7
  %423 = load float, ptr %165, align 4, !dbg !8
  %424 = select i1 %29, float %423, float -7.000000e+00, !dbg !8
  %425 = load float, ptr %169, align 4, !dbg !8
  %426 = select i1 %30, float %425, float -7.000000e+00, !dbg !8
  %427 = load float, ptr %170, align 4, !dbg !8
  %428 = select i1 %31, float %427, float -7.000000e+00, !dbg !8
  %429 = load float, ptr %171, align 4, !dbg !8
  %430 = select i1 %32, float %429, float -7.000000e+00, !dbg !8
  %431 = load float, ptr %172, align 4, !dbg !8
  %432 = select i1 %33, float %431, float -7.000000e+00, !dbg !8
  %433 = load float, ptr %173, align 4, !dbg !8
  %434 = select i1 %34, float %433, float -7.000000e+00, !dbg !8
  %435 = load float, ptr %174, align 4, !dbg !8
  %436 = select i1 %35, float %435, float -7.000000e+00, !dbg !8
  %437 = load float, ptr %175, align 4, !dbg !8
  %438 = select i1 %36, float %437, float -7.000000e+00, !dbg !8
  %439 = load float, ptr %176, align 4, !dbg !8
  %440 = select i1 %37, float %439, float -7.000000e+00, !dbg !8
  %441 = load float, ptr %177, align 4, !dbg !8
  %442 = select i1 %38, float %441, float -7.000000e+00, !dbg !8
  %443 = load float, ptr %178, align 4, !dbg !8
  %444 = select i1 %39, float %443, float -7.000000e+00, !dbg !8
  %445 = load float, ptr %179, align 4, !dbg !8
  %446 = select i1 %40, float %445, float -7.000000e+00, !dbg !8
  %447 = load float, ptr %180, align 4, !dbg !8
  %448 = select i1 %41, float %447, float -7.000000e+00, !dbg !8
  %449 = load float, ptr %181, align 4, !dbg !8
  %450 = select i1 %42, float %449, float -7.000000e+00, !dbg !8
  %451 = load float, ptr %182, align 4, !dbg !8
  %452 = select i1 %43, float %451, float -7.000000e+00, !dbg !8
  %453 = load float, ptr %183, align 4, !dbg !8
  %454 = select i1 %44, float %453, float -7.000000e+00, !dbg !8
  %455 = load float, ptr %184, align 4, !dbg !8
  %456 = select i1 %45, float %455, float -7.000000e+00, !dbg !8
  %457 = load float, ptr %185, align 4, !dbg !8
  %458 = select i1 %46, float %457, float -7.000000e+00, !dbg !8
  %459 = load float, ptr %186, align 4, !dbg !8
  %460 = select i1 %47, float %459, float -7.000000e+00, !dbg !8
  %461 = load float, ptr %187, align 4, !dbg !8
  %462 = select i1 %48, float %461, float -7.000000e+00, !dbg !8
  %463 = load float, ptr %188, align 4, !dbg !8
  %464 = select i1 %49, float %463, float -7.000000e+00, !dbg !8
  %465 = load float, ptr %189, align 4, !dbg !8
  %466 = select i1 %50, float %465, float -7.000000e+00, !dbg !8
  %467 = load float, ptr %190, align 4, !dbg !8
  %468 = select i1 %51, float %467, float -7.000000e+00, !dbg !8
  %469 = load float, ptr %191, align 4, !dbg !8
  %470 = select i1 %52, float %469, float -7.000000e+00, !dbg !8
  %471 = load float, ptr %192, align 4, !dbg !8
  %472 = select i1 %53, float %471, float -7.000000e+00, !dbg !8
  %473 = load float, ptr %193, align 4, !dbg !8
  %474 = select i1 %54, float %473, float -7.000000e+00, !dbg !8
  %475 = load float, ptr %194, align 4, !dbg !8
  %476 = select i1 %55, float %475, float -7.000000e+00, !dbg !8
  %477 = load float, ptr %195, align 4, !dbg !8
  %478 = select i1 %56, float %477, float -7.000000e+00, !dbg !8
  %479 = load float, ptr %196, align 4, !dbg !8
  %480 = select i1 %57, float %479, float -7.000000e+00, !dbg !8
  %481 = load float, ptr %197, align 4, !dbg !8
  %482 = select i1 %58, float %481, float -7.000000e+00, !dbg !8
  %483 = load float, ptr %198, align 4, !dbg !8
  %484 = select i1 %59, float %483, float -7.000000e+00, !dbg !8
  %485 = load float, ptr %199, align 4, !dbg !8
  %486 = select i1 %60, float %485, float -7.000000e+00, !dbg !8
  %487 = load float, ptr %200, align 4, !dbg !8
  %488 = select i1 %61, float %487, float -7.000000e+00, !dbg !8
  %489 = load float, ptr %201, align 4, !dbg !8
  %490 = select i1 %62, float %489, float -7.000000e+00, !dbg !8
  %491 = load float, ptr %202, align 4, !dbg !8
  %492 = select i1 %63, float %491, float -7.000000e+00, !dbg !8
  %493 = load float, ptr %203, align 4, !dbg !8
  %494 = select i1 %64, float %493, float -7.000000e+00, !dbg !8
  %495 = load float, ptr %204, align 4, !dbg !8
  %496 = select i1 %65, float %495, float -7.000000e+00, !dbg !8
  %497 = load float, ptr %205, align 4, !dbg !8
  %498 = select i1 %66, float %497, float -7.000000e+00, !dbg !8
  %499 = load float, ptr %206, align 4, !dbg !8
  %500 = select i1 %67, float %499, float -7.000000e+00, !dbg !8
  %501 = load float, ptr %207, align 4, !dbg !8
  %502 = select i1 %68, float %501, float -7.000000e+00, !dbg !8
  %503 = load float, ptr %208, align 4, !dbg !8
  %504 = select i1 %69, float %503, float -7.000000e+00, !dbg !8
  %505 = load float, ptr %209, align 4, !dbg !8
  %506 = select i1 %70, float %505, float -7.000000e+00, !dbg !8
  %507 = load float, ptr %210, align 4, !dbg !8
  %508 = select i1 %71, float %507, float -7.000000e+00, !dbg !8
  %509 = load float, ptr %211, align 4, !dbg !8
  %510 = select i1 %72, float %509, float -7.000000e+00, !dbg !8
  %511 = load float, ptr %212, align 4, !dbg !8
  %512 = select i1 %73, float %511, float -7.000000e+00, !dbg !8
  %513 = load float, ptr %213, align 4, !dbg !8
  %514 = select i1 %74, float %513, float -7.000000e+00, !dbg !8
  %515 = load float, ptr %214, align 4, !dbg !8
  %516 = select i1 %75, float %515, float -7.000000e+00, !dbg !8
  %517 = load float, ptr %215, align 4, !dbg !8
  %518 = select i1 %76, float %517, float -7.000000e+00, !dbg !8
  %519 = load float, ptr %216, align 4, !dbg !8
  %520 = select i1 %77, float %519, float -7.000000e+00, !dbg !8
  %521 = load float, ptr %217, align 4, !dbg !8
  %522 = select i1 %78, float %521, float -7.000000e+00, !dbg !8
  %523 = load float, ptr %218, align 4, !dbg !8
  %524 = select i1 %79, float %523, float -7.000000e+00, !dbg !8
  %525 = load float, ptr %219, align 4, !dbg !8
  %526 = select i1 %80, float %525, float -7.000000e+00, !dbg !8
  %527 = load float, ptr %220, align 4, !dbg !8
  %528 = select i1 %81, float %527, float -7.000000e+00, !dbg !8
  %529 = load float, ptr %221, align 4, !dbg !8
  %530 = select i1 %82, float %529, float -7.000000e+00, !dbg !8
  %531 = load float, ptr %222, align 4, !dbg !8
  %532 = select i1 %83, float %531, float -7.000000e+00, !dbg !8
  %533 = load float, ptr %223, align 4, !dbg !8
  %534 = select i1 %84, float %533, float -7.000000e+00, !dbg !8
  %535 = load float, ptr %224, align 4, !dbg !8
  %536 = select i1 %85, float %535, float -7.000000e+00, !dbg !8
  %537 = load float, ptr %225, align 4, !dbg !8
  %538 = select i1 %86, float %537, float -7.000000e+00, !dbg !8
  %539 = load float, ptr %226, align 4, !dbg !8
  %540 = select i1 %87, float %539, float -7.000000e+00, !dbg !8
  %541 = load float, ptr %227, align 4, !dbg !8
  %542 = select i1 %88, float %541, float -7.000000e+00, !dbg !8
  %543 = load float, ptr %228, align 4, !dbg !8
  %544 = select i1 %89, float %543, float -7.000000e+00, !dbg !8
  %545 = load float, ptr %229, align 4, !dbg !8
  %546 = select i1 %90, float %545, float -7.000000e+00, !dbg !8
  %547 = load float, ptr %230, align 4, !dbg !8
  %548 = select i1 %91, float %547, float -7.000000e+00, !dbg !8
  %549 = load float, ptr %231, align 4, !dbg !8
  %550 = select i1 %92, float %549, float -7.000000e+00, !dbg !8
  %551 = load float, ptr %232, align 4, !dbg !8
  %552 = select i1 %93, float %551, float -7.000000e+00, !dbg !8
  %553 = load float, ptr %233, align 4, !dbg !8
  %554 = select i1 %94, float %553, float -7.000000e+00, !dbg !8
  %555 = load float, ptr %234, align 4, !dbg !8
  %556 = select i1 %95, float %555, float -7.000000e+00, !dbg !8
  %557 = load float, ptr %235, align 4, !dbg !8
  %558 = select i1 %96, float %557, float -7.000000e+00, !dbg !8
  %559 = load float, ptr %236, align 4, !dbg !8
  %560 = select i1 %97, float %559, float -7.000000e+00, !dbg !8
  %561 = load float, ptr %237, align 4, !dbg !8
  %562 = select i1 %98, float %561, float -7.000000e+00, !dbg !8
  %563 = load float, ptr %238, align 4, !dbg !8
  %564 = select i1 %99, float %563, float -7.000000e+00, !dbg !8
  %565 = load float, ptr %239, align 4, !dbg !8
  %566 = select i1 %100, float %565, float -7.000000e+00, !dbg !8
  %567 = load float, ptr %240, align 4, !dbg !8
  %568 = select i1 %101, float %567, float -7.000000e+00, !dbg !8
  %569 = load float, ptr %241, align 4, !dbg !8
  %570 = select i1 %102, float %569, float -7.000000e+00, !dbg !8
  %571 = load float, ptr %242, align 4, !dbg !8
  %572 = select i1 %103, float %571, float -7.000000e+00, !dbg !8
  %573 = load float, ptr %243, align 4, !dbg !8
  %574 = select i1 %104, float %573, float -7.000000e+00, !dbg !8
  %575 = load float, ptr %244, align 4, !dbg !8
  %576 = select i1 %105, float %575, float -7.000000e+00, !dbg !8
  %577 = load float, ptr %245, align 4, !dbg !8
  %578 = select i1 %106, float %577, float -7.000000e+00, !dbg !8
  %579 = load float, ptr %246, align 4, !dbg !8
  %580 = select i1 %107, float %579, float -7.000000e+00, !dbg !8
  %581 = load float, ptr %247, align 4, !dbg !8
  %582 = select i1 %108, float %581, float -7.000000e+00, !dbg !8
  %583 = load float, ptr %248, align 4, !dbg !8
  %584 = select i1 %109, float %583, float -7.000000e+00, !dbg !8
  %585 = load float, ptr %249, align 4, !dbg !8
  %586 = select i1 %110, float %585, float -7.000000e+00, !dbg !8
  %587 = load float, ptr %250, align 4, !dbg !8
  %588 = select i1 %111, float %587, float -7.000000e+00, !dbg !8
  %589 = load float, ptr %251, align 4, !dbg !8
  %590 = select i1 %112, float %589, float -7.000000e+00, !dbg !8
  %591 = load float, ptr %252, align 4, !dbg !8
  %592 = select i1 %113, float %591, float -7.000000e+00, !dbg !8
  %593 = load float, ptr %253, align 4, !dbg !8
  %594 = select i1 %114, float %593, float -7.000000e+00, !dbg !8
  %595 = load float, ptr %254, align 4, !dbg !8
  %596 = select i1 %115, float %595, float -7.000000e+00, !dbg !8
  %597 = load float, ptr %255, align 4, !dbg !8
  %598 = select i1 %116, float %597, float -7.000000e+00, !dbg !8
  %599 = load float, ptr %256, align 4, !dbg !8
  %600 = select i1 %117, float %599, float -7.000000e+00, !dbg !8
  %601 = load float, ptr %257, align 4, !dbg !8
  %602 = select i1 %118, float %601, float -7.000000e+00, !dbg !8
  %603 = load float, ptr %258, align 4, !dbg !8
  %604 = select i1 %119, float %603, float -7.000000e+00, !dbg !8
  %605 = load float, ptr %259, align 4, !dbg !8
  %606 = select i1 %120, float %605, float -7.000000e+00, !dbg !8
  %607 = load float, ptr %260, align 4, !dbg !8
  %608 = select i1 %121, float %607, float -7.000000e+00, !dbg !8
  %609 = load float, ptr %261, align 4, !dbg !8
  %610 = select i1 %122, float %609, float -7.000000e+00, !dbg !8
  %611 = load float, ptr %262, align 4, !dbg !8
  %612 = select i1 %123, float %611, float -7.000000e+00, !dbg !8
  %613 = load float, ptr %263, align 4, !dbg !8
  %614 = select i1 %124, float %613, float -7.000000e+00, !dbg !8
  %615 = load float, ptr %264, align 4, !dbg !8
  %616 = select i1 %125, float %615, float -7.000000e+00, !dbg !8
  %617 = load float, ptr %265, align 4, !dbg !8
  %618 = select i1 %126, float %617, float -7.000000e+00, !dbg !8
  %619 = load float, ptr %266, align 4, !dbg !8
  %620 = select i1 %127, float %619, float -7.000000e+00, !dbg !8
  %621 = load float, ptr %267, align 4, !dbg !8
  %622 = select i1 %128, float %621, float -7.000000e+00, !dbg !8
  %623 = load float, ptr %268, align 4, !dbg !8
  %624 = select i1 %129, float %623, float -7.000000e+00, !dbg !8
  %625 = load float, ptr %269, align 4, !dbg !8
  %626 = select i1 %130, float %625, float -7.000000e+00, !dbg !8
  %627 = load float, ptr %270, align 4, !dbg !8
  %628 = select i1 %131, float %627, float -7.000000e+00, !dbg !8
  %629 = load float, ptr %271, align 4, !dbg !8
  %630 = select i1 %132, float %629, float -7.000000e+00, !dbg !8
  %631 = load float, ptr %272, align 4, !dbg !8
  %632 = select i1 %133, float %631, float -7.000000e+00, !dbg !8
  %633 = load float, ptr %273, align 4, !dbg !8
  %634 = select i1 %134, float %633, float -7.000000e+00, !dbg !8
  %635 = load float, ptr %274, align 4, !dbg !8
  %636 = select i1 %135, float %635, float -7.000000e+00, !dbg !8
  %637 = load float, ptr %275, align 4, !dbg !8
  %638 = select i1 %136, float %637, float -7.000000e+00, !dbg !8
  %639 = load float, ptr %276, align 4, !dbg !8
  %640 = select i1 %137, float %639, float -7.000000e+00, !dbg !8
  %641 = load float, ptr %277, align 4, !dbg !8
  %642 = select i1 %138, float %641, float -7.000000e+00, !dbg !8
  %643 = load float, ptr %278, align 4, !dbg !8
  %644 = select i1 %139, float %643, float -7.000000e+00, !dbg !8
  %645 = load float, ptr %279, align 4, !dbg !8
  %646 = select i1 %140, float %645, float -7.000000e+00, !dbg !8
  %647 = load float, ptr %280, align 4, !dbg !8
  %648 = select i1 %141, float %647, float -7.000000e+00, !dbg !8
  %649 = load float, ptr %281, align 4, !dbg !8
  %650 = select i1 %142, float %649, float -7.000000e+00, !dbg !8
  %651 = load float, ptr %282, align 4, !dbg !8
  %652 = select i1 %143, float %651, float -7.000000e+00, !dbg !8
  %653 = load float, ptr %283, align 4, !dbg !8
  %654 = select i1 %144, float %653, float -7.000000e+00, !dbg !8
  %655 = load float, ptr %284, align 4, !dbg !8
  %656 = select i1 %145, float %655, float -7.000000e+00, !dbg !8
  %657 = load float, ptr %285, align 4, !dbg !8
  %658 = select i1 %146, float %657, float -7.000000e+00, !dbg !8
  %659 = load float, ptr %286, align 4, !dbg !8
  %660 = select i1 %147, float %659, float -7.000000e+00, !dbg !8
  %661 = load float, ptr %287, align 4, !dbg !8
  %662 = select i1 %148, float %661, float -7.000000e+00, !dbg !8
  %663 = load float, ptr %288, align 4, !dbg !8
  %664 = select i1 %149, float %663, float -7.000000e+00, !dbg !8
  %665 = load float, ptr %289, align 4, !dbg !8
  %666 = select i1 %150, float %665, float -7.000000e+00, !dbg !8
  %667 = load float, ptr %290, align 4, !dbg !8
  %668 = select i1 %151, float %667, float -7.000000e+00, !dbg !8
  %669 = load float, ptr %291, align 4, !dbg !8
  %670 = select i1 %152, float %669, float -7.000000e+00, !dbg !8
  %671 = load float, ptr %292, align 4, !dbg !8
  %672 = select i1 %153, float %671, float -7.000000e+00, !dbg !8
  %673 = load float, ptr %293, align 4, !dbg !8
  %674 = select i1 %154, float %673, float -7.000000e+00, !dbg !8
  %675 = load float, ptr %294, align 4, !dbg !8
  %676 = select i1 %155, float %675, float -7.000000e+00, !dbg !8
  %677 = load float, ptr %295, align 4, !dbg !8
  %678 = select i1 %156, float %677, float -7.000000e+00, !dbg !8
  store float %424, ptr %166, align 4, !dbg !9
  store float %426, ptr %296, align 4, !dbg !9
  store float %428, ptr %297, align 4, !dbg !9
  store float %430, ptr %298, align 4, !dbg !9
  store float %432, ptr %299, align 4, !dbg !9
  store float %434, ptr %300, align 4, !dbg !9
  store float %436, ptr %301, align 4, !dbg !9
  store float %438, ptr %302, align 4, !dbg !9
  store float %440, ptr %303, align 4, !dbg !9
  store float %442, ptr %304, align 4, !dbg !9
  store float %444, ptr %305, align 4, !dbg !9
  store float %446, ptr %306, align 4, !dbg !9
  store float %448, ptr %307, align 4, !dbg !9
  store float %450, ptr %308, align 4, !dbg !9
  store float %452, ptr %309, align 4, !dbg !9
  store float %454, ptr %310, align 4, !dbg !9
  store float %456, ptr %311, align 4, !dbg !9
  store float %458, ptr %312, align 4, !dbg !9
  store float %460, ptr %313, align 4, !dbg !9
  store float %462, ptr %314, align 4, !dbg !9
  store float %464, ptr %315, align 4, !dbg !9
  store float %466, ptr %316, align 4, !dbg !9
  store float %468, ptr %317, align 4, !dbg !9
  store float %470, ptr %318, align 4, !dbg !9
  store float %472, ptr %319, align 4, !dbg !9
  store float %474, ptr %320, align 4, !dbg !9
  store float %476, ptr %321, align 4, !dbg !9
  store float %478, ptr %322, align 4, !dbg !9
  store float %480, ptr %323, align 4, !dbg !9
  store float %482, ptr %324, align 4, !dbg !9
  store float %484, ptr %325, align 4, !dbg !9
  store float %486, ptr %326, align 4, !dbg !9
  store float %488, ptr %327, align 4, !dbg !9
  store float %490, ptr %328, align 4, !dbg !9
  store float %492, ptr %329, align 4, !dbg !9
  store float %494, ptr %330, align 4, !dbg !9
  store float %496, ptr %331, align 4, !dbg !9
  store float %498, ptr %332, align 4, !dbg !9
  store float %500, ptr %333, align 4, !dbg !9
  store float %502, ptr %334, align 4, !dbg !9
  store float %504, ptr %335, align 4, !dbg !9
  store float %506, ptr %336, align 4, !dbg !9
  store float %508, ptr %337, align 4, !dbg !9
  store float %510, ptr %338, align 4, !dbg !9
  store float %512, ptr %339, align 4, !dbg !9
  store float %514, ptr %340, align 4, !dbg !9
  store float %516, ptr %341, align 4, !dbg !9
  store float %518, ptr %342, align 4, !dbg !9
  store float %520, ptr %343, align 4, !dbg !9
  store float %522, ptr %344, align 4, !dbg !9
  store float %524, ptr %345, align 4, !dbg !9
  store float %526, ptr %346, align 4, !dbg !9
  store float %528, ptr %347, align 4, !dbg !9
  store float %530, ptr %348, align 4, !dbg !9
  store float %532, ptr %349, align 4, !dbg !9
  store float %534, ptr %350, align 4, !dbg !9
  store float %536, ptr %351, align 4, !dbg !9
  store float %538, ptr %352, align 4, !dbg !9
  store float %540, ptr %353, align 4, !dbg !9
  store float %542, ptr %354, align 4, !dbg !9
  store float %544, ptr %355, align 4, !dbg !9
  store float %546, ptr %356, align 4, !dbg !9
  store float %548, ptr %357, align 4, !dbg !9
  store float %550, ptr %358, align 4, !dbg !9
  store float %552, ptr %359, align 4, !dbg !9
  store float %554, ptr %360, align 4, !dbg !9
  store float %556, ptr %361, align 4, !dbg !9
  store float %558, ptr %362, align 4, !dbg !9
  store float %560, ptr %363, align 4, !dbg !9
  store float %562, ptr %364, align 4, !dbg !9
  store float %564, ptr %365, align 4, !dbg !9
  store float %566, ptr %366, align 4, !dbg !9
  store float %568, ptr %367, align 4, !dbg !9
  store float %570, ptr %368, align 4, !dbg !9
  store float %572, ptr %369, align 4, !dbg !9
  store float %574, ptr %370, align 4, !dbg !9
  store float %576, ptr %371, align 4, !dbg !9
  store float %578, ptr %372, align 4, !dbg !9
  store float %580, ptr %373, align 4, !dbg !9
  store float %582, ptr %374, align 4, !dbg !9
  store float %584, ptr %375, align 4, !dbg !9
  store float %586, ptr %376, align 4, !dbg !9
  store float %588, ptr %377, align 4, !dbg !9
  store float %590, ptr %378, align 4, !dbg !9
  store float %592, ptr %379, align 4, !dbg !9
  store float %594, ptr %380, align 4, !dbg !9
  store float %596, ptr %381, align 4, !dbg !9
  store float %598, ptr %382, align 4, !dbg !9
  store float %600, ptr %383, align 4, !dbg !9
  store float %602, ptr %384, align 4, !dbg !9
  store float %604, ptr %385, align 4, !dbg !9
  store float %606, ptr %386, align 4, !dbg !9
  store float %608, ptr %387, align 4, !dbg !9
  store float %610, ptr %388, align 4, !dbg !9
  store float %612, ptr %389, align 4, !dbg !9
  store float %614, ptr %390, align 4, !dbg !9
  store float %616, ptr %391, align 4, !dbg !9
  store float %618, ptr %392, align 4, !dbg !9
  store float %620, ptr %393, align 4, !dbg !9
  store float %622, ptr %394, align 4, !dbg !9
  store float %624, ptr %395, align 4, !dbg !9
  store float %626, ptr %396, align 4, !dbg !9
  store float %628, ptr %397, align 4, !dbg !9
  store float %630, ptr %398, align 4, !dbg !9
  store float %632, ptr %399, align 4, !dbg !9
  store float %634, ptr %400, align 4, !dbg !9
  store float %636, ptr %401, align 4, !dbg !9
  store float %638, ptr %402, align 4, !dbg !9
  store float %640, ptr %403, align 4, !dbg !9
  store float %642, ptr %404, align 4, !dbg !9
  store float %644, ptr %405, align 4, !dbg !9
  store float %646, ptr %406, align 4, !dbg !9
  store float %648, ptr %407, align 4, !dbg !9
  store float %650, ptr %408, align 4, !dbg !9
  store float %652, ptr %409, align 4, !dbg !9
  store float %654, ptr %410, align 4, !dbg !9
  store float %656, ptr %411, align 4, !dbg !9
  store float %658, ptr %412, align 4, !dbg !9
  store float %660, ptr %413, align 4, !dbg !9
  store float %662, ptr %414, align 4, !dbg !9
  store float %664, ptr %415, align 4, !dbg !9
  store float %666, ptr %416, align 4, !dbg !9
  store float %668, ptr %417, align 4, !dbg !9
  store float %670, ptr %418, align 4, !dbg !9
  store float %672, ptr %419, align 4, !dbg !9
  store float %674, ptr %420, align 4, !dbg !9
  store float %676, ptr %421, align 4, !dbg !9
  store float %678, ptr %422, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %680, label %679, !dbg !7

679:                                              ; preds = %168
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %162, ptr nonnull %166, i32 0, i32 %159), !dbg !7
  br label %680, !dbg !7

680:                                              ; preds = %679, %168
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %681 = add i32 %164, %16
  %682 = icmp slt i32 %681, %18
  br i1 %682, label %163, label %._crit_edge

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
