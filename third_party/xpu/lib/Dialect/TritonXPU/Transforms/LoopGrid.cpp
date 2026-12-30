//===----------------------------------------------------------------------===//
// TODO[dyq]: Pass Description
//===----------------------------------------------------------------------===//

#include "triton/Dialect/Triton/IR/Utility.h"
#include "triton/Dialect/TritonXPU/IR/Dialect.h"
#include "triton/Dialect/TritonXPU/Transforms/Passes.h"
#include "llvm/ADT/DenseMap.h"
#include <array>

namespace mlir {
namespace triton {
namespace xpu {

#define GEN_PASS_DEF_TRITONXPULOOPGRID
#include "triton/Dialect/TritonXPU/Transforms/Passes.h.inc"

struct TritonXPULoopGrid
    : public impl::TritonXPULoopGridBase<TritonXPULoopGrid> {

  using impl::TritonXPULoopGridBase<TritonXPULoopGrid>::TritonXPULoopGridBase;

  static unsigned int constexpr TRITON_PROGRAM_INFO_ARG_COUNT = 3;

  Value ceilDiv(OpBuilder &builder, Location loc, Value lhs, Value rhs) {
    auto c1 = builder.create<arith::ConstantIntOp>(loc, lhs.getType(), 1);
    auto sub = builder.create<arith::SubIOp>(loc, rhs, c1);
    auto add = builder.create<arith::AddIOp>(loc, lhs, sub);
    auto div = builder.create<arith::DivSIOp>(loc, add, rhs);
    return div.getResult();
  }

  void runOnOperation() override {
    ModuleOp m = getOperation();
    // [pid.x, pid.y, pid.z, grid.x, grid.y, grid.z] for this logical program.
    DenseMap<Operation *, std::array<Value, 6>> programInfo;
    DenseMap<Operation *, SmallVector<triton::CallOp>> callers;
    m.walk([&](triton::CallOp call) {
      callers[m.lookupSymbol<triton::FuncOp>(call.getCallee())].push_back(call);
    });

    m.walk([&](triton::FuncOp func) {
      // Only a launch entry owns the cluster loop and the grid arguments.
      if (!triton::isKernel(func))
        return;
      OpBuilder b(func);

      auto i32Ty = b.getI32Type();
      auto origFuncType = func.getFunctionType();
      auto origInputTypes = origFuncType.getInputs();
      SmallVector<Type> newInputTypes(origInputTypes.begin(),
                                      origInputTypes.end());
      newInputTypes.append(TRITON_PROGRAM_INFO_ARG_COUNT, i32Ty);

      auto newFuncType =
          b.getFunctionType(newInputTypes, origFuncType.getResults());

      func.setType(newFuncType);

      auto &body = func.getBody().front();
      for (unsigned int i = 0; i < TRITON_PROGRAM_INFO_ARG_COUNT; i++) {
        body.addArgument(i32Ty, func.getLoc());
      }

      // Filter operations based on the condition
      SmallVector<Operation *> operations;
      for (auto &op : body.getOperations()) {
        if (!isa<triton::ReturnOp>(op)) {
          operations.push_back(&op);
        }
      }

      b.setInsertionPoint(&body, body.begin());
      auto loc = b.getUnknownLoc();
      auto idxTy = b.getIndexType();
      auto argIdx = func.getNumArguments() - TRITON_PROGRAM_INFO_ARG_COUNT;
      auto idxCluster = b.create<triton::xpu::GetClusterIdOp>(loc, i32Ty);
      auto numCluster = b.create<triton::xpu::GetNumClusterOp>(loc, i32Ty);
      auto gridX = func.getArgument(argIdx + 0);
      auto gridY = func.getArgument(argIdx + 1);
      auto gridZ = func.getArgument(argIdx + 2);
      auto gridXY = b.create<arith::MulIOp>(loc, gridX, gridY);
      auto gridXYZ = b.create<arith::MulIOp>(loc, gridXY, gridZ);
      auto numProgramsPerCluster = ceilDiv(b, loc, gridXYZ, numCluster);
      auto lower = b.create<arith::IndexCastOp>(loc, idxTy, idxCluster);
      auto upper = b.create<arith::IndexCastOp>(loc, idxTy, gridXYZ);
      auto step = b.create<arith::IndexCastOp>(loc, idxTy, numCluster);
      auto loopGrid = b.create<scf::ForOp>(loc, lower, upper, step);

      for (auto op : operations) {
        op->moveBefore(loopGrid.getBody()->getTerminator());
      }

      b.setInsertionPointToStart(loopGrid.getBody());
      Value index =
          b.create<arith::IndexCastOp>(loc, i32Ty, loopGrid.getInductionVar());
      auto pidZ = b.create<arith::RemSIOp>(loc, index, gridZ);
      index = b.create<arith::DivSIOp>(loc, index, gridZ);
      auto pidY = b.create<arith::RemSIOp>(loc, index, gridY);
      auto pidX = b.create<arith::DivSIOp>(loc, index, gridY);

      programInfo[func] = {pidX, pidY, pidZ, gridX, gridY, gridZ};
      func.walk([&](XPUPrintOp op) {
        OpBuilder replacer(op);
        Value outerIdx = replacer.create<arith::ExtSIOp>(
            op.getLoc(), replacer.getI64Type(), index);
        op->setOperand(3, outerIdx);
      });
    });

    // A physical cluster may run several logical programs. Forward a queried
    // coordinate once per private function, including intermediate callers.
    auto getInfo = [&](auto &&self, triton::FuncOp func, unsigned key) -> Value {
      if (Value value = programInfo[func][key])
        return value;
      unsigned n = func.getNumArguments();
      if (failed(func.insertArgument(n, IntegerType::get(&getContext(), 32),
                                     {}, func.getLoc())))
        return {};
      Value arg = func.getArgument(n);
      programInfo[func][key] = arg;
      for (auto call : callers.lookup(func)) {
        Value value = self(self, call->getParentOfType<triton::FuncOp>(), key);
        if (!value)
          return {};
        call->insertOperands(call.getNumOperands(), {value});
      }
      return arg;
    };
    WalkResult result = m.walk([&](Operation *op) -> WalkResult {
      unsigned key;
      if (auto pid = dyn_cast<triton::GetProgramIdOp>(op))
        key = pid.getAxisAsInt();
      else if (auto dim = dyn_cast<triton::GetNumProgramsOp>(op))
        key = TRITON_PROGRAM_INFO_ARG_COUNT + dim.getAxisAsInt();
      else
        return WalkResult::advance();
      Value value = getInfo(getInfo, op->getParentOfType<triton::FuncOp>(), key);
      if (!value)
        return WalkResult::interrupt();
      op->getResult(0).replaceAllUsesWith(value);
      op->erase();
      return WalkResult::advance();
    });
    if (result.wasInterrupted())
      signalPassFailure();
  }
};

} // namespace xpu
} // namespace triton
} // namespace mlir
