#cluster = #triton_xpu.cluster<{sizePerCore = [16], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
#cluster1 = #triton_xpu.cluster<{sizePerCore = [1, 16], coresPerGroup = [1, 64], groupsPerCluster = [1, 1], order = [0, 1]}>
#cluster2 = #triton_xpu.cluster<{sizePerCore = [1, 1], coresPerGroup = [1, 64], groupsPerCluster = [1, 1], order = [0, 1]}>
#cluster3 = #triton_xpu.cluster<{sizePerCore = [1], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
#cluster4 = #triton_xpu.cluster<{sizePerCore = [1, 1], coresPerGroup = [64, 1], groupsPerCluster = [1, 1], order = [0, 1]}>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32, "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} {
  tt.func public @ordinary_2d(%arg0: !tt.ptr<f32> {tt.divisibility = 16 : i32}, %arg1: !tt.ptr<f32> {tt.divisibility = 16 : i32}) attributes {noinline = false} {
    %0 = "triton_xpu.alloca"() <{size = 1024 : si64}> : () -> tensor<1024x!tt.ptr<f32, 0>, #cluster>
    %1 = "triton_xpu.alloca"() <{size = 1024 : si64}> : () -> tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>
    %c8_i32 = arith.constant 8 : i32
    %c1024_i32 = arith.constant 1024 : i32
    %cst = arith.constant dense<1024> : tensor<1x1xi32, #cluster2>
    %c0 = arith.constant 0 : index
    %c8 = arith.constant 8 : index
    %c1 = arith.constant 1 : index
    %2 = tt.get_program_id x : i32
    %3 = triton_xpu.make_range   {end = 1024 : i32, realSize = 1024 : i32, start = 0 : i32} :   -> tensor<1024xi32, #cluster>
    %4 = arith.muli %2, %c8_i32 : i32
    %5 = tt.splat %4 : i32 -> tensor<1x1xi32, #cluster2>
    %6 = tt.splat %arg0 : !tt.ptr<f32> -> tensor<1x1x!tt.ptr<f32>, #cluster2>
    %7 = triton_xpu.convert_layout %3 : tensor<1024xi32, #cluster> -> tensor<1024xi32, #ttg.slice<{dim = 0, parent = #cluster1}>>
    %8 = tt.expand_dims %7 {axis = 0 : i32} : tensor<1024xi32, #ttg.slice<{dim = 0, parent = #cluster1}>> -> tensor<1x1024xi32, #cluster1>
    %9 = arith.muli %2, %c1024_i32 : i32
    %10 = tt.addptr %arg1, %9 : !tt.ptr<f32>, i32
    %11 = tt.splat %10 : !tt.ptr<f32> -> tensor<1024x!tt.ptr<f32>, #cluster>
    %12 = tt.addptr %11, %3 : tensor<1024x!tt.ptr<f32>, #cluster>, tensor<1024xi32, #cluster>
    scf.for %arg2 = %c0 to %c8 step %c1 {
      %13 = arith.index_cast %arg2 : index to i32
      %14 = "triton_xpu.out_range"(%13) <{groupsize = 64 : i32, rowspercore = 1 : i32}> : (i32) -> tensor<1xi32, #cluster3>
      %15 = triton_xpu.convert_layout %14 : tensor<1xi32, #cluster3> -> tensor<1xi32, #ttg.slice<{dim = 1, parent = #cluster4}>>
      %16 = tt.expand_dims %15 {axis = 1 : i32} : tensor<1xi32, #ttg.slice<{dim = 1, parent = #cluster4}>> -> tensor<1x1xi32, #cluster4>
      %17 = triton_xpu.convert_layout %16 : tensor<1x1xi32, #cluster4> -> tensor<1x1xi32, #cluster2>
      %18 = arith.addi %5, %17 : tensor<1x1xi32, #cluster2>
      %19 = arith.muli %18, %cst : tensor<1x1xi32, #cluster2>
      %20 = tt.addptr %6, %19 : tensor<1x1x!tt.ptr<f32>, #cluster2>, tensor<1x1xi32, #cluster2>
      %21 = triton_xpu.broadcast %20 : tensor<1x1x!tt.ptr<f32>, #cluster2> -> tensor<1x1024x!tt.ptr<f32>, #cluster2>
      %22 = triton_xpu.convert_layout %21 : tensor<1x1024x!tt.ptr<f32>, #cluster2> -> tensor<1x1024x!tt.ptr<f32>, #cluster1>
      %23 = tt.addptr %22, %8 : tensor<1x1024x!tt.ptr<f32>, #cluster1>, tensor<1x1024xi32, #cluster1>
      %24 = "triton_xpu.gm2lm"(%23, %1) <{SVOpt = false, atomicSim = false, cache = false, fixedStride = 1 : si32, handwrittenOffsetState = false, lrie = -1 : si32, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 0, 0, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 2 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32>, #cluster1>, tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>) -> tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>
      %c1_i32 = arith.constant 1 : i32
      llvm_xpu.mfence %c1_i32
      %25 = "triton_xpu.load"(%24) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 0, 0, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>) -> tensor<1x1024xf32, #cluster1>
      %26 = "triton_xpu.reduce"(%25, %13) <{axis = 0 : i32, loopNum = 8 : i32}> ({
      ^bb0(%arg3: f32, %arg4: f32):
        %28 = arith.addf %arg3, %arg4 : f32
        triton_xpu.reduce.return %28 : f32
      }) : (tensor<1x1024xf32, #cluster1>, i32) -> tensor<1024xf32, #ttg.slice<{dim = 0, parent = #cluster1}>>
      %27 = triton_xpu.convert_layout %26 : tensor<1024xf32, #ttg.slice<{dim = 0, parent = #cluster1}>> -> tensor<1024xf32, #cluster>
      "triton_xpu.store"(%0, %27) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 0>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1024x!tt.ptr<f32, 0>, #cluster>, tensor<1024xf32, #cluster>) -> ()
      "triton_xpu.lm2gm"(%12, %0) <{atomicSim = false, handwrittenOffsetState = true, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 0, 0, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1024x!tt.ptr<f32>, #cluster>, tensor<1024x!tt.ptr<f32, 0>, #cluster>) -> ()
    }
    tt.return
  }
}

{-#
  external_resources: {
    mlir_reproducer: {
      pipeline: "builtin.module(tritonxpu-unroll-control{budget-tiling=true core-num=64 is-use-mask-zero=false lm-buflen=128 open-decision-entry=false pin-unroll-num=0 unroll-num=2 vrf-budget=24})",
      disable_threading: true,
      verify_each: true
    }
  }
#-}
