// Allocation analysis only. Each allocation is 512 bytes. Do not launch.
#shared = #ttg.swizzled_shared<{vec = 2, perPhase = 2, maxPhase = 4, order = [1, 0]}>
module attributes {"ttg.num-warps" = 4 : i32, "ttg.num-ctas" = 1 : i32} {
  tt.func @disjoint() {
    %a = ttg.local_alloc : () -> !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    ttg.local_dealloc %a : !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    %b = ttg.local_alloc : () -> !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    ttg.local_dealloc %b : !ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>
    tt.return
  }
}
