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
  %24 = shl nuw nsw i32 %23, 1
  %25 = shl i64 %3, 1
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

34:                                               ; preds = %.lr.ph, %551
  %35 = phi i32 [ %14, %.lr.ph ], [ %552, %551 ]
  %36 = alloca [128 x bfloat], align 2, !dbg !7
  %37 = alloca [128 x float], align 4, !dbg !7
  br i1 %.not, label %39, label %38, !dbg !7

38:                                               ; preds = %34
  call void @llvm.xpu.gm2lm_v3(ptr nonnull %36, ptr addrspace(1) %27, i32 0, i32 %24), !dbg !7
  br label %39, !dbg !7

39:                                               ; preds = %38, %34
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %40 = getelementptr inbounds i8, ptr %36, i32 2, !dbg !7
  %41 = getelementptr inbounds i8, ptr %36, i32 4, !dbg !7
  %42 = getelementptr inbounds i8, ptr %36, i32 6, !dbg !7
  %43 = getelementptr inbounds i8, ptr %36, i32 8, !dbg !7
  %44 = getelementptr inbounds i8, ptr %36, i32 10, !dbg !7
  %45 = getelementptr inbounds i8, ptr %36, i32 12, !dbg !7
  %46 = getelementptr inbounds i8, ptr %36, i32 14, !dbg !7
  %47 = getelementptr inbounds i8, ptr %36, i32 16, !dbg !7
  %48 = getelementptr inbounds i8, ptr %36, i32 18, !dbg !7
  %49 = getelementptr inbounds i8, ptr %36, i32 20, !dbg !7
  %50 = getelementptr inbounds i8, ptr %36, i32 22, !dbg !7
  %51 = getelementptr inbounds i8, ptr %36, i32 24, !dbg !7
  %52 = getelementptr inbounds i8, ptr %36, i32 26, !dbg !7
  %53 = getelementptr inbounds i8, ptr %36, i32 28, !dbg !7
  %54 = getelementptr inbounds i8, ptr %36, i32 30, !dbg !7
  %55 = getelementptr inbounds i8, ptr %36, i32 32, !dbg !7
  %56 = getelementptr inbounds i8, ptr %36, i32 34, !dbg !7
  %57 = getelementptr inbounds i8, ptr %36, i32 36, !dbg !7
  %58 = getelementptr inbounds i8, ptr %36, i32 38, !dbg !7
  %59 = getelementptr inbounds i8, ptr %36, i32 40, !dbg !7
  %60 = getelementptr inbounds i8, ptr %36, i32 42, !dbg !7
  %61 = getelementptr inbounds i8, ptr %36, i32 44, !dbg !7
  %62 = getelementptr inbounds i8, ptr %36, i32 46, !dbg !7
  %63 = getelementptr inbounds i8, ptr %36, i32 48, !dbg !7
  %64 = getelementptr inbounds i8, ptr %36, i32 50, !dbg !7
  %65 = getelementptr inbounds i8, ptr %36, i32 52, !dbg !7
  %66 = getelementptr inbounds i8, ptr %36, i32 54, !dbg !7
  %67 = getelementptr inbounds i8, ptr %36, i32 56, !dbg !7
  %68 = getelementptr inbounds i8, ptr %36, i32 58, !dbg !7
  %69 = getelementptr inbounds i8, ptr %36, i32 60, !dbg !7
  %70 = getelementptr inbounds i8, ptr %36, i32 62, !dbg !7
  %71 = getelementptr inbounds i8, ptr %36, i32 64, !dbg !7
  %72 = getelementptr inbounds i8, ptr %36, i32 66, !dbg !7
  %73 = getelementptr inbounds i8, ptr %36, i32 68, !dbg !7
  %74 = getelementptr inbounds i8, ptr %36, i32 70, !dbg !7
  %75 = getelementptr inbounds i8, ptr %36, i32 72, !dbg !7
  %76 = getelementptr inbounds i8, ptr %36, i32 74, !dbg !7
  %77 = getelementptr inbounds i8, ptr %36, i32 76, !dbg !7
  %78 = getelementptr inbounds i8, ptr %36, i32 78, !dbg !7
  %79 = getelementptr inbounds i8, ptr %36, i32 80, !dbg !7
  %80 = getelementptr inbounds i8, ptr %36, i32 82, !dbg !7
  %81 = getelementptr inbounds i8, ptr %36, i32 84, !dbg !7
  %82 = getelementptr inbounds i8, ptr %36, i32 86, !dbg !7
  %83 = getelementptr inbounds i8, ptr %36, i32 88, !dbg !7
  %84 = getelementptr inbounds i8, ptr %36, i32 90, !dbg !7
  %85 = getelementptr inbounds i8, ptr %36, i32 92, !dbg !7
  %86 = getelementptr inbounds i8, ptr %36, i32 94, !dbg !7
  %87 = getelementptr inbounds i8, ptr %36, i32 96, !dbg !7
  %88 = getelementptr inbounds i8, ptr %36, i32 98, !dbg !7
  %89 = getelementptr inbounds i8, ptr %36, i32 100, !dbg !7
  %90 = getelementptr inbounds i8, ptr %36, i32 102, !dbg !7
  %91 = getelementptr inbounds i8, ptr %36, i32 104, !dbg !7
  %92 = getelementptr inbounds i8, ptr %36, i32 106, !dbg !7
  %93 = getelementptr inbounds i8, ptr %36, i32 108, !dbg !7
  %94 = getelementptr inbounds i8, ptr %36, i32 110, !dbg !7
  %95 = getelementptr inbounds i8, ptr %36, i32 112, !dbg !7
  %96 = getelementptr inbounds i8, ptr %36, i32 114, !dbg !7
  %97 = getelementptr inbounds i8, ptr %36, i32 116, !dbg !7
  %98 = getelementptr inbounds i8, ptr %36, i32 118, !dbg !7
  %99 = getelementptr inbounds i8, ptr %36, i32 120, !dbg !7
  %100 = getelementptr inbounds i8, ptr %36, i32 122, !dbg !7
  %101 = getelementptr inbounds i8, ptr %36, i32 124, !dbg !7
  %102 = getelementptr inbounds i8, ptr %36, i32 126, !dbg !7
  %103 = getelementptr inbounds i8, ptr %36, i32 128, !dbg !7
  %104 = getelementptr inbounds i8, ptr %36, i32 130, !dbg !7
  %105 = getelementptr inbounds i8, ptr %36, i32 132, !dbg !7
  %106 = getelementptr inbounds i8, ptr %36, i32 134, !dbg !7
  %107 = getelementptr inbounds i8, ptr %36, i32 136, !dbg !7
  %108 = getelementptr inbounds i8, ptr %36, i32 138, !dbg !7
  %109 = getelementptr inbounds i8, ptr %36, i32 140, !dbg !7
  %110 = getelementptr inbounds i8, ptr %36, i32 142, !dbg !7
  %111 = getelementptr inbounds i8, ptr %36, i32 144, !dbg !7
  %112 = getelementptr inbounds i8, ptr %36, i32 146, !dbg !7
  %113 = getelementptr inbounds i8, ptr %36, i32 148, !dbg !7
  %114 = getelementptr inbounds i8, ptr %36, i32 150, !dbg !7
  %115 = getelementptr inbounds i8, ptr %36, i32 152, !dbg !7
  %116 = getelementptr inbounds i8, ptr %36, i32 154, !dbg !7
  %117 = getelementptr inbounds i8, ptr %36, i32 156, !dbg !7
  %118 = getelementptr inbounds i8, ptr %36, i32 158, !dbg !7
  %119 = getelementptr inbounds i8, ptr %36, i32 160, !dbg !7
  %120 = getelementptr inbounds i8, ptr %36, i32 162, !dbg !7
  %121 = getelementptr inbounds i8, ptr %36, i32 164, !dbg !7
  %122 = getelementptr inbounds i8, ptr %36, i32 166, !dbg !7
  %123 = getelementptr inbounds i8, ptr %36, i32 168, !dbg !7
  %124 = getelementptr inbounds i8, ptr %36, i32 170, !dbg !7
  %125 = getelementptr inbounds i8, ptr %36, i32 172, !dbg !7
  %126 = getelementptr inbounds i8, ptr %36, i32 174, !dbg !7
  %127 = getelementptr inbounds i8, ptr %36, i32 176, !dbg !7
  %128 = getelementptr inbounds i8, ptr %36, i32 178, !dbg !7
  %129 = getelementptr inbounds i8, ptr %36, i32 180, !dbg !7
  %130 = getelementptr inbounds i8, ptr %36, i32 182, !dbg !7
  %131 = getelementptr inbounds i8, ptr %36, i32 184, !dbg !7
  %132 = getelementptr inbounds i8, ptr %36, i32 186, !dbg !7
  %133 = getelementptr inbounds i8, ptr %36, i32 188, !dbg !7
  %134 = getelementptr inbounds i8, ptr %36, i32 190, !dbg !7
  %135 = getelementptr inbounds i8, ptr %36, i32 192, !dbg !7
  %136 = getelementptr inbounds i8, ptr %36, i32 194, !dbg !7
  %137 = getelementptr inbounds i8, ptr %36, i32 196, !dbg !7
  %138 = getelementptr inbounds i8, ptr %36, i32 198, !dbg !7
  %139 = getelementptr inbounds i8, ptr %36, i32 200, !dbg !7
  %140 = getelementptr inbounds i8, ptr %36, i32 202, !dbg !7
  %141 = getelementptr inbounds i8, ptr %36, i32 204, !dbg !7
  %142 = getelementptr inbounds i8, ptr %36, i32 206, !dbg !7
  %143 = getelementptr inbounds i8, ptr %36, i32 208, !dbg !7
  %144 = getelementptr inbounds i8, ptr %36, i32 210, !dbg !7
  %145 = getelementptr inbounds i8, ptr %36, i32 212, !dbg !7
  %146 = getelementptr inbounds i8, ptr %36, i32 214, !dbg !7
  %147 = getelementptr inbounds i8, ptr %36, i32 216, !dbg !7
  %148 = getelementptr inbounds i8, ptr %36, i32 218, !dbg !7
  %149 = getelementptr inbounds i8, ptr %36, i32 220, !dbg !7
  %150 = getelementptr inbounds i8, ptr %36, i32 222, !dbg !7
  %151 = getelementptr inbounds i8, ptr %36, i32 224, !dbg !7
  %152 = getelementptr inbounds i8, ptr %36, i32 226, !dbg !7
  %153 = getelementptr inbounds i8, ptr %36, i32 228, !dbg !7
  %154 = getelementptr inbounds i8, ptr %36, i32 230, !dbg !7
  %155 = getelementptr inbounds i8, ptr %36, i32 232, !dbg !7
  %156 = getelementptr inbounds i8, ptr %36, i32 234, !dbg !7
  %157 = getelementptr inbounds i8, ptr %36, i32 236, !dbg !7
  %158 = getelementptr inbounds i8, ptr %36, i32 238, !dbg !7
  %159 = getelementptr inbounds i8, ptr %36, i32 240, !dbg !7
  %160 = getelementptr inbounds i8, ptr %36, i32 242, !dbg !7
  %161 = getelementptr inbounds i8, ptr %36, i32 244, !dbg !7
  %162 = getelementptr inbounds i8, ptr %36, i32 246, !dbg !7
  %163 = getelementptr inbounds i8, ptr %36, i32 248, !dbg !7
  %164 = getelementptr inbounds i8, ptr %36, i32 250, !dbg !7
  %165 = getelementptr inbounds i8, ptr %36, i32 252, !dbg !7
  %166 = getelementptr inbounds i8, ptr %36, i32 254, !dbg !7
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
  %294 = load bfloat, ptr %36, align 2, !dbg !8
  %295 = load bfloat, ptr %40, align 2, !dbg !8
  %296 = load bfloat, ptr %41, align 2, !dbg !8
  %297 = load bfloat, ptr %42, align 2, !dbg !8
  %298 = load bfloat, ptr %43, align 2, !dbg !8
  %299 = load bfloat, ptr %44, align 2, !dbg !8
  %300 = load bfloat, ptr %45, align 2, !dbg !8
  %301 = load bfloat, ptr %46, align 2, !dbg !8
  %302 = load bfloat, ptr %47, align 2, !dbg !8
  %303 = load bfloat, ptr %48, align 2, !dbg !8
  %304 = load bfloat, ptr %49, align 2, !dbg !8
  %305 = load bfloat, ptr %50, align 2, !dbg !8
  %306 = load bfloat, ptr %51, align 2, !dbg !8
  %307 = load bfloat, ptr %52, align 2, !dbg !8
  %308 = load bfloat, ptr %53, align 2, !dbg !8
  %309 = load bfloat, ptr %54, align 2, !dbg !8
  %310 = load bfloat, ptr %55, align 2, !dbg !8
  %311 = load bfloat, ptr %56, align 2, !dbg !8
  %312 = load bfloat, ptr %57, align 2, !dbg !8
  %313 = load bfloat, ptr %58, align 2, !dbg !8
  %314 = load bfloat, ptr %59, align 2, !dbg !8
  %315 = load bfloat, ptr %60, align 2, !dbg !8
  %316 = load bfloat, ptr %61, align 2, !dbg !8
  %317 = load bfloat, ptr %62, align 2, !dbg !8
  %318 = load bfloat, ptr %63, align 2, !dbg !8
  %319 = load bfloat, ptr %64, align 2, !dbg !8
  %320 = load bfloat, ptr %65, align 2, !dbg !8
  %321 = load bfloat, ptr %66, align 2, !dbg !8
  %322 = load bfloat, ptr %67, align 2, !dbg !8
  %323 = load bfloat, ptr %68, align 2, !dbg !8
  %324 = load bfloat, ptr %69, align 2, !dbg !8
  %325 = load bfloat, ptr %70, align 2, !dbg !8
  %326 = load bfloat, ptr %71, align 2, !dbg !8
  %327 = load bfloat, ptr %72, align 2, !dbg !8
  %328 = load bfloat, ptr %73, align 2, !dbg !8
  %329 = load bfloat, ptr %74, align 2, !dbg !8
  %330 = load bfloat, ptr %75, align 2, !dbg !8
  %331 = load bfloat, ptr %76, align 2, !dbg !8
  %332 = load bfloat, ptr %77, align 2, !dbg !8
  %333 = load bfloat, ptr %78, align 2, !dbg !8
  %334 = load bfloat, ptr %79, align 2, !dbg !8
  %335 = load bfloat, ptr %80, align 2, !dbg !8
  %336 = load bfloat, ptr %81, align 2, !dbg !8
  %337 = load bfloat, ptr %82, align 2, !dbg !8
  %338 = load bfloat, ptr %83, align 2, !dbg !8
  %339 = load bfloat, ptr %84, align 2, !dbg !8
  %340 = load bfloat, ptr %85, align 2, !dbg !8
  %341 = load bfloat, ptr %86, align 2, !dbg !8
  %342 = load bfloat, ptr %87, align 2, !dbg !8
  %343 = load bfloat, ptr %88, align 2, !dbg !8
  %344 = load bfloat, ptr %89, align 2, !dbg !8
  %345 = load bfloat, ptr %90, align 2, !dbg !8
  %346 = load bfloat, ptr %91, align 2, !dbg !8
  %347 = load bfloat, ptr %92, align 2, !dbg !8
  %348 = load bfloat, ptr %93, align 2, !dbg !8
  %349 = load bfloat, ptr %94, align 2, !dbg !8
  %350 = load bfloat, ptr %95, align 2, !dbg !8
  %351 = load bfloat, ptr %96, align 2, !dbg !8
  %352 = load bfloat, ptr %97, align 2, !dbg !8
  %353 = load bfloat, ptr %98, align 2, !dbg !8
  %354 = load bfloat, ptr %99, align 2, !dbg !8
  %355 = load bfloat, ptr %100, align 2, !dbg !8
  %356 = load bfloat, ptr %101, align 2, !dbg !8
  %357 = load bfloat, ptr %102, align 2, !dbg !8
  %358 = load bfloat, ptr %103, align 2, !dbg !8
  %359 = load bfloat, ptr %104, align 2, !dbg !8
  %360 = load bfloat, ptr %105, align 2, !dbg !8
  %361 = load bfloat, ptr %106, align 2, !dbg !8
  %362 = load bfloat, ptr %107, align 2, !dbg !8
  %363 = load bfloat, ptr %108, align 2, !dbg !8
  %364 = load bfloat, ptr %109, align 2, !dbg !8
  %365 = load bfloat, ptr %110, align 2, !dbg !8
  %366 = load bfloat, ptr %111, align 2, !dbg !8
  %367 = load bfloat, ptr %112, align 2, !dbg !8
  %368 = load bfloat, ptr %113, align 2, !dbg !8
  %369 = load bfloat, ptr %114, align 2, !dbg !8
  %370 = load bfloat, ptr %115, align 2, !dbg !8
  %371 = load bfloat, ptr %116, align 2, !dbg !8
  %372 = load bfloat, ptr %117, align 2, !dbg !8
  %373 = load bfloat, ptr %118, align 2, !dbg !8
  %374 = load bfloat, ptr %119, align 2, !dbg !8
  %375 = load bfloat, ptr %120, align 2, !dbg !8
  %376 = load bfloat, ptr %121, align 2, !dbg !8
  %377 = load bfloat, ptr %122, align 2, !dbg !8
  %378 = load bfloat, ptr %123, align 2, !dbg !8
  %379 = load bfloat, ptr %124, align 2, !dbg !8
  %380 = load bfloat, ptr %125, align 2, !dbg !8
  %381 = load bfloat, ptr %126, align 2, !dbg !8
  %382 = load bfloat, ptr %127, align 2, !dbg !8
  %383 = load bfloat, ptr %128, align 2, !dbg !8
  %384 = load bfloat, ptr %129, align 2, !dbg !8
  %385 = load bfloat, ptr %130, align 2, !dbg !8
  %386 = load bfloat, ptr %131, align 2, !dbg !8
  %387 = load bfloat, ptr %132, align 2, !dbg !8
  %388 = load bfloat, ptr %133, align 2, !dbg !8
  %389 = load bfloat, ptr %134, align 2, !dbg !8
  %390 = load bfloat, ptr %135, align 2, !dbg !8
  %391 = load bfloat, ptr %136, align 2, !dbg !8
  %392 = load bfloat, ptr %137, align 2, !dbg !8
  %393 = load bfloat, ptr %138, align 2, !dbg !8
  %394 = load bfloat, ptr %139, align 2, !dbg !8
  %395 = load bfloat, ptr %140, align 2, !dbg !8
  %396 = load bfloat, ptr %141, align 2, !dbg !8
  %397 = load bfloat, ptr %142, align 2, !dbg !8
  %398 = load bfloat, ptr %143, align 2, !dbg !8
  %399 = load bfloat, ptr %144, align 2, !dbg !8
  %400 = load bfloat, ptr %145, align 2, !dbg !8
  %401 = load bfloat, ptr %146, align 2, !dbg !8
  %402 = load bfloat, ptr %147, align 2, !dbg !8
  %403 = load bfloat, ptr %148, align 2, !dbg !8
  %404 = load bfloat, ptr %149, align 2, !dbg !8
  %405 = load bfloat, ptr %150, align 2, !dbg !8
  %406 = load bfloat, ptr %151, align 2, !dbg !8
  %407 = load bfloat, ptr %152, align 2, !dbg !8
  %408 = load bfloat, ptr %153, align 2, !dbg !8
  %409 = load bfloat, ptr %154, align 2, !dbg !8
  %410 = load bfloat, ptr %155, align 2, !dbg !8
  %411 = load bfloat, ptr %156, align 2, !dbg !8
  %412 = load bfloat, ptr %157, align 2, !dbg !8
  %413 = load bfloat, ptr %158, align 2, !dbg !8
  %414 = load bfloat, ptr %159, align 2, !dbg !8
  %415 = load bfloat, ptr %160, align 2, !dbg !8
  %416 = load bfloat, ptr %161, align 2, !dbg !8
  %417 = load bfloat, ptr %162, align 2, !dbg !8
  %418 = load bfloat, ptr %163, align 2, !dbg !8
  %419 = load bfloat, ptr %164, align 2, !dbg !8
  %420 = load bfloat, ptr %165, align 2, !dbg !8
  %421 = load bfloat, ptr %166, align 2, !dbg !8
  %422 = fpext bfloat %294 to float, !dbg !9
  %423 = fpext bfloat %295 to float, !dbg !9
  %424 = fpext bfloat %296 to float, !dbg !9
  %425 = fpext bfloat %297 to float, !dbg !9
  %426 = fpext bfloat %298 to float, !dbg !9
  %427 = fpext bfloat %299 to float, !dbg !9
  %428 = fpext bfloat %300 to float, !dbg !9
  %429 = fpext bfloat %301 to float, !dbg !9
  %430 = fpext bfloat %302 to float, !dbg !9
  %431 = fpext bfloat %303 to float, !dbg !9
  %432 = fpext bfloat %304 to float, !dbg !9
  %433 = fpext bfloat %305 to float, !dbg !9
  %434 = fpext bfloat %306 to float, !dbg !9
  %435 = fpext bfloat %307 to float, !dbg !9
  %436 = fpext bfloat %308 to float, !dbg !9
  %437 = fpext bfloat %309 to float, !dbg !9
  %438 = fpext bfloat %310 to float, !dbg !9
  %439 = fpext bfloat %311 to float, !dbg !9
  %440 = fpext bfloat %312 to float, !dbg !9
  %441 = fpext bfloat %313 to float, !dbg !9
  %442 = fpext bfloat %314 to float, !dbg !9
  %443 = fpext bfloat %315 to float, !dbg !9
  %444 = fpext bfloat %316 to float, !dbg !9
  %445 = fpext bfloat %317 to float, !dbg !9
  %446 = fpext bfloat %318 to float, !dbg !9
  %447 = fpext bfloat %319 to float, !dbg !9
  %448 = fpext bfloat %320 to float, !dbg !9
  %449 = fpext bfloat %321 to float, !dbg !9
  %450 = fpext bfloat %322 to float, !dbg !9
  %451 = fpext bfloat %323 to float, !dbg !9
  %452 = fpext bfloat %324 to float, !dbg !9
  %453 = fpext bfloat %325 to float, !dbg !9
  %454 = fpext bfloat %326 to float, !dbg !9
  %455 = fpext bfloat %327 to float, !dbg !9
  %456 = fpext bfloat %328 to float, !dbg !9
  %457 = fpext bfloat %329 to float, !dbg !9
  %458 = fpext bfloat %330 to float, !dbg !9
  %459 = fpext bfloat %331 to float, !dbg !9
  %460 = fpext bfloat %332 to float, !dbg !9
  %461 = fpext bfloat %333 to float, !dbg !9
  %462 = fpext bfloat %334 to float, !dbg !9
  %463 = fpext bfloat %335 to float, !dbg !9
  %464 = fpext bfloat %336 to float, !dbg !9
  %465 = fpext bfloat %337 to float, !dbg !9
  %466 = fpext bfloat %338 to float, !dbg !9
  %467 = fpext bfloat %339 to float, !dbg !9
  %468 = fpext bfloat %340 to float, !dbg !9
  %469 = fpext bfloat %341 to float, !dbg !9
  %470 = fpext bfloat %342 to float, !dbg !9
  %471 = fpext bfloat %343 to float, !dbg !9
  %472 = fpext bfloat %344 to float, !dbg !9
  %473 = fpext bfloat %345 to float, !dbg !9
  %474 = fpext bfloat %346 to float, !dbg !9
  %475 = fpext bfloat %347 to float, !dbg !9
  %476 = fpext bfloat %348 to float, !dbg !9
  %477 = fpext bfloat %349 to float, !dbg !9
  %478 = fpext bfloat %350 to float, !dbg !9
  %479 = fpext bfloat %351 to float, !dbg !9
  %480 = fpext bfloat %352 to float, !dbg !9
  %481 = fpext bfloat %353 to float, !dbg !9
  %482 = fpext bfloat %354 to float, !dbg !9
  %483 = fpext bfloat %355 to float, !dbg !9
  %484 = fpext bfloat %356 to float, !dbg !9
  %485 = fpext bfloat %357 to float, !dbg !9
  %486 = fpext bfloat %358 to float, !dbg !9
  %487 = fpext bfloat %359 to float, !dbg !9
  %488 = fpext bfloat %360 to float, !dbg !9
  %489 = fpext bfloat %361 to float, !dbg !9
  %490 = fpext bfloat %362 to float, !dbg !9
  %491 = fpext bfloat %363 to float, !dbg !9
  %492 = fpext bfloat %364 to float, !dbg !9
  %493 = fpext bfloat %365 to float, !dbg !9
  %494 = fpext bfloat %366 to float, !dbg !9
  %495 = fpext bfloat %367 to float, !dbg !9
  %496 = fpext bfloat %368 to float, !dbg !9
  %497 = fpext bfloat %369 to float, !dbg !9
  %498 = fpext bfloat %370 to float, !dbg !9
  %499 = fpext bfloat %371 to float, !dbg !9
  %500 = fpext bfloat %372 to float, !dbg !9
  %501 = fpext bfloat %373 to float, !dbg !9
  %502 = fpext bfloat %374 to float, !dbg !9
  %503 = fpext bfloat %375 to float, !dbg !9
  %504 = fpext bfloat %376 to float, !dbg !9
  %505 = fpext bfloat %377 to float, !dbg !9
  %506 = fpext bfloat %378 to float, !dbg !9
  %507 = fpext bfloat %379 to float, !dbg !9
  %508 = fpext bfloat %380 to float, !dbg !9
  %509 = fpext bfloat %381 to float, !dbg !9
  %510 = fpext bfloat %382 to float, !dbg !9
  %511 = fpext bfloat %383 to float, !dbg !9
  %512 = fpext bfloat %384 to float, !dbg !9
  %513 = fpext bfloat %385 to float, !dbg !9
  %514 = fpext bfloat %386 to float, !dbg !9
  %515 = fpext bfloat %387 to float, !dbg !9
  %516 = fpext bfloat %388 to float, !dbg !9
  %517 = fpext bfloat %389 to float, !dbg !9
  %518 = fpext bfloat %390 to float, !dbg !9
  %519 = fpext bfloat %391 to float, !dbg !9
  %520 = fpext bfloat %392 to float, !dbg !9
  %521 = fpext bfloat %393 to float, !dbg !9
  %522 = fpext bfloat %394 to float, !dbg !9
  %523 = fpext bfloat %395 to float, !dbg !9
  %524 = fpext bfloat %396 to float, !dbg !9
  %525 = fpext bfloat %397 to float, !dbg !9
  %526 = fpext bfloat %398 to float, !dbg !9
  %527 = fpext bfloat %399 to float, !dbg !9
  %528 = fpext bfloat %400 to float, !dbg !9
  %529 = fpext bfloat %401 to float, !dbg !9
  %530 = fpext bfloat %402 to float, !dbg !9
  %531 = fpext bfloat %403 to float, !dbg !9
  %532 = fpext bfloat %404 to float, !dbg !9
  %533 = fpext bfloat %405 to float, !dbg !9
  %534 = fpext bfloat %406 to float, !dbg !9
  %535 = fpext bfloat %407 to float, !dbg !9
  %536 = fpext bfloat %408 to float, !dbg !9
  %537 = fpext bfloat %409 to float, !dbg !9
  %538 = fpext bfloat %410 to float, !dbg !9
  %539 = fpext bfloat %411 to float, !dbg !9
  %540 = fpext bfloat %412 to float, !dbg !9
  %541 = fpext bfloat %413 to float, !dbg !9
  %542 = fpext bfloat %414 to float, !dbg !9
  %543 = fpext bfloat %415 to float, !dbg !9
  %544 = fpext bfloat %416 to float, !dbg !9
  %545 = fpext bfloat %417 to float, !dbg !9
  %546 = fpext bfloat %418 to float, !dbg !9
  %547 = fpext bfloat %419 to float, !dbg !9
  %548 = fpext bfloat %420 to float, !dbg !9
  %549 = fpext bfloat %421 to float, !dbg !9
  store float %422, ptr %37, align 4, !dbg !10
  store float %423, ptr %167, align 4, !dbg !10
  store float %424, ptr %168, align 4, !dbg !10
  store float %425, ptr %169, align 4, !dbg !10
  store float %426, ptr %170, align 4, !dbg !10
  store float %427, ptr %171, align 4, !dbg !10
  store float %428, ptr %172, align 4, !dbg !10
  store float %429, ptr %173, align 4, !dbg !10
  store float %430, ptr %174, align 4, !dbg !10
  store float %431, ptr %175, align 4, !dbg !10
  store float %432, ptr %176, align 4, !dbg !10
  store float %433, ptr %177, align 4, !dbg !10
  store float %434, ptr %178, align 4, !dbg !10
  store float %435, ptr %179, align 4, !dbg !10
  store float %436, ptr %180, align 4, !dbg !10
  store float %437, ptr %181, align 4, !dbg !10
  store float %438, ptr %182, align 4, !dbg !10
  store float %439, ptr %183, align 4, !dbg !10
  store float %440, ptr %184, align 4, !dbg !10
  store float %441, ptr %185, align 4, !dbg !10
  store float %442, ptr %186, align 4, !dbg !10
  store float %443, ptr %187, align 4, !dbg !10
  store float %444, ptr %188, align 4, !dbg !10
  store float %445, ptr %189, align 4, !dbg !10
  store float %446, ptr %190, align 4, !dbg !10
  store float %447, ptr %191, align 4, !dbg !10
  store float %448, ptr %192, align 4, !dbg !10
  store float %449, ptr %193, align 4, !dbg !10
  store float %450, ptr %194, align 4, !dbg !10
  store float %451, ptr %195, align 4, !dbg !10
  store float %452, ptr %196, align 4, !dbg !10
  store float %453, ptr %197, align 4, !dbg !10
  store float %454, ptr %198, align 4, !dbg !10
  store float %455, ptr %199, align 4, !dbg !10
  store float %456, ptr %200, align 4, !dbg !10
  store float %457, ptr %201, align 4, !dbg !10
  store float %458, ptr %202, align 4, !dbg !10
  store float %459, ptr %203, align 4, !dbg !10
  store float %460, ptr %204, align 4, !dbg !10
  store float %461, ptr %205, align 4, !dbg !10
  store float %462, ptr %206, align 4, !dbg !10
  store float %463, ptr %207, align 4, !dbg !10
  store float %464, ptr %208, align 4, !dbg !10
  store float %465, ptr %209, align 4, !dbg !10
  store float %466, ptr %210, align 4, !dbg !10
  store float %467, ptr %211, align 4, !dbg !10
  store float %468, ptr %212, align 4, !dbg !10
  store float %469, ptr %213, align 4, !dbg !10
  store float %470, ptr %214, align 4, !dbg !10
  store float %471, ptr %215, align 4, !dbg !10
  store float %472, ptr %216, align 4, !dbg !10
  store float %473, ptr %217, align 4, !dbg !10
  store float %474, ptr %218, align 4, !dbg !10
  store float %475, ptr %219, align 4, !dbg !10
  store float %476, ptr %220, align 4, !dbg !10
  store float %477, ptr %221, align 4, !dbg !10
  store float %478, ptr %222, align 4, !dbg !10
  store float %479, ptr %223, align 4, !dbg !10
  store float %480, ptr %224, align 4, !dbg !10
  store float %481, ptr %225, align 4, !dbg !10
  store float %482, ptr %226, align 4, !dbg !10
  store float %483, ptr %227, align 4, !dbg !10
  store float %484, ptr %228, align 4, !dbg !10
  store float %485, ptr %229, align 4, !dbg !10
  store float %486, ptr %230, align 4, !dbg !10
  store float %487, ptr %231, align 4, !dbg !10
  store float %488, ptr %232, align 4, !dbg !10
  store float %489, ptr %233, align 4, !dbg !10
  store float %490, ptr %234, align 4, !dbg !10
  store float %491, ptr %235, align 4, !dbg !10
  store float %492, ptr %236, align 4, !dbg !10
  store float %493, ptr %237, align 4, !dbg !10
  store float %494, ptr %238, align 4, !dbg !10
  store float %495, ptr %239, align 4, !dbg !10
  store float %496, ptr %240, align 4, !dbg !10
  store float %497, ptr %241, align 4, !dbg !10
  store float %498, ptr %242, align 4, !dbg !10
  store float %499, ptr %243, align 4, !dbg !10
  store float %500, ptr %244, align 4, !dbg !10
  store float %501, ptr %245, align 4, !dbg !10
  store float %502, ptr %246, align 4, !dbg !10
  store float %503, ptr %247, align 4, !dbg !10
  store float %504, ptr %248, align 4, !dbg !10
  store float %505, ptr %249, align 4, !dbg !10
  store float %506, ptr %250, align 4, !dbg !10
  store float %507, ptr %251, align 4, !dbg !10
  store float %508, ptr %252, align 4, !dbg !10
  store float %509, ptr %253, align 4, !dbg !10
  store float %510, ptr %254, align 4, !dbg !10
  store float %511, ptr %255, align 4, !dbg !10
  store float %512, ptr %256, align 4, !dbg !10
  store float %513, ptr %257, align 4, !dbg !10
  store float %514, ptr %258, align 4, !dbg !10
  store float %515, ptr %259, align 4, !dbg !10
  store float %516, ptr %260, align 4, !dbg !10
  store float %517, ptr %261, align 4, !dbg !10
  store float %518, ptr %262, align 4, !dbg !10
  store float %519, ptr %263, align 4, !dbg !10
  store float %520, ptr %264, align 4, !dbg !10
  store float %521, ptr %265, align 4, !dbg !10
  store float %522, ptr %266, align 4, !dbg !10
  store float %523, ptr %267, align 4, !dbg !10
  store float %524, ptr %268, align 4, !dbg !10
  store float %525, ptr %269, align 4, !dbg !10
  store float %526, ptr %270, align 4, !dbg !10
  store float %527, ptr %271, align 4, !dbg !10
  store float %528, ptr %272, align 4, !dbg !10
  store float %529, ptr %273, align 4, !dbg !10
  store float %530, ptr %274, align 4, !dbg !10
  store float %531, ptr %275, align 4, !dbg !10
  store float %532, ptr %276, align 4, !dbg !10
  store float %533, ptr %277, align 4, !dbg !10
  store float %534, ptr %278, align 4, !dbg !10
  store float %535, ptr %279, align 4, !dbg !10
  store float %536, ptr %280, align 4, !dbg !10
  store float %537, ptr %281, align 4, !dbg !10
  store float %538, ptr %282, align 4, !dbg !10
  store float %539, ptr %283, align 4, !dbg !10
  store float %540, ptr %284, align 4, !dbg !10
  store float %541, ptr %285, align 4, !dbg !10
  store float %542, ptr %286, align 4, !dbg !10
  store float %543, ptr %287, align 4, !dbg !10
  store float %544, ptr %288, align 4, !dbg !10
  store float %545, ptr %289, align 4, !dbg !10
  store float %546, ptr %290, align 4, !dbg !10
  store float %547, ptr %291, align 4, !dbg !10
  store float %548, ptr %292, align 4, !dbg !10
  store float %549, ptr %293, align 4, !dbg !10
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  br i1 %.not4, label %551, label %550, !dbg !7

550:                                              ; preds = %39
  call void @llvm.xpu.lm2gm_v3(ptr addrspace(1) %33, ptr nonnull %37, i32 0, i32 %30), !dbg !7
  br label %551, !dbg !7

551:                                              ; preds = %550, %39
  call void @llvm.xpu.mfence.v2(i32 1), !dbg !7
  %552 = add i32 %35, %15
  %553 = icmp slt i32 %552, %17
  br i1 %553, label %34, label %._crit_edge

._crit_edge:                                      ; preds = %551, %13
  ret void, !dbg !11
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
!9 = !DILocation(line: 66, column: 35, scope: !4)
!10 = !DILocation(line: 66, column: 25, scope: !4)
!11 = !DILocation(line: 67, column: 4, scope: !4)
