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
  %114 = icmp sge i32 %21, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %114, i1 true, i1 %.not45
  %115 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %116 = shl nuw nsw i32 %115, 2
  %117 = shl i64 %8, 2
  %118 = mul i64 %117, %22
  %119 = getelementptr i8, ptr addrspace(1) %5, i64 %118
  br label %120

120:                                              ; preds = %.lr.ph, %508
  %121 = phi i32 [ %15, %.lr.ph ], [ %509, %508 ]
  %122 = alloca [128 x float], align 4, !dbg !7
  %123 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %125, label %124, !dbg !7

124:                                              ; preds = %120
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %122, ptr addrspace(1) %28, i32 0, i32 %25), !dbg !7
  br label %125, !dbg !7

125:                                              ; preds = %124, %120
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %126 = getelementptr inbounds i8, ptr %122, i32 8, !dbg !7
  %127 = getelementptr inbounds i8, ptr %122, i32 12, !dbg !7
  %128 = getelementptr inbounds i8, ptr %122, i32 20, !dbg !7
  %129 = getelementptr inbounds i8, ptr %122, i32 24, !dbg !7
  %130 = getelementptr inbounds i8, ptr %122, i32 32, !dbg !7
  %131 = getelementptr inbounds i8, ptr %122, i32 36, !dbg !7
  %132 = getelementptr inbounds i8, ptr %122, i32 44, !dbg !7
  %133 = getelementptr inbounds i8, ptr %122, i32 48, !dbg !7
  %134 = getelementptr inbounds i8, ptr %122, i32 56, !dbg !7
  %135 = getelementptr inbounds i8, ptr %122, i32 60, !dbg !7
  %136 = getelementptr inbounds i8, ptr %122, i32 68, !dbg !7
  %137 = getelementptr inbounds i8, ptr %122, i32 72, !dbg !7
  %138 = getelementptr inbounds i8, ptr %122, i32 80, !dbg !7
  %139 = getelementptr inbounds i8, ptr %122, i32 84, !dbg !7
  %140 = getelementptr inbounds i8, ptr %122, i32 92, !dbg !7
  %141 = getelementptr inbounds i8, ptr %122, i32 96, !dbg !7
  %142 = getelementptr inbounds i8, ptr %122, i32 104, !dbg !7
  %143 = getelementptr inbounds i8, ptr %122, i32 108, !dbg !7
  %144 = getelementptr inbounds i8, ptr %122, i32 116, !dbg !7
  %145 = getelementptr inbounds i8, ptr %122, i32 120, !dbg !7
  %146 = getelementptr inbounds i8, ptr %122, i32 128, !dbg !7
  %147 = getelementptr inbounds i8, ptr %122, i32 132, !dbg !7
  %148 = getelementptr inbounds i8, ptr %122, i32 140, !dbg !7
  %149 = getelementptr inbounds i8, ptr %122, i32 144, !dbg !7
  %150 = getelementptr inbounds i8, ptr %122, i32 152, !dbg !7
  %151 = getelementptr inbounds i8, ptr %122, i32 156, !dbg !7
  %152 = getelementptr inbounds i8, ptr %122, i32 164, !dbg !7
  %153 = getelementptr inbounds i8, ptr %122, i32 168, !dbg !7
  %154 = getelementptr inbounds i8, ptr %122, i32 176, !dbg !7
  %155 = getelementptr inbounds i8, ptr %122, i32 180, !dbg !7
  %156 = getelementptr inbounds i8, ptr %122, i32 188, !dbg !7
  %157 = getelementptr inbounds i8, ptr %122, i32 192, !dbg !7
  %158 = getelementptr inbounds i8, ptr %122, i32 200, !dbg !7
  %159 = getelementptr inbounds i8, ptr %122, i32 204, !dbg !7
  %160 = getelementptr inbounds i8, ptr %122, i32 212, !dbg !7
  %161 = getelementptr inbounds i8, ptr %122, i32 216, !dbg !7
  %162 = getelementptr inbounds i8, ptr %122, i32 224, !dbg !7
  %163 = getelementptr inbounds i8, ptr %122, i32 228, !dbg !7
  %164 = getelementptr inbounds i8, ptr %122, i32 236, !dbg !7
  %165 = getelementptr inbounds i8, ptr %122, i32 240, !dbg !7
  %166 = getelementptr inbounds i8, ptr %122, i32 248, !dbg !7
  %167 = getelementptr inbounds i8, ptr %122, i32 252, !dbg !7
  %168 = getelementptr inbounds i8, ptr %122, i32 260, !dbg !7
  %169 = getelementptr inbounds i8, ptr %122, i32 264, !dbg !7
  %170 = getelementptr inbounds i8, ptr %122, i32 272, !dbg !7
  %171 = getelementptr inbounds i8, ptr %122, i32 276, !dbg !7
  %172 = getelementptr inbounds i8, ptr %122, i32 284, !dbg !7
  %173 = getelementptr inbounds i8, ptr %122, i32 288, !dbg !7
  %174 = getelementptr inbounds i8, ptr %122, i32 296, !dbg !7
  %175 = getelementptr inbounds i8, ptr %122, i32 300, !dbg !7
  %176 = getelementptr inbounds i8, ptr %122, i32 308, !dbg !7
  %177 = getelementptr inbounds i8, ptr %122, i32 312, !dbg !7
  %178 = getelementptr inbounds i8, ptr %122, i32 320, !dbg !7
  %179 = getelementptr inbounds i8, ptr %122, i32 324, !dbg !7
  %180 = getelementptr inbounds i8, ptr %122, i32 332, !dbg !7
  %181 = getelementptr inbounds i8, ptr %122, i32 336, !dbg !7
  %182 = getelementptr inbounds i8, ptr %122, i32 344, !dbg !7
  %183 = getelementptr inbounds i8, ptr %122, i32 348, !dbg !7
  %184 = getelementptr inbounds i8, ptr %122, i32 356, !dbg !7
  %185 = getelementptr inbounds i8, ptr %122, i32 360, !dbg !7
  %186 = getelementptr inbounds i8, ptr %122, i32 368, !dbg !7
  %187 = getelementptr inbounds i8, ptr %122, i32 372, !dbg !7
  %188 = getelementptr inbounds i8, ptr %122, i32 380, !dbg !7
  %189 = getelementptr inbounds i8, ptr %122, i32 384, !dbg !7
  %190 = getelementptr inbounds i8, ptr %122, i32 392, !dbg !7
  %191 = getelementptr inbounds i8, ptr %122, i32 396, !dbg !7
  %192 = getelementptr inbounds i8, ptr %122, i32 404, !dbg !7
  %193 = getelementptr inbounds i8, ptr %122, i32 408, !dbg !7
  %194 = getelementptr inbounds i8, ptr %122, i32 416, !dbg !7
  %195 = getelementptr inbounds i8, ptr %122, i32 420, !dbg !7
  %196 = getelementptr inbounds i8, ptr %122, i32 428, !dbg !7
  %197 = getelementptr inbounds i8, ptr %122, i32 432, !dbg !7
  %198 = getelementptr inbounds i8, ptr %122, i32 440, !dbg !7
  %199 = getelementptr inbounds i8, ptr %122, i32 444, !dbg !7
  %200 = getelementptr inbounds i8, ptr %122, i32 452, !dbg !7
  %201 = getelementptr inbounds i8, ptr %122, i32 456, !dbg !7
  %202 = getelementptr inbounds i8, ptr %122, i32 464, !dbg !7
  %203 = getelementptr inbounds i8, ptr %122, i32 468, !dbg !7
  %204 = getelementptr inbounds i8, ptr %122, i32 476, !dbg !7
  %205 = getelementptr inbounds i8, ptr %122, i32 480, !dbg !7
  %206 = getelementptr inbounds i8, ptr %122, i32 488, !dbg !7
  %207 = getelementptr inbounds i8, ptr %122, i32 492, !dbg !7
  %208 = getelementptr inbounds i8, ptr %122, i32 500, !dbg !7
  %209 = getelementptr inbounds i8, ptr %122, i32 504, !dbg !7
  %210 = getelementptr inbounds i8, ptr %123, i32 4, !dbg !7
  %211 = getelementptr inbounds i8, ptr %123, i32 8, !dbg !7
  %212 = getelementptr inbounds i8, ptr %123, i32 12, !dbg !7
  %213 = getelementptr inbounds i8, ptr %123, i32 16, !dbg !7
  %214 = getelementptr inbounds i8, ptr %123, i32 20, !dbg !7
  %215 = getelementptr inbounds i8, ptr %123, i32 24, !dbg !7
  %216 = getelementptr inbounds i8, ptr %123, i32 28, !dbg !7
  %217 = getelementptr inbounds i8, ptr %123, i32 32, !dbg !7
  %218 = getelementptr inbounds i8, ptr %123, i32 36, !dbg !7
  %219 = getelementptr inbounds i8, ptr %123, i32 40, !dbg !7
  %220 = getelementptr inbounds i8, ptr %123, i32 44, !dbg !7
  %221 = getelementptr inbounds i8, ptr %123, i32 48, !dbg !7
  %222 = getelementptr inbounds i8, ptr %123, i32 52, !dbg !7
  %223 = getelementptr inbounds i8, ptr %123, i32 56, !dbg !7
  %224 = getelementptr inbounds i8, ptr %123, i32 60, !dbg !7
  %225 = getelementptr inbounds i8, ptr %123, i32 64, !dbg !7
  %226 = getelementptr inbounds i8, ptr %123, i32 68, !dbg !7
  %227 = getelementptr inbounds i8, ptr %123, i32 72, !dbg !7
  %228 = getelementptr inbounds i8, ptr %123, i32 76, !dbg !7
  %229 = getelementptr inbounds i8, ptr %123, i32 80, !dbg !7
  %230 = getelementptr inbounds i8, ptr %123, i32 84, !dbg !7
  %231 = getelementptr inbounds i8, ptr %123, i32 88, !dbg !7
  %232 = getelementptr inbounds i8, ptr %123, i32 92, !dbg !7
  %233 = getelementptr inbounds i8, ptr %123, i32 96, !dbg !7
  %234 = getelementptr inbounds i8, ptr %123, i32 100, !dbg !7
  %235 = getelementptr inbounds i8, ptr %123, i32 104, !dbg !7
  %236 = getelementptr inbounds i8, ptr %123, i32 108, !dbg !7
  %237 = getelementptr inbounds i8, ptr %123, i32 112, !dbg !7
  %238 = getelementptr inbounds i8, ptr %123, i32 116, !dbg !7
  %239 = getelementptr inbounds i8, ptr %123, i32 120, !dbg !7
  %240 = getelementptr inbounds i8, ptr %123, i32 124, !dbg !7
  %241 = getelementptr inbounds i8, ptr %123, i32 128, !dbg !7
  %242 = getelementptr inbounds i8, ptr %123, i32 132, !dbg !7
  %243 = getelementptr inbounds i8, ptr %123, i32 136, !dbg !7
  %244 = getelementptr inbounds i8, ptr %123, i32 140, !dbg !7
  %245 = getelementptr inbounds i8, ptr %123, i32 144, !dbg !7
  %246 = getelementptr inbounds i8, ptr %123, i32 148, !dbg !7
  %247 = getelementptr inbounds i8, ptr %123, i32 152, !dbg !7
  %248 = getelementptr inbounds i8, ptr %123, i32 156, !dbg !7
  %249 = getelementptr inbounds i8, ptr %123, i32 160, !dbg !7
  %250 = getelementptr inbounds i8, ptr %123, i32 164, !dbg !7
  %251 = getelementptr inbounds i8, ptr %123, i32 168, !dbg !7
  %252 = getelementptr inbounds i8, ptr %123, i32 172, !dbg !7
  %253 = getelementptr inbounds i8, ptr %123, i32 176, !dbg !7
  %254 = getelementptr inbounds i8, ptr %123, i32 180, !dbg !7
  %255 = getelementptr inbounds i8, ptr %123, i32 184, !dbg !7
  %256 = getelementptr inbounds i8, ptr %123, i32 188, !dbg !7
  %257 = getelementptr inbounds i8, ptr %123, i32 192, !dbg !7
  %258 = getelementptr inbounds i8, ptr %123, i32 196, !dbg !7
  %259 = getelementptr inbounds i8, ptr %123, i32 200, !dbg !7
  %260 = getelementptr inbounds i8, ptr %123, i32 204, !dbg !7
  %261 = getelementptr inbounds i8, ptr %123, i32 208, !dbg !7
  %262 = getelementptr inbounds i8, ptr %123, i32 212, !dbg !7
  %263 = getelementptr inbounds i8, ptr %123, i32 216, !dbg !7
  %264 = getelementptr inbounds i8, ptr %123, i32 220, !dbg !7
  %265 = getelementptr inbounds i8, ptr %123, i32 224, !dbg !7
  %266 = getelementptr inbounds i8, ptr %123, i32 228, !dbg !7
  %267 = getelementptr inbounds i8, ptr %123, i32 232, !dbg !7
  %268 = getelementptr inbounds i8, ptr %123, i32 236, !dbg !7
  %269 = getelementptr inbounds i8, ptr %123, i32 240, !dbg !7
  %270 = getelementptr inbounds i8, ptr %123, i32 244, !dbg !7
  %271 = getelementptr inbounds i8, ptr %123, i32 248, !dbg !7
  %272 = getelementptr inbounds i8, ptr %123, i32 252, !dbg !7
  %273 = getelementptr inbounds i8, ptr %123, i32 256, !dbg !7
  %274 = getelementptr inbounds i8, ptr %123, i32 260, !dbg !7
  %275 = getelementptr inbounds i8, ptr %123, i32 264, !dbg !7
  %276 = getelementptr inbounds i8, ptr %123, i32 268, !dbg !7
  %277 = getelementptr inbounds i8, ptr %123, i32 272, !dbg !7
  %278 = getelementptr inbounds i8, ptr %123, i32 276, !dbg !7
  %279 = getelementptr inbounds i8, ptr %123, i32 280, !dbg !7
  %280 = getelementptr inbounds i8, ptr %123, i32 284, !dbg !7
  %281 = getelementptr inbounds i8, ptr %123, i32 288, !dbg !7
  %282 = getelementptr inbounds i8, ptr %123, i32 292, !dbg !7
  %283 = getelementptr inbounds i8, ptr %123, i32 296, !dbg !7
  %284 = getelementptr inbounds i8, ptr %123, i32 300, !dbg !7
  %285 = getelementptr inbounds i8, ptr %123, i32 304, !dbg !7
  %286 = getelementptr inbounds i8, ptr %123, i32 308, !dbg !7
  %287 = getelementptr inbounds i8, ptr %123, i32 312, !dbg !7
  %288 = getelementptr inbounds i8, ptr %123, i32 316, !dbg !7
  %289 = getelementptr inbounds i8, ptr %123, i32 320, !dbg !7
  %290 = getelementptr inbounds i8, ptr %123, i32 324, !dbg !7
  %291 = getelementptr inbounds i8, ptr %123, i32 328, !dbg !7
  %292 = getelementptr inbounds i8, ptr %123, i32 332, !dbg !7
  %293 = getelementptr inbounds i8, ptr %123, i32 336, !dbg !7
  %294 = getelementptr inbounds i8, ptr %123, i32 340, !dbg !7
  %295 = getelementptr inbounds i8, ptr %123, i32 344, !dbg !7
  %296 = getelementptr inbounds i8, ptr %123, i32 348, !dbg !7
  %297 = getelementptr inbounds i8, ptr %123, i32 352, !dbg !7
  %298 = getelementptr inbounds i8, ptr %123, i32 356, !dbg !7
  %299 = getelementptr inbounds i8, ptr %123, i32 360, !dbg !7
  %300 = getelementptr inbounds i8, ptr %123, i32 364, !dbg !7
  %301 = getelementptr inbounds i8, ptr %123, i32 368, !dbg !7
  %302 = getelementptr inbounds i8, ptr %123, i32 372, !dbg !7
  %303 = getelementptr inbounds i8, ptr %123, i32 376, !dbg !7
  %304 = getelementptr inbounds i8, ptr %123, i32 380, !dbg !7
  %305 = getelementptr inbounds i8, ptr %123, i32 384, !dbg !7
  %306 = getelementptr inbounds i8, ptr %123, i32 388, !dbg !7
  %307 = getelementptr inbounds i8, ptr %123, i32 392, !dbg !7
  %308 = getelementptr inbounds i8, ptr %123, i32 396, !dbg !7
  %309 = getelementptr inbounds i8, ptr %123, i32 400, !dbg !7
  %310 = getelementptr inbounds i8, ptr %123, i32 404, !dbg !7
  %311 = getelementptr inbounds i8, ptr %123, i32 408, !dbg !7
  %312 = getelementptr inbounds i8, ptr %123, i32 412, !dbg !7
  %313 = getelementptr inbounds i8, ptr %123, i32 416, !dbg !7
  %314 = getelementptr inbounds i8, ptr %123, i32 420, !dbg !7
  %315 = getelementptr inbounds i8, ptr %123, i32 424, !dbg !7
  %316 = getelementptr inbounds i8, ptr %123, i32 428, !dbg !7
  %317 = getelementptr inbounds i8, ptr %123, i32 432, !dbg !7
  %318 = getelementptr inbounds i8, ptr %123, i32 436, !dbg !7
  %319 = getelementptr inbounds i8, ptr %123, i32 440, !dbg !7
  %320 = getelementptr inbounds i8, ptr %123, i32 444, !dbg !7
  %321 = getelementptr inbounds i8, ptr %123, i32 448, !dbg !7
  %322 = getelementptr inbounds i8, ptr %123, i32 452, !dbg !7
  %323 = getelementptr inbounds i8, ptr %123, i32 456, !dbg !7
  %324 = getelementptr inbounds i8, ptr %123, i32 460, !dbg !7
  %325 = getelementptr inbounds i8, ptr %123, i32 464, !dbg !7
  %326 = getelementptr inbounds i8, ptr %123, i32 468, !dbg !7
  %327 = getelementptr inbounds i8, ptr %123, i32 472, !dbg !7
  %328 = getelementptr inbounds i8, ptr %123, i32 476, !dbg !7
  %329 = getelementptr inbounds i8, ptr %123, i32 480, !dbg !7
  %330 = getelementptr inbounds i8, ptr %123, i32 484, !dbg !7
  %331 = getelementptr inbounds i8, ptr %123, i32 488, !dbg !7
  %332 = getelementptr inbounds i8, ptr %123, i32 492, !dbg !7
  %333 = getelementptr inbounds i8, ptr %123, i32 496, !dbg !7
  %334 = getelementptr inbounds i8, ptr %123, i32 500, !dbg !7
  %335 = getelementptr inbounds i8, ptr %123, i32 504, !dbg !7
  %336 = getelementptr inbounds i8, ptr %123, i32 508, !dbg !7
  %337 = load float, ptr %122, align 4, !dbg !8
  %338 = select i1 %29, float %337, float -7.000000e+00, !dbg !8
  %339 = load float, ptr %126, align 4, !dbg !8
  %340 = select i1 %30, float %339, float -7.000000e+00, !dbg !8
  %341 = load float, ptr %127, align 4, !dbg !8
  %342 = select i1 %31, float %341, float -7.000000e+00, !dbg !8
  %343 = load float, ptr %128, align 4, !dbg !8
  %344 = select i1 %32, float %343, float -7.000000e+00, !dbg !8
  %345 = load float, ptr %129, align 4, !dbg !8
  %346 = select i1 %33, float %345, float -7.000000e+00, !dbg !8
  %347 = load float, ptr %130, align 4, !dbg !8
  %348 = select i1 %34, float %347, float -7.000000e+00, !dbg !8
  %349 = load float, ptr %131, align 4, !dbg !8
  %350 = select i1 %35, float %349, float -7.000000e+00, !dbg !8
  %351 = load float, ptr %132, align 4, !dbg !8
  %352 = select i1 %36, float %351, float -7.000000e+00, !dbg !8
  %353 = load float, ptr %133, align 4, !dbg !8
  %354 = select i1 %37, float %353, float -7.000000e+00, !dbg !8
  %355 = load float, ptr %134, align 4, !dbg !8
  %356 = select i1 %38, float %355, float -7.000000e+00, !dbg !8
  %357 = load float, ptr %135, align 4, !dbg !8
  %358 = select i1 %39, float %357, float -7.000000e+00, !dbg !8
  %359 = load float, ptr %136, align 4, !dbg !8
  %360 = select i1 %40, float %359, float -7.000000e+00, !dbg !8
  %361 = load float, ptr %137, align 4, !dbg !8
  %362 = select i1 %41, float %361, float -7.000000e+00, !dbg !8
  %363 = load float, ptr %138, align 4, !dbg !8
  %364 = select i1 %42, float %363, float -7.000000e+00, !dbg !8
  %365 = load float, ptr %139, align 4, !dbg !8
  %366 = select i1 %43, float %365, float -7.000000e+00, !dbg !8
  %367 = load float, ptr %140, align 4, !dbg !8
  %368 = select i1 %44, float %367, float -7.000000e+00, !dbg !8
  %369 = load float, ptr %141, align 4, !dbg !8
  %370 = select i1 %45, float %369, float -7.000000e+00, !dbg !8
  %371 = load float, ptr %142, align 4, !dbg !8
  %372 = select i1 %46, float %371, float -7.000000e+00, !dbg !8
  %373 = load float, ptr %143, align 4, !dbg !8
  %374 = select i1 %47, float %373, float -7.000000e+00, !dbg !8
  %375 = load float, ptr %144, align 4, !dbg !8
  %376 = select i1 %48, float %375, float -7.000000e+00, !dbg !8
  %377 = load float, ptr %145, align 4, !dbg !8
  %378 = select i1 %49, float %377, float -7.000000e+00, !dbg !8
  %379 = load float, ptr %146, align 4, !dbg !8
  %380 = select i1 %50, float %379, float -7.000000e+00, !dbg !8
  %381 = load float, ptr %147, align 4, !dbg !8
  %382 = select i1 %51, float %381, float -7.000000e+00, !dbg !8
  %383 = load float, ptr %148, align 4, !dbg !8
  %384 = select i1 %52, float %383, float -7.000000e+00, !dbg !8
  %385 = load float, ptr %149, align 4, !dbg !8
  %386 = select i1 %53, float %385, float -7.000000e+00, !dbg !8
  %387 = load float, ptr %150, align 4, !dbg !8
  %388 = select i1 %54, float %387, float -7.000000e+00, !dbg !8
  %389 = load float, ptr %151, align 4, !dbg !8
  %390 = select i1 %55, float %389, float -7.000000e+00, !dbg !8
  %391 = load float, ptr %152, align 4, !dbg !8
  %392 = select i1 %56, float %391, float -7.000000e+00, !dbg !8
  %393 = load float, ptr %153, align 4, !dbg !8
  %394 = select i1 %57, float %393, float -7.000000e+00, !dbg !8
  %395 = load float, ptr %154, align 4, !dbg !8
  %396 = select i1 %58, float %395, float -7.000000e+00, !dbg !8
  %397 = load float, ptr %155, align 4, !dbg !8
  %398 = select i1 %59, float %397, float -7.000000e+00, !dbg !8
  %399 = load float, ptr %156, align 4, !dbg !8
  %400 = select i1 %60, float %399, float -7.000000e+00, !dbg !8
  %401 = load float, ptr %157, align 4, !dbg !8
  %402 = select i1 %61, float %401, float -7.000000e+00, !dbg !8
  %403 = load float, ptr %158, align 4, !dbg !8
  %404 = select i1 %62, float %403, float -7.000000e+00, !dbg !8
  %405 = load float, ptr %159, align 4, !dbg !8
  %406 = select i1 %63, float %405, float -7.000000e+00, !dbg !8
  %407 = load float, ptr %160, align 4, !dbg !8
  %408 = select i1 %64, float %407, float -7.000000e+00, !dbg !8
  %409 = load float, ptr %161, align 4, !dbg !8
  %410 = select i1 %65, float %409, float -7.000000e+00, !dbg !8
  %411 = load float, ptr %162, align 4, !dbg !8
  %412 = select i1 %66, float %411, float -7.000000e+00, !dbg !8
  %413 = load float, ptr %163, align 4, !dbg !8
  %414 = select i1 %67, float %413, float -7.000000e+00, !dbg !8
  %415 = load float, ptr %164, align 4, !dbg !8
  %416 = select i1 %68, float %415, float -7.000000e+00, !dbg !8
  %417 = load float, ptr %165, align 4, !dbg !8
  %418 = select i1 %69, float %417, float -7.000000e+00, !dbg !8
  %419 = load float, ptr %166, align 4, !dbg !8
  %420 = select i1 %70, float %419, float -7.000000e+00, !dbg !8
  %421 = load float, ptr %167, align 4, !dbg !8
  %422 = select i1 %71, float %421, float -7.000000e+00, !dbg !8
  %423 = load float, ptr %168, align 4, !dbg !8
  %424 = select i1 %72, float %423, float -7.000000e+00, !dbg !8
  %425 = load float, ptr %169, align 4, !dbg !8
  %426 = select i1 %73, float %425, float -7.000000e+00, !dbg !8
  %427 = load float, ptr %170, align 4, !dbg !8
  %428 = select i1 %74, float %427, float -7.000000e+00, !dbg !8
  %429 = load float, ptr %171, align 4, !dbg !8
  %430 = select i1 %75, float %429, float -7.000000e+00, !dbg !8
  %431 = load float, ptr %172, align 4, !dbg !8
  %432 = select i1 %76, float %431, float -7.000000e+00, !dbg !8
  %433 = load float, ptr %173, align 4, !dbg !8
  %434 = select i1 %77, float %433, float -7.000000e+00, !dbg !8
  %435 = load float, ptr %174, align 4, !dbg !8
  %436 = select i1 %78, float %435, float -7.000000e+00, !dbg !8
  %437 = load float, ptr %175, align 4, !dbg !8
  %438 = select i1 %79, float %437, float -7.000000e+00, !dbg !8
  %439 = load float, ptr %176, align 4, !dbg !8
  %440 = select i1 %80, float %439, float -7.000000e+00, !dbg !8
  %441 = load float, ptr %177, align 4, !dbg !8
  %442 = select i1 %81, float %441, float -7.000000e+00, !dbg !8
  %443 = load float, ptr %178, align 4, !dbg !8
  %444 = select i1 %82, float %443, float -7.000000e+00, !dbg !8
  %445 = load float, ptr %179, align 4, !dbg !8
  %446 = select i1 %83, float %445, float -7.000000e+00, !dbg !8
  %447 = load float, ptr %180, align 4, !dbg !8
  %448 = select i1 %84, float %447, float -7.000000e+00, !dbg !8
  %449 = load float, ptr %181, align 4, !dbg !8
  %450 = select i1 %85, float %449, float -7.000000e+00, !dbg !8
  %451 = load float, ptr %182, align 4, !dbg !8
  %452 = select i1 %86, float %451, float -7.000000e+00, !dbg !8
  %453 = load float, ptr %183, align 4, !dbg !8
  %454 = select i1 %87, float %453, float -7.000000e+00, !dbg !8
  %455 = load float, ptr %184, align 4, !dbg !8
  %456 = select i1 %88, float %455, float -7.000000e+00, !dbg !8
  %457 = load float, ptr %185, align 4, !dbg !8
  %458 = select i1 %89, float %457, float -7.000000e+00, !dbg !8
  %459 = load float, ptr %186, align 4, !dbg !8
  %460 = select i1 %90, float %459, float -7.000000e+00, !dbg !8
  %461 = load float, ptr %187, align 4, !dbg !8
  %462 = select i1 %91, float %461, float -7.000000e+00, !dbg !8
  %463 = load float, ptr %188, align 4, !dbg !8
  %464 = select i1 %92, float %463, float -7.000000e+00, !dbg !8
  %465 = load float, ptr %189, align 4, !dbg !8
  %466 = select i1 %93, float %465, float -7.000000e+00, !dbg !8
  %467 = load float, ptr %190, align 4, !dbg !8
  %468 = select i1 %94, float %467, float -7.000000e+00, !dbg !8
  %469 = load float, ptr %191, align 4, !dbg !8
  %470 = select i1 %95, float %469, float -7.000000e+00, !dbg !8
  %471 = load float, ptr %192, align 4, !dbg !8
  %472 = select i1 %96, float %471, float -7.000000e+00, !dbg !8
  %473 = load float, ptr %193, align 4, !dbg !8
  %474 = select i1 %97, float %473, float -7.000000e+00, !dbg !8
  %475 = load float, ptr %194, align 4, !dbg !8
  %476 = select i1 %98, float %475, float -7.000000e+00, !dbg !8
  %477 = load float, ptr %195, align 4, !dbg !8
  %478 = select i1 %99, float %477, float -7.000000e+00, !dbg !8
  %479 = load float, ptr %196, align 4, !dbg !8
  %480 = select i1 %100, float %479, float -7.000000e+00, !dbg !8
  %481 = load float, ptr %197, align 4, !dbg !8
  %482 = select i1 %101, float %481, float -7.000000e+00, !dbg !8
  %483 = load float, ptr %198, align 4, !dbg !8
  %484 = select i1 %102, float %483, float -7.000000e+00, !dbg !8
  %485 = load float, ptr %199, align 4, !dbg !8
  %486 = select i1 %103, float %485, float -7.000000e+00, !dbg !8
  %487 = load float, ptr %200, align 4, !dbg !8
  %488 = select i1 %104, float %487, float -7.000000e+00, !dbg !8
  %489 = load float, ptr %201, align 4, !dbg !8
  %490 = select i1 %105, float %489, float -7.000000e+00, !dbg !8
  %491 = load float, ptr %202, align 4, !dbg !8
  %492 = select i1 %106, float %491, float -7.000000e+00, !dbg !8
  %493 = load float, ptr %203, align 4, !dbg !8
  %494 = select i1 %107, float %493, float -7.000000e+00, !dbg !8
  %495 = load float, ptr %204, align 4, !dbg !8
  %496 = select i1 %108, float %495, float -7.000000e+00, !dbg !8
  %497 = load float, ptr %205, align 4, !dbg !8
  %498 = select i1 %109, float %497, float -7.000000e+00, !dbg !8
  %499 = load float, ptr %206, align 4, !dbg !8
  %500 = select i1 %110, float %499, float -7.000000e+00, !dbg !8
  %501 = load float, ptr %207, align 4, !dbg !8
  %502 = select i1 %111, float %501, float -7.000000e+00, !dbg !8
  %503 = load float, ptr %208, align 4, !dbg !8
  %504 = select i1 %112, float %503, float -7.000000e+00, !dbg !8
  %505 = load float, ptr %209, align 4, !dbg !8
  %506 = select i1 %113, float %505, float -7.000000e+00, !dbg !8
  store float %338, ptr %123, align 4, !dbg !9
  store float -7.000000e+00, ptr %210, align 4, !dbg !9
  store float %340, ptr %211, align 4, !dbg !9
  store float %342, ptr %212, align 4, !dbg !9
  store float -7.000000e+00, ptr %213, align 4, !dbg !9
  store float %344, ptr %214, align 4, !dbg !9
  store float %346, ptr %215, align 4, !dbg !9
  store float -7.000000e+00, ptr %216, align 4, !dbg !9
  store float %348, ptr %217, align 4, !dbg !9
  store float %350, ptr %218, align 4, !dbg !9
  store float -7.000000e+00, ptr %219, align 4, !dbg !9
  store float %352, ptr %220, align 4, !dbg !9
  store float %354, ptr %221, align 4, !dbg !9
  store float -7.000000e+00, ptr %222, align 4, !dbg !9
  store float %356, ptr %223, align 4, !dbg !9
  store float %358, ptr %224, align 4, !dbg !9
  store float -7.000000e+00, ptr %225, align 4, !dbg !9
  store float %360, ptr %226, align 4, !dbg !9
  store float %362, ptr %227, align 4, !dbg !9
  store float -7.000000e+00, ptr %228, align 4, !dbg !9
  store float %364, ptr %229, align 4, !dbg !9
  store float %366, ptr %230, align 4, !dbg !9
  store float -7.000000e+00, ptr %231, align 4, !dbg !9
  store float %368, ptr %232, align 4, !dbg !9
  store float %370, ptr %233, align 4, !dbg !9
  store float -7.000000e+00, ptr %234, align 4, !dbg !9
  store float %372, ptr %235, align 4, !dbg !9
  store float %374, ptr %236, align 4, !dbg !9
  store float -7.000000e+00, ptr %237, align 4, !dbg !9
  store float %376, ptr %238, align 4, !dbg !9
  store float %378, ptr %239, align 4, !dbg !9
  store float -7.000000e+00, ptr %240, align 4, !dbg !9
  store float %380, ptr %241, align 4, !dbg !9
  store float %382, ptr %242, align 4, !dbg !9
  store float -7.000000e+00, ptr %243, align 4, !dbg !9
  store float %384, ptr %244, align 4, !dbg !9
  store float %386, ptr %245, align 4, !dbg !9
  store float -7.000000e+00, ptr %246, align 4, !dbg !9
  store float %388, ptr %247, align 4, !dbg !9
  store float %390, ptr %248, align 4, !dbg !9
  store float -7.000000e+00, ptr %249, align 4, !dbg !9
  store float %392, ptr %250, align 4, !dbg !9
  store float %394, ptr %251, align 4, !dbg !9
  store float -7.000000e+00, ptr %252, align 4, !dbg !9
  store float %396, ptr %253, align 4, !dbg !9
  store float %398, ptr %254, align 4, !dbg !9
  store float -7.000000e+00, ptr %255, align 4, !dbg !9
  store float %400, ptr %256, align 4, !dbg !9
  store float %402, ptr %257, align 4, !dbg !9
  store float -7.000000e+00, ptr %258, align 4, !dbg !9
  store float %404, ptr %259, align 4, !dbg !9
  store float %406, ptr %260, align 4, !dbg !9
  store float -7.000000e+00, ptr %261, align 4, !dbg !9
  store float %408, ptr %262, align 4, !dbg !9
  store float %410, ptr %263, align 4, !dbg !9
  store float -7.000000e+00, ptr %264, align 4, !dbg !9
  store float %412, ptr %265, align 4, !dbg !9
  store float %414, ptr %266, align 4, !dbg !9
  store float -7.000000e+00, ptr %267, align 4, !dbg !9
  store float %416, ptr %268, align 4, !dbg !9
  store float %418, ptr %269, align 4, !dbg !9
  store float -7.000000e+00, ptr %270, align 4, !dbg !9
  store float %420, ptr %271, align 4, !dbg !9
  store float %422, ptr %272, align 4, !dbg !9
  store float -7.000000e+00, ptr %273, align 4, !dbg !9
  store float %424, ptr %274, align 4, !dbg !9
  store float %426, ptr %275, align 4, !dbg !9
  store float -7.000000e+00, ptr %276, align 4, !dbg !9
  store float %428, ptr %277, align 4, !dbg !9
  store float %430, ptr %278, align 4, !dbg !9
  store float -7.000000e+00, ptr %279, align 4, !dbg !9
  store float %432, ptr %280, align 4, !dbg !9
  store float %434, ptr %281, align 4, !dbg !9
  store float -7.000000e+00, ptr %282, align 4, !dbg !9
  store float %436, ptr %283, align 4, !dbg !9
  store float %438, ptr %284, align 4, !dbg !9
  store float -7.000000e+00, ptr %285, align 4, !dbg !9
  store float %440, ptr %286, align 4, !dbg !9
  store float %442, ptr %287, align 4, !dbg !9
  store float -7.000000e+00, ptr %288, align 4, !dbg !9
  store float %444, ptr %289, align 4, !dbg !9
  store float %446, ptr %290, align 4, !dbg !9
  store float -7.000000e+00, ptr %291, align 4, !dbg !9
  store float %448, ptr %292, align 4, !dbg !9
  store float %450, ptr %293, align 4, !dbg !9
  store float -7.000000e+00, ptr %294, align 4, !dbg !9
  store float %452, ptr %295, align 4, !dbg !9
  store float %454, ptr %296, align 4, !dbg !9
  store float -7.000000e+00, ptr %297, align 4, !dbg !9
  store float %456, ptr %298, align 4, !dbg !9
  store float %458, ptr %299, align 4, !dbg !9
  store float -7.000000e+00, ptr %300, align 4, !dbg !9
  store float %460, ptr %301, align 4, !dbg !9
  store float %462, ptr %302, align 4, !dbg !9
  store float -7.000000e+00, ptr %303, align 4, !dbg !9
  store float %464, ptr %304, align 4, !dbg !9
  store float %466, ptr %305, align 4, !dbg !9
  store float -7.000000e+00, ptr %306, align 4, !dbg !9
  store float %468, ptr %307, align 4, !dbg !9
  store float %470, ptr %308, align 4, !dbg !9
  store float -7.000000e+00, ptr %309, align 4, !dbg !9
  store float %472, ptr %310, align 4, !dbg !9
  store float %474, ptr %311, align 4, !dbg !9
  store float -7.000000e+00, ptr %312, align 4, !dbg !9
  store float %476, ptr %313, align 4, !dbg !9
  store float %478, ptr %314, align 4, !dbg !9
  store float -7.000000e+00, ptr %315, align 4, !dbg !9
  store float %480, ptr %316, align 4, !dbg !9
  store float %482, ptr %317, align 4, !dbg !9
  store float -7.000000e+00, ptr %318, align 4, !dbg !9
  store float %484, ptr %319, align 4, !dbg !9
  store float %486, ptr %320, align 4, !dbg !9
  store float -7.000000e+00, ptr %321, align 4, !dbg !9
  store float %488, ptr %322, align 4, !dbg !9
  store float %490, ptr %323, align 4, !dbg !9
  store float -7.000000e+00, ptr %324, align 4, !dbg !9
  store float %492, ptr %325, align 4, !dbg !9
  store float %494, ptr %326, align 4, !dbg !9
  store float -7.000000e+00, ptr %327, align 4, !dbg !9
  store float %496, ptr %328, align 4, !dbg !9
  store float %498, ptr %329, align 4, !dbg !9
  store float -7.000000e+00, ptr %330, align 4, !dbg !9
  store float %500, ptr %331, align 4, !dbg !9
  store float %502, ptr %332, align 4, !dbg !9
  store float -7.000000e+00, ptr %333, align 4, !dbg !9
  store float %504, ptr %334, align 4, !dbg !9
  store float %506, ptr %335, align 4, !dbg !9
  store float -7.000000e+00, ptr %336, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %508, label %507, !dbg !7

507:                                              ; preds = %125
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %119, ptr nonnull %123, i32 0, i32 %116), !dbg !7
  br label %508, !dbg !7

508:                                              ; preds = %507, %125
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %509 = add i32 %121, %16
  %510 = icmp slt i32 %509, %18
  br i1 %510, label %120, label %._crit_edge

._crit_edge:                                      ; preds = %508, %14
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
