// Compile-only fixture for one TritonXPUUnrollControl pass.
#cluster = #triton_xpu.cluster<{sizePerCore = [16], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
#cluster1 = #triton_xpu.cluster<{sizePerCore = [1, 16], coresPerGroup = [1, 64], groupsPerCluster = [1, 1], order = [0, 1]}>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32, "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} {
  tt.func public @axis_zero_tile() {
    %output = "triton_xpu.alloca"() <{size = 1024 : si64}> : () -> tensor<1024x!tt.ptr<f32, 0>, #cluster>
    %input = "triton_xpu.alloca"() <{size = 1024 : si64}> : () -> tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>
    %init = arith.constant dense<1.0> : tensor<1x1024xf32, #cluster1>
    "triton_xpu.store"(%input, %init) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 0>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>, tensor<1x1024xf32, #cluster1>) -> ()
    %c0 = arith.constant 0 : index
    %c8 = arith.constant 8 : index
    %c1 = arith.constant 1 : index
    scf.for %row = %c0 to %c8 step %c1 {
      %row_i32 = arith.index_cast %row : index to i32
      %values = "triton_xpu.load"(%input) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 0, 0, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1x1024x!tt.ptr<f32, 0>, #cluster1>) -> tensor<1x1024xf32, #cluster1>
      %sum = "triton_xpu.reduce"(%values, %row_i32) <{axis = 0 : i32, loopNum = 8 : i32}> ({
      ^bb0(%x: f32, %y: f32):
        %v = arith.addf %x, %y : f32
        triton_xpu.reduce.return %v : f32
      }) : (tensor<1x1024xf32, #cluster1>, i32) -> tensor<1024xf32, #ttg.slice<{dim = 0, parent = #cluster1}>>
      %columns = triton_xpu.convert_layout %sum : tensor<1024xf32, #ttg.slice<{dim = 0, parent = #cluster1}>> -> tensor<1024xf32, #cluster>
      "triton_xpu.store"(%output, %columns) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 0>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<1024x!tt.ptr<f32, 0>, #cluster>, tensor<1024xf32, #cluster>) -> ()
    }
    tt.return
  }
}
