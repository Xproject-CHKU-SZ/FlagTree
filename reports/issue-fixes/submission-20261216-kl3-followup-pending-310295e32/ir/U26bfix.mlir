#cluster = #triton_xpu.cluster<{sizePerCore = [1, 128], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster1 = #triton_xpu.cluster<{sizePerCore = [1], coresPerGroup = [1], groupsPerCluster = [64], order = [0]}>
#cluster2 = #triton_xpu.cluster<{sizePerCore = [1, 1], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster3 = #triton_xpu.cluster<{sizePerCore = [128], coresPerGroup = [1], groupsPerCluster = [1], order = [0]}>
#shared = #ttg.swizzled_shared<{vec = 1, perPhase = 1, maxPhase = 1, order = [1, 0]}>
#smem = #ttg.shared_memory
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32, "ttg.num-warps" = 64 : i32, "ttg.threads-per-warp" = 1 : i32} {
  tt.func public @_masked_tile(%arg0: !tt.tensordesc<tensor<64x128xf32>>, %arg1: i32, %arg2: i32, %arg3: i64, %arg4: i64, %arg5: !tt.tensordesc<tensor<64x128xf32>>, %arg6: i32, %arg7: i32, %arg8: i64, %arg9: i64, %arg10: i32, %arg11: i32, %arg12: i32, %arg13: i32) attributes {noinline = false} {
    %cst = arith.constant dense<-7.000000e+00> : tensor<64x128xf32, #cluster>
    %c0_i32 = arith.constant 0 : i32
    %0 = triton_xpu.get_cluster_id : i32
    %1 = triton_xpu.get_num_cluster : i32
    %2 = arith.muli %arg11, %arg12 : i32
    %3 = arith.muli %2, %arg13 : i32
    %4 = arith.index_cast %0 : i32 to index
    %5 = arith.index_cast %3 : i32 to index
    %6 = arith.index_cast %1 : i32 to index
    scf.for %arg14 = %4 to %5 step %6 {
      %7 = triton_xpu.convert_layout %cst : tensor<64x128xf32, #cluster> -> tensor<64x128xf32>
      %8 = ttg.local_alloc {xpu.tile_layout = #cluster} : () -> !ttg.memdesc<64x128xf32, #shared, #smem, mutable>
      %9 = ttg.local_alloc {xpu.tile_layout = #cluster} : () -> !ttg.memdesc<64x128xf32, #shared, #smem, mutable>
      %10 = tt.make_range {end = 64 : i32, start = 0 : i32} : tensor<64xi32, #cluster1>
      %11 = triton_xpu.convert_layout %10 : tensor<64xi32, #cluster1> -> tensor<64xi32, #ttg.slice<{dim = 1, parent = #cluster2}>>
      %12 = tt.expand_dims %11 {axis = 1 : i32} : tensor<64xi32, #ttg.slice<{dim = 1, parent = #cluster2}>> -> tensor<64x1xi32, #cluster2>
      %13 = triton_xpu.broadcast %12 : tensor<64x1xi32, #cluster2> -> tensor<64x128xi32, #cluster>
      %14 = triton_xpu.convert_layout %13 : tensor<64x128xi32, #cluster> -> tensor<64x128xi32>
      %15 = tt.make_range {end = 128 : i32, start = 0 : i32} : tensor<128xi32, #cluster3>
      %16 = triton_xpu.convert_layout %15 : tensor<128xi32, #cluster3> -> tensor<128xi32, #ttg.slice<{dim = 0, parent = #cluster}>>
      %17 = tt.expand_dims %16 {axis = 0 : i32} : tensor<128xi32, #ttg.slice<{dim = 0, parent = #cluster}>> -> tensor<1x128xi32, #cluster>
      %18 = triton_xpu.broadcast %17 : tensor<1x128xi32, #cluster> -> tensor<64x128xi32, #cluster>
      %19 = triton_xpu.convert_layout %18 : tensor<64x128xi32, #cluster> -> tensor<64x128xi32>
      "triton_xpu.tle_copy_g2l"(%arg0, %c0_i32, %c0_i32, %8, %arg3, %arg4, %arg1, %arg2) <{is_sync = true, operandSegmentSizes = array<i32: 1, 2, 1, 2, 2>}> {xpu.tile_layout = #cluster} : (!tt.tensordesc<tensor<64x128xf32>>, i32, i32, !ttg.memdesc<64x128xf32, #shared, #smem, mutable>, i64, i64, i32, i32) -> ()
      %20 = "triton_xpu.tle_local_ptr"(%8, %14, %19) <{operandSegmentSizes = array<i32: 1, 2, 0>}> : (!ttg.memdesc<64x128xf32, #shared, #smem, mutable>, tensor<64x128xi32>, tensor<64x128xi32>) -> tensor<64x128x!tt.ptr<f32, 0>, #cluster>
      %21 = "triton_xpu.tle_local_ptr"(%9, %14, %19) <{operandSegmentSizes = array<i32: 1, 2, 0>}> : (!ttg.memdesc<64x128xf32, #shared, #smem, mutable>, tensor<64x128xi32>, tensor<64x128xi32>) -> tensor<64x128x!tt.ptr<f32, 0>>
      %22 = tt.splat %arg10 : i32 -> tensor<1x128xi32, #cluster>
      %23 = arith.cmpi slt, %17, %22 : tensor<1x128xi32, #cluster>
      %24 = triton_xpu.broadcast %23 : tensor<1x128xi1, #cluster> -> tensor<64x128xi1, #cluster>
      %25 = triton_xpu.convert_layout %24 : tensor<64x128xi1, #cluster> -> tensor<64x128xi1>
      %26 = triton_xpu.convert_layout %25 : tensor<64x128xi1> -> tensor<64x128xi1, #cluster>
      %27 = triton_xpu.convert_layout %7 : tensor<64x128xf32> -> tensor<64x128xf32, #cluster>
      %28 = tt.load %20, %26, %27 : tensor<64x128x!tt.ptr<f32, 0>, #cluster>
      %29 = triton_xpu.convert_layout %28 : tensor<64x128xf32, #cluster> -> tensor<64x128xf32>
      tt.store %21, %29 : tensor<64x128x!tt.ptr<f32, 0>>
      "triton_xpu.tle_copy_l2g"(%arg5, %c0_i32, %c0_i32, %9, %arg8, %arg9, %arg6, %arg7) <{is_sync = true, operandSegmentSizes = array<i32: 1, 2, 1, 2, 2>}> {xpu.tile_layout = #cluster} : (!tt.tensordesc<tensor<64x128xf32>>, i32, i32, !ttg.memdesc<64x128xf32, #shared, #smem, mutable>, i64, i64, i32, i32) -> ()
    }
    tt.return
  }
}

{-#
  external_resources: {
    mlir_reproducer: {
      pipeline: "any(convert-scf-to-cf{allow-pattern-rollback=true},allocate-xpu-shared-memory,convert-triton-xpu-to-llvm{buffer_size=128 is-use-mask-zero=false xpu_arch=3},canonicalize{  max-iterations=10 max-num-rewrites=-1 region-simplify=normal test-convergence=false top-down=true},cse,symbol-dce,enable-line-info,llvm.func(llvmxpu-mfence-check))",
      disable_threading: false,
      verify_each: false
    }
  }
#-}
