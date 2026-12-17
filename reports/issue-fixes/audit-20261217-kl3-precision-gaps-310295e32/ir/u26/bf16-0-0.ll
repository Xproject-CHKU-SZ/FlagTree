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

163:                                              ; preds = %.lr.ph, %808
  %164 = phi i32 [ %15, %.lr.ph ], [ %809, %808 ]
  %165 = alloca [128 x bfloat], align 2, !dbg !7
  %166 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %168, label %167, !dbg !7

167:                                              ; preds = %163
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %165, ptr addrspace(1) %28, i32 0, i32 %25), !dbg !7
  br label %168, !dbg !7

168:                                              ; preds = %167, %163
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %169 = getelementptr inbounds i8, ptr %165, i32 2, !dbg !7
  %170 = getelementptr inbounds i8, ptr %165, i32 4, !dbg !7
  %171 = getelementptr inbounds i8, ptr %165, i32 6, !dbg !7
  %172 = getelementptr inbounds i8, ptr %165, i32 8, !dbg !7
  %173 = getelementptr inbounds i8, ptr %165, i32 10, !dbg !7
  %174 = getelementptr inbounds i8, ptr %165, i32 12, !dbg !7
  %175 = getelementptr inbounds i8, ptr %165, i32 14, !dbg !7
  %176 = getelementptr inbounds i8, ptr %165, i32 16, !dbg !7
  %177 = getelementptr inbounds i8, ptr %165, i32 18, !dbg !7
  %178 = getelementptr inbounds i8, ptr %165, i32 20, !dbg !7
  %179 = getelementptr inbounds i8, ptr %165, i32 22, !dbg !7
  %180 = getelementptr inbounds i8, ptr %165, i32 24, !dbg !7
  %181 = getelementptr inbounds i8, ptr %165, i32 26, !dbg !7
  %182 = getelementptr inbounds i8, ptr %165, i32 28, !dbg !7
  %183 = getelementptr inbounds i8, ptr %165, i32 30, !dbg !7
  %184 = getelementptr inbounds i8, ptr %165, i32 32, !dbg !7
  %185 = getelementptr inbounds i8, ptr %165, i32 34, !dbg !7
  %186 = getelementptr inbounds i8, ptr %165, i32 36, !dbg !7
  %187 = getelementptr inbounds i8, ptr %165, i32 38, !dbg !7
  %188 = getelementptr inbounds i8, ptr %165, i32 40, !dbg !7
  %189 = getelementptr inbounds i8, ptr %165, i32 42, !dbg !7
  %190 = getelementptr inbounds i8, ptr %165, i32 44, !dbg !7
  %191 = getelementptr inbounds i8, ptr %165, i32 46, !dbg !7
  %192 = getelementptr inbounds i8, ptr %165, i32 48, !dbg !7
  %193 = getelementptr inbounds i8, ptr %165, i32 50, !dbg !7
  %194 = getelementptr inbounds i8, ptr %165, i32 52, !dbg !7
  %195 = getelementptr inbounds i8, ptr %165, i32 54, !dbg !7
  %196 = getelementptr inbounds i8, ptr %165, i32 56, !dbg !7
  %197 = getelementptr inbounds i8, ptr %165, i32 58, !dbg !7
  %198 = getelementptr inbounds i8, ptr %165, i32 60, !dbg !7
  %199 = getelementptr inbounds i8, ptr %165, i32 62, !dbg !7
  %200 = getelementptr inbounds i8, ptr %165, i32 64, !dbg !7
  %201 = getelementptr inbounds i8, ptr %165, i32 66, !dbg !7
  %202 = getelementptr inbounds i8, ptr %165, i32 68, !dbg !7
  %203 = getelementptr inbounds i8, ptr %165, i32 70, !dbg !7
  %204 = getelementptr inbounds i8, ptr %165, i32 72, !dbg !7
  %205 = getelementptr inbounds i8, ptr %165, i32 74, !dbg !7
  %206 = getelementptr inbounds i8, ptr %165, i32 76, !dbg !7
  %207 = getelementptr inbounds i8, ptr %165, i32 78, !dbg !7
  %208 = getelementptr inbounds i8, ptr %165, i32 80, !dbg !7
  %209 = getelementptr inbounds i8, ptr %165, i32 82, !dbg !7
  %210 = getelementptr inbounds i8, ptr %165, i32 84, !dbg !7
  %211 = getelementptr inbounds i8, ptr %165, i32 86, !dbg !7
  %212 = getelementptr inbounds i8, ptr %165, i32 88, !dbg !7
  %213 = getelementptr inbounds i8, ptr %165, i32 90, !dbg !7
  %214 = getelementptr inbounds i8, ptr %165, i32 92, !dbg !7
  %215 = getelementptr inbounds i8, ptr %165, i32 94, !dbg !7
  %216 = getelementptr inbounds i8, ptr %165, i32 96, !dbg !7
  %217 = getelementptr inbounds i8, ptr %165, i32 98, !dbg !7
  %218 = getelementptr inbounds i8, ptr %165, i32 100, !dbg !7
  %219 = getelementptr inbounds i8, ptr %165, i32 102, !dbg !7
  %220 = getelementptr inbounds i8, ptr %165, i32 104, !dbg !7
  %221 = getelementptr inbounds i8, ptr %165, i32 106, !dbg !7
  %222 = getelementptr inbounds i8, ptr %165, i32 108, !dbg !7
  %223 = getelementptr inbounds i8, ptr %165, i32 110, !dbg !7
  %224 = getelementptr inbounds i8, ptr %165, i32 112, !dbg !7
  %225 = getelementptr inbounds i8, ptr %165, i32 114, !dbg !7
  %226 = getelementptr inbounds i8, ptr %165, i32 116, !dbg !7
  %227 = getelementptr inbounds i8, ptr %165, i32 118, !dbg !7
  %228 = getelementptr inbounds i8, ptr %165, i32 120, !dbg !7
  %229 = getelementptr inbounds i8, ptr %165, i32 122, !dbg !7
  %230 = getelementptr inbounds i8, ptr %165, i32 124, !dbg !7
  %231 = getelementptr inbounds i8, ptr %165, i32 126, !dbg !7
  %232 = getelementptr inbounds i8, ptr %165, i32 128, !dbg !7
  %233 = getelementptr inbounds i8, ptr %165, i32 130, !dbg !7
  %234 = getelementptr inbounds i8, ptr %165, i32 132, !dbg !7
  %235 = getelementptr inbounds i8, ptr %165, i32 134, !dbg !7
  %236 = getelementptr inbounds i8, ptr %165, i32 136, !dbg !7
  %237 = getelementptr inbounds i8, ptr %165, i32 138, !dbg !7
  %238 = getelementptr inbounds i8, ptr %165, i32 140, !dbg !7
  %239 = getelementptr inbounds i8, ptr %165, i32 142, !dbg !7
  %240 = getelementptr inbounds i8, ptr %165, i32 144, !dbg !7
  %241 = getelementptr inbounds i8, ptr %165, i32 146, !dbg !7
  %242 = getelementptr inbounds i8, ptr %165, i32 148, !dbg !7
  %243 = getelementptr inbounds i8, ptr %165, i32 150, !dbg !7
  %244 = getelementptr inbounds i8, ptr %165, i32 152, !dbg !7
  %245 = getelementptr inbounds i8, ptr %165, i32 154, !dbg !7
  %246 = getelementptr inbounds i8, ptr %165, i32 156, !dbg !7
  %247 = getelementptr inbounds i8, ptr %165, i32 158, !dbg !7
  %248 = getelementptr inbounds i8, ptr %165, i32 160, !dbg !7
  %249 = getelementptr inbounds i8, ptr %165, i32 162, !dbg !7
  %250 = getelementptr inbounds i8, ptr %165, i32 164, !dbg !7
  %251 = getelementptr inbounds i8, ptr %165, i32 166, !dbg !7
  %252 = getelementptr inbounds i8, ptr %165, i32 168, !dbg !7
  %253 = getelementptr inbounds i8, ptr %165, i32 170, !dbg !7
  %254 = getelementptr inbounds i8, ptr %165, i32 172, !dbg !7
  %255 = getelementptr inbounds i8, ptr %165, i32 174, !dbg !7
  %256 = getelementptr inbounds i8, ptr %165, i32 176, !dbg !7
  %257 = getelementptr inbounds i8, ptr %165, i32 178, !dbg !7
  %258 = getelementptr inbounds i8, ptr %165, i32 180, !dbg !7
  %259 = getelementptr inbounds i8, ptr %165, i32 182, !dbg !7
  %260 = getelementptr inbounds i8, ptr %165, i32 184, !dbg !7
  %261 = getelementptr inbounds i8, ptr %165, i32 186, !dbg !7
  %262 = getelementptr inbounds i8, ptr %165, i32 188, !dbg !7
  %263 = getelementptr inbounds i8, ptr %165, i32 190, !dbg !7
  %264 = getelementptr inbounds i8, ptr %165, i32 192, !dbg !7
  %265 = getelementptr inbounds i8, ptr %165, i32 194, !dbg !7
  %266 = getelementptr inbounds i8, ptr %165, i32 196, !dbg !7
  %267 = getelementptr inbounds i8, ptr %165, i32 198, !dbg !7
  %268 = getelementptr inbounds i8, ptr %165, i32 200, !dbg !7
  %269 = getelementptr inbounds i8, ptr %165, i32 202, !dbg !7
  %270 = getelementptr inbounds i8, ptr %165, i32 204, !dbg !7
  %271 = getelementptr inbounds i8, ptr %165, i32 206, !dbg !7
  %272 = getelementptr inbounds i8, ptr %165, i32 208, !dbg !7
  %273 = getelementptr inbounds i8, ptr %165, i32 210, !dbg !7
  %274 = getelementptr inbounds i8, ptr %165, i32 212, !dbg !7
  %275 = getelementptr inbounds i8, ptr %165, i32 214, !dbg !7
  %276 = getelementptr inbounds i8, ptr %165, i32 216, !dbg !7
  %277 = getelementptr inbounds i8, ptr %165, i32 218, !dbg !7
  %278 = getelementptr inbounds i8, ptr %165, i32 220, !dbg !7
  %279 = getelementptr inbounds i8, ptr %165, i32 222, !dbg !7
  %280 = getelementptr inbounds i8, ptr %165, i32 224, !dbg !7
  %281 = getelementptr inbounds i8, ptr %165, i32 226, !dbg !7
  %282 = getelementptr inbounds i8, ptr %165, i32 228, !dbg !7
  %283 = getelementptr inbounds i8, ptr %165, i32 230, !dbg !7
  %284 = getelementptr inbounds i8, ptr %165, i32 232, !dbg !7
  %285 = getelementptr inbounds i8, ptr %165, i32 234, !dbg !7
  %286 = getelementptr inbounds i8, ptr %165, i32 236, !dbg !7
  %287 = getelementptr inbounds i8, ptr %165, i32 238, !dbg !7
  %288 = getelementptr inbounds i8, ptr %165, i32 240, !dbg !7
  %289 = getelementptr inbounds i8, ptr %165, i32 242, !dbg !7
  %290 = getelementptr inbounds i8, ptr %165, i32 244, !dbg !7
  %291 = getelementptr inbounds i8, ptr %165, i32 246, !dbg !7
  %292 = getelementptr inbounds i8, ptr %165, i32 248, !dbg !7
  %293 = getelementptr inbounds i8, ptr %165, i32 250, !dbg !7
  %294 = getelementptr inbounds i8, ptr %165, i32 252, !dbg !7
  %295 = getelementptr inbounds i8, ptr %165, i32 254, !dbg !7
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
  %423 = load bfloat, ptr %165, align 2, !dbg !8
  %424 = fpext bfloat %423 to float, !dbg !8
  %425 = select i1 %29, float %424, float -7.000000e+00, !dbg !8
  %426 = load bfloat, ptr %169, align 2, !dbg !8
  %427 = fpext bfloat %426 to float, !dbg !8
  %428 = select i1 %30, float %427, float -7.000000e+00, !dbg !8
  %429 = load bfloat, ptr %170, align 2, !dbg !8
  %430 = fpext bfloat %429 to float, !dbg !8
  %431 = select i1 %31, float %430, float -7.000000e+00, !dbg !8
  %432 = load bfloat, ptr %171, align 2, !dbg !8
  %433 = fpext bfloat %432 to float, !dbg !8
  %434 = select i1 %32, float %433, float -7.000000e+00, !dbg !8
  %435 = load bfloat, ptr %172, align 2, !dbg !8
  %436 = fpext bfloat %435 to float, !dbg !8
  %437 = select i1 %33, float %436, float -7.000000e+00, !dbg !8
  %438 = load bfloat, ptr %173, align 2, !dbg !8
  %439 = fpext bfloat %438 to float, !dbg !8
  %440 = select i1 %34, float %439, float -7.000000e+00, !dbg !8
  %441 = load bfloat, ptr %174, align 2, !dbg !8
  %442 = fpext bfloat %441 to float, !dbg !8
  %443 = select i1 %35, float %442, float -7.000000e+00, !dbg !8
  %444 = load bfloat, ptr %175, align 2, !dbg !8
  %445 = fpext bfloat %444 to float, !dbg !8
  %446 = select i1 %36, float %445, float -7.000000e+00, !dbg !8
  %447 = load bfloat, ptr %176, align 2, !dbg !8
  %448 = fpext bfloat %447 to float, !dbg !8
  %449 = select i1 %37, float %448, float -7.000000e+00, !dbg !8
  %450 = load bfloat, ptr %177, align 2, !dbg !8
  %451 = fpext bfloat %450 to float, !dbg !8
  %452 = select i1 %38, float %451, float -7.000000e+00, !dbg !8
  %453 = load bfloat, ptr %178, align 2, !dbg !8
  %454 = fpext bfloat %453 to float, !dbg !8
  %455 = select i1 %39, float %454, float -7.000000e+00, !dbg !8
  %456 = load bfloat, ptr %179, align 2, !dbg !8
  %457 = fpext bfloat %456 to float, !dbg !8
  %458 = select i1 %40, float %457, float -7.000000e+00, !dbg !8
  %459 = load bfloat, ptr %180, align 2, !dbg !8
  %460 = fpext bfloat %459 to float, !dbg !8
  %461 = select i1 %41, float %460, float -7.000000e+00, !dbg !8
  %462 = load bfloat, ptr %181, align 2, !dbg !8
  %463 = fpext bfloat %462 to float, !dbg !8
  %464 = select i1 %42, float %463, float -7.000000e+00, !dbg !8
  %465 = load bfloat, ptr %182, align 2, !dbg !8
  %466 = fpext bfloat %465 to float, !dbg !8
  %467 = select i1 %43, float %466, float -7.000000e+00, !dbg !8
  %468 = load bfloat, ptr %183, align 2, !dbg !8
  %469 = fpext bfloat %468 to float, !dbg !8
  %470 = select i1 %44, float %469, float -7.000000e+00, !dbg !8
  %471 = load bfloat, ptr %184, align 2, !dbg !8
  %472 = fpext bfloat %471 to float, !dbg !8
  %473 = select i1 %45, float %472, float -7.000000e+00, !dbg !8
  %474 = load bfloat, ptr %185, align 2, !dbg !8
  %475 = fpext bfloat %474 to float, !dbg !8
  %476 = select i1 %46, float %475, float -7.000000e+00, !dbg !8
  %477 = load bfloat, ptr %186, align 2, !dbg !8
  %478 = fpext bfloat %477 to float, !dbg !8
  %479 = select i1 %47, float %478, float -7.000000e+00, !dbg !8
  %480 = load bfloat, ptr %187, align 2, !dbg !8
  %481 = fpext bfloat %480 to float, !dbg !8
  %482 = select i1 %48, float %481, float -7.000000e+00, !dbg !8
  %483 = load bfloat, ptr %188, align 2, !dbg !8
  %484 = fpext bfloat %483 to float, !dbg !8
  %485 = select i1 %49, float %484, float -7.000000e+00, !dbg !8
  %486 = load bfloat, ptr %189, align 2, !dbg !8
  %487 = fpext bfloat %486 to float, !dbg !8
  %488 = select i1 %50, float %487, float -7.000000e+00, !dbg !8
  %489 = load bfloat, ptr %190, align 2, !dbg !8
  %490 = fpext bfloat %489 to float, !dbg !8
  %491 = select i1 %51, float %490, float -7.000000e+00, !dbg !8
  %492 = load bfloat, ptr %191, align 2, !dbg !8
  %493 = fpext bfloat %492 to float, !dbg !8
  %494 = select i1 %52, float %493, float -7.000000e+00, !dbg !8
  %495 = load bfloat, ptr %192, align 2, !dbg !8
  %496 = fpext bfloat %495 to float, !dbg !8
  %497 = select i1 %53, float %496, float -7.000000e+00, !dbg !8
  %498 = load bfloat, ptr %193, align 2, !dbg !8
  %499 = fpext bfloat %498 to float, !dbg !8
  %500 = select i1 %54, float %499, float -7.000000e+00, !dbg !8
  %501 = load bfloat, ptr %194, align 2, !dbg !8
  %502 = fpext bfloat %501 to float, !dbg !8
  %503 = select i1 %55, float %502, float -7.000000e+00, !dbg !8
  %504 = load bfloat, ptr %195, align 2, !dbg !8
  %505 = fpext bfloat %504 to float, !dbg !8
  %506 = select i1 %56, float %505, float -7.000000e+00, !dbg !8
  %507 = load bfloat, ptr %196, align 2, !dbg !8
  %508 = fpext bfloat %507 to float, !dbg !8
  %509 = select i1 %57, float %508, float -7.000000e+00, !dbg !8
  %510 = load bfloat, ptr %197, align 2, !dbg !8
  %511 = fpext bfloat %510 to float, !dbg !8
  %512 = select i1 %58, float %511, float -7.000000e+00, !dbg !8
  %513 = load bfloat, ptr %198, align 2, !dbg !8
  %514 = fpext bfloat %513 to float, !dbg !8
  %515 = select i1 %59, float %514, float -7.000000e+00, !dbg !8
  %516 = load bfloat, ptr %199, align 2, !dbg !8
  %517 = fpext bfloat %516 to float, !dbg !8
  %518 = select i1 %60, float %517, float -7.000000e+00, !dbg !8
  %519 = load bfloat, ptr %200, align 2, !dbg !8
  %520 = fpext bfloat %519 to float, !dbg !8
  %521 = select i1 %61, float %520, float -7.000000e+00, !dbg !8
  %522 = load bfloat, ptr %201, align 2, !dbg !8
  %523 = fpext bfloat %522 to float, !dbg !8
  %524 = select i1 %62, float %523, float -7.000000e+00, !dbg !8
  %525 = load bfloat, ptr %202, align 2, !dbg !8
  %526 = fpext bfloat %525 to float, !dbg !8
  %527 = select i1 %63, float %526, float -7.000000e+00, !dbg !8
  %528 = load bfloat, ptr %203, align 2, !dbg !8
  %529 = fpext bfloat %528 to float, !dbg !8
  %530 = select i1 %64, float %529, float -7.000000e+00, !dbg !8
  %531 = load bfloat, ptr %204, align 2, !dbg !8
  %532 = fpext bfloat %531 to float, !dbg !8
  %533 = select i1 %65, float %532, float -7.000000e+00, !dbg !8
  %534 = load bfloat, ptr %205, align 2, !dbg !8
  %535 = fpext bfloat %534 to float, !dbg !8
  %536 = select i1 %66, float %535, float -7.000000e+00, !dbg !8
  %537 = load bfloat, ptr %206, align 2, !dbg !8
  %538 = fpext bfloat %537 to float, !dbg !8
  %539 = select i1 %67, float %538, float -7.000000e+00, !dbg !8
  %540 = load bfloat, ptr %207, align 2, !dbg !8
  %541 = fpext bfloat %540 to float, !dbg !8
  %542 = select i1 %68, float %541, float -7.000000e+00, !dbg !8
  %543 = load bfloat, ptr %208, align 2, !dbg !8
  %544 = fpext bfloat %543 to float, !dbg !8
  %545 = select i1 %69, float %544, float -7.000000e+00, !dbg !8
  %546 = load bfloat, ptr %209, align 2, !dbg !8
  %547 = fpext bfloat %546 to float, !dbg !8
  %548 = select i1 %70, float %547, float -7.000000e+00, !dbg !8
  %549 = load bfloat, ptr %210, align 2, !dbg !8
  %550 = fpext bfloat %549 to float, !dbg !8
  %551 = select i1 %71, float %550, float -7.000000e+00, !dbg !8
  %552 = load bfloat, ptr %211, align 2, !dbg !8
  %553 = fpext bfloat %552 to float, !dbg !8
  %554 = select i1 %72, float %553, float -7.000000e+00, !dbg !8
  %555 = load bfloat, ptr %212, align 2, !dbg !8
  %556 = fpext bfloat %555 to float, !dbg !8
  %557 = select i1 %73, float %556, float -7.000000e+00, !dbg !8
  %558 = load bfloat, ptr %213, align 2, !dbg !8
  %559 = fpext bfloat %558 to float, !dbg !8
  %560 = select i1 %74, float %559, float -7.000000e+00, !dbg !8
  %561 = load bfloat, ptr %214, align 2, !dbg !8
  %562 = fpext bfloat %561 to float, !dbg !8
  %563 = select i1 %75, float %562, float -7.000000e+00, !dbg !8
  %564 = load bfloat, ptr %215, align 2, !dbg !8
  %565 = fpext bfloat %564 to float, !dbg !8
  %566 = select i1 %76, float %565, float -7.000000e+00, !dbg !8
  %567 = load bfloat, ptr %216, align 2, !dbg !8
  %568 = fpext bfloat %567 to float, !dbg !8
  %569 = select i1 %77, float %568, float -7.000000e+00, !dbg !8
  %570 = load bfloat, ptr %217, align 2, !dbg !8
  %571 = fpext bfloat %570 to float, !dbg !8
  %572 = select i1 %78, float %571, float -7.000000e+00, !dbg !8
  %573 = load bfloat, ptr %218, align 2, !dbg !8
  %574 = fpext bfloat %573 to float, !dbg !8
  %575 = select i1 %79, float %574, float -7.000000e+00, !dbg !8
  %576 = load bfloat, ptr %219, align 2, !dbg !8
  %577 = fpext bfloat %576 to float, !dbg !8
  %578 = select i1 %80, float %577, float -7.000000e+00, !dbg !8
  %579 = load bfloat, ptr %220, align 2, !dbg !8
  %580 = fpext bfloat %579 to float, !dbg !8
  %581 = select i1 %81, float %580, float -7.000000e+00, !dbg !8
  %582 = load bfloat, ptr %221, align 2, !dbg !8
  %583 = fpext bfloat %582 to float, !dbg !8
  %584 = select i1 %82, float %583, float -7.000000e+00, !dbg !8
  %585 = load bfloat, ptr %222, align 2, !dbg !8
  %586 = fpext bfloat %585 to float, !dbg !8
  %587 = select i1 %83, float %586, float -7.000000e+00, !dbg !8
  %588 = load bfloat, ptr %223, align 2, !dbg !8
  %589 = fpext bfloat %588 to float, !dbg !8
  %590 = select i1 %84, float %589, float -7.000000e+00, !dbg !8
  %591 = load bfloat, ptr %224, align 2, !dbg !8
  %592 = fpext bfloat %591 to float, !dbg !8
  %593 = select i1 %85, float %592, float -7.000000e+00, !dbg !8
  %594 = load bfloat, ptr %225, align 2, !dbg !8
  %595 = fpext bfloat %594 to float, !dbg !8
  %596 = select i1 %86, float %595, float -7.000000e+00, !dbg !8
  %597 = load bfloat, ptr %226, align 2, !dbg !8
  %598 = fpext bfloat %597 to float, !dbg !8
  %599 = select i1 %87, float %598, float -7.000000e+00, !dbg !8
  %600 = load bfloat, ptr %227, align 2, !dbg !8
  %601 = fpext bfloat %600 to float, !dbg !8
  %602 = select i1 %88, float %601, float -7.000000e+00, !dbg !8
  %603 = load bfloat, ptr %228, align 2, !dbg !8
  %604 = fpext bfloat %603 to float, !dbg !8
  %605 = select i1 %89, float %604, float -7.000000e+00, !dbg !8
  %606 = load bfloat, ptr %229, align 2, !dbg !8
  %607 = fpext bfloat %606 to float, !dbg !8
  %608 = select i1 %90, float %607, float -7.000000e+00, !dbg !8
  %609 = load bfloat, ptr %230, align 2, !dbg !8
  %610 = fpext bfloat %609 to float, !dbg !8
  %611 = select i1 %91, float %610, float -7.000000e+00, !dbg !8
  %612 = load bfloat, ptr %231, align 2, !dbg !8
  %613 = fpext bfloat %612 to float, !dbg !8
  %614 = select i1 %92, float %613, float -7.000000e+00, !dbg !8
  %615 = load bfloat, ptr %232, align 2, !dbg !8
  %616 = fpext bfloat %615 to float, !dbg !8
  %617 = select i1 %93, float %616, float -7.000000e+00, !dbg !8
  %618 = load bfloat, ptr %233, align 2, !dbg !8
  %619 = fpext bfloat %618 to float, !dbg !8
  %620 = select i1 %94, float %619, float -7.000000e+00, !dbg !8
  %621 = load bfloat, ptr %234, align 2, !dbg !8
  %622 = fpext bfloat %621 to float, !dbg !8
  %623 = select i1 %95, float %622, float -7.000000e+00, !dbg !8
  %624 = load bfloat, ptr %235, align 2, !dbg !8
  %625 = fpext bfloat %624 to float, !dbg !8
  %626 = select i1 %96, float %625, float -7.000000e+00, !dbg !8
  %627 = load bfloat, ptr %236, align 2, !dbg !8
  %628 = fpext bfloat %627 to float, !dbg !8
  %629 = select i1 %97, float %628, float -7.000000e+00, !dbg !8
  %630 = load bfloat, ptr %237, align 2, !dbg !8
  %631 = fpext bfloat %630 to float, !dbg !8
  %632 = select i1 %98, float %631, float -7.000000e+00, !dbg !8
  %633 = load bfloat, ptr %238, align 2, !dbg !8
  %634 = fpext bfloat %633 to float, !dbg !8
  %635 = select i1 %99, float %634, float -7.000000e+00, !dbg !8
  %636 = load bfloat, ptr %239, align 2, !dbg !8
  %637 = fpext bfloat %636 to float, !dbg !8
  %638 = select i1 %100, float %637, float -7.000000e+00, !dbg !8
  %639 = load bfloat, ptr %240, align 2, !dbg !8
  %640 = fpext bfloat %639 to float, !dbg !8
  %641 = select i1 %101, float %640, float -7.000000e+00, !dbg !8
  %642 = load bfloat, ptr %241, align 2, !dbg !8
  %643 = fpext bfloat %642 to float, !dbg !8
  %644 = select i1 %102, float %643, float -7.000000e+00, !dbg !8
  %645 = load bfloat, ptr %242, align 2, !dbg !8
  %646 = fpext bfloat %645 to float, !dbg !8
  %647 = select i1 %103, float %646, float -7.000000e+00, !dbg !8
  %648 = load bfloat, ptr %243, align 2, !dbg !8
  %649 = fpext bfloat %648 to float, !dbg !8
  %650 = select i1 %104, float %649, float -7.000000e+00, !dbg !8
  %651 = load bfloat, ptr %244, align 2, !dbg !8
  %652 = fpext bfloat %651 to float, !dbg !8
  %653 = select i1 %105, float %652, float -7.000000e+00, !dbg !8
  %654 = load bfloat, ptr %245, align 2, !dbg !8
  %655 = fpext bfloat %654 to float, !dbg !8
  %656 = select i1 %106, float %655, float -7.000000e+00, !dbg !8
  %657 = load bfloat, ptr %246, align 2, !dbg !8
  %658 = fpext bfloat %657 to float, !dbg !8
  %659 = select i1 %107, float %658, float -7.000000e+00, !dbg !8
  %660 = load bfloat, ptr %247, align 2, !dbg !8
  %661 = fpext bfloat %660 to float, !dbg !8
  %662 = select i1 %108, float %661, float -7.000000e+00, !dbg !8
  %663 = load bfloat, ptr %248, align 2, !dbg !8
  %664 = fpext bfloat %663 to float, !dbg !8
  %665 = select i1 %109, float %664, float -7.000000e+00, !dbg !8
  %666 = load bfloat, ptr %249, align 2, !dbg !8
  %667 = fpext bfloat %666 to float, !dbg !8
  %668 = select i1 %110, float %667, float -7.000000e+00, !dbg !8
  %669 = load bfloat, ptr %250, align 2, !dbg !8
  %670 = fpext bfloat %669 to float, !dbg !8
  %671 = select i1 %111, float %670, float -7.000000e+00, !dbg !8
  %672 = load bfloat, ptr %251, align 2, !dbg !8
  %673 = fpext bfloat %672 to float, !dbg !8
  %674 = select i1 %112, float %673, float -7.000000e+00, !dbg !8
  %675 = load bfloat, ptr %252, align 2, !dbg !8
  %676 = fpext bfloat %675 to float, !dbg !8
  %677 = select i1 %113, float %676, float -7.000000e+00, !dbg !8
  %678 = load bfloat, ptr %253, align 2, !dbg !8
  %679 = fpext bfloat %678 to float, !dbg !8
  %680 = select i1 %114, float %679, float -7.000000e+00, !dbg !8
  %681 = load bfloat, ptr %254, align 2, !dbg !8
  %682 = fpext bfloat %681 to float, !dbg !8
  %683 = select i1 %115, float %682, float -7.000000e+00, !dbg !8
  %684 = load bfloat, ptr %255, align 2, !dbg !8
  %685 = fpext bfloat %684 to float, !dbg !8
  %686 = select i1 %116, float %685, float -7.000000e+00, !dbg !8
  %687 = load bfloat, ptr %256, align 2, !dbg !8
  %688 = fpext bfloat %687 to float, !dbg !8
  %689 = select i1 %117, float %688, float -7.000000e+00, !dbg !8
  %690 = load bfloat, ptr %257, align 2, !dbg !8
  %691 = fpext bfloat %690 to float, !dbg !8
  %692 = select i1 %118, float %691, float -7.000000e+00, !dbg !8
  %693 = load bfloat, ptr %258, align 2, !dbg !8
  %694 = fpext bfloat %693 to float, !dbg !8
  %695 = select i1 %119, float %694, float -7.000000e+00, !dbg !8
  %696 = load bfloat, ptr %259, align 2, !dbg !8
  %697 = fpext bfloat %696 to float, !dbg !8
  %698 = select i1 %120, float %697, float -7.000000e+00, !dbg !8
  %699 = load bfloat, ptr %260, align 2, !dbg !8
  %700 = fpext bfloat %699 to float, !dbg !8
  %701 = select i1 %121, float %700, float -7.000000e+00, !dbg !8
  %702 = load bfloat, ptr %261, align 2, !dbg !8
  %703 = fpext bfloat %702 to float, !dbg !8
  %704 = select i1 %122, float %703, float -7.000000e+00, !dbg !8
  %705 = load bfloat, ptr %262, align 2, !dbg !8
  %706 = fpext bfloat %705 to float, !dbg !8
  %707 = select i1 %123, float %706, float -7.000000e+00, !dbg !8
  %708 = load bfloat, ptr %263, align 2, !dbg !8
  %709 = fpext bfloat %708 to float, !dbg !8
  %710 = select i1 %124, float %709, float -7.000000e+00, !dbg !8
  %711 = load bfloat, ptr %264, align 2, !dbg !8
  %712 = fpext bfloat %711 to float, !dbg !8
  %713 = select i1 %125, float %712, float -7.000000e+00, !dbg !8
  %714 = load bfloat, ptr %265, align 2, !dbg !8
  %715 = fpext bfloat %714 to float, !dbg !8
  %716 = select i1 %126, float %715, float -7.000000e+00, !dbg !8
  %717 = load bfloat, ptr %266, align 2, !dbg !8
  %718 = fpext bfloat %717 to float, !dbg !8
  %719 = select i1 %127, float %718, float -7.000000e+00, !dbg !8
  %720 = load bfloat, ptr %267, align 2, !dbg !8
  %721 = fpext bfloat %720 to float, !dbg !8
  %722 = select i1 %128, float %721, float -7.000000e+00, !dbg !8
  %723 = load bfloat, ptr %268, align 2, !dbg !8
  %724 = fpext bfloat %723 to float, !dbg !8
  %725 = select i1 %129, float %724, float -7.000000e+00, !dbg !8
  %726 = load bfloat, ptr %269, align 2, !dbg !8
  %727 = fpext bfloat %726 to float, !dbg !8
  %728 = select i1 %130, float %727, float -7.000000e+00, !dbg !8
  %729 = load bfloat, ptr %270, align 2, !dbg !8
  %730 = fpext bfloat %729 to float, !dbg !8
  %731 = select i1 %131, float %730, float -7.000000e+00, !dbg !8
  %732 = load bfloat, ptr %271, align 2, !dbg !8
  %733 = fpext bfloat %732 to float, !dbg !8
  %734 = select i1 %132, float %733, float -7.000000e+00, !dbg !8
  %735 = load bfloat, ptr %272, align 2, !dbg !8
  %736 = fpext bfloat %735 to float, !dbg !8
  %737 = select i1 %133, float %736, float -7.000000e+00, !dbg !8
  %738 = load bfloat, ptr %273, align 2, !dbg !8
  %739 = fpext bfloat %738 to float, !dbg !8
  %740 = select i1 %134, float %739, float -7.000000e+00, !dbg !8
  %741 = load bfloat, ptr %274, align 2, !dbg !8
  %742 = fpext bfloat %741 to float, !dbg !8
  %743 = select i1 %135, float %742, float -7.000000e+00, !dbg !8
  %744 = load bfloat, ptr %275, align 2, !dbg !8
  %745 = fpext bfloat %744 to float, !dbg !8
  %746 = select i1 %136, float %745, float -7.000000e+00, !dbg !8
  %747 = load bfloat, ptr %276, align 2, !dbg !8
  %748 = fpext bfloat %747 to float, !dbg !8
  %749 = select i1 %137, float %748, float -7.000000e+00, !dbg !8
  %750 = load bfloat, ptr %277, align 2, !dbg !8
  %751 = fpext bfloat %750 to float, !dbg !8
  %752 = select i1 %138, float %751, float -7.000000e+00, !dbg !8
  %753 = load bfloat, ptr %278, align 2, !dbg !8
  %754 = fpext bfloat %753 to float, !dbg !8
  %755 = select i1 %139, float %754, float -7.000000e+00, !dbg !8
  %756 = load bfloat, ptr %279, align 2, !dbg !8
  %757 = fpext bfloat %756 to float, !dbg !8
  %758 = select i1 %140, float %757, float -7.000000e+00, !dbg !8
  %759 = load bfloat, ptr %280, align 2, !dbg !8
  %760 = fpext bfloat %759 to float, !dbg !8
  %761 = select i1 %141, float %760, float -7.000000e+00, !dbg !8
  %762 = load bfloat, ptr %281, align 2, !dbg !8
  %763 = fpext bfloat %762 to float, !dbg !8
  %764 = select i1 %142, float %763, float -7.000000e+00, !dbg !8
  %765 = load bfloat, ptr %282, align 2, !dbg !8
  %766 = fpext bfloat %765 to float, !dbg !8
  %767 = select i1 %143, float %766, float -7.000000e+00, !dbg !8
  %768 = load bfloat, ptr %283, align 2, !dbg !8
  %769 = fpext bfloat %768 to float, !dbg !8
  %770 = select i1 %144, float %769, float -7.000000e+00, !dbg !8
  %771 = load bfloat, ptr %284, align 2, !dbg !8
  %772 = fpext bfloat %771 to float, !dbg !8
  %773 = select i1 %145, float %772, float -7.000000e+00, !dbg !8
  %774 = load bfloat, ptr %285, align 2, !dbg !8
  %775 = fpext bfloat %774 to float, !dbg !8
  %776 = select i1 %146, float %775, float -7.000000e+00, !dbg !8
  %777 = load bfloat, ptr %286, align 2, !dbg !8
  %778 = fpext bfloat %777 to float, !dbg !8
  %779 = select i1 %147, float %778, float -7.000000e+00, !dbg !8
  %780 = load bfloat, ptr %287, align 2, !dbg !8
  %781 = fpext bfloat %780 to float, !dbg !8
  %782 = select i1 %148, float %781, float -7.000000e+00, !dbg !8
  %783 = load bfloat, ptr %288, align 2, !dbg !8
  %784 = fpext bfloat %783 to float, !dbg !8
  %785 = select i1 %149, float %784, float -7.000000e+00, !dbg !8
  %786 = load bfloat, ptr %289, align 2, !dbg !8
  %787 = fpext bfloat %786 to float, !dbg !8
  %788 = select i1 %150, float %787, float -7.000000e+00, !dbg !8
  %789 = load bfloat, ptr %290, align 2, !dbg !8
  %790 = fpext bfloat %789 to float, !dbg !8
  %791 = select i1 %151, float %790, float -7.000000e+00, !dbg !8
  %792 = load bfloat, ptr %291, align 2, !dbg !8
  %793 = fpext bfloat %792 to float, !dbg !8
  %794 = select i1 %152, float %793, float -7.000000e+00, !dbg !8
  %795 = load bfloat, ptr %292, align 2, !dbg !8
  %796 = fpext bfloat %795 to float, !dbg !8
  %797 = select i1 %153, float %796, float -7.000000e+00, !dbg !8
  %798 = load bfloat, ptr %293, align 2, !dbg !8
  %799 = fpext bfloat %798 to float, !dbg !8
  %800 = select i1 %154, float %799, float -7.000000e+00, !dbg !8
  %801 = load bfloat, ptr %294, align 2, !dbg !8
  %802 = fpext bfloat %801 to float, !dbg !8
  %803 = select i1 %155, float %802, float -7.000000e+00, !dbg !8
  %804 = load bfloat, ptr %295, align 2, !dbg !8
  %805 = fpext bfloat %804 to float, !dbg !8
  %806 = select i1 %156, float %805, float -7.000000e+00, !dbg !8
  store float %425, ptr %166, align 4, !dbg !9
  store float %428, ptr %296, align 4, !dbg !9
  store float %431, ptr %297, align 4, !dbg !9
  store float %434, ptr %298, align 4, !dbg !9
  store float %437, ptr %299, align 4, !dbg !9
  store float %440, ptr %300, align 4, !dbg !9
  store float %443, ptr %301, align 4, !dbg !9
  store float %446, ptr %302, align 4, !dbg !9
  store float %449, ptr %303, align 4, !dbg !9
  store float %452, ptr %304, align 4, !dbg !9
  store float %455, ptr %305, align 4, !dbg !9
  store float %458, ptr %306, align 4, !dbg !9
  store float %461, ptr %307, align 4, !dbg !9
  store float %464, ptr %308, align 4, !dbg !9
  store float %467, ptr %309, align 4, !dbg !9
  store float %470, ptr %310, align 4, !dbg !9
  store float %473, ptr %311, align 4, !dbg !9
  store float %476, ptr %312, align 4, !dbg !9
  store float %479, ptr %313, align 4, !dbg !9
  store float %482, ptr %314, align 4, !dbg !9
  store float %485, ptr %315, align 4, !dbg !9
  store float %488, ptr %316, align 4, !dbg !9
  store float %491, ptr %317, align 4, !dbg !9
  store float %494, ptr %318, align 4, !dbg !9
  store float %497, ptr %319, align 4, !dbg !9
  store float %500, ptr %320, align 4, !dbg !9
  store float %503, ptr %321, align 4, !dbg !9
  store float %506, ptr %322, align 4, !dbg !9
  store float %509, ptr %323, align 4, !dbg !9
  store float %512, ptr %324, align 4, !dbg !9
  store float %515, ptr %325, align 4, !dbg !9
  store float %518, ptr %326, align 4, !dbg !9
  store float %521, ptr %327, align 4, !dbg !9
  store float %524, ptr %328, align 4, !dbg !9
  store float %527, ptr %329, align 4, !dbg !9
  store float %530, ptr %330, align 4, !dbg !9
  store float %533, ptr %331, align 4, !dbg !9
  store float %536, ptr %332, align 4, !dbg !9
  store float %539, ptr %333, align 4, !dbg !9
  store float %542, ptr %334, align 4, !dbg !9
  store float %545, ptr %335, align 4, !dbg !9
  store float %548, ptr %336, align 4, !dbg !9
  store float %551, ptr %337, align 4, !dbg !9
  store float %554, ptr %338, align 4, !dbg !9
  store float %557, ptr %339, align 4, !dbg !9
  store float %560, ptr %340, align 4, !dbg !9
  store float %563, ptr %341, align 4, !dbg !9
  store float %566, ptr %342, align 4, !dbg !9
  store float %569, ptr %343, align 4, !dbg !9
  store float %572, ptr %344, align 4, !dbg !9
  store float %575, ptr %345, align 4, !dbg !9
  store float %578, ptr %346, align 4, !dbg !9
  store float %581, ptr %347, align 4, !dbg !9
  store float %584, ptr %348, align 4, !dbg !9
  store float %587, ptr %349, align 4, !dbg !9
  store float %590, ptr %350, align 4, !dbg !9
  store float %593, ptr %351, align 4, !dbg !9
  store float %596, ptr %352, align 4, !dbg !9
  store float %599, ptr %353, align 4, !dbg !9
  store float %602, ptr %354, align 4, !dbg !9
  store float %605, ptr %355, align 4, !dbg !9
  store float %608, ptr %356, align 4, !dbg !9
  store float %611, ptr %357, align 4, !dbg !9
  store float %614, ptr %358, align 4, !dbg !9
  store float %617, ptr %359, align 4, !dbg !9
  store float %620, ptr %360, align 4, !dbg !9
  store float %623, ptr %361, align 4, !dbg !9
  store float %626, ptr %362, align 4, !dbg !9
  store float %629, ptr %363, align 4, !dbg !9
  store float %632, ptr %364, align 4, !dbg !9
  store float %635, ptr %365, align 4, !dbg !9
  store float %638, ptr %366, align 4, !dbg !9
  store float %641, ptr %367, align 4, !dbg !9
  store float %644, ptr %368, align 4, !dbg !9
  store float %647, ptr %369, align 4, !dbg !9
  store float %650, ptr %370, align 4, !dbg !9
  store float %653, ptr %371, align 4, !dbg !9
  store float %656, ptr %372, align 4, !dbg !9
  store float %659, ptr %373, align 4, !dbg !9
  store float %662, ptr %374, align 4, !dbg !9
  store float %665, ptr %375, align 4, !dbg !9
  store float %668, ptr %376, align 4, !dbg !9
  store float %671, ptr %377, align 4, !dbg !9
  store float %674, ptr %378, align 4, !dbg !9
  store float %677, ptr %379, align 4, !dbg !9
  store float %680, ptr %380, align 4, !dbg !9
  store float %683, ptr %381, align 4, !dbg !9
  store float %686, ptr %382, align 4, !dbg !9
  store float %689, ptr %383, align 4, !dbg !9
  store float %692, ptr %384, align 4, !dbg !9
  store float %695, ptr %385, align 4, !dbg !9
  store float %698, ptr %386, align 4, !dbg !9
  store float %701, ptr %387, align 4, !dbg !9
  store float %704, ptr %388, align 4, !dbg !9
  store float %707, ptr %389, align 4, !dbg !9
  store float %710, ptr %390, align 4, !dbg !9
  store float %713, ptr %391, align 4, !dbg !9
  store float %716, ptr %392, align 4, !dbg !9
  store float %719, ptr %393, align 4, !dbg !9
  store float %722, ptr %394, align 4, !dbg !9
  store float %725, ptr %395, align 4, !dbg !9
  store float %728, ptr %396, align 4, !dbg !9
  store float %731, ptr %397, align 4, !dbg !9
  store float %734, ptr %398, align 4, !dbg !9
  store float %737, ptr %399, align 4, !dbg !9
  store float %740, ptr %400, align 4, !dbg !9
  store float %743, ptr %401, align 4, !dbg !9
  store float %746, ptr %402, align 4, !dbg !9
  store float %749, ptr %403, align 4, !dbg !9
  store float %752, ptr %404, align 4, !dbg !9
  store float %755, ptr %405, align 4, !dbg !9
  store float %758, ptr %406, align 4, !dbg !9
  store float %761, ptr %407, align 4, !dbg !9
  store float %764, ptr %408, align 4, !dbg !9
  store float %767, ptr %409, align 4, !dbg !9
  store float %770, ptr %410, align 4, !dbg !9
  store float %773, ptr %411, align 4, !dbg !9
  store float %776, ptr %412, align 4, !dbg !9
  store float %779, ptr %413, align 4, !dbg !9
  store float %782, ptr %414, align 4, !dbg !9
  store float %785, ptr %415, align 4, !dbg !9
  store float %788, ptr %416, align 4, !dbg !9
  store float %791, ptr %417, align 4, !dbg !9
  store float %794, ptr %418, align 4, !dbg !9
  store float %797, ptr %419, align 4, !dbg !9
  store float %800, ptr %420, align 4, !dbg !9
  store float %803, ptr %421, align 4, !dbg !9
  store float %806, ptr %422, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %808, label %807, !dbg !7

807:                                              ; preds = %168
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %162, ptr nonnull %166, i32 0, i32 %159), !dbg !7
  br label %808, !dbg !7

808:                                              ; preds = %807, %168
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %809 = add i32 %164, %16
  %810 = icmp slt i32 %809, %18
  br i1 %810, label %163, label %._crit_edge

._crit_edge:                                      ; preds = %808, %14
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
