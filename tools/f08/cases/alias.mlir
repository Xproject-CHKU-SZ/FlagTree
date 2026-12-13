// Allocation analysis only. Each allocation is 512 bytes. Do not launch.
#shared = #ttg.swizzled_shared<{vec = 2, perPhase = 2, maxPhase = 4, order = [1, 0]}>
#blocked = #ttg.blocked<{sizePerThread = [1, 4], threadsPerWarp = [4, 8], warpsPerCTA = [4, 1], order = [1, 0]}>
module attributes {"ttg.num-warps" = 4 : i32, "ttg.num-ctas" = 1 : i32} {
  tt.func @alias() {
    %a = ttg.local_alloc : () -> !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    %index = arith.constant 0 : i32
    %view = ttg.memdesc_index %a[%index] : !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable> -> !ttg.memdesc<16x16xf16, #shared, #ttg.shared_memory, mutable>
    %b = ttg.local_alloc : () -> !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    %read = ttg.local_load %view : !ttg.memdesc<16x16xf16, #shared, #ttg.shared_memory, mutable> -> tensor<16x16xf16, #blocked>
    ttg.local_dealloc %b : !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    tt.return
  }
}
