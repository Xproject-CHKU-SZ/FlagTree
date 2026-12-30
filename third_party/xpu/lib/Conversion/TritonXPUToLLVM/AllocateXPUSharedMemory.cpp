#include "triton/Analysis/Allocation.h"
#include "triton/Conversion/TritonGPUToLLVM/AllocateSharedMemoryUtility.h"
#include "triton/Conversion/TritonXPUToLLVM/Passes.h"
#include "triton/Dialect/Triton/IR/Utility.h"
#include "triton/Dialect/TritonXPU/IR/Dialect.h"

namespace mlir::triton {
#define GEN_PASS_DEF_ALLOCATEXPUSHAREDMEMORY
#include "triton/Conversion/TritonXPUToLLVM/Passes.h.inc"
} // namespace mlir::triton

using namespace mlir;

namespace {

struct AllocateXPUSharedMemory
    : public triton::impl::AllocateXPUSharedMemoryBase<
          AllocateXPUSharedMemory> {
  void runOnOperation() override {
    ModuleOp mod = getOperation();
    const auto plan = triton::xpu::planScratch(mod);
    if (failed(plan))
      return signalPassFailure();
    auto getXPUAllocationAnalysisScratchSize = [&](Operation *op) {
      if (plan->loopStarts.contains(op))
        return 0u;
      auto it = plan->sizes.find(op);
      if (it != plan->sizes.end())
        return it->second;
      return triton::defaultAllocationAnalysisScratchSizeFn(op);
    };
    ModuleAllocation allocation(mod, getXPUAllocationAnalysisScratchSize);

    triton::gpu::attachAllocationSizeAndOffsetAttr(mod, allocation);
    plan->placeLoopScratch(allocation);
  }
};

} // namespace

namespace mlir::triton {

std::unique_ptr<OperationPass<ModuleOp>> createAllocateXPUSharedMemoryPass() {
  return std::make_unique<AllocateXPUSharedMemory>();
}

} // namespace mlir::triton
