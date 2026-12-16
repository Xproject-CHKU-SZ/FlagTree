#cluster = #triton_xpu.cluster<{sizePerCore = [2, 1], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster1 = #triton_xpu.cluster<{sizePerCore = [1, 16], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster2 = #triton_xpu.cluster<{sizePerCore = [2, 16], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster3 = #triton_xpu.cluster<{sizePerCore = [16], coresPerGroup = [1], groupsPerCluster = [1], order = [0]}>
#cluster4 = #triton_xpu.cluster<{sizePerCore = [2], coresPerGroup = [1], groupsPerCluster = [64], order = [0]}>
#cluster5 = #triton_xpu.cluster<{sizePerCore = [2, 16], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [1, 0]}>
#cluster6 = #triton_xpu.cluster<{sizePerCore = [2, 2], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster7 = #triton_xpu.cluster<{sizePerCore = [1, 2], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [0, 1]}>
#cluster8 = #triton_xpu.cluster<{sizePerCore = [2], coresPerGroup = [1], groupsPerCluster = [1], order = [0]}>
#cluster9 = #triton_xpu.cluster<{sizePerCore = [2, 2], coresPerGroup = [1, 1], groupsPerCluster = [64, 1], order = [1, 0]}>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32, "ttg.num-warps" = 64 : i32, "ttg.threads-per-warp" = 1 : i32} {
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
    %c128_i32 = arith.constant 128 : i32
    %cst = arith.constant dense<144> : tensor<128x1xi32, #cluster>
    %cst_0 = arith.constant dense<12> : tensor<1x16xi32, #cluster1>
    %cst_1 = arith.constant dense<12> : tensor<128x1xi32, #cluster>
    %cst_2 = arith.constant dense<0xFF800000> : tensor<128x16xf32, #cluster2>
    %cst_3 = arith.constant dense<0.000000e+00> : tensor<128x16xf16, #cluster2>
    %c0_i32 = arith.constant 0 : i32
    %9 = triton_xpu.make_range   {end = 16 : i32, realSize = 16 : i32, start = 0 : i32} :   -> tensor<16xi32, #cluster3>
    %10 = triton_xpu.convert_layout %9 : tensor<16xi32, #cluster3> -> tensor<16xi32, #ttg.slice<{dim = 0, parent = #cluster1}>>
    %11 = tt.expand_dims %10 {axis = 0 : i32} : tensor<16xi32, #ttg.slice<{dim = 0, parent = #cluster1}>> -> tensor<1x16xi32, #cluster1>
    scf.for %arg6 = %6 to %7 step %8 {
      %12 = arith.index_cast %arg6 : index to i32
      %13 = arith.divsi %12, %arg5 : i32
      %14 = arith.divsi %13, %arg4 : i32
      %15 = "triton_xpu.alloca"() <{size = 2048 : si64}> : () -> tensor<128x16x!tt.ptr<f32, 0>, #cluster2>
      %16 = "triton_xpu.alloca"() <{size = 2048 : si64}> : () -> tensor<128x16x!tt.ptr<f16, 0>, #cluster2>
      %17 = "triton_xpu.alloca"() <{size = 2048 : si64}> : () -> tensor<128x16x!tt.ptr<f16, 0>, #cluster2>
      %18 = arith.muli %14, %c128_i32 : i32
      %19 = "triton_xpu.out_range"(%c0_i32) <{groupsize = 1 : i32, rowspercore = 2 : i32}> : (i32) -> tensor<128xi32, #cluster4>
      %20 = triton_xpu.convert_layout %19 : tensor<128xi32, #cluster4> -> tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster}>>
      %21 = tt.expand_dims %20 {axis = 1 : i32} : tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster}>> -> tensor<128x1xi32, #cluster>
      %22 = tt.splat %18 : i32 -> tensor<128x1xi32, #cluster>
      %23 = arith.addi %22, %21 : tensor<128x1xi32, #cluster>
      %24 = "triton_xpu.out_range"(%c0_i32) <{groupsize = 1 : i32, rowspercore = 2 : i32}> : (i32) -> tensor<16xi32, #cluster3>
      %25 = arith.cmpi slt, %23, %cst : tensor<128x1xi32, #cluster>
      %26 = "triton_xpu.extract"(%25) <{index = 0 : i32}> : (tensor<128x1xi1, #cluster>) -> i1
      scf.if %26 {
        %27 = arith.subi %cst_0, %11 : tensor<1x16xi32, #cluster1>
        %28 = arith.cmpi slt, %11, %cst_0 : tensor<1x16xi32, #cluster1>
        %29 = "triton_xpu.extract"(%28) <{index = 0 : i32}> : (tensor<1x16xi1, #cluster1>) -> i1
        scf.if %29 {
          %30 = arith.muli %23, %cst_1 : tensor<128x1xi32, #cluster>
          %31 = tt.splat %arg0 : !tt.ptr<f16> -> tensor<128x1x!tt.ptr<f16>, #cluster>
          %32 = tt.addptr %31, %30 : tensor<128x1x!tt.ptr<f16>, #cluster>, tensor<128x1xi32, #cluster>
          %33 = triton_xpu.broadcast %32 : tensor<128x1x!tt.ptr<f16>, #cluster> -> tensor<128x16x!tt.ptr<f16>, #cluster5>
          %34 = triton_xpu.convert_layout %33 : tensor<128x16x!tt.ptr<f16>, #cluster5> -> tensor<128x16x!tt.ptr<f16>, #cluster2>
          %35 = triton_xpu.broadcast %11 : tensor<1x16xi32, #cluster1> -> tensor<128x16xi32, #cluster5>
          %36 = triton_xpu.convert_layout %35 : tensor<128x16xi32, #cluster5> -> tensor<128x16xi32, #cluster2>
          %37 = tt.addptr %34, %36 : tensor<128x16x!tt.ptr<f16>, #cluster2>, tensor<128x16xi32, #cluster2>
          %38 = "triton_xpu.extract_slice"(%cst_3) : (tensor<128x16xf16, #cluster2>) -> tensor<128x1xf16, #cluster>
          %c0 = arith.constant 0 : index
          %c16 = arith.constant 16 : index
          %c1 = arith.constant 1 : index
          scf.for %arg7 = %c0 to %c16 step %c1 {
            %87 = arith.index_cast %arg7 : index to i32
            "triton_xpu.store"(%17, %38, %87) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x1xf16, #cluster>, i32) -> ()
          }
          %39 = "triton_xpu.gm2lm"(%37, %27, %cst_3, %17) <{SVOpt = false, atomicSim = false, cache = false, fixedStride = 1 : si32, handwrittenOffsetState = false, lrie = -1 : si32, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 1, 1, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 2 : i32, tensorColSize = 12 : si32}> : (tensor<128x16x!tt.ptr<f16>, #cluster2>, tensor<1x16xi32, #cluster1>, tensor<128x16xf16, #cluster2>, tensor<128x16x!tt.ptr<f16, 0>, #cluster2>) -> tensor<128x16x!tt.ptr<f16, 0>, #cluster2>
          %40 = tt.splat %arg1 : !tt.ptr<f16> -> tensor<128x1x!tt.ptr<f16>, #cluster>
          %41 = tt.addptr %40, %30 : tensor<128x1x!tt.ptr<f16>, #cluster>, tensor<128x1xi32, #cluster>
          %42 = triton_xpu.broadcast %41 : tensor<128x1x!tt.ptr<f16>, #cluster> -> tensor<128x16x!tt.ptr<f16>, #cluster5>
          %43 = triton_xpu.convert_layout %42 : tensor<128x16x!tt.ptr<f16>, #cluster5> -> tensor<128x16x!tt.ptr<f16>, #cluster2>
          %44 = tt.addptr %43, %36 : tensor<128x16x!tt.ptr<f16>, #cluster2>, tensor<128x16xi32, #cluster2>
          %45 = "triton_xpu.extract_slice"(%cst_3) : (tensor<128x16xf16, #cluster2>) -> tensor<128x1xf16, #cluster>
          scf.for %arg7 = %c0 to %c16 step %c1 {
            %87 = arith.index_cast %arg7 : index to i32
            "triton_xpu.store"(%16, %45, %87) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 0, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x1xf16, #cluster>, i32) -> ()
          }
          %46 = "triton_xpu.gm2lm"(%44, %27, %cst_3, %16) <{SVOpt = false, atomicSim = false, cache = false, fixedStride = 1 : si32, handwrittenOffsetState = false, lrie = -1 : si32, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 1, 1, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 2 : i32, tensorColSize = 12 : si32}> : (tensor<128x16x!tt.ptr<f16>, #cluster2>, tensor<1x16xi32, #cluster1>, tensor<128x16xf16, #cluster2>, tensor<128x16x!tt.ptr<f16, 0>, #cluster2>) -> tensor<128x16x!tt.ptr<f16, 0>, #cluster2>
          %47 = triton_xpu.broadcast %25 : tensor<128x1xi1, #cluster> -> tensor<128x16xi1, #cluster5>
          %48 = triton_xpu.convert_layout %47 : tensor<128x16xi1, #cluster5> -> tensor<128x16xi1, #cluster2>
          %49 = triton_xpu.broadcast %28 : tensor<1x16xi1, #cluster1> -> tensor<128x16xi1, #cluster5>
          %50 = triton_xpu.convert_layout %49 : tensor<128x16xi1, #cluster5> -> tensor<128x16xi1, #cluster2>
          %51 = arith.andi %48, %50 : tensor<128x16xi1, #cluster2>
          llvm_xpu.mfence %c1_i32
          %52 = "triton_xpu.load"(%39, %51, %cst_3) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x16xi1, #cluster2>, tensor<128x16xf16, #cluster2>) -> tensor<128x16xf16, #cluster2>
          %53 = arith.extf %52 : tensor<128x16xf16, #cluster2> to tensor<128x16xf32, #cluster2>
          %54 = "triton_xpu.load"(%46, %51, %cst_3) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 0>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x16xi1, #cluster2>, tensor<128x16xf16, #cluster2>) -> tensor<128x16xf16, #cluster2>
          %55 = arith.extf %54 : tensor<128x16xf16, #cluster2> to tensor<128x16xf32, #cluster2>
          %56 = arith.addf %53, %55 : tensor<128x16xf32, #cluster2>
          %57 = arith.select %51, %56, %cst_2 : tensor<128x16xi1, #cluster2>, tensor<128x16xf32, #cluster2>
          %58 = "triton_xpu.extract_slice"(%57) : (tensor<128x16xf32, #cluster2>) -> tensor<128x2xf32, #cluster6>
          %c8 = arith.constant 8 : index
          %cst_4 = arith.constant dense<12> : tensor<1x2xi32, #cluster7>
          %cst_5 = arith.constant dense<0xFF800000> : tensor<128x2xf32, #cluster6>
          %cst_6 = arith.constant dense<0.000000e+00> : tensor<128x2xf16, #cluster6>
          %59 = scf.for %arg7 = %c1 to %c8 step %c1 iter_args(%arg8 = %58) -> (tensor<128x2xf32, #cluster6>) {
            %87 = arith.index_cast %arg7 : index to i32
            %88 = "triton_xpu.out_range"(%c0_i32) <{groupsize = 1 : i32, rowspercore = 2 : i32}> : (i32) -> tensor<128xi32, #cluster4>
            %89 = triton_xpu.convert_layout %88 : tensor<128xi32, #cluster4> -> tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster}>>
            %90 = tt.expand_dims %89 {axis = 1 : i32} : tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster}>> -> tensor<128x1xi32, #cluster>
            %91 = arith.addi %22, %90 : tensor<128x1xi32, #cluster>
            %92 = triton_xpu.make_range  %87 {end = 16 : i32, realSize = 16 : i32, start = 0 : i32} :  i32 -> tensor<2xi32, #cluster8>
            %93 = triton_xpu.convert_layout %92 : tensor<2xi32, #cluster8> -> tensor<2xi32, #ttg.slice<{dim = 0, parent = #cluster7}>>
            %94 = tt.expand_dims %93 {axis = 0 : i32} : tensor<2xi32, #ttg.slice<{dim = 0, parent = #cluster7}>> -> tensor<1x2xi32, #cluster7>
            %95 = arith.cmpi slt, %91, %cst : tensor<128x1xi32, #cluster>
            %96 = arith.cmpi slt, %94, %cst_4 : tensor<1x2xi32, #cluster7>
            %97 = triton_xpu.broadcast %95 : tensor<128x1xi1, #cluster> -> tensor<128x2xi1, #cluster9>
            %98 = triton_xpu.convert_layout %97 : tensor<128x2xi1, #cluster9> -> tensor<128x2xi1, #cluster6>
            %99 = triton_xpu.broadcast %96 : tensor<1x2xi1, #cluster7> -> tensor<128x2xi1, #cluster9>
            %100 = triton_xpu.convert_layout %99 : tensor<128x2xi1, #cluster9> -> tensor<128x2xi1, #cluster6>
            %101 = arith.andi %98, %100 : tensor<128x2xi1, #cluster6>
            %102 = "triton_xpu.load"(%39, %101, %cst_6, %87) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x2xi1, #cluster6>, tensor<128x2xf16, #cluster6>, i32) -> tensor<128x2xf16, #cluster6>
            %103 = arith.extf %102 : tensor<128x2xf16, #cluster6> to tensor<128x2xf32, #cluster6>
            %104 = "triton_xpu.load"(%46, %101, %cst_6, %87) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x2xi1, #cluster6>, tensor<128x2xf16, #cluster6>, i32) -> tensor<128x2xf16, #cluster6>
            %105 = arith.extf %104 : tensor<128x2xf16, #cluster6> to tensor<128x2xf32, #cluster6>
            %106 = arith.addf %103, %105 : tensor<128x2xf32, #cluster6>
            %107 = arith.select %101, %106, %cst_5 : tensor<128x2xi1, #cluster6>, tensor<128x2xf32, #cluster6>
            %108 = arith.maxnumf %arg8, %107 : tensor<128x2xf32, #cluster6>
            scf.yield %108 : tensor<128x2xf32, #cluster6>
          }
          %60 = "triton_xpu.reduce"(%59, %c0_i32) <{axis = 1 : i32, loopNum = 1 : i32}> ({
          ^bb0(%arg7: f32, %arg8: f32):
            %87 = arith.maxnumf %arg7, %arg8 : f32
            triton_xpu.reduce.return %87 : f32
          }) : (tensor<128x2xf32, #cluster6>, i32) -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster6}>>
          %61 = triton_xpu.convert_layout %60 : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster6}>> -> tensor<128xf32, #cluster4>
          %62 = triton_xpu.convert_layout %61 : tensor<128xf32, #cluster4> -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster}>>
          %63 = tt.expand_dims %62 {axis = 1 : i32} : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster}>> -> tensor<128x1xf32, #cluster>
          %64 = triton_xpu.broadcast %63 : tensor<128x1xf32, #cluster> -> tensor<128x16xf32, #cluster5>
          %65 = triton_xpu.convert_layout %64 : tensor<128x16xf32, #cluster5> -> tensor<128x16xf32, #cluster2>
          %66 = arith.subf %57, %65 : tensor<128x16xf32, #cluster2>
          %67 = math.exp %66 : tensor<128x16xf32, #cluster2>
          %68 = tt.splat %arg2 : !tt.ptr<f32> -> tensor<128x1x!tt.ptr<f32>, #cluster>
          %69 = tt.addptr %68, %30 : tensor<128x1x!tt.ptr<f32>, #cluster>, tensor<128x1xi32, #cluster>
          %70 = triton_xpu.broadcast %69 : tensor<128x1x!tt.ptr<f32>, #cluster> -> tensor<128x16x!tt.ptr<f32>, #cluster5>
          %71 = triton_xpu.convert_layout %70 : tensor<128x16x!tt.ptr<f32>, #cluster5> -> tensor<128x16x!tt.ptr<f32>, #cluster2>
          %72 = tt.addptr %71, %36 : tensor<128x16x!tt.ptr<f32>, #cluster2>, tensor<128x16xi32, #cluster2>
          %73 = "triton_xpu.extract_slice"(%67) : (tensor<128x16xf32, #cluster2>) -> tensor<128x2xf32, #cluster6>
          %cst_7 = arith.constant dense<12> : tensor<1x2xi32, #cluster7>
          %cst_8 = arith.constant dense<0xFF800000> : tensor<128x2xf32, #cluster6>
          %cst_9 = arith.constant dense<0.000000e+00> : tensor<128x2xf16, #cluster6>
          %74 = triton_xpu.broadcast %63 : tensor<128x1xf32, #cluster> -> tensor<128x2xf32, #cluster9>
          %75 = triton_xpu.convert_layout %74 : tensor<128x2xf32, #cluster9> -> tensor<128x2xf32, #cluster6>
          %76 = scf.for %arg7 = %c1 to %c8 step %c1 iter_args(%arg8 = %73) -> (tensor<128x2xf32, #cluster6>) {
            %87 = arith.index_cast %arg7 : index to i32
            %88 = "triton_xpu.out_range"(%c0_i32) <{groupsize = 1 : i32, rowspercore = 2 : i32}> : (i32) -> tensor<128xi32, #cluster4>
            %89 = triton_xpu.convert_layout %88 : tensor<128xi32, #cluster4> -> tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster}>>
            %90 = tt.expand_dims %89 {axis = 1 : i32} : tensor<128xi32, #ttg.slice<{dim = 1, parent = #cluster}>> -> tensor<128x1xi32, #cluster>
            %91 = arith.addi %22, %90 : tensor<128x1xi32, #cluster>
            %92 = triton_xpu.make_range  %87 {end = 16 : i32, realSize = 16 : i32, start = 0 : i32} :  i32 -> tensor<2xi32, #cluster8>
            %93 = triton_xpu.convert_layout %92 : tensor<2xi32, #cluster8> -> tensor<2xi32, #ttg.slice<{dim = 0, parent = #cluster7}>>
            %94 = tt.expand_dims %93 {axis = 0 : i32} : tensor<2xi32, #ttg.slice<{dim = 0, parent = #cluster7}>> -> tensor<1x2xi32, #cluster7>
            %95 = arith.cmpi slt, %91, %cst : tensor<128x1xi32, #cluster>
            %96 = arith.cmpi slt, %94, %cst_7 : tensor<1x2xi32, #cluster7>
            %97 = triton_xpu.broadcast %95 : tensor<128x1xi1, #cluster> -> tensor<128x2xi1, #cluster9>
            %98 = triton_xpu.convert_layout %97 : tensor<128x2xi1, #cluster9> -> tensor<128x2xi1, #cluster6>
            %99 = triton_xpu.broadcast %96 : tensor<1x2xi1, #cluster7> -> tensor<128x2xi1, #cluster9>
            %100 = triton_xpu.convert_layout %99 : tensor<128x2xi1, #cluster9> -> tensor<128x2xi1, #cluster6>
            %101 = arith.andi %98, %100 : tensor<128x2xi1, #cluster6>
            %102 = "triton_xpu.load"(%39, %101, %cst_9, %87) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x2xi1, #cluster6>, tensor<128x2xf16, #cluster6>, i32) -> tensor<128x2xf16, #cluster6>
            %103 = arith.extf %102 : tensor<128x2xf16, #cluster6> to tensor<128x2xf32, #cluster6>
            %104 = "triton_xpu.load"(%46, %101, %cst_9, %87) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x2xi1, #cluster6>, tensor<128x2xf16, #cluster6>, i32) -> tensor<128x2xf16, #cluster6>
            %105 = arith.extf %104 : tensor<128x2xf16, #cluster6> to tensor<128x2xf32, #cluster6>
            %106 = arith.addf %103, %105 : tensor<128x2xf32, #cluster6>
            %107 = arith.select %101, %106, %cst_8 : tensor<128x2xi1, #cluster6>, tensor<128x2xf32, #cluster6>
            %108 = arith.subf %107, %75 : tensor<128x2xf32, #cluster6>
            %109 = math.exp %108 : tensor<128x2xf32, #cluster6>
            %110 = arith.addf %arg8, %109 : tensor<128x2xf32, #cluster6>
            scf.yield %110 : tensor<128x2xf32, #cluster6>
          }
          %77 = "triton_xpu.reduce"(%76, %c0_i32) <{axis = 1 : i32, loopNum = 1 : i32}> ({
          ^bb0(%arg7: f32, %arg8: f32):
            %87 = arith.addf %arg7, %arg8 : f32
            triton_xpu.reduce.return %87 : f32
          }) : (tensor<128x2xf32, #cluster6>, i32) -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster6}>>
          %78 = triton_xpu.convert_layout %77 : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster6}>> -> tensor<128xf32, #cluster4>
          %79 = triton_xpu.convert_layout %78 : tensor<128xf32, #cluster4> -> tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster}>>
          %80 = tt.expand_dims %79 {axis = 1 : i32} : tensor<128xf32, #ttg.slice<{dim = 1, parent = #cluster}>> -> tensor<128x1xf32, #cluster>
          %cst_10 = arith.constant dense<12> : tensor<1x2xi32, #cluster7>
          %cst_11 = arith.constant dense<0xFF800000> : tensor<128x2xf32, #cluster6>
          %81 = triton_xpu.broadcast %25 : tensor<128x1xi1, #cluster> -> tensor<128x2xi1, #cluster9>
          %82 = triton_xpu.convert_layout %81 : tensor<128x2xi1, #cluster9> -> tensor<128x2xi1, #cluster6>
          %cst_12 = arith.constant dense<0.000000e+00> : tensor<128x2xf16, #cluster6>
          %83 = triton_xpu.broadcast %63 : tensor<128x1xf32, #cluster> -> tensor<128x2xf32, #cluster9>
          %84 = triton_xpu.convert_layout %83 : tensor<128x2xf32, #cluster9> -> tensor<128x2xf32, #cluster6>
          %85 = triton_xpu.broadcast %80 : tensor<128x1xf32, #cluster> -> tensor<128x2xf32, #cluster9>
          %86 = triton_xpu.convert_layout %85 : tensor<128x2xf32, #cluster9> -> tensor<128x2xf32, #cluster6>
          scf.for %arg7 = %c0 to %c8 step %c1 {
            %87 = arith.index_cast %arg7 : index to i32
            %88 = triton_xpu.make_range  %87 {end = 16 : i32, realSize = 16 : i32, start = 0 : i32} :  i32 -> tensor<2xi32, #cluster8>
            %89 = triton_xpu.convert_layout %88 : tensor<2xi32, #cluster8> -> tensor<2xi32, #ttg.slice<{dim = 0, parent = #cluster7}>>
            %90 = tt.expand_dims %89 {axis = 0 : i32} : tensor<2xi32, #ttg.slice<{dim = 0, parent = #cluster7}>> -> tensor<1x2xi32, #cluster7>
            %91 = arith.cmpi slt, %90, %cst_10 : tensor<1x2xi32, #cluster7>
            %92 = triton_xpu.broadcast %91 : tensor<1x2xi1, #cluster7> -> tensor<128x2xi1, #cluster9>
            %93 = triton_xpu.convert_layout %92 : tensor<128x2xi1, #cluster9> -> tensor<128x2xi1, #cluster6>
            %94 = arith.andi %82, %93 : tensor<128x2xi1, #cluster6>
            %95 = "triton_xpu.load"(%39, %94, %cst_12, %87) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x2xi1, #cluster6>, tensor<128x2xf16, #cluster6>, i32) -> tensor<128x2xf16, #cluster6>
            %96 = arith.extf %95 : tensor<128x2xf16, #cluster6> to tensor<128x2xf32, #cluster6>
            %97 = "triton_xpu.load"(%46, %94, %cst_12, %87) <{SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false, operandSegmentSizes = array<i32: 1, 1, 1, 1>, stride = 1 : si32, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f16, 0>, #cluster2>, tensor<128x2xi1, #cluster6>, tensor<128x2xf16, #cluster6>, i32) -> tensor<128x2xf16, #cluster6>
            %98 = arith.extf %97 : tensor<128x2xf16, #cluster6> to tensor<128x2xf32, #cluster6>
            %99 = arith.addf %96, %98 : tensor<128x2xf32, #cluster6>
            %100 = arith.select %94, %99, %cst_11 : tensor<128x2xi1, #cluster6>, tensor<128x2xf32, #cluster6>
            %101 = arith.subf %100, %84 : tensor<128x2xf32, #cluster6>
            %102 = math.exp %101 : tensor<128x2xf32, #cluster6>
            %103 = arith.divf %102, %86 : tensor<128x2xf32, #cluster6>
            "triton_xpu.store"(%15, %103, %94, %87) <{bf16Tofp32Unordered = false, dtype = 0 : i32, operandSegmentSizes = array<i32: 1, 1, 1, 1>, syncMode = 1 : i32, tensorColSize = 16 : si32}> : (tensor<128x16x!tt.ptr<f32, 0>, #cluster2>, tensor<128x2xf32, #cluster6>, tensor<128x2xi1, #cluster6>, i32) -> ()
          }
          "triton_xpu.lm2gm"(%72, %27, %15) <{atomicSim = false, handwrittenOffsetState = false, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 0, 1, 1>, rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 1 : i32, tensorColSize = 12 : si32}> : (tensor<128x16x!tt.ptr<f32>, #cluster2>, tensor<1x16xi32, #cluster1>, tensor<128x16x!tt.ptr<f32, 0>, #cluster2>) -> ()
        }
      }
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
