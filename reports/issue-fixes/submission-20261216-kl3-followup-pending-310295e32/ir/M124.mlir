#cluster = #triton_xpu.cluster<{sizePerCore = [2, 16], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster1 = #triton_xpu.cluster<{sizePerCore = [2, 1], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster2 = #triton_xpu.cluster<{sizePerCore = [1, 16], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster3 = #triton_xpu.cluster<{sizePerCore = [16], coresPerGroup = [1], groupsPerCluster = [1], order = [0]}>
#cluster4 = #triton_xpu.cluster<{sizePerCore = [2], coresPerGroup = [1], groupsPerCluster = [64], order = [0]}>
#cluster5 = #triton_xpu.cluster<{sizePerCore = [2, 16], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [1, 0]}>
#cluster6 = #triton_xpu.cluster<{sizePerCore = [2, 1], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [1, 0]}>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32, "ttg.num-warps" = 64 : i32, ttg.shared = 32768 : i32, "ttg.threads-per-warp" = 1 : i32} {
  tt.func public @_window_bias(%arg0: !tt.ptr<f16> {tt.divisibility = 16 : i32}, %arg1: !tt.ptr<f16> {tt.divisibility = 16 : i32}, %arg2: !tt.ptr<f32> {tt.divisibility = 16 : i32}, %arg3: i32, %arg4: i32, %arg5: i32) attributes {noinline = false} {
    %0 = triton_xpu.get_cluster_id : i32
    %1 = triton_xpu.get_num_cluster : i32
    %2 = arith.muli %arg3, %arg4 : i32
    %3 = arith.muli %2, %arg5 : i32
    %c1_i32 = arith.constant 1 : i32
    %4 = arith.subi %1, %c1_i32 : i32
    %5 = arith.addi %3, %4 : i32
    %6 = arith.index_cast %0 : i32 to index
    %7 = arith.index_cast %3 : i32 to index
    %8 = arith.index_cast %1 : i32 to index
    %c0_i32 = arith.constant 0 : i32
    %cst = arith.constant dense<0.000000e+00> : tensor<128x16xf16, #cluster>
    %c128_i32 = arith.constant 128 : i32
    %cst_0 = arith.constant dense<144> : tensor<128x1xi32, #cluster1>
    %cst_1 = arith.constant dense<12> : tensor<1x16xi32, #cluster2>
    %cst_2 = arith.constant dense<12> : tensor<128x1xi32, #cluster1>
    %9 = triton_xpu.make_range   {end = 16 : i32, realSize = 16 : i32, start = 0 : i32} :   -> tensor<16xi32, #cluster3>
    %10 = triton_xpu.convert_layout %9 : tensor<16xi32, #cluster3> -> tensor<16xi32, #ttg.slice<{dim = 0, parent = #cluster2}>>
    %11 = tt.expand_dims %10 {axis = 0 : i32} : tensor<16xi32, #ttg.slice<{dim = 0, parent = #cluster2}>> -> tensor<1x16xi32, #cluster2>
    cf.br ^bb1(%6 : index)
  ^bb1(%12: index):  // 2 preds: ^bb0, ^bb14
    %13 = arith.cmpi slt, %12, %7 : index
    cf.cond_br %13, ^bb2, ^bb15
  ^bb2:  // pred: ^bb1
    %14 = arith.index_cast %12 : index to i32
    %15 = arith.divsi %14, %arg5 : i32
    %16 = arith.divsi %15, %arg4 : i32
    %17 = "triton_xpu.alloca"() <{size = 2048 : si64}> : () -> tensor<128x16x!tt.ptr<f32, 0>, #cluster>
    %18 = "triton_xpu.alloca"() <{size = 2048 : si64}> : () -> tensor<128x16x!tt.ptr<f16, 0>, #cluster>
    %19 = "triton_xpu.vconst"() <{value = dense<0xFF800000> : tensor<128x16xf32, #cluster>}> : () -> tensor<128x1xvector<16xf32>, #cluster1>
    %20 = arith.muli %16, %c128_i32 : i32
    %21 = "triton_xpu.out_range"(%c0_i32) <{groupsize = 1 : i32, rowspercore = 2 : i32}> : (i32) -> tensor<128xi32, #cluster4>
    %22 = triton_xpu.convert_layout %21 : tensor<128xi32, #cluster4> -> tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster1}>>
    %23 = tt.expand_dims %22 {axis = 1 : i32} : tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster1}>> -> tensor<128x1xi32, #cluster1>
    %24 = tt.splat %20 : i32 -> tensor<128x1xi32, #cluster1>
    %25 = arith.addi %24, %23 : tensor<128x1xi32, #cluster1>
    %26 = "triton_xpu.out_range"(%c0_i32) <{groupsize = 1 : i32, rowspercore = 2 : i32}> : (i32) -> tensor<16xi32, #cluster3>
    %27 = arith.cmpi slt, %25, %cst_0 : tensor<128x1xi32, #cluster1>
    %28 = "triton_xpu.extract"(%27) <{index = 0 : i32}> : (tensor<128x1xi1, #cluster1>) -> i1
    cf.cond_br %28, ^bb3, ^bb14
  ^bb3:  // pred: ^bb2
    %29 = arith.subi %cst_1, %11 : tensor<1x16xi32, #cluster2>
    %30 = arith.cmpi slt, %11, %cst_1 : tensor<1x16xi32, #cluster2>
    %31 = "triton_xpu.extract"(%30) <{index = 0 : i32}> : (tensor<1x16xi1, #cluster2>) -> i1
    cf.cond_br %31, ^bb4, ^bb13
  ^bb4:  // pred: ^bb3
    %32 = arith.muli %25, %cst_2 : tensor<128x1xi32, #cluster1>
    %33 = tt.splat %arg0 : !tt.ptr<f16> -> tensor<128x1x!tt.ptr<f16>, #cluster1>
    %34 = tt.addptr %33, %32 : tensor<128x1x!tt.ptr<f16>, #cluster1>, tensor<128x1xi32, #cluster1>
    %35 = triton_xpu.broadcast %34 : tensor<128x1x!tt.ptr<f16>, #cluster1> -> tensor<128x16x!tt.ptr<f16>, #cluster5>
    %36 = triton_xpu.convert_layout %35 : tensor<128x16x!tt.ptr<f16>, #cluster5> -> tensor<128x16x!tt.ptr<f16>, #cluster>
    %37 = triton_xpu.broadcast %11 : tensor<1x16xi32, #cluster2> -> tensor<128x16xi32, #cluster5>
    %38 = triton_xpu.convert_layout %37 : tensor<128x16xi32, #cluster5> -> tensor<128x16xi32, #cluster>
    %39 = tt.addptr %36, %38 : tensor<128x16x!tt.ptr<f16>, #cluster>, tensor<128x16xi32, #cluster>
    %40 = "triton_xpu.extract_slice"(%cst) : (tensor<128x16xf16, #cluster>) -> tensor<128x1xf16, #cluster1>
    %c0 = arith.constant 0 : index
    %c16 = arith.constant 16 : index
    %c1 = arith.constant 1 : index
    cf.br ^bb5(%c0 : index)
  ^bb5(%41: index):  // 2 preds: ^bb4, ^bb6
    %42 = arith.cmpi slt, %41, %c16 : index
    cf.cond_br %42, ^bb6, ^bb7
  ^bb6:  // pred: ^bb5
    %43 = arith.index_cast %41 : index to i32
    "triton_xpu.store"(%18, %40, %43) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster>, tensor<128x1xf16, #cluster1>, i32) -> ()
    %44 = arith.addi %41, %c1 : index
    cf.br ^bb5(%44 : index)
  ^bb7:  // pred: ^bb5
    %45 = "triton_xpu.gm2lm"(%39, %29, %cst, %18) <{SVOpt = false, atomicSim = false, cache = false, fixedStride = 1 : si32, handwrittenOffsetState = false, lrie = -1 : si32, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 1, 1, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 2 : i32, tensorColSize = 12 : si32}> : (tensor<128x16x!tt.ptr<f16>, #cluster>, tensor<1x16xi32, #cluster2>, tensor<128x16xf16, #cluster>, tensor<128x16x!tt.ptr<f16, 0>, #cluster>) -> tensor<128x16x!tt.ptr<f16, 0>, #cluster>
    %46 = triton_xpu.broadcast %27 : tensor<128x1xi1, #cluster1> -> tensor<128x16xi1, #cluster5>
    %47 = triton_xpu.convert_layout %46 : tensor<128x16xi1, #cluster5> -> tensor<128x16xi1, #cluster>
    %48 = triton_xpu.broadcast %30 : tensor<1x16xi1, #cluster2> -> tensor<128x16xi1, #cluster5>
    %49 = triton_xpu.convert_layout %48 : tensor<128x16xi1, #cluster5> -> tensor<128x16xi1, #cluster>
    %50 = arith.andi %47, %49 : tensor<128x16xi1, #cluster>
    llvm_xpu.mfence %c1_i32
    %51 = "triton_xpu.load"(%45, %50, %cst) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster>, tensor<128x16xi1, #cluster>, tensor<128x16xf16, #cluster>) -> tensor<128x0xvector<32xf16>, #cluster1>
    %52 = "triton_xpu.vextf"(%51) : (tensor<128x0xvector<32xf16>, #cluster1>) -> tensor<128x1xvector<16xf32>, #cluster1>
    %53 = tt.splat %arg1 : !tt.ptr<f16> -> tensor<128x1x!tt.ptr<f16>, #cluster1>
    %54 = tt.addptr %53, %32 : tensor<128x1x!tt.ptr<f16>, #cluster1>, tensor<128x1xi32, #cluster1>
    %55 = triton_xpu.broadcast %54 : tensor<128x1x!tt.ptr<f16>, #cluster1> -> tensor<128x16x!tt.ptr<f16>, #cluster5>
    %56 = triton_xpu.convert_layout %55 : tensor<128x16x!tt.ptr<f16>, #cluster5> -> tensor<128x16x!tt.ptr<f16>, #cluster>
    %57 = tt.addptr %56, %38 : tensor<128x16x!tt.ptr<f16>, #cluster>, tensor<128x16xi32, #cluster>
    %58 = "triton_xpu.extract_slice"(%cst) : (tensor<128x16xf16, #cluster>) -> tensor<128x1xf16, #cluster1>
    cf.br ^bb8(%c0 : index)
  ^bb8(%59: index):  // 2 preds: ^bb7, ^bb9
    %60 = arith.cmpi slt, %59, %c16 : index
    cf.cond_br %60, ^bb9, ^bb10
  ^bb9:  // pred: ^bb8
    %61 = arith.index_cast %59 : index to i32
    "triton_xpu.store"(%18, %58, %61) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster>, tensor<128x1xf16, #cluster1>, i32) -> ()
    %62 = arith.addi %59, %c1 : index
    cf.br ^bb8(%62 : index)
  ^bb10:  // pred: ^bb8
    %63 = "triton_xpu.gm2lm"(%57, %29, %cst, %18) <{SVOpt = false, atomicSim = false, cache = false, fixedStride = 1 : si32, handwrittenOffsetState = false, lrie = -1 : si32, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 1, 1, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 2 : i32, tensorColSize = 12 : si32}> : (tensor<128x16x!tt.ptr<f16>, #cluster>, tensor<1x16xi32, #cluster2>, tensor<128x16xf16, #cluster>, tensor<128x16x!tt.ptr<f16, 0>, #cluster>) -> tensor<128x16x!tt.ptr<f16, 0>, #cluster>
    llvm_xpu.mfence %c1_i32
    %64 = "triton_xpu.load"(%63, %50, %cst) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster>, tensor<128x16xi1, #cluster>, tensor<128x16xf16, #cluster>) -> tensor<128x0xvector<32xf16>, #cluster1>
    %65 = "triton_xpu.vextf"(%64) : (tensor<128x0xvector<32xf16>, #cluster1>) -> tensor<128x1xvector<16xf32>, #cluster1>
    %66 = triton_xpu.vvaddf %52, %65 : tensor<128x1xvector<16xf32>, #cluster1>
    %67 = "triton_xpu.vselect"(%50, %66, %19) : (tensor<128x16xi1, #cluster>, tensor<128x1xvector<16xf32>, #cluster1>, tensor<128x1xvector<16xf32>, #cluster1>) -> tensor<128x1xvector<16xf32>, #cluster1>
    %68 = "triton_xpu.reduce"(%67, %c0_i32) <{axis = 1 : i32, loopNum = 1 : i32}> ({
    ^bb0(%arg6: vector<16xf32>, %arg7: vector<16xf32>):
      %93 = arith.maxnumf %arg6, %arg7 : vector<16xf32>
      triton_xpu.reduce.return %93 : vector<16xf32>
    }) {allocation.offset = 0 : i32} : (tensor<128x1xvector<16xf32>, #cluster1>, i32) -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>>
    %69 = triton_xpu.convert_layout %68 : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>> -> tensor<128xf32, #cluster4>
    %70 = triton_xpu.convert_layout %69 : tensor<128xf32, #cluster4> -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>>
    %71 = tt.expand_dims %70 {axis = 1 : i32} : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>> -> tensor<128x1xf32, #cluster1>
    %72 = arith.negf %71 : tensor<128x1xf32, #cluster1>
    %73 = "triton_xpu.svaddf"(%67, %72) <{elemState = 2 : i32}> : (tensor<128x1xvector<16xf32>, #cluster1>, tensor<128x1xf32, #cluster1>) -> tensor<128x1xvector<16xf32>, #cluster1>
    %74 = triton_xpu.vexpf %73, : tensor<128x1xvector<16xf32>, #cluster1>
    %75 = tt.splat %arg2 : !tt.ptr<f32> -> tensor<128x1x!tt.ptr<f32>, #cluster1>
    %76 = tt.addptr %75, %32 : tensor<128x1x!tt.ptr<f32>, #cluster1>, tensor<128x1xi32, #cluster1>
    %77 = triton_xpu.broadcast %76 : tensor<128x1x!tt.ptr<f32>, #cluster1> -> tensor<128x16x!tt.ptr<f32>, #cluster5>
    %78 = triton_xpu.convert_layout %77 : tensor<128x16x!tt.ptr<f32>, #cluster5> -> tensor<128x16x!tt.ptr<f32>, #cluster>
    %79 = tt.addptr %78, %38 : tensor<128x16x!tt.ptr<f32>, #cluster>, tensor<128x16xi32, #cluster>
    %80 = "triton_xpu.reduce"(%74, %c0_i32) <{axis = 1 : i32, loopNum = 1 : i32}> ({
    ^bb0(%arg6: vector<16xf32>, %arg7: vector<16xf32>):
      %93 = arith.addf %arg6, %arg7 : vector<16xf32>
      triton_xpu.reduce.return %93 : vector<16xf32>
    }) {allocation.offset = 0 : i32} : (tensor<128x1xvector<16xf32>, #cluster1>, i32) -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>>
    %81 = triton_xpu.convert_layout %80 : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>> -> tensor<128xf32, #cluster4>
    %82 = triton_xpu.convert_layout %81 : tensor<128xf32, #cluster4> -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>>
    %83 = tt.expand_dims %82 {axis = 1 : i32} : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster1}>> -> tensor<128x1xf32, #cluster1>
    %84 = triton_xpu.broadcast %83 : tensor<128x1xf32, #cluster1> -> tensor<128x1xvector<16xf32>, #cluster6>
    %85 = triton_xpu.convert_layout %84 : tensor<128x1xvector<16xf32>, #cluster6> -> tensor<128x1xvector<16xf32>, #cluster1>
    %86 = triton_xpu.vvdivf %74, %85 : tensor<128x1xvector<16xf32>, #cluster1>
    %87 = "triton_xpu.get_core_id"() : () -> i32
    %88 = arith.remsi %87, %c1_i32 : i32
    %89 = arith.cmpi eq, %88, %c0_i32 : i32
    %c64_i32 = arith.constant 64 : i32
    %90 = arith.cmpi slt, %87, %c64_i32 : i32
    %91 = arith.andi %89, %90 : i1
    cf.cond_br %91, ^bb11, ^bb12
  ^bb11:  // pred: ^bb10
    "triton_xpu.store"(%17, %86, %50) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 1, 0>, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f32, 0>, #cluster>, tensor<128x1xvector<16xf32>, #cluster1>, tensor<128x16xi1, #cluster>) -> ()
    "triton_xpu.lm2gm"(%79, %29, %17) <{atomicSim = false, handwrittenOffsetState = false, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 0, 1, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 1 : i32, tensorColSize = 12 : si32}> : (tensor<128x16x!tt.ptr<f32>, #cluster>, tensor<1x16xi32, #cluster2>, tensor<128x16x!tt.ptr<f32, 0>, #cluster>) -> ()
    cf.br ^bb12
  ^bb12:  // 2 preds: ^bb10, ^bb11
    cf.br ^bb13
  ^bb13:  // 2 preds: ^bb3, ^bb12
    cf.br ^bb14
  ^bb14:  // 2 preds: ^bb2, ^bb13
    %92 = arith.addi %12, %8 : index
    cf.br ^bb1(%92 : index)
  ^bb15:  // pred: ^bb1
    tt.return
  }
}

{-#
  external_resources: {
    mlir_reproducer: {
      pipeline: "builtin.module(convert-triton-xpu-to-llvm{buffer_size=128 is-use-mask-zero=false xpu_arch=3})",
      disable_threading: true,
      verify_each: true
    }
  }
#-}
