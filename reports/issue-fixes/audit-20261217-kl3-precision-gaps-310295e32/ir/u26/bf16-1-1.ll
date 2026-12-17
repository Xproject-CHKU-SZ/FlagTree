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
  %114 = icmp sge i32 %21, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %114, i1 true, i1 %.not45
  %115 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %116 = shl nuw nsw i32 %115, 2
  %117 = shl i64 %8, 2
  %118 = mul i64 %117, %22
  %119 = getelementptr i8, ptr addrspace(1) %5, i64 %118
  br label %120

120:                                              ; preds = %.lr.ph, %593
  %121 = phi i32 [ %15, %.lr.ph ], [ %594, %593 ]
  %122 = alloca [128 x bfloat], align 2, !dbg !7
  %123 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %125, label %124, !dbg !7

124:                                              ; preds = %120
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %122, ptr addrspace(1) %28, i32 0, i32 %25), !dbg !7
  br label %125, !dbg !7

125:                                              ; preds = %124, %120
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %126 = getelementptr inbounds i8, ptr %122, i32 4, !dbg !7
  %127 = getelementptr inbounds i8, ptr %122, i32 6, !dbg !7
  %128 = getelementptr inbounds i8, ptr %122, i32 10, !dbg !7
  %129 = getelementptr inbounds i8, ptr %122, i32 12, !dbg !7
  %130 = getelementptr inbounds i8, ptr %122, i32 16, !dbg !7
  %131 = getelementptr inbounds i8, ptr %122, i32 18, !dbg !7
  %132 = getelementptr inbounds i8, ptr %122, i32 22, !dbg !7
  %133 = getelementptr inbounds i8, ptr %122, i32 24, !dbg !7
  %134 = getelementptr inbounds i8, ptr %122, i32 28, !dbg !7
  %135 = getelementptr inbounds i8, ptr %122, i32 30, !dbg !7
  %136 = getelementptr inbounds i8, ptr %122, i32 34, !dbg !7
  %137 = getelementptr inbounds i8, ptr %122, i32 36, !dbg !7
  %138 = getelementptr inbounds i8, ptr %122, i32 40, !dbg !7
  %139 = getelementptr inbounds i8, ptr %122, i32 42, !dbg !7
  %140 = getelementptr inbounds i8, ptr %122, i32 46, !dbg !7
  %141 = getelementptr inbounds i8, ptr %122, i32 48, !dbg !7
  %142 = getelementptr inbounds i8, ptr %122, i32 52, !dbg !7
  %143 = getelementptr inbounds i8, ptr %122, i32 54, !dbg !7
  %144 = getelementptr inbounds i8, ptr %122, i32 58, !dbg !7
  %145 = getelementptr inbounds i8, ptr %122, i32 60, !dbg !7
  %146 = getelementptr inbounds i8, ptr %122, i32 64, !dbg !7
  %147 = getelementptr inbounds i8, ptr %122, i32 66, !dbg !7
  %148 = getelementptr inbounds i8, ptr %122, i32 70, !dbg !7
  %149 = getelementptr inbounds i8, ptr %122, i32 72, !dbg !7
  %150 = getelementptr inbounds i8, ptr %122, i32 76, !dbg !7
  %151 = getelementptr inbounds i8, ptr %122, i32 78, !dbg !7
  %152 = getelementptr inbounds i8, ptr %122, i32 82, !dbg !7
  %153 = getelementptr inbounds i8, ptr %122, i32 84, !dbg !7
  %154 = getelementptr inbounds i8, ptr %122, i32 88, !dbg !7
  %155 = getelementptr inbounds i8, ptr %122, i32 90, !dbg !7
  %156 = getelementptr inbounds i8, ptr %122, i32 94, !dbg !7
  %157 = getelementptr inbounds i8, ptr %122, i32 96, !dbg !7
  %158 = getelementptr inbounds i8, ptr %122, i32 100, !dbg !7
  %159 = getelementptr inbounds i8, ptr %122, i32 102, !dbg !7
  %160 = getelementptr inbounds i8, ptr %122, i32 106, !dbg !7
  %161 = getelementptr inbounds i8, ptr %122, i32 108, !dbg !7
  %162 = getelementptr inbounds i8, ptr %122, i32 112, !dbg !7
  %163 = getelementptr inbounds i8, ptr %122, i32 114, !dbg !7
  %164 = getelementptr inbounds i8, ptr %122, i32 118, !dbg !7
  %165 = getelementptr inbounds i8, ptr %122, i32 120, !dbg !7
  %166 = getelementptr inbounds i8, ptr %122, i32 124, !dbg !7
  %167 = getelementptr inbounds i8, ptr %122, i32 126, !dbg !7
  %168 = getelementptr inbounds i8, ptr %122, i32 130, !dbg !7
  %169 = getelementptr inbounds i8, ptr %122, i32 132, !dbg !7
  %170 = getelementptr inbounds i8, ptr %122, i32 136, !dbg !7
  %171 = getelementptr inbounds i8, ptr %122, i32 138, !dbg !7
  %172 = getelementptr inbounds i8, ptr %122, i32 142, !dbg !7
  %173 = getelementptr inbounds i8, ptr %122, i32 144, !dbg !7
  %174 = getelementptr inbounds i8, ptr %122, i32 148, !dbg !7
  %175 = getelementptr inbounds i8, ptr %122, i32 150, !dbg !7
  %176 = getelementptr inbounds i8, ptr %122, i32 154, !dbg !7
  %177 = getelementptr inbounds i8, ptr %122, i32 156, !dbg !7
  %178 = getelementptr inbounds i8, ptr %122, i32 160, !dbg !7
  %179 = getelementptr inbounds i8, ptr %122, i32 162, !dbg !7
  %180 = getelementptr inbounds i8, ptr %122, i32 166, !dbg !7
  %181 = getelementptr inbounds i8, ptr %122, i32 168, !dbg !7
  %182 = getelementptr inbounds i8, ptr %122, i32 172, !dbg !7
  %183 = getelementptr inbounds i8, ptr %122, i32 174, !dbg !7
  %184 = getelementptr inbounds i8, ptr %122, i32 178, !dbg !7
  %185 = getelementptr inbounds i8, ptr %122, i32 180, !dbg !7
  %186 = getelementptr inbounds i8, ptr %122, i32 184, !dbg !7
  %187 = getelementptr inbounds i8, ptr %122, i32 186, !dbg !7
  %188 = getelementptr inbounds i8, ptr %122, i32 190, !dbg !7
  %189 = getelementptr inbounds i8, ptr %122, i32 192, !dbg !7
  %190 = getelementptr inbounds i8, ptr %122, i32 196, !dbg !7
  %191 = getelementptr inbounds i8, ptr %122, i32 198, !dbg !7
  %192 = getelementptr inbounds i8, ptr %122, i32 202, !dbg !7
  %193 = getelementptr inbounds i8, ptr %122, i32 204, !dbg !7
  %194 = getelementptr inbounds i8, ptr %122, i32 208, !dbg !7
  %195 = getelementptr inbounds i8, ptr %122, i32 210, !dbg !7
  %196 = getelementptr inbounds i8, ptr %122, i32 214, !dbg !7
  %197 = getelementptr inbounds i8, ptr %122, i32 216, !dbg !7
  %198 = getelementptr inbounds i8, ptr %122, i32 220, !dbg !7
  %199 = getelementptr inbounds i8, ptr %122, i32 222, !dbg !7
  %200 = getelementptr inbounds i8, ptr %122, i32 226, !dbg !7
  %201 = getelementptr inbounds i8, ptr %122, i32 228, !dbg !7
  %202 = getelementptr inbounds i8, ptr %122, i32 232, !dbg !7
  %203 = getelementptr inbounds i8, ptr %122, i32 234, !dbg !7
  %204 = getelementptr inbounds i8, ptr %122, i32 238, !dbg !7
  %205 = getelementptr inbounds i8, ptr %122, i32 240, !dbg !7
  %206 = getelementptr inbounds i8, ptr %122, i32 244, !dbg !7
  %207 = getelementptr inbounds i8, ptr %122, i32 246, !dbg !7
  %208 = getelementptr inbounds i8, ptr %122, i32 250, !dbg !7
  %209 = getelementptr inbounds i8, ptr %122, i32 252, !dbg !7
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
  %337 = load bfloat, ptr %122, align 2, !dbg !8
  %338 = fpext bfloat %337 to float, !dbg !8
  %339 = select i1 %29, float %338, float -7.000000e+00, !dbg !8
  %340 = load bfloat, ptr %126, align 2, !dbg !8
  %341 = fpext bfloat %340 to float, !dbg !8
  %342 = select i1 %30, float %341, float -7.000000e+00, !dbg !8
  %343 = load bfloat, ptr %127, align 2, !dbg !8
  %344 = fpext bfloat %343 to float, !dbg !8
  %345 = select i1 %31, float %344, float -7.000000e+00, !dbg !8
  %346 = load bfloat, ptr %128, align 2, !dbg !8
  %347 = fpext bfloat %346 to float, !dbg !8
  %348 = select i1 %32, float %347, float -7.000000e+00, !dbg !8
  %349 = load bfloat, ptr %129, align 2, !dbg !8
  %350 = fpext bfloat %349 to float, !dbg !8
  %351 = select i1 %33, float %350, float -7.000000e+00, !dbg !8
  %352 = load bfloat, ptr %130, align 2, !dbg !8
  %353 = fpext bfloat %352 to float, !dbg !8
  %354 = select i1 %34, float %353, float -7.000000e+00, !dbg !8
  %355 = load bfloat, ptr %131, align 2, !dbg !8
  %356 = fpext bfloat %355 to float, !dbg !8
  %357 = select i1 %35, float %356, float -7.000000e+00, !dbg !8
  %358 = load bfloat, ptr %132, align 2, !dbg !8
  %359 = fpext bfloat %358 to float, !dbg !8
  %360 = select i1 %36, float %359, float -7.000000e+00, !dbg !8
  %361 = load bfloat, ptr %133, align 2, !dbg !8
  %362 = fpext bfloat %361 to float, !dbg !8
  %363 = select i1 %37, float %362, float -7.000000e+00, !dbg !8
  %364 = load bfloat, ptr %134, align 2, !dbg !8
  %365 = fpext bfloat %364 to float, !dbg !8
  %366 = select i1 %38, float %365, float -7.000000e+00, !dbg !8
  %367 = load bfloat, ptr %135, align 2, !dbg !8
  %368 = fpext bfloat %367 to float, !dbg !8
  %369 = select i1 %39, float %368, float -7.000000e+00, !dbg !8
  %370 = load bfloat, ptr %136, align 2, !dbg !8
  %371 = fpext bfloat %370 to float, !dbg !8
  %372 = select i1 %40, float %371, float -7.000000e+00, !dbg !8
  %373 = load bfloat, ptr %137, align 2, !dbg !8
  %374 = fpext bfloat %373 to float, !dbg !8
  %375 = select i1 %41, float %374, float -7.000000e+00, !dbg !8
  %376 = load bfloat, ptr %138, align 2, !dbg !8
  %377 = fpext bfloat %376 to float, !dbg !8
  %378 = select i1 %42, float %377, float -7.000000e+00, !dbg !8
  %379 = load bfloat, ptr %139, align 2, !dbg !8
  %380 = fpext bfloat %379 to float, !dbg !8
  %381 = select i1 %43, float %380, float -7.000000e+00, !dbg !8
  %382 = load bfloat, ptr %140, align 2, !dbg !8
  %383 = fpext bfloat %382 to float, !dbg !8
  %384 = select i1 %44, float %383, float -7.000000e+00, !dbg !8
  %385 = load bfloat, ptr %141, align 2, !dbg !8
  %386 = fpext bfloat %385 to float, !dbg !8
  %387 = select i1 %45, float %386, float -7.000000e+00, !dbg !8
  %388 = load bfloat, ptr %142, align 2, !dbg !8
  %389 = fpext bfloat %388 to float, !dbg !8
  %390 = select i1 %46, float %389, float -7.000000e+00, !dbg !8
  %391 = load bfloat, ptr %143, align 2, !dbg !8
  %392 = fpext bfloat %391 to float, !dbg !8
  %393 = select i1 %47, float %392, float -7.000000e+00, !dbg !8
  %394 = load bfloat, ptr %144, align 2, !dbg !8
  %395 = fpext bfloat %394 to float, !dbg !8
  %396 = select i1 %48, float %395, float -7.000000e+00, !dbg !8
  %397 = load bfloat, ptr %145, align 2, !dbg !8
  %398 = fpext bfloat %397 to float, !dbg !8
  %399 = select i1 %49, float %398, float -7.000000e+00, !dbg !8
  %400 = load bfloat, ptr %146, align 2, !dbg !8
  %401 = fpext bfloat %400 to float, !dbg !8
  %402 = select i1 %50, float %401, float -7.000000e+00, !dbg !8
  %403 = load bfloat, ptr %147, align 2, !dbg !8
  %404 = fpext bfloat %403 to float, !dbg !8
  %405 = select i1 %51, float %404, float -7.000000e+00, !dbg !8
  %406 = load bfloat, ptr %148, align 2, !dbg !8
  %407 = fpext bfloat %406 to float, !dbg !8
  %408 = select i1 %52, float %407, float -7.000000e+00, !dbg !8
  %409 = load bfloat, ptr %149, align 2, !dbg !8
  %410 = fpext bfloat %409 to float, !dbg !8
  %411 = select i1 %53, float %410, float -7.000000e+00, !dbg !8
  %412 = load bfloat, ptr %150, align 2, !dbg !8
  %413 = fpext bfloat %412 to float, !dbg !8
  %414 = select i1 %54, float %413, float -7.000000e+00, !dbg !8
  %415 = load bfloat, ptr %151, align 2, !dbg !8
  %416 = fpext bfloat %415 to float, !dbg !8
  %417 = select i1 %55, float %416, float -7.000000e+00, !dbg !8
  %418 = load bfloat, ptr %152, align 2, !dbg !8
  %419 = fpext bfloat %418 to float, !dbg !8
  %420 = select i1 %56, float %419, float -7.000000e+00, !dbg !8
  %421 = load bfloat, ptr %153, align 2, !dbg !8
  %422 = fpext bfloat %421 to float, !dbg !8
  %423 = select i1 %57, float %422, float -7.000000e+00, !dbg !8
  %424 = load bfloat, ptr %154, align 2, !dbg !8
  %425 = fpext bfloat %424 to float, !dbg !8
  %426 = select i1 %58, float %425, float -7.000000e+00, !dbg !8
  %427 = load bfloat, ptr %155, align 2, !dbg !8
  %428 = fpext bfloat %427 to float, !dbg !8
  %429 = select i1 %59, float %428, float -7.000000e+00, !dbg !8
  %430 = load bfloat, ptr %156, align 2, !dbg !8
  %431 = fpext bfloat %430 to float, !dbg !8
  %432 = select i1 %60, float %431, float -7.000000e+00, !dbg !8
  %433 = load bfloat, ptr %157, align 2, !dbg !8
  %434 = fpext bfloat %433 to float, !dbg !8
  %435 = select i1 %61, float %434, float -7.000000e+00, !dbg !8
  %436 = load bfloat, ptr %158, align 2, !dbg !8
  %437 = fpext bfloat %436 to float, !dbg !8
  %438 = select i1 %62, float %437, float -7.000000e+00, !dbg !8
  %439 = load bfloat, ptr %159, align 2, !dbg !8
  %440 = fpext bfloat %439 to float, !dbg !8
  %441 = select i1 %63, float %440, float -7.000000e+00, !dbg !8
  %442 = load bfloat, ptr %160, align 2, !dbg !8
  %443 = fpext bfloat %442 to float, !dbg !8
  %444 = select i1 %64, float %443, float -7.000000e+00, !dbg !8
  %445 = load bfloat, ptr %161, align 2, !dbg !8
  %446 = fpext bfloat %445 to float, !dbg !8
  %447 = select i1 %65, float %446, float -7.000000e+00, !dbg !8
  %448 = load bfloat, ptr %162, align 2, !dbg !8
  %449 = fpext bfloat %448 to float, !dbg !8
  %450 = select i1 %66, float %449, float -7.000000e+00, !dbg !8
  %451 = load bfloat, ptr %163, align 2, !dbg !8
  %452 = fpext bfloat %451 to float, !dbg !8
  %453 = select i1 %67, float %452, float -7.000000e+00, !dbg !8
  %454 = load bfloat, ptr %164, align 2, !dbg !8
  %455 = fpext bfloat %454 to float, !dbg !8
  %456 = select i1 %68, float %455, float -7.000000e+00, !dbg !8
  %457 = load bfloat, ptr %165, align 2, !dbg !8
  %458 = fpext bfloat %457 to float, !dbg !8
  %459 = select i1 %69, float %458, float -7.000000e+00, !dbg !8
  %460 = load bfloat, ptr %166, align 2, !dbg !8
  %461 = fpext bfloat %460 to float, !dbg !8
  %462 = select i1 %70, float %461, float -7.000000e+00, !dbg !8
  %463 = load bfloat, ptr %167, align 2, !dbg !8
  %464 = fpext bfloat %463 to float, !dbg !8
  %465 = select i1 %71, float %464, float -7.000000e+00, !dbg !8
  %466 = load bfloat, ptr %168, align 2, !dbg !8
  %467 = fpext bfloat %466 to float, !dbg !8
  %468 = select i1 %72, float %467, float -7.000000e+00, !dbg !8
  %469 = load bfloat, ptr %169, align 2, !dbg !8
  %470 = fpext bfloat %469 to float, !dbg !8
  %471 = select i1 %73, float %470, float -7.000000e+00, !dbg !8
  %472 = load bfloat, ptr %170, align 2, !dbg !8
  %473 = fpext bfloat %472 to float, !dbg !8
  %474 = select i1 %74, float %473, float -7.000000e+00, !dbg !8
  %475 = load bfloat, ptr %171, align 2, !dbg !8
  %476 = fpext bfloat %475 to float, !dbg !8
  %477 = select i1 %75, float %476, float -7.000000e+00, !dbg !8
  %478 = load bfloat, ptr %172, align 2, !dbg !8
  %479 = fpext bfloat %478 to float, !dbg !8
  %480 = select i1 %76, float %479, float -7.000000e+00, !dbg !8
  %481 = load bfloat, ptr %173, align 2, !dbg !8
  %482 = fpext bfloat %481 to float, !dbg !8
  %483 = select i1 %77, float %482, float -7.000000e+00, !dbg !8
  %484 = load bfloat, ptr %174, align 2, !dbg !8
  %485 = fpext bfloat %484 to float, !dbg !8
  %486 = select i1 %78, float %485, float -7.000000e+00, !dbg !8
  %487 = load bfloat, ptr %175, align 2, !dbg !8
  %488 = fpext bfloat %487 to float, !dbg !8
  %489 = select i1 %79, float %488, float -7.000000e+00, !dbg !8
  %490 = load bfloat, ptr %176, align 2, !dbg !8
  %491 = fpext bfloat %490 to float, !dbg !8
  %492 = select i1 %80, float %491, float -7.000000e+00, !dbg !8
  %493 = load bfloat, ptr %177, align 2, !dbg !8
  %494 = fpext bfloat %493 to float, !dbg !8
  %495 = select i1 %81, float %494, float -7.000000e+00, !dbg !8
  %496 = load bfloat, ptr %178, align 2, !dbg !8
  %497 = fpext bfloat %496 to float, !dbg !8
  %498 = select i1 %82, float %497, float -7.000000e+00, !dbg !8
  %499 = load bfloat, ptr %179, align 2, !dbg !8
  %500 = fpext bfloat %499 to float, !dbg !8
  %501 = select i1 %83, float %500, float -7.000000e+00, !dbg !8
  %502 = load bfloat, ptr %180, align 2, !dbg !8
  %503 = fpext bfloat %502 to float, !dbg !8
  %504 = select i1 %84, float %503, float -7.000000e+00, !dbg !8
  %505 = load bfloat, ptr %181, align 2, !dbg !8
  %506 = fpext bfloat %505 to float, !dbg !8
  %507 = select i1 %85, float %506, float -7.000000e+00, !dbg !8
  %508 = load bfloat, ptr %182, align 2, !dbg !8
  %509 = fpext bfloat %508 to float, !dbg !8
  %510 = select i1 %86, float %509, float -7.000000e+00, !dbg !8
  %511 = load bfloat, ptr %183, align 2, !dbg !8
  %512 = fpext bfloat %511 to float, !dbg !8
  %513 = select i1 %87, float %512, float -7.000000e+00, !dbg !8
  %514 = load bfloat, ptr %184, align 2, !dbg !8
  %515 = fpext bfloat %514 to float, !dbg !8
  %516 = select i1 %88, float %515, float -7.000000e+00, !dbg !8
  %517 = load bfloat, ptr %185, align 2, !dbg !8
  %518 = fpext bfloat %517 to float, !dbg !8
  %519 = select i1 %89, float %518, float -7.000000e+00, !dbg !8
  %520 = load bfloat, ptr %186, align 2, !dbg !8
  %521 = fpext bfloat %520 to float, !dbg !8
  %522 = select i1 %90, float %521, float -7.000000e+00, !dbg !8
  %523 = load bfloat, ptr %187, align 2, !dbg !8
  %524 = fpext bfloat %523 to float, !dbg !8
  %525 = select i1 %91, float %524, float -7.000000e+00, !dbg !8
  %526 = load bfloat, ptr %188, align 2, !dbg !8
  %527 = fpext bfloat %526 to float, !dbg !8
  %528 = select i1 %92, float %527, float -7.000000e+00, !dbg !8
  %529 = load bfloat, ptr %189, align 2, !dbg !8
  %530 = fpext bfloat %529 to float, !dbg !8
  %531 = select i1 %93, float %530, float -7.000000e+00, !dbg !8
  %532 = load bfloat, ptr %190, align 2, !dbg !8
  %533 = fpext bfloat %532 to float, !dbg !8
  %534 = select i1 %94, float %533, float -7.000000e+00, !dbg !8
  %535 = load bfloat, ptr %191, align 2, !dbg !8
  %536 = fpext bfloat %535 to float, !dbg !8
  %537 = select i1 %95, float %536, float -7.000000e+00, !dbg !8
  %538 = load bfloat, ptr %192, align 2, !dbg !8
  %539 = fpext bfloat %538 to float, !dbg !8
  %540 = select i1 %96, float %539, float -7.000000e+00, !dbg !8
  %541 = load bfloat, ptr %193, align 2, !dbg !8
  %542 = fpext bfloat %541 to float, !dbg !8
  %543 = select i1 %97, float %542, float -7.000000e+00, !dbg !8
  %544 = load bfloat, ptr %194, align 2, !dbg !8
  %545 = fpext bfloat %544 to float, !dbg !8
  %546 = select i1 %98, float %545, float -7.000000e+00, !dbg !8
  %547 = load bfloat, ptr %195, align 2, !dbg !8
  %548 = fpext bfloat %547 to float, !dbg !8
  %549 = select i1 %99, float %548, float -7.000000e+00, !dbg !8
  %550 = load bfloat, ptr %196, align 2, !dbg !8
  %551 = fpext bfloat %550 to float, !dbg !8
  %552 = select i1 %100, float %551, float -7.000000e+00, !dbg !8
  %553 = load bfloat, ptr %197, align 2, !dbg !8
  %554 = fpext bfloat %553 to float, !dbg !8
  %555 = select i1 %101, float %554, float -7.000000e+00, !dbg !8
  %556 = load bfloat, ptr %198, align 2, !dbg !8
  %557 = fpext bfloat %556 to float, !dbg !8
  %558 = select i1 %102, float %557, float -7.000000e+00, !dbg !8
  %559 = load bfloat, ptr %199, align 2, !dbg !8
  %560 = fpext bfloat %559 to float, !dbg !8
  %561 = select i1 %103, float %560, float -7.000000e+00, !dbg !8
  %562 = load bfloat, ptr %200, align 2, !dbg !8
  %563 = fpext bfloat %562 to float, !dbg !8
  %564 = select i1 %104, float %563, float -7.000000e+00, !dbg !8
  %565 = load bfloat, ptr %201, align 2, !dbg !8
  %566 = fpext bfloat %565 to float, !dbg !8
  %567 = select i1 %105, float %566, float -7.000000e+00, !dbg !8
  %568 = load bfloat, ptr %202, align 2, !dbg !8
  %569 = fpext bfloat %568 to float, !dbg !8
  %570 = select i1 %106, float %569, float -7.000000e+00, !dbg !8
  %571 = load bfloat, ptr %203, align 2, !dbg !8
  %572 = fpext bfloat %571 to float, !dbg !8
  %573 = select i1 %107, float %572, float -7.000000e+00, !dbg !8
  %574 = load bfloat, ptr %204, align 2, !dbg !8
  %575 = fpext bfloat %574 to float, !dbg !8
  %576 = select i1 %108, float %575, float -7.000000e+00, !dbg !8
  %577 = load bfloat, ptr %205, align 2, !dbg !8
  %578 = fpext bfloat %577 to float, !dbg !8
  %579 = select i1 %109, float %578, float -7.000000e+00, !dbg !8
  %580 = load bfloat, ptr %206, align 2, !dbg !8
  %581 = fpext bfloat %580 to float, !dbg !8
  %582 = select i1 %110, float %581, float -7.000000e+00, !dbg !8
  %583 = load bfloat, ptr %207, align 2, !dbg !8
  %584 = fpext bfloat %583 to float, !dbg !8
  %585 = select i1 %111, float %584, float -7.000000e+00, !dbg !8
  %586 = load bfloat, ptr %208, align 2, !dbg !8
  %587 = fpext bfloat %586 to float, !dbg !8
  %588 = select i1 %112, float %587, float -7.000000e+00, !dbg !8
  %589 = load bfloat, ptr %209, align 2, !dbg !8
  %590 = fpext bfloat %589 to float, !dbg !8
  %591 = select i1 %113, float %590, float -7.000000e+00, !dbg !8
  store float %339, ptr %123, align 4, !dbg !9
  store float -7.000000e+00, ptr %210, align 4, !dbg !9
  store float %342, ptr %211, align 4, !dbg !9
  store float %345, ptr %212, align 4, !dbg !9
  store float -7.000000e+00, ptr %213, align 4, !dbg !9
  store float %348, ptr %214, align 4, !dbg !9
  store float %351, ptr %215, align 4, !dbg !9
  store float -7.000000e+00, ptr %216, align 4, !dbg !9
  store float %354, ptr %217, align 4, !dbg !9
  store float %357, ptr %218, align 4, !dbg !9
  store float -7.000000e+00, ptr %219, align 4, !dbg !9
  store float %360, ptr %220, align 4, !dbg !9
  store float %363, ptr %221, align 4, !dbg !9
  store float -7.000000e+00, ptr %222, align 4, !dbg !9
  store float %366, ptr %223, align 4, !dbg !9
  store float %369, ptr %224, align 4, !dbg !9
  store float -7.000000e+00, ptr %225, align 4, !dbg !9
  store float %372, ptr %226, align 4, !dbg !9
  store float %375, ptr %227, align 4, !dbg !9
  store float -7.000000e+00, ptr %228, align 4, !dbg !9
  store float %378, ptr %229, align 4, !dbg !9
  store float %381, ptr %230, align 4, !dbg !9
  store float -7.000000e+00, ptr %231, align 4, !dbg !9
  store float %384, ptr %232, align 4, !dbg !9
  store float %387, ptr %233, align 4, !dbg !9
  store float -7.000000e+00, ptr %234, align 4, !dbg !9
  store float %390, ptr %235, align 4, !dbg !9
  store float %393, ptr %236, align 4, !dbg !9
  store float -7.000000e+00, ptr %237, align 4, !dbg !9
  store float %396, ptr %238, align 4, !dbg !9
  store float %399, ptr %239, align 4, !dbg !9
  store float -7.000000e+00, ptr %240, align 4, !dbg !9
  store float %402, ptr %241, align 4, !dbg !9
  store float %405, ptr %242, align 4, !dbg !9
  store float -7.000000e+00, ptr %243, align 4, !dbg !9
  store float %408, ptr %244, align 4, !dbg !9
  store float %411, ptr %245, align 4, !dbg !9
  store float -7.000000e+00, ptr %246, align 4, !dbg !9
  store float %414, ptr %247, align 4, !dbg !9
  store float %417, ptr %248, align 4, !dbg !9
  store float -7.000000e+00, ptr %249, align 4, !dbg !9
  store float %420, ptr %250, align 4, !dbg !9
  store float %423, ptr %251, align 4, !dbg !9
  store float -7.000000e+00, ptr %252, align 4, !dbg !9
  store float %426, ptr %253, align 4, !dbg !9
  store float %429, ptr %254, align 4, !dbg !9
  store float -7.000000e+00, ptr %255, align 4, !dbg !9
  store float %432, ptr %256, align 4, !dbg !9
  store float %435, ptr %257, align 4, !dbg !9
  store float -7.000000e+00, ptr %258, align 4, !dbg !9
  store float %438, ptr %259, align 4, !dbg !9
  store float %441, ptr %260, align 4, !dbg !9
  store float -7.000000e+00, ptr %261, align 4, !dbg !9
  store float %444, ptr %262, align 4, !dbg !9
  store float %447, ptr %263, align 4, !dbg !9
  store float -7.000000e+00, ptr %264, align 4, !dbg !9
  store float %450, ptr %265, align 4, !dbg !9
  store float %453, ptr %266, align 4, !dbg !9
  store float -7.000000e+00, ptr %267, align 4, !dbg !9
  store float %456, ptr %268, align 4, !dbg !9
  store float %459, ptr %269, align 4, !dbg !9
  store float -7.000000e+00, ptr %270, align 4, !dbg !9
  store float %462, ptr %271, align 4, !dbg !9
  store float %465, ptr %272, align 4, !dbg !9
  store float -7.000000e+00, ptr %273, align 4, !dbg !9
  store float %468, ptr %274, align 4, !dbg !9
  store float %471, ptr %275, align 4, !dbg !9
  store float -7.000000e+00, ptr %276, align 4, !dbg !9
  store float %474, ptr %277, align 4, !dbg !9
  store float %477, ptr %278, align 4, !dbg !9
  store float -7.000000e+00, ptr %279, align 4, !dbg !9
  store float %480, ptr %280, align 4, !dbg !9
  store float %483, ptr %281, align 4, !dbg !9
  store float -7.000000e+00, ptr %282, align 4, !dbg !9
  store float %486, ptr %283, align 4, !dbg !9
  store float %489, ptr %284, align 4, !dbg !9
  store float -7.000000e+00, ptr %285, align 4, !dbg !9
  store float %492, ptr %286, align 4, !dbg !9
  store float %495, ptr %287, align 4, !dbg !9
  store float -7.000000e+00, ptr %288, align 4, !dbg !9
  store float %498, ptr %289, align 4, !dbg !9
  store float %501, ptr %290, align 4, !dbg !9
  store float -7.000000e+00, ptr %291, align 4, !dbg !9
  store float %504, ptr %292, align 4, !dbg !9
  store float %507, ptr %293, align 4, !dbg !9
  store float -7.000000e+00, ptr %294, align 4, !dbg !9
  store float %510, ptr %295, align 4, !dbg !9
  store float %513, ptr %296, align 4, !dbg !9
  store float -7.000000e+00, ptr %297, align 4, !dbg !9
  store float %516, ptr %298, align 4, !dbg !9
  store float %519, ptr %299, align 4, !dbg !9
  store float -7.000000e+00, ptr %300, align 4, !dbg !9
  store float %522, ptr %301, align 4, !dbg !9
  store float %525, ptr %302, align 4, !dbg !9
  store float -7.000000e+00, ptr %303, align 4, !dbg !9
  store float %528, ptr %304, align 4, !dbg !9
  store float %531, ptr %305, align 4, !dbg !9
  store float -7.000000e+00, ptr %306, align 4, !dbg !9
  store float %534, ptr %307, align 4, !dbg !9
  store float %537, ptr %308, align 4, !dbg !9
  store float -7.000000e+00, ptr %309, align 4, !dbg !9
  store float %540, ptr %310, align 4, !dbg !9
  store float %543, ptr %311, align 4, !dbg !9
  store float -7.000000e+00, ptr %312, align 4, !dbg !9
  store float %546, ptr %313, align 4, !dbg !9
  store float %549, ptr %314, align 4, !dbg !9
  store float -7.000000e+00, ptr %315, align 4, !dbg !9
  store float %552, ptr %316, align 4, !dbg !9
  store float %555, ptr %317, align 4, !dbg !9
  store float -7.000000e+00, ptr %318, align 4, !dbg !9
  store float %558, ptr %319, align 4, !dbg !9
  store float %561, ptr %320, align 4, !dbg !9
  store float -7.000000e+00, ptr %321, align 4, !dbg !9
  store float %564, ptr %322, align 4, !dbg !9
  store float %567, ptr %323, align 4, !dbg !9
  store float -7.000000e+00, ptr %324, align 4, !dbg !9
  store float %570, ptr %325, align 4, !dbg !9
  store float %573, ptr %326, align 4, !dbg !9
  store float -7.000000e+00, ptr %327, align 4, !dbg !9
  store float %576, ptr %328, align 4, !dbg !9
  store float %579, ptr %329, align 4, !dbg !9
  store float -7.000000e+00, ptr %330, align 4, !dbg !9
  store float %582, ptr %331, align 4, !dbg !9
  store float %585, ptr %332, align 4, !dbg !9
  store float -7.000000e+00, ptr %333, align 4, !dbg !9
  store float %588, ptr %334, align 4, !dbg !9
  store float %591, ptr %335, align 4, !dbg !9
  store float -7.000000e+00, ptr %336, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %593, label %592, !dbg !7

592:                                              ; preds = %125
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %119, ptr nonnull %123, i32 0, i32 %116), !dbg !7
  br label %593, !dbg !7

593:                                              ; preds = %592, %125
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %594 = add i32 %121, %16
  %595 = icmp slt i32 %594, %18
  br i1 %595, label %120, label %._crit_edge

._crit_edge:                                      ; preds = %593, %14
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
