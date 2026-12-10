#cluster = #triton_xpu.cluster<{sizePerCore = [16], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
#cluster1 = #triton_xpu.cluster<{sizePerCore = [1, 16], coresPerGroup = [1, 64], groupsPerCluster = [1, 1], order = [0, 1]}>
#cluster2 = #triton_xpu.cluster<{sizePerCore = [1, 2], coresPerGroup = [1, 64], groupsPerCluster = [1, 1], order = [0, 1]}>
#loc4 = loc("minimal.mlir":9:5)
#loc10 = loc("minimal.mlir":13:13)
#loc13 = loc("minimal.mlir":16:14)
#loc15 = loc("minimal.mlir":17:12)
#loc16 = loc("minimal.mlir":17:21)
"builtin.module"() ({
  "tt.func"() <{function_type = () -> (), sym_name = "axis_zero_tile", sym_visibility = "public"}> ({
    %0 = "triton_xpu.alloca"() <{size = 1024 : si64}> : () -> tensor<1024x!tt.ptr<f32, 0>, #cluster> loc(#loc2)
    %1 = "triton_xpu.alloca"() <{size = 1024 : si64}> : () -> tensor<1x1024x!tt.ptr<f32, 0>, #cluster1> loc(#loc3)
    %2 = "arith.constant"() <{value = 0 : index}> : () -> index loc(#loc4)
    %3 = "arith.constant"() <{value = 8 : index}> : () -> index loc(#loc4)
    %4 = "arith.constant"() <{value = 1 : index}> : () -> index loc(#loc4)
    "scf.for"(%2, %3, %4) ({
    ^bb0(%arg5: index loc("minimal.mlir":9:5)):
      %21 = "arith.index_cast"(%arg5) : (index) -> i32 loc(#loc4)
      %22 = "arith.constant"() <{value = dense<1.000000e+00> : tensor<1x128xf32, #cluster2>}> : () -> tensor<1x128xf32, #cluster2> loc(#loc5)
      "triton_xpu.store"(%1, %22, %21) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>, tensor<1x128xf32, #cluster2>, i32) -> () loc(#loc4)
      "scf.yield"() : () -> () loc(#loc4)
    }) : (index, index, index) -> () loc(#loc4)
    %5 = "arith.constant"() <{value = 0 : index}> : () -> index loc(#loc6)
    %6 = "arith.constant"() <{value = 8 : index}> : () -> index loc(#loc7)
    %7 = "arith.constant"() <{value = 1 : index}> : () -> index loc(#loc8)
    "scf.for"(%5, %6, %7) ({
    ^bb0(%arg0: index loc("minimal.mlir":13:13)):
      %8 = "arith.index_cast"(%arg0) : (index) -> i32 loc(#loc11)
      %9 = "triton_xpu.load"(%1) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 0, 0, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>) -> tensor<1x1024xf32, #cluster1> loc(#loc12)
      %10 = "triton_xpu.extract_slice"(%9) : (tensor<1x1024xf32, #cluster1>) -> tensor<1x128xf32, #cluster2> loc(#loc13)
      %11 = "arith.constant"() <{value = 1 : index}> : () -> index loc(#loc13)
      %12 = "arith.constant"() <{value = 8 : index}> : () -> index loc(#loc13)
      %13 = "arith.constant"() <{value = 1 : index}> : () -> index loc(#loc13)
      %14 = "scf.for"(%11, %12, %13, %10) ({
      ^bb0(%arg3: index loc("minimal.mlir":16:14), %arg4: tensor<1x128xf32, #cluster2> loc("minimal.mlir":16:14)):
        %18 = "arith.index_cast"(%arg3) : (index) -> i32 loc(#loc13)
        %19 = "triton_xpu.load"(%1, %18) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 0, 0, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>, i32) -> tensor<1x128xf32, #cluster2> loc(#loc12)
        %20 = "arith.addf"(%arg4, %19) <{fastmath = #arith.fastmath<none>}> : (tensor<1x128xf32, #cluster2>, tensor<1x128xf32, #cluster2>) -> tensor<1x128xf32, #cluster2> loc(#loc14)
        "scf.yield"(%20) : (tensor<1x128xf32, #cluster2>) -> () loc(#loc13)
      }) : (index, index, index, tensor<1x128xf32, #cluster2>) -> tensor<1x128xf32, #cluster2> loc(#loc13)
      %15 = "triton_xpu.reduce"(%14, %8) <{axis = 0 : i32, loopNum = 8 : i32}> ({
      ^bb0(%arg1: f32 loc("minimal.mlir":17:12), %arg2: f32 loc("minimal.mlir":17:21)):
        %17 = "arith.addf"(%arg1, %arg2) <{fastmath = #arith.fastmath<none>}> : (f32, f32) -> f32 loc(#loc14)
        "triton_xpu.reduce.return"(%17) : (f32) -> () loc(#loc17)
      }) : (tensor<1x128xf32, #cluster2>, i32) -> tensor<128xf32, #ttg.slice<{dim = 0, parent = #cluster2}>> loc(#loc13)
      %16 = "triton_xpu.convert_layout"(%15) : (tensor<128xf32, #ttg.slice<{dim = 0, parent = #cluster2}>>) -> tensor<1024xf32, #cluster> loc(#loc18)
      "triton_xpu.store"(%0, %16) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 0>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1024x!tt.ptr<f32, 0>, #cluster>, tensor<1024xf32, #cluster>) -> () loc(#loc19)
      "scf.yield"() : () -> () loc(#loc9)
    }) : (index, index, index) -> () loc(#loc9)
    "tt.return"() : () -> () loc(#loc20)
  }) : () -> () loc(#loc1)
}) {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32, "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} : () -> () loc(#loc)
#loc = loc("minimal.mlir":4:1)
#loc1 = loc("minimal.mlir":5:3)
#loc2 = loc("minimal.mlir":6:15)
#loc3 = loc("minimal.mlir":7:14)
#loc5 = loc("minimal.mlir":8:13)
#loc6 = loc("minimal.mlir":10:11)
#loc7 = loc("minimal.mlir":11:11)
#loc8 = loc("minimal.mlir":12:11)
#loc9 = loc("minimal.mlir":13:5)
#loc11 = loc("minimal.mlir":14:18)
#loc12 = loc("minimal.mlir":15:17)
#loc14 = loc("minimal.mlir":18:14)
#loc17 = loc("minimal.mlir":19:9)
#loc18 = loc("minimal.mlir":21:18)
#loc19 = loc("minimal.mlir":22:7)
#loc20 = loc("minimal.mlir":24:5)
