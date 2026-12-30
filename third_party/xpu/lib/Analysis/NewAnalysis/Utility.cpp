#include "triton/Analysis/NewAnalysis/Utility.h"
#include "mlir/IR/Iterators.h"
#include "mlir/IR/Matchers.h"
#include "mlir/IR/RegionGraphTraits.h"
#include "mlir/Interfaces/FunctionInterfaces.h"
#include "mlir/Interfaces/LoopLikeInterface.h"
#include "triton/Analysis/Allocation.h"
#include "llvm/ADT/SCCIterator.h"
#include "llvm/Support/raw_ostream.h"

namespace mlir {

thread_local std::map<unsigned, std::unique_ptr<redSMOffsetInfo>>
    ReduceOpHelper::reduceSMOffsetMap;

thread_local std::map<unsigned, std::unique_ptr<redSMOffsetInfo>>
    XPUScanLoweringHelper::scanSMOffsetMap;

// Only cross-core operations publish a shared-memory footprint. Derive each
// kind's order from the current function: a clone, reparse or erased operation
// must not leave a stale predecessor. Follow CFG successors in the same order
// as dialect conversion, even when blocks are stored out of order.
template <typename Helper, typename Op>
static unsigned getScratchOrdinal(Op current) {
  FunctionOpInterface func =
      current->template getParentOfType<FunctionOpInterface>();
  unsigned ordinal = 0;
  auto visit = [&](Op other) {
    if (other == current)
      return WalkResult::interrupt();
    if (!Helper(other).isCoreSynchronous())
      ++ordinal;
    return WalkResult::advance();
  };
  func.walk<WalkOrder::PreOrder, ForwardDominanceIterator<>>(visit);
  return ordinal;
}

unsigned ReduceOpHelper::getReduceId() {
  return getScratchOrdinal<ReduceOpHelper>(xpu_op);
}

unsigned XPUScanLoweringHelper::getScanId() {
  return getScratchOrdinal<XPUScanLoweringHelper>(xpu_op);
}

bool ReduceOpHelper::isCoreSynchronous() {
  auto srcLayout = getSrcLayout();
  auto srcShape = getSrcShape();
  return triton::xpu::getCoresPerClusterWithUniqueData(srcLayout,
                                                       srcShape)[axis] == 1;
}

unsigned ReduceOpHelper::getIntraGroupSizeWithUniqueData() {
  auto srcReduceDimSize = static_cast<unsigned>(srcShape[axis]);
  unsigned elementPerThreads =
      triton::xpu::getUniqueContigPerCore(getSrcLayout(), getSrcShape())[axis];
  return std::min(srcReduceDimSize / elementPerThreads,
                  triton::xpu::getCoresPerGroupWithUniqueData(
                      getSrcLayout(), getSrcShape())[axis]);
}

SmallVector<unsigned> ReduceOpHelper::getXPUScratchConfig() {
  SmallVector<unsigned> smemShape;
  smemShape = convertType<unsigned>(getSrcShape());
  smemShape[axis] = 64;
  return smemShape;
}

unsigned ReduceOpHelper::getXPUScratchSizeInBytes() {
  auto smemShape = getXPUScratchConfig();
  auto elems = product<unsigned>(smemShape);

  unsigned bytesPerElem = 0;
  for (const auto &ty : srcElementTypes) {
    bytesPerElem +=
        ceil<unsigned>(getElementTypeOrSelf(ty).getIntOrFloatBitWidth(), 8);
  }
  return bytesPerElem * elems;
}

bool XPUScanLoweringHelper::isCoreSynchronous() { return false; }

unsigned XPUScanLoweringHelper::getIntraGroupSizeWithUniqueData() {
  auto srcReduceDimSize = static_cast<unsigned>(srcShape[getXPUAxis()]);
  unsigned elementPerThreads = triton::xpu::getUniqueContigPerCore(
      getSrcLayout(), getShape())[getXPUAxis()];
  return std::min(srcReduceDimSize / elementPerThreads,
                  triton::xpu::getCoresPerGroupWithUniqueData(
                      getSrcLayout(), getShape())[getXPUAxis()]);
}

triton::xpu::ClusterLayoutAttr XPUScanLoweringHelper::getXPUEncoding() {
  return cast<triton::xpu::ClusterLayoutAttr>(srcEncoding);
}

unsigned XPUScanLoweringHelper::getAxisNumElementsPerThreadXPU() {
  return getXPUEncoding().getSizePerCore()[getAxis()];
}

unsigned XPUScanLoweringHelper::getScratchSizeInElemsXPU() { return 64; }

FailureOr<triton::xpu::ScratchPlan> triton::xpu::planScratch(ModuleOp module) {
  ScratchPlan plan;
  auto checkTypes = [](auto op) -> LogicalResult {
    for (auto [i, type] : llvm::enumerate(op.getElementTypes())) {
      Type scalar = getElementTypeOrSelf(type);
      if (!scalar.isIntOrFloat())
        return op.emitOpError("cannot allocate shared scratch for operand ")
               << i << " with element type " << scalar
               << "; expected an integer or floating-point scalar";
    }
    return success();
  };
  auto result = module.walk([&](FunctionOpInterface func) -> WalkResult {
    if (func.getFunctionBody().empty())
      return WalkResult::advance();
    // The standalone pass can see a CFG inside an unflattened region.
    // A carry is live across a backedge in any enclosing region.
    DenseSet<Block *> cyclic;
    func.walk([&](Block *block) {
      if (!block->isEntryBlock())
        return;
      for (auto it = llvm::scc_begin(block); !it.isAtEnd(); ++it)
        if (it.hasCycle())
          cyclic.insert(it->begin(), it->end());
    });
    auto inLoop = [&](Operation *op) {
      for (; op != func.getOperation(); op = op->getParentOp())
        if (cyclic.contains(op->getBlock()) || isa<LoopLikeOpInterface>(op))
          return true;
      return false;
    };

    struct Footprint {
      unsigned bytes = 0;
      bool exact = true;
    } prevReduce, prevScan;
    auto reserve = [&](auto op, unsigned slots, bool carry,
                       Footprint &previous) {
      // Both consumers use the preceding local byte count as a *typed GEP
      // index*. Cover the actual displacement without changing their ABI.
      // The widest scalar bounds all slots for mixed-width tuples.
      auto types = op.getElementTypes();
      unsigned width = 0;
      for (Type type : types) {
        unsigned bits = getElementTypeOrSelf(type).getIntOrFloatBitWidth();
        width = std::max(width, ceil<unsigned>(bits, 8));
      }
      unsigned local = slots * width * types.size();
      unsigned prefix = previous.bytes * width;
      plan.sizes[op.getOperation()] = prefix + local;
      bool exact = types.size() == 1 &&
                   getElementTypeOrSelf(types.front()).getIntOrFloatBitWidth() ==
                       8 * width;
      if (carry && !matchPattern(op.getLoopIndex(), m_Zero()) &&
          inLoop(op.getOperation())) {
        // A conservative tuple bound is not an exact GEP displacement.
        plan.loopStarts[op.getOperation()] =
            previous.exact && exact ? prefix : 0;
      }
      previous = {local, exact};
    };
    return func.walk<WalkOrder::PreOrder, ForwardDominanceIterator<>>(
        [&](Operation *op) -> WalkResult {
          if (auto reduce = dyn_cast<triton::xpu::ReduceOp>(op)) {
            if (failed(checkTypes(reduce)))
              return WalkResult::interrupt();
            ReduceOpHelper helper(reduce);
            // The standalone allocation pass also accepts unencoded inputs.
            // Only a cluster encoding provides the XPU core-count query.
            if (!isa_and_nonnull<triton::xpu::ClusterLayoutAttr>(
                    helper.getSrcLayout()) ||
                helper.isCoreSynchronous()) {
              // Keep the pre-layout reservation. Neither case publishes a
              // cluster scratch offset to the next cross-core reduction.
              plan.sizes[op] = helper.getXPUScratchSizeInBytes();
              return WalkResult::advance();
            }
            // Partial results and one slot for a cached loop result.
            auto result = dyn_cast<RankedTensorType>(op->getResult(0).getType());
            bool carry = reduce.getAxis() != 1 &&
                         (!result || result.getRank() == 1);
            reserve(reduce, product<unsigned>(helper.getXPUScratchConfig()) + 1,
                    carry, prevReduce);
          } else if (auto scan = dyn_cast<triton::xpu::ScanOp>(op)) {
            XPUScanLoweringHelper helper(scan);
            if (!isa_and_nonnull<triton::xpu::ClusterLayoutAttr>(
                    helper.getSrcLayout())) {
              plan.sizes[op] = 128 * 4;
              return WalkResult::advance();
            }
            if (failed(checkTypes(scan)))
              return WalkResult::interrupt();
            // Input, prefix cache, and the carry for a tiled one-dimensional
            // scan. Independent row scans do not have a carry.
            bool carry = scan.getLoopIndex() && scan.getAxis() != 1 &&
                         helper.getShape().size() == 1;
            reserve(scan, 2 * helper.getScratchSizeInElemsXPU() + carry,
                    carry, prevScan);
          }
          return WalkResult::advance();
        });
  });
  if (result.wasInterrupted())
    return failure();
  return plan;
}

void triton::xpu::ScratchPlan::placeLoopScratch(
    ModuleAllocation &allocation) const {
  if (loopStarts.empty())
    return;
  // Generic scratch is live for one operation. Keep loop-carried values
  // outside that reusable area for the entire function. Place callees first
  // so their callers also reserve the enlarged frame.
  DenseMap<FunctionOpInterface, size_t> ends;
  DenseSet<Operation *> placed;
  Builder builder(allocation.getModuleOp().getContext());
  auto place = [&](Operation *op, size_t bytes, size_t prefix) {
    if (!placed.insert(op).second)
      return;
    auto func = op->getParentOfType<FunctionOpInterface>();
    auto &end = ends.try_emplace(func, allocation.getSharedMemorySize(func))
                    .first->second;
    // Only the bytes after the typed GEP are touched. Match the generic
    // scratch alignment without adding the same prefix twice.
    size_t base = llvm::alignTo(end > prefix ? end - prefix : 0, 128);
    op->setAttr("allocation.offset", builder.getI32IntegerAttr(base));
    end = base + bytes;
  };
  allocation.walk<WalkOrder::PostOrder, WalkOrder::PostOrder>(
      [&](CallOpInterface call, FunctionOpInterface callee) {
        if (auto it = ends.find(callee); it != ends.end())
          place(call.getOperation(), it->second, 0);
      },
      [&](FunctionOpInterface func) {
        func.walk([&](Operation *op) {
          if (auto it = loopStarts.find(op); it != loopStarts.end())
            place(op, sizes.lookup(op), it->second);
        });
      });
  size_t shared = allocation.getSharedMemorySize();
  for (auto root : allocation.getRoots())
    shared = std::max(shared, ends.lookup(root));
  allocation.getModuleOp()->setAttr("ttg.shared",
                                    builder.getI32IntegerAttr(shared));
}

std::map<Operation *, int64_t> SMHelper::smOffsetMap;

llvm::raw_ostream &operator<<(llvm::raw_ostream &os, const OffsetState &state) {
  switch (state) {
  case OffsetState::Unknown:
    os << "Unknown";
    break;
  case OffsetState::DiscreteSame:
    os << "Discrete Same";
    break;
  case OffsetState::Continuous:
    os << "Continuous";
    break;
  case OffsetState::Discrete:
    os << "Discrete";
    break;
  case OffsetState::LocallyContinuous:
    os << "Locally Continuous";
    break;
  case OffsetState::LocallyScalar:
    os << "Locally Scalar";
    break;
  default:
    os << "Invalid State";
    break;
  }
  return os;
}

size_t previousPowerOf2(size_t n) {
  size_t exp = std::log2(n);
  return std::pow(2, exp);
}

Type addrspaceCast(Type type, int addressSpace) {
  if (auto tensorType = mlir::dyn_cast<RankedTensorType>(type)) {
    auto elemTy = tensorType.getElementType();
    auto ptrTy = mlir::cast<triton::PointerType>(elemTy);
    auto valTy = ptrTy.getPointeeType();
    auto ptrTyWithNewAS = triton::PointerType::get(valTy, addressSpace);
    return RankedTensorType::get(tensorType.getShape(), ptrTyWithNewAS,
                                 tensorType.getEncoding());
  } else if (auto pointerType = mlir::dyn_cast<triton::PointerType>(type)) {
    auto valTy = pointerType.getPointeeType();
    auto ptrTyWithNewAS = triton::PointerType::get(valTy, addressSpace);
    return ptrTyWithNewAS;
  } else {
    llvm_unreachable("`type` must be a PointerType or RankedTensorType whose "
                     "element type is PointerType.");
  }
}

bool inOpChain(llvm::SetVector<Operation *> &opChain, Operation *op) {
  if (!op || opChain.empty())
    return false;
  for (int i = 0; i < opChain.size(); ++i) {
    if (op == opChain[i]) {
      return true;
    }
  }
  return false;
}

void getOpChainBwd(llvm::SetVector<Operation *> &opChain, Operation *op) {
  if (!op) {
    return;
  }
  opChain.insert(op);

  int noDefCnt = 0;
  for (auto operand : op->getOperands()) {
    if (!operand.getDefiningOp()) {
      noDefCnt++;
    }
  }

  if (isa<mlir::arith::ConstantOp>(op) || isa<triton::xpu::StoreOp>(op) ||
      noDefCnt == op->getNumOperands()) {
    return;
  }

  for (auto operand : op->getOperands()) {
    getOpChainBwd(opChain, operand.getDefiningOp());
  }
}

void getOpChainFwd(llvm::SetVector<Operation *> &opChain, Operation *op) {
  opChain.insert(op);

  if (isa<triton::xpu::LM2GMOp, triton::xpu::LM2GMMaskOp>(op)) {
    return;
  }

  for (auto userOp : op->getUsers()) {
    if (!opChain.contains(userOp)) {
      getOpChainFwd(opChain, userOp);
    }
  }
}

void getOpTreeBwd(llvm::SetVector<Operation *> &opTree,
                  llvm::SetVector<Operation *> &visitedOps, Operation *op) {
  if (!op) {
    return;
  }
  visitedOps.insert(op);
  opTree.insert(op);

  if (isa<mlir::arith::ConstantOp>(op)) {
    // Do nothing
  } else {
    for (auto operand : op->getOperands()) {
      if (!visitedOps.contains(operand.getDefiningOp())) {
        getOpTreeBwd(opTree, visitedOps, operand.getDefiningOp());
      }
    }
  }

  for (auto userOp : op->getUsers()) {
    if (!visitedOps.contains(userOp)) {
      getOpTreeBwd(opTree, visitedOps, userOp);
    }
  }

  return;
}

void getOpTreeBwd(llvm::SetVector<Operation *> &opTree,
                  llvm::SetVector<Operation *> &visitedOps, Operation *op,
                  Block *block) {
  if (!op) {
    return;
  }
  visitedOps.insert(op);

  if (isa<mlir::arith::ConstantOp>(op)) {
    // Do nothing
  } else {
    if (auto forOp = dyn_cast<mlir::scf::ForOp>(op)) {
      forOp->walk([&](Operation *innerOp) {
        if (!visitedOps.contains(innerOp)) {
          getOpTreeBwd(opTree, visitedOps, innerOp, block);
        }
      });
    }
    for (auto operand : op->getOperands()) {
      if (!visitedOps.contains(operand.getDefiningOp())) {
        getOpTreeBwd(opTree, visitedOps, operand.getDefiningOp(), block);
      }
    }
  }

  for (auto userOp : op->getUsers()) {
    if (!visitedOps.contains(userOp)) {
      getOpTreeBwd(opTree, visitedOps, userOp, block);
    }
  }
  if (op->getBlock() == block) {
    opTree.insert(op);
  }
  return;
}

llvm::SmallVector<Operation *>
sortOpTreeBwd(llvm::SmallVector<Operation *> &opTree) {
  auto compareOps = [](Operation *op1, Operation *op2) {
    auto *block1 = op1->getBlock();
    auto *block2 = op2->getBlock();

    if (block1 == block2) {
      return op2->isBeforeInBlock(op1);
    }

    auto *region = block1->getParent();
    assert(region == block2->getParent() &&
           "Operations are in different regions!");
    return std::distance(region->begin(), Region::iterator(block1)) >
           std::distance(region->begin(), Region::iterator(block2));
  };
  auto sortedOpTree = opTree;
  llvm::stable_sort(sortedOpTree, compareOps);
  return sortedOpTree;
}

llvm::SetVector<Operation *>
sortOpTreeBwd(llvm::SetVector<Operation *> &opTree) {
  auto compareOps = [](Operation *op1, Operation *op2) {
    auto *block1 = op1->getBlock();
    auto *block2 = op2->getBlock();

    if (block1 == block2) {
      return op2->isBeforeInBlock(op1);
    }

    auto *region = block1->getParent();
    assert(region == block2->getParent() &&
           "Operations are in different regions!");
    return std::distance(region->begin(), Region::iterator(block1)) >
           std::distance(region->begin(), Region::iterator(block2));
  };
  llvm::SmallVector<Operation *> opTreeVec;
  for (auto op : opTree) {
    opTreeVec.emplace_back(op);
  }
  llvm::stable_sort(opTreeVec, compareOps);
  llvm::SetVector<Operation *> sortedOpTree;
  for (auto op : opTreeVec) {
    sortedOpTree.insert(op);
  }
  return sortedOpTree;
}

llvm::SetVector<Operation *> sortOpTree(llvm::SetVector<Operation *> &opTree) {
  auto compareOps = [](Operation *op1, Operation *op2) {
    auto *parentOp1 = op1;
    auto *parentOp2 = op2;
    for (mlir::Block *block1 = parentOp1->getBlock(); block1 != nullptr;) {
      for (mlir::Block *block2 = parentOp2->getBlock(); block2 != nullptr;) {
        if (block1 == block2) {
          return parentOp1->isBeforeInBlock(parentOp2);
        }
        parentOp2 = block2->getParentOp();
        if (parentOp2 == nullptr) {
          break;
        }
        block2 = parentOp2->getBlock();
      }
      parentOp2 = op2; // reset for next iteration
      parentOp1 = block1->getParentOp();
      if (parentOp1 == nullptr) {
        break;
      }
      block1 = parentOp1->getBlock();
    }
    assert(0 && "Sort Op Tree Failed!");
    return false;
  };
  llvm::SmallVector<Operation *> opTreeVec;
  for (auto op : opTree) {
    opTreeVec.emplace_back(op);
  }
  llvm::stable_sort(opTreeVec, compareOps);
  llvm::SetVector<Operation *> sortedOpTree;
  for (auto op : opTreeVec) {
    sortedOpTree.insert(op);
  }
  return sortedOpTree;
}

// Only Create Loop Once If StoreOp in SCF.IF
bool inSameSCFIfBlock(llvm::SetVector<Operation *> &storeOps,
                      Operation *storeOp) {
  auto block1 = storeOp->getBlock();
  Operation *parentOp1 = block1->getParentOp();

  for (auto otherStoreOp : storeOps) {
    auto block2 = otherStoreOp->getBlock();
    Operation *parentOp2 = block2->getParentOp();
    if (parentOp1 == parentOp2 && dyn_cast<scf::IfOp>(parentOp1) &&
        dyn_cast<scf::IfOp>(parentOp2)) {
      return true;
    }
  }
  return false;
}

void checkShapeMatch(Value value) {
  Operation *defOp = value.getDefiningOp();
  if (!defOp)
    return;

  auto tensorType = mlir::dyn_cast<TensorType>(value.getType());
  if (!tensorType)
    return;

  ArrayRef<int64_t> defShape = tensorType.getShape();

  for (OpOperand &use : value.getUses()) {
    Operation *useOp = use.getOwner();

    auto useType = mlir::dyn_cast<TensorType>(use.get().getType());
    if (!useType) {
      useOp->emitError("Use is not a tensor type.");
      continue;
    }

    ArrayRef<int64_t> useShape = useType.getShape();

    if (defShape != useShape) {
      useOp->emitError("Shape mismatch between def and use:")
          << "\nDef shape: " << defShape << "\nUse shape: " << useShape;
    }
  }
}

void traverseAndCheckDefUse(Operation *op) {
  for (Value result : op->getResults()) {
    checkShapeMatch(result);
  }

  for (Region &region : op->getRegions()) {
    for (Block &block : region) {
      for (Operation &childOp : block) {
        traverseAndCheckDefUse(&childOp);
      }
    }
  }
}

void checkDefUseShapeMatch(ModuleOp &m, MLIRContext *context) {
  for (Operation &op : m.getOps()) {
    traverseAndCheckDefUse(&op);
  }
}

void getOpLine(ModuleOp &m, DenseMap<mlir::Operation *, unsigned> &op2Line) {
  unsigned line = 0;
  m.walk([&](mlir::Operation *op) { op2Line[op] = line++; });
}

int64_t getTensorSize(Type type) {
  if (auto tensorTy = dyn_cast<RankedTensorType>(type))
    return product(tensorTy.getShape());
  else
    return 1;
}

} // namespace mlir
