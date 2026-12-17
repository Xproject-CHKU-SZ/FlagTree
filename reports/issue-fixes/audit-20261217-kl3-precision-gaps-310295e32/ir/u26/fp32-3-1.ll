; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"
target datalayout = "e-m:e-p:32:32-p1:64:64-p2:32:32-p4:32:32-p135:64:64-p134:64:64-p133:32:32-p131:64:64-i1:8:32-i8:8:32-i16:16:32-i64:64:64-f64:64:64-v512:512-a:0:32-n32-S32"
target triple = "xpu3-baidu-none-gnu"

; Function Attrs: nounwind
define dso_local xpu_kernel void @_full_tile(ptr addrspace(1) %0, i32 %1, i32 %2, i64 %3, i64 %4, ptr addrspace(1) %5, i32 %6, i32 %7, i64 %8, i64 %9, i32 %10, i32 %11, i32 %12) local_unnamed_addr #0 !dbg !4 {
  %14 = tail call i32 @llvm.xpu.load_param(i32 0)
  %15 = tail call i32 @llvm.xpu.load_param(i32 1)
  %16 = mul i32 %11, %10
  %17 = mul i32 %16, %12
  %18 = icmp slt i32 %14, %17
  br i1 %18, label %.lr.ph, label %._crit_edge

.lr.ph:                                           ; preds = %13
  %19 = tail call i32 @llvm.xpu.core_id()
  %20 = and i32 %19, 63
  %21 = zext nneg i32 %20 to i64
  %22 = icmp sge i32 %20, %1
  %.not3 = icmp slt i32 %2, 1
  %.not = select i1 %22, i1 true, i1 %.not3
  %23 = tail call i32 @llvm.umin.i32(i32 %2, i32 128)
  %24 = shl nuw nsw i32 %23, 2
  %25 = shl i64 %3, 2
  %26 = mul i64 %25, %21
  %27 = getelementptr i8, ptr addrspace(1) %0, i64 %26
  %28 = icmp sge i32 %20, %6
  %.not45 = icmp slt i32 %7, 1
  %.not4 = select i1 %28, i1 true, i1 %.not45
  %29 = tail call i32 @llvm.umin.i32(i32 %7, i32 128)
  %30 = shl nuw nsw i32 %29, 2
  %31 = shl i64 %8, 2
  %32 = mul i64 %31, %21
  %33 = getelementptr i8, ptr addrspace(1) %5, i64 %32
  br label %34

34:                                               ; preds = %.lr.ph, %423
  %35 = phi i32 [ %14, %.lr.ph ], [ %424, %423 ]
  %36 = alloca [128 x float], align 4, !dbg !7
  %37 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %39, label %38, !dbg !7

38:                                               ; preds = %34
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  br label %39, !dbg !7

39:                                               ; preds = %38, %34
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %40 = getelementptr inbounds i8, ptr %36, i32 4, !dbg !7
  %41 = getelementptr inbounds i8, ptr %36, i32 8, !dbg !7
  %42 = getelementptr inbounds i8, ptr %36, i32 12, !dbg !7
  %43 = getelementptr inbounds i8, ptr %36, i32 16, !dbg !7
  %44 = getelementptr inbounds i8, ptr %36, i32 20, !dbg !7
  %45 = getelementptr inbounds i8, ptr %36, i32 24, !dbg !7
  %46 = getelementptr inbounds i8, ptr %36, i32 28, !dbg !7
  %47 = getelementptr inbounds i8, ptr %36, i32 32, !dbg !7
  %48 = getelementptr inbounds i8, ptr %36, i32 36, !dbg !7
  %49 = getelementptr inbounds i8, ptr %36, i32 40, !dbg !7
  %50 = getelementptr inbounds i8, ptr %36, i32 44, !dbg !7
  %51 = getelementptr inbounds i8, ptr %36, i32 48, !dbg !7
  %52 = getelementptr inbounds i8, ptr %36, i32 52, !dbg !7
  %53 = getelementptr inbounds i8, ptr %36, i32 56, !dbg !7
  %54 = getelementptr inbounds i8, ptr %36, i32 60, !dbg !7
  %55 = getelementptr inbounds i8, ptr %36, i32 64, !dbg !7
  %56 = getelementptr inbounds i8, ptr %36, i32 68, !dbg !7
  %57 = getelementptr inbounds i8, ptr %36, i32 72, !dbg !7
  %58 = getelementptr inbounds i8, ptr %36, i32 76, !dbg !7
  %59 = getelementptr inbounds i8, ptr %36, i32 80, !dbg !7
  %60 = getelementptr inbounds i8, ptr %36, i32 84, !dbg !7
  %61 = getelementptr inbounds i8, ptr %36, i32 88, !dbg !7
  %62 = getelementptr inbounds i8, ptr %36, i32 92, !dbg !7
  %63 = getelementptr inbounds i8, ptr %36, i32 96, !dbg !7
  %64 = getelementptr inbounds i8, ptr %36, i32 100, !dbg !7
  %65 = getelementptr inbounds i8, ptr %36, i32 104, !dbg !7
  %66 = getelementptr inbounds i8, ptr %36, i32 108, !dbg !7
  %67 = getelementptr inbounds i8, ptr %36, i32 112, !dbg !7
  %68 = getelementptr inbounds i8, ptr %36, i32 116, !dbg !7
  %69 = getelementptr inbounds i8, ptr %36, i32 120, !dbg !7
  %70 = getelementptr inbounds i8, ptr %36, i32 124, !dbg !7
  %71 = getelementptr inbounds i8, ptr %36, i32 128, !dbg !7
  %72 = getelementptr inbounds i8, ptr %36, i32 132, !dbg !7
  %73 = getelementptr inbounds i8, ptr %36, i32 136, !dbg !7
  %74 = getelementptr inbounds i8, ptr %36, i32 140, !dbg !7
  %75 = getelementptr inbounds i8, ptr %36, i32 144, !dbg !7
  %76 = getelementptr inbounds i8, ptr %36, i32 148, !dbg !7
  %77 = getelementptr inbounds i8, ptr %36, i32 152, !dbg !7
  %78 = getelementptr inbounds i8, ptr %36, i32 156, !dbg !7
  %79 = getelementptr inbounds i8, ptr %36, i32 160, !dbg !7
  %80 = getelementptr inbounds i8, ptr %36, i32 164, !dbg !7
  %81 = getelementptr inbounds i8, ptr %36, i32 168, !dbg !7
  %82 = getelementptr inbounds i8, ptr %36, i32 172, !dbg !7
  %83 = getelementptr inbounds i8, ptr %36, i32 176, !dbg !7
  %84 = getelementptr inbounds i8, ptr %36, i32 180, !dbg !7
  %85 = getelementptr inbounds i8, ptr %36, i32 184, !dbg !7
  %86 = getelementptr inbounds i8, ptr %36, i32 188, !dbg !7
  %87 = getelementptr inbounds i8, ptr %36, i32 192, !dbg !7
  %88 = getelementptr inbounds i8, ptr %36, i32 196, !dbg !7
  %89 = getelementptr inbounds i8, ptr %36, i32 200, !dbg !7
  %90 = getelementptr inbounds i8, ptr %36, i32 204, !dbg !7
  %91 = getelementptr inbounds i8, ptr %36, i32 208, !dbg !7
  %92 = getelementptr inbounds i8, ptr %36, i32 212, !dbg !7
  %93 = getelementptr inbounds i8, ptr %36, i32 216, !dbg !7
  %94 = getelementptr inbounds i8, ptr %36, i32 220, !dbg !7
  %95 = getelementptr inbounds i8, ptr %36, i32 224, !dbg !7
  %96 = getelementptr inbounds i8, ptr %36, i32 228, !dbg !7
  %97 = getelementptr inbounds i8, ptr %36, i32 232, !dbg !7
  %98 = getelementptr inbounds i8, ptr %36, i32 236, !dbg !7
  %99 = getelementptr inbounds i8, ptr %36, i32 240, !dbg !7
  %100 = getelementptr inbounds i8, ptr %36, i32 244, !dbg !7
  %101 = getelementptr inbounds i8, ptr %36, i32 248, !dbg !7
  %102 = getelementptr inbounds i8, ptr %36, i32 252, !dbg !7
  %103 = getelementptr inbounds i8, ptr %36, i32 256, !dbg !7
  %104 = getelementptr inbounds i8, ptr %36, i32 260, !dbg !7
  %105 = getelementptr inbounds i8, ptr %36, i32 264, !dbg !7
  %106 = getelementptr inbounds i8, ptr %36, i32 268, !dbg !7
  %107 = getelementptr inbounds i8, ptr %36, i32 272, !dbg !7
  %108 = getelementptr inbounds i8, ptr %36, i32 276, !dbg !7
  %109 = getelementptr inbounds i8, ptr %36, i32 280, !dbg !7
  %110 = getelementptr inbounds i8, ptr %36, i32 284, !dbg !7
  %111 = getelementptr inbounds i8, ptr %36, i32 288, !dbg !7
  %112 = getelementptr inbounds i8, ptr %36, i32 292, !dbg !7
  %113 = getelementptr inbounds i8, ptr %36, i32 296, !dbg !7
  %114 = getelementptr inbounds i8, ptr %36, i32 300, !dbg !7
  %115 = getelementptr inbounds i8, ptr %36, i32 304, !dbg !7
  %116 = getelementptr inbounds i8, ptr %36, i32 308, !dbg !7
  %117 = getelementptr inbounds i8, ptr %36, i32 312, !dbg !7
  %118 = getelementptr inbounds i8, ptr %36, i32 316, !dbg !7
  %119 = getelementptr inbounds i8, ptr %36, i32 320, !dbg !7
  %120 = getelementptr inbounds i8, ptr %36, i32 324, !dbg !7
  %121 = getelementptr inbounds i8, ptr %36, i32 328, !dbg !7
  %122 = getelementptr inbounds i8, ptr %36, i32 332, !dbg !7
  %123 = getelementptr inbounds i8, ptr %36, i32 336, !dbg !7
  %124 = getelementptr inbounds i8, ptr %36, i32 340, !dbg !7
  %125 = getelementptr inbounds i8, ptr %36, i32 344, !dbg !7
  %126 = getelementptr inbounds i8, ptr %36, i32 348, !dbg !7
  %127 = getelementptr inbounds i8, ptr %36, i32 352, !dbg !7
  %128 = getelementptr inbounds i8, ptr %36, i32 356, !dbg !7
  %129 = getelementptr inbounds i8, ptr %36, i32 360, !dbg !7
  %130 = getelementptr inbounds i8, ptr %36, i32 364, !dbg !7
  %131 = getelementptr inbounds i8, ptr %36, i32 368, !dbg !7
  %132 = getelementptr inbounds i8, ptr %36, i32 372, !dbg !7
  %133 = getelementptr inbounds i8, ptr %36, i32 376, !dbg !7
  %134 = getelementptr inbounds i8, ptr %36, i32 380, !dbg !7
  %135 = getelementptr inbounds i8, ptr %36, i32 384, !dbg !7
  %136 = getelementptr inbounds i8, ptr %36, i32 388, !dbg !7
  %137 = getelementptr inbounds i8, ptr %36, i32 392, !dbg !7
  %138 = getelementptr inbounds i8, ptr %36, i32 396, !dbg !7
  %139 = getelementptr inbounds i8, ptr %36, i32 400, !dbg !7
  %140 = getelementptr inbounds i8, ptr %36, i32 404, !dbg !7
  %141 = getelementptr inbounds i8, ptr %36, i32 408, !dbg !7
  %142 = getelementptr inbounds i8, ptr %36, i32 412, !dbg !7
  %143 = getelementptr inbounds i8, ptr %36, i32 416, !dbg !7
  %144 = getelementptr inbounds i8, ptr %36, i32 420, !dbg !7
  %145 = getelementptr inbounds i8, ptr %36, i32 424, !dbg !7
  %146 = getelementptr inbounds i8, ptr %36, i32 428, !dbg !7
  %147 = getelementptr inbounds i8, ptr %36, i32 432, !dbg !7
  %148 = getelementptr inbounds i8, ptr %36, i32 436, !dbg !7
  %149 = getelementptr inbounds i8, ptr %36, i32 440, !dbg !7
  %150 = getelementptr inbounds i8, ptr %36, i32 444, !dbg !7
  %151 = getelementptr inbounds i8, ptr %36, i32 448, !dbg !7
  %152 = getelementptr inbounds i8, ptr %36, i32 452, !dbg !7
  %153 = getelementptr inbounds i8, ptr %36, i32 456, !dbg !7
  %154 = getelementptr inbounds i8, ptr %36, i32 460, !dbg !7
  %155 = getelementptr inbounds i8, ptr %36, i32 464, !dbg !7
  %156 = getelementptr inbounds i8, ptr %36, i32 468, !dbg !7
  %157 = getelementptr inbounds i8, ptr %36, i32 472, !dbg !7
  %158 = getelementptr inbounds i8, ptr %36, i32 476, !dbg !7
  %159 = getelementptr inbounds i8, ptr %36, i32 480, !dbg !7
  %160 = getelementptr inbounds i8, ptr %36, i32 484, !dbg !7
  %161 = getelementptr inbounds i8, ptr %36, i32 488, !dbg !7
  %162 = getelementptr inbounds i8, ptr %36, i32 492, !dbg !7
  %163 = getelementptr inbounds i8, ptr %36, i32 496, !dbg !7
  %164 = getelementptr inbounds i8, ptr %36, i32 500, !dbg !7
  %165 = getelementptr inbounds i8, ptr %36, i32 504, !dbg !7
  %166 = getelementptr inbounds i8, ptr %36, i32 508, !dbg !7
  %167 = getelementptr inbounds i8, ptr %37, i32 4, !dbg !7
  %168 = getelementptr inbounds i8, ptr %37, i32 8, !dbg !7
  %169 = getelementptr inbounds i8, ptr %37, i32 12, !dbg !7
  %170 = getelementptr inbounds i8, ptr %37, i32 16, !dbg !7
  %171 = getelementptr inbounds i8, ptr %37, i32 20, !dbg !7
  %172 = getelementptr inbounds i8, ptr %37, i32 24, !dbg !7
  %173 = getelementptr inbounds i8, ptr %37, i32 28, !dbg !7
  %174 = getelementptr inbounds i8, ptr %37, i32 32, !dbg !7
  %175 = getelementptr inbounds i8, ptr %37, i32 36, !dbg !7
  %176 = getelementptr inbounds i8, ptr %37, i32 40, !dbg !7
  %177 = getelementptr inbounds i8, ptr %37, i32 44, !dbg !7
  %178 = getelementptr inbounds i8, ptr %37, i32 48, !dbg !7
  %179 = getelementptr inbounds i8, ptr %37, i32 52, !dbg !7
  %180 = getelementptr inbounds i8, ptr %37, i32 56, !dbg !7
  %181 = getelementptr inbounds i8, ptr %37, i32 60, !dbg !7
  %182 = getelementptr inbounds i8, ptr %37, i32 64, !dbg !7
  %183 = getelementptr inbounds i8, ptr %37, i32 68, !dbg !7
  %184 = getelementptr inbounds i8, ptr %37, i32 72, !dbg !7
  %185 = getelementptr inbounds i8, ptr %37, i32 76, !dbg !7
  %186 = getelementptr inbounds i8, ptr %37, i32 80, !dbg !7
  %187 = getelementptr inbounds i8, ptr %37, i32 84, !dbg !7
  %188 = getelementptr inbounds i8, ptr %37, i32 88, !dbg !7
  %189 = getelementptr inbounds i8, ptr %37, i32 92, !dbg !7
  %190 = getelementptr inbounds i8, ptr %37, i32 96, !dbg !7
  %191 = getelementptr inbounds i8, ptr %37, i32 100, !dbg !7
  %192 = getelementptr inbounds i8, ptr %37, i32 104, !dbg !7
  %193 = getelementptr inbounds i8, ptr %37, i32 108, !dbg !7
  %194 = getelementptr inbounds i8, ptr %37, i32 112, !dbg !7
  %195 = getelementptr inbounds i8, ptr %37, i32 116, !dbg !7
  %196 = getelementptr inbounds i8, ptr %37, i32 120, !dbg !7
  %197 = getelementptr inbounds i8, ptr %37, i32 124, !dbg !7
  %198 = getelementptr inbounds i8, ptr %37, i32 128, !dbg !7
  %199 = getelementptr inbounds i8, ptr %37, i32 132, !dbg !7
  %200 = getelementptr inbounds i8, ptr %37, i32 136, !dbg !7
  %201 = getelementptr inbounds i8, ptr %37, i32 140, !dbg !7
  %202 = getelementptr inbounds i8, ptr %37, i32 144, !dbg !7
  %203 = getelementptr inbounds i8, ptr %37, i32 148, !dbg !7
  %204 = getelementptr inbounds i8, ptr %37, i32 152, !dbg !7
  %205 = getelementptr inbounds i8, ptr %37, i32 156, !dbg !7
  %206 = getelementptr inbounds i8, ptr %37, i32 160, !dbg !7
  %207 = getelementptr inbounds i8, ptr %37, i32 164, !dbg !7
  %208 = getelementptr inbounds i8, ptr %37, i32 168, !dbg !7
  %209 = getelementptr inbounds i8, ptr %37, i32 172, !dbg !7
  %210 = getelementptr inbounds i8, ptr %37, i32 176, !dbg !7
  %211 = getelementptr inbounds i8, ptr %37, i32 180, !dbg !7
  %212 = getelementptr inbounds i8, ptr %37, i32 184, !dbg !7
  %213 = getelementptr inbounds i8, ptr %37, i32 188, !dbg !7
  %214 = getelementptr inbounds i8, ptr %37, i32 192, !dbg !7
  %215 = getelementptr inbounds i8, ptr %37, i32 196, !dbg !7
  %216 = getelementptr inbounds i8, ptr %37, i32 200, !dbg !7
  %217 = getelementptr inbounds i8, ptr %37, i32 204, !dbg !7
  %218 = getelementptr inbounds i8, ptr %37, i32 208, !dbg !7
  %219 = getelementptr inbounds i8, ptr %37, i32 212, !dbg !7
  %220 = getelementptr inbounds i8, ptr %37, i32 216, !dbg !7
  %221 = getelementptr inbounds i8, ptr %37, i32 220, !dbg !7
  %222 = getelementptr inbounds i8, ptr %37, i32 224, !dbg !7
  %223 = getelementptr inbounds i8, ptr %37, i32 228, !dbg !7
  %224 = getelementptr inbounds i8, ptr %37, i32 232, !dbg !7
  %225 = getelementptr inbounds i8, ptr %37, i32 236, !dbg !7
  %226 = getelementptr inbounds i8, ptr %37, i32 240, !dbg !7
  %227 = getelementptr inbounds i8, ptr %37, i32 244, !dbg !7
  %228 = getelementptr inbounds i8, ptr %37, i32 248, !dbg !7
  %229 = getelementptr inbounds i8, ptr %37, i32 252, !dbg !7
  %230 = getelementptr inbounds i8, ptr %37, i32 256, !dbg !7
  %231 = getelementptr inbounds i8, ptr %37, i32 260, !dbg !7
  %232 = getelementptr inbounds i8, ptr %37, i32 264, !dbg !7
  %233 = getelementptr inbounds i8, ptr %37, i32 268, !dbg !7
  %234 = getelementptr inbounds i8, ptr %37, i32 272, !dbg !7
  %235 = getelementptr inbounds i8, ptr %37, i32 276, !dbg !7
  %236 = getelementptr inbounds i8, ptr %37, i32 280, !dbg !7
  %237 = getelementptr inbounds i8, ptr %37, i32 284, !dbg !7
  %238 = getelementptr inbounds i8, ptr %37, i32 288, !dbg !7
  %239 = getelementptr inbounds i8, ptr %37, i32 292, !dbg !7
  %240 = getelementptr inbounds i8, ptr %37, i32 296, !dbg !7
  %241 = getelementptr inbounds i8, ptr %37, i32 300, !dbg !7
  %242 = getelementptr inbounds i8, ptr %37, i32 304, !dbg !7
  %243 = getelementptr inbounds i8, ptr %37, i32 308, !dbg !7
  %244 = getelementptr inbounds i8, ptr %37, i32 312, !dbg !7
  %245 = getelementptr inbounds i8, ptr %37, i32 316, !dbg !7
  %246 = getelementptr inbounds i8, ptr %37, i32 320, !dbg !7
  %247 = getelementptr inbounds i8, ptr %37, i32 324, !dbg !7
  %248 = getelementptr inbounds i8, ptr %37, i32 328, !dbg !7
  %249 = getelementptr inbounds i8, ptr %37, i32 332, !dbg !7
  %250 = getelementptr inbounds i8, ptr %37, i32 336, !dbg !7
  %251 = getelementptr inbounds i8, ptr %37, i32 340, !dbg !7
  %252 = getelementptr inbounds i8, ptr %37, i32 344, !dbg !7
  %253 = getelementptr inbounds i8, ptr %37, i32 348, !dbg !7
  %254 = getelementptr inbounds i8, ptr %37, i32 352, !dbg !7
  %255 = getelementptr inbounds i8, ptr %37, i32 356, !dbg !7
  %256 = getelementptr inbounds i8, ptr %37, i32 360, !dbg !7
  %257 = getelementptr inbounds i8, ptr %37, i32 364, !dbg !7
  %258 = getelementptr inbounds i8, ptr %37, i32 368, !dbg !7
  %259 = getelementptr inbounds i8, ptr %37, i32 372, !dbg !7
  %260 = getelementptr inbounds i8, ptr %37, i32 376, !dbg !7
  %261 = getelementptr inbounds i8, ptr %37, i32 380, !dbg !7
  %262 = getelementptr inbounds i8, ptr %37, i32 384, !dbg !7
  %263 = getelementptr inbounds i8, ptr %37, i32 388, !dbg !7
  %264 = getelementptr inbounds i8, ptr %37, i32 392, !dbg !7
  %265 = getelementptr inbounds i8, ptr %37, i32 396, !dbg !7
  %266 = getelementptr inbounds i8, ptr %37, i32 400, !dbg !7
  %267 = getelementptr inbounds i8, ptr %37, i32 404, !dbg !7
  %268 = getelementptr inbounds i8, ptr %37, i32 408, !dbg !7
  %269 = getelementptr inbounds i8, ptr %37, i32 412, !dbg !7
  %270 = getelementptr inbounds i8, ptr %37, i32 416, !dbg !7
  %271 = getelementptr inbounds i8, ptr %37, i32 420, !dbg !7
  %272 = getelementptr inbounds i8, ptr %37, i32 424, !dbg !7
  %273 = getelementptr inbounds i8, ptr %37, i32 428, !dbg !7
  %274 = getelementptr inbounds i8, ptr %37, i32 432, !dbg !7
  %275 = getelementptr inbounds i8, ptr %37, i32 436, !dbg !7
  %276 = getelementptr inbounds i8, ptr %37, i32 440, !dbg !7
  %277 = getelementptr inbounds i8, ptr %37, i32 444, !dbg !7
  %278 = getelementptr inbounds i8, ptr %37, i32 448, !dbg !7
  %279 = getelementptr inbounds i8, ptr %37, i32 452, !dbg !7
  %280 = getelementptr inbounds i8, ptr %37, i32 456, !dbg !7
  %281 = getelementptr inbounds i8, ptr %37, i32 460, !dbg !7
  %282 = getelementptr inbounds i8, ptr %37, i32 464, !dbg !7
  %283 = getelementptr inbounds i8, ptr %37, i32 468, !dbg !7
  %284 = getelementptr inbounds i8, ptr %37, i32 472, !dbg !7
  %285 = getelementptr inbounds i8, ptr %37, i32 476, !dbg !7
  %286 = getelementptr inbounds i8, ptr %37, i32 480, !dbg !7
  %287 = getelementptr inbounds i8, ptr %37, i32 484, !dbg !7
  %288 = getelementptr inbounds i8, ptr %37, i32 488, !dbg !7
  %289 = getelementptr inbounds i8, ptr %37, i32 492, !dbg !7
  %290 = getelementptr inbounds i8, ptr %37, i32 496, !dbg !7
  %291 = getelementptr inbounds i8, ptr %37, i32 500, !dbg !7
  %292 = getelementptr inbounds i8, ptr %37, i32 504, !dbg !7
  %293 = getelementptr inbounds i8, ptr %37, i32 508, !dbg !7
  %294 = load float, ptr %36, align 4, !dbg !8
  %295 = load float, ptr %40, align 4, !dbg !8
  %296 = load float, ptr %41, align 4, !dbg !8
  %297 = load float, ptr %42, align 4, !dbg !8
  %298 = load float, ptr %43, align 4, !dbg !8
  %299 = load float, ptr %44, align 4, !dbg !8
  %300 = load float, ptr %45, align 4, !dbg !8
  %301 = load float, ptr %46, align 4, !dbg !8
  %302 = load float, ptr %47, align 4, !dbg !8
  %303 = load float, ptr %48, align 4, !dbg !8
  %304 = load float, ptr %49, align 4, !dbg !8
  %305 = load float, ptr %50, align 4, !dbg !8
  %306 = load float, ptr %51, align 4, !dbg !8
  %307 = load float, ptr %52, align 4, !dbg !8
  %308 = load float, ptr %53, align 4, !dbg !8
  %309 = load float, ptr %54, align 4, !dbg !8
  %310 = load float, ptr %55, align 4, !dbg !8
  %311 = load float, ptr %56, align 4, !dbg !8
  %312 = load float, ptr %57, align 4, !dbg !8
  %313 = load float, ptr %58, align 4, !dbg !8
  %314 = load float, ptr %59, align 4, !dbg !8
  %315 = load float, ptr %60, align 4, !dbg !8
  %316 = load float, ptr %61, align 4, !dbg !8
  %317 = load float, ptr %62, align 4, !dbg !8
  %318 = load float, ptr %63, align 4, !dbg !8
  %319 = load float, ptr %64, align 4, !dbg !8
  %320 = load float, ptr %65, align 4, !dbg !8
  %321 = load float, ptr %66, align 4, !dbg !8
  %322 = load float, ptr %67, align 4, !dbg !8
  %323 = load float, ptr %68, align 4, !dbg !8
  %324 = load float, ptr %69, align 4, !dbg !8
  %325 = load float, ptr %70, align 4, !dbg !8
  %326 = load float, ptr %71, align 4, !dbg !8
  %327 = load float, ptr %72, align 4, !dbg !8
  %328 = load float, ptr %73, align 4, !dbg !8
  %329 = load float, ptr %74, align 4, !dbg !8
  %330 = load float, ptr %75, align 4, !dbg !8
  %331 = load float, ptr %76, align 4, !dbg !8
  %332 = load float, ptr %77, align 4, !dbg !8
  %333 = load float, ptr %78, align 4, !dbg !8
  %334 = load float, ptr %79, align 4, !dbg !8
  %335 = load float, ptr %80, align 4, !dbg !8
  %336 = load float, ptr %81, align 4, !dbg !8
  %337 = load float, ptr %82, align 4, !dbg !8
  %338 = load float, ptr %83, align 4, !dbg !8
  %339 = load float, ptr %84, align 4, !dbg !8
  %340 = load float, ptr %85, align 4, !dbg !8
  %341 = load float, ptr %86, align 4, !dbg !8
  %342 = load float, ptr %87, align 4, !dbg !8
  %343 = load float, ptr %88, align 4, !dbg !8
  %344 = load float, ptr %89, align 4, !dbg !8
  %345 = load float, ptr %90, align 4, !dbg !8
  %346 = load float, ptr %91, align 4, !dbg !8
  %347 = load float, ptr %92, align 4, !dbg !8
  %348 = load float, ptr %93, align 4, !dbg !8
  %349 = load float, ptr %94, align 4, !dbg !8
  %350 = load float, ptr %95, align 4, !dbg !8
  %351 = load float, ptr %96, align 4, !dbg !8
  %352 = load float, ptr %97, align 4, !dbg !8
  %353 = load float, ptr %98, align 4, !dbg !8
  %354 = load float, ptr %99, align 4, !dbg !8
  %355 = load float, ptr %100, align 4, !dbg !8
  %356 = load float, ptr %101, align 4, !dbg !8
  %357 = load float, ptr %102, align 4, !dbg !8
  %358 = load float, ptr %103, align 4, !dbg !8
  %359 = load float, ptr %104, align 4, !dbg !8
  %360 = load float, ptr %105, align 4, !dbg !8
  %361 = load float, ptr %106, align 4, !dbg !8
  %362 = load float, ptr %107, align 4, !dbg !8
  %363 = load float, ptr %108, align 4, !dbg !8
  %364 = load float, ptr %109, align 4, !dbg !8
  %365 = load float, ptr %110, align 4, !dbg !8
  %366 = load float, ptr %111, align 4, !dbg !8
  %367 = load float, ptr %112, align 4, !dbg !8
  %368 = load float, ptr %113, align 4, !dbg !8
  %369 = load float, ptr %114, align 4, !dbg !8
  %370 = load float, ptr %115, align 4, !dbg !8
  %371 = load float, ptr %116, align 4, !dbg !8
  %372 = load float, ptr %117, align 4, !dbg !8
  %373 = load float, ptr %118, align 4, !dbg !8
  %374 = load float, ptr %119, align 4, !dbg !8
  %375 = load float, ptr %120, align 4, !dbg !8
  %376 = load float, ptr %121, align 4, !dbg !8
  %377 = load float, ptr %122, align 4, !dbg !8
  %378 = load float, ptr %123, align 4, !dbg !8
  %379 = load float, ptr %124, align 4, !dbg !8
  %380 = load float, ptr %125, align 4, !dbg !8
  %381 = load float, ptr %126, align 4, !dbg !8
  %382 = load float, ptr %127, align 4, !dbg !8
  %383 = load float, ptr %128, align 4, !dbg !8
  %384 = load float, ptr %129, align 4, !dbg !8
  %385 = load float, ptr %130, align 4, !dbg !8
  %386 = load float, ptr %131, align 4, !dbg !8
  %387 = load float, ptr %132, align 4, !dbg !8
  %388 = load float, ptr %133, align 4, !dbg !8
  %389 = load float, ptr %134, align 4, !dbg !8
  %390 = load float, ptr %135, align 4, !dbg !8
  %391 = load float, ptr %136, align 4, !dbg !8
  %392 = load float, ptr %137, align 4, !dbg !8
  %393 = load float, ptr %138, align 4, !dbg !8
  %394 = load float, ptr %139, align 4, !dbg !8
  %395 = load float, ptr %140, align 4, !dbg !8
  %396 = load float, ptr %141, align 4, !dbg !8
  %397 = load float, ptr %142, align 4, !dbg !8
  %398 = load float, ptr %143, align 4, !dbg !8
  %399 = load float, ptr %144, align 4, !dbg !8
  %400 = load float, ptr %145, align 4, !dbg !8
  %401 = load float, ptr %146, align 4, !dbg !8
  %402 = load float, ptr %147, align 4, !dbg !8
  %403 = load float, ptr %148, align 4, !dbg !8
  %404 = load float, ptr %149, align 4, !dbg !8
  %405 = load float, ptr %150, align 4, !dbg !8
  %406 = load float, ptr %151, align 4, !dbg !8
  %407 = load float, ptr %152, align 4, !dbg !8
  %408 = load float, ptr %153, align 4, !dbg !8
  %409 = load float, ptr %154, align 4, !dbg !8
  %410 = load float, ptr %155, align 4, !dbg !8
  %411 = load float, ptr %156, align 4, !dbg !8
  %412 = load float, ptr %157, align 4, !dbg !8
  %413 = load float, ptr %158, align 4, !dbg !8
  %414 = load float, ptr %159, align 4, !dbg !8
  %415 = load float, ptr %160, align 4, !dbg !8
  %416 = load float, ptr %161, align 4, !dbg !8
  %417 = load float, ptr %162, align 4, !dbg !8
  %418 = load float, ptr %163, align 4, !dbg !8
  %419 = load float, ptr %164, align 4, !dbg !8
  %420 = load float, ptr %165, align 4, !dbg !8
  %421 = load float, ptr %166, align 4, !dbg !8
  store float %294, ptr %37, align 4, !dbg !9
  store float %295, ptr %167, align 4, !dbg !9
  store float %296, ptr %168, align 4, !dbg !9
  store float %297, ptr %169, align 4, !dbg !9
  store float %298, ptr %170, align 4, !dbg !9
  store float %299, ptr %171, align 4, !dbg !9
  store float %300, ptr %172, align 4, !dbg !9
  store float %301, ptr %173, align 4, !dbg !9
  store float %302, ptr %174, align 4, !dbg !9
  store float %303, ptr %175, align 4, !dbg !9
  store float %304, ptr %176, align 4, !dbg !9
  store float %305, ptr %177, align 4, !dbg !9
  store float %306, ptr %178, align 4, !dbg !9
  store float %307, ptr %179, align 4, !dbg !9
  store float %308, ptr %180, align 4, !dbg !9
  store float %309, ptr %181, align 4, !dbg !9
  store float %310, ptr %182, align 4, !dbg !9
  store float %311, ptr %183, align 4, !dbg !9
  store float %312, ptr %184, align 4, !dbg !9
  store float %313, ptr %185, align 4, !dbg !9
  store float %314, ptr %186, align 4, !dbg !9
  store float %315, ptr %187, align 4, !dbg !9
  store float %316, ptr %188, align 4, !dbg !9
  store float %317, ptr %189, align 4, !dbg !9
  store float %318, ptr %190, align 4, !dbg !9
  store float %319, ptr %191, align 4, !dbg !9
  store float %320, ptr %192, align 4, !dbg !9
  store float %321, ptr %193, align 4, !dbg !9
  store float %322, ptr %194, align 4, !dbg !9
  store float %323, ptr %195, align 4, !dbg !9
  store float %324, ptr %196, align 4, !dbg !9
  store float %325, ptr %197, align 4, !dbg !9
  store float %326, ptr %198, align 4, !dbg !9
  store float %327, ptr %199, align 4, !dbg !9
  store float %328, ptr %200, align 4, !dbg !9
  store float %329, ptr %201, align 4, !dbg !9
  store float %330, ptr %202, align 4, !dbg !9
  store float %331, ptr %203, align 4, !dbg !9
  store float %332, ptr %204, align 4, !dbg !9
  store float %333, ptr %205, align 4, !dbg !9
  store float %334, ptr %206, align 4, !dbg !9
  store float %335, ptr %207, align 4, !dbg !9
  store float %336, ptr %208, align 4, !dbg !9
  store float %337, ptr %209, align 4, !dbg !9
  store float %338, ptr %210, align 4, !dbg !9
  store float %339, ptr %211, align 4, !dbg !9
  store float %340, ptr %212, align 4, !dbg !9
  store float %341, ptr %213, align 4, !dbg !9
  store float %342, ptr %214, align 4, !dbg !9
  store float %343, ptr %215, align 4, !dbg !9
  store float %344, ptr %216, align 4, !dbg !9
  store float %345, ptr %217, align 4, !dbg !9
  store float %346, ptr %218, align 4, !dbg !9
  store float %347, ptr %219, align 4, !dbg !9
  store float %348, ptr %220, align 4, !dbg !9
  store float %349, ptr %221, align 4, !dbg !9
  store float %350, ptr %222, align 4, !dbg !9
  store float %351, ptr %223, align 4, !dbg !9
  store float %352, ptr %224, align 4, !dbg !9
  store float %353, ptr %225, align 4, !dbg !9
  store float %354, ptr %226, align 4, !dbg !9
  store float %355, ptr %227, align 4, !dbg !9
  store float %356, ptr %228, align 4, !dbg !9
  store float %357, ptr %229, align 4, !dbg !9
  store float %358, ptr %230, align 4, !dbg !9
  store float %359, ptr %231, align 4, !dbg !9
  store float %360, ptr %232, align 4, !dbg !9
  store float %361, ptr %233, align 4, !dbg !9
  store float %362, ptr %234, align 4, !dbg !9
  store float %363, ptr %235, align 4, !dbg !9
  store float %364, ptr %236, align 4, !dbg !9
  store float %365, ptr %237, align 4, !dbg !9
  store float %366, ptr %238, align 4, !dbg !9
  store float %367, ptr %239, align 4, !dbg !9
  store float %368, ptr %240, align 4, !dbg !9
  store float %369, ptr %241, align 4, !dbg !9
  store float %370, ptr %242, align 4, !dbg !9
  store float %371, ptr %243, align 4, !dbg !9
  store float %372, ptr %244, align 4, !dbg !9
  store float %373, ptr %245, align 4, !dbg !9
  store float %374, ptr %246, align 4, !dbg !9
  store float %375, ptr %247, align 4, !dbg !9
  store float %376, ptr %248, align 4, !dbg !9
  store float %377, ptr %249, align 4, !dbg !9
  store float %378, ptr %250, align 4, !dbg !9
  store float %379, ptr %251, align 4, !dbg !9
  store float %380, ptr %252, align 4, !dbg !9
  store float %381, ptr %253, align 4, !dbg !9
  store float %382, ptr %254, align 4, !dbg !9
  store float %383, ptr %255, align 4, !dbg !9
  store float %384, ptr %256, align 4, !dbg !9
  store float %385, ptr %257, align 4, !dbg !9
  store float %386, ptr %258, align 4, !dbg !9
  store float %387, ptr %259, align 4, !dbg !9
  store float %388, ptr %260, align 4, !dbg !9
  store float %389, ptr %261, align 4, !dbg !9
  store float %390, ptr %262, align 4, !dbg !9
  store float %391, ptr %263, align 4, !dbg !9
  store float %392, ptr %264, align 4, !dbg !9
  store float %393, ptr %265, align 4, !dbg !9
  store float %394, ptr %266, align 4, !dbg !9
  store float %395, ptr %267, align 4, !dbg !9
  store float %396, ptr %268, align 4, !dbg !9
  store float %397, ptr %269, align 4, !dbg !9
  store float %398, ptr %270, align 4, !dbg !9
  store float %399, ptr %271, align 4, !dbg !9
  store float %400, ptr %272, align 4, !dbg !9
  store float %401, ptr %273, align 4, !dbg !9
  store float %402, ptr %274, align 4, !dbg !9
  store float %403, ptr %275, align 4, !dbg !9
  store float %404, ptr %276, align 4, !dbg !9
  store float %405, ptr %277, align 4, !dbg !9
  store float %406, ptr %278, align 4, !dbg !9
  store float %407, ptr %279, align 4, !dbg !9
  store float %408, ptr %280, align 4, !dbg !9
  store float %409, ptr %281, align 4, !dbg !9
  store float %410, ptr %282, align 4, !dbg !9
  store float %411, ptr %283, align 4, !dbg !9
  store float %412, ptr %284, align 4, !dbg !9
  store float %413, ptr %285, align 4, !dbg !9
  store float %414, ptr %286, align 4, !dbg !9
  store float %415, ptr %287, align 4, !dbg !9
  store float %416, ptr %288, align 4, !dbg !9
  store float %417, ptr %289, align 4, !dbg !9
  store float %418, ptr %290, align 4, !dbg !9
  store float %419, ptr %291, align 4, !dbg !9
  store float %420, ptr %292, align 4, !dbg !9
  store float %421, ptr %293, align 4, !dbg !9
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %423, label %422, !dbg !7

422:                                              ; preds = %39
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %37, i32 0, i32 %30), !dbg !7
  br label %423, !dbg !7

423:                                              ; preds = %422, %39
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %424 = add i32 %35, %15
  %425 = icmp slt i32 %424, %17
  br i1 %425, label %34, label %._crit_edge

._crit_edge:                                      ; preds = %423, %13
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
!3 = !{ptr @_full_tile, !"kernel", i32 1}
!4 = distinct !DISubprogram(name: "_full_tile", linkageName: "_full_tile", scope: !1, file: !1, line: 57, type: !5, scopeLine: 57, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !0)
!5 = !DISubroutineType(cc: DW_CC_normal, types: !6)
!6 = !{}
!7 = !DILocation(line: 57, scope: !4)
!8 = !DILocation(line: 65, column: 21, scope: !4)
!9 = !DILocation(line: 66, column: 25, scope: !4)
!10 = !DILocation(line: 67, column: 4, scope: !4)
