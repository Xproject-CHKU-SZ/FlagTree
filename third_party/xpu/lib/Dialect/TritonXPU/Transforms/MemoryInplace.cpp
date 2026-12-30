//===----------------------------------------------------------------------===//
// TODO: Pass Description
//===----------------------------------------------------------------------===//

#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/SCF/IR/SCF.h"
#include "mlir/Dialect/Utils/StaticValueUtils.h"
#include "mlir/IR/Dominance.h"
#include "mlir/IR/Matchers.h"
#include "mlir/Interfaces/LoopLikeInterface.h"
#include "mlir/Interfaces/SideEffectInterfaces.h"
#include "triton/Dialect/LLVMXPU/IR/Dialect.h"
#include "triton/Dialect/TritonXPU/IR/Dialect.h"
#include "triton/Dialect/TritonXPU/Transforms/Passes.h"
#include "triton/Tools/Sys/GetEnv.hpp"
#include "llvm/ADT/SetVector.h"
#include "llvm/ADT/SmallPtrSet.h"

#define DEBUG_TYPE "tritonxpu-lm-inplace"
#include <iostream>
#include <queue>
#include <tuple>

namespace mlir {
namespace triton {
namespace xpu {

#define GEN_PASS_DEF_TRITONXPUMEMORYINPLACE
#include "triton/Dialect/TritonXPU/Transforms/Passes.h.inc"

struct MemoryBlock {
  unsigned start;
  unsigned end;
  Operation *op;
  bool operator<(const MemoryBlock &other) const {
    return start != other.start ? start < other.start : end < other.end;
  }
};

struct TritonXPUMemoryInplace
    : public impl::TritonXPUMemoryInplaceBase<TritonXPUMemoryInplace> {

public:
  using impl::TritonXPUMemoryInplaceBase<
      TritonXPUMemoryInplace>::TritonXPUMemoryInplaceBase;

  TritonXPUMemoryInplace() = default;
  TritonXPUMemoryInplace(unsigned bufferSize, unsigned coreNum) {
    this->bufferSize = bufferSize;
    this->coreNum = coreNum;
  }

  // An async transfer still accesses its local source or destination after
  // issue. A conditional fence need not execute on the transfer's path.
  template <typename CopyOp> static Operation *getTransferEnd(CopyOp copy) {
    if (copy.getSyncMode() != MemorySyncMode::ASYNC)
      return copy.getOperation();
    for (Operation *op = copy->getNextNode(); op; op = op->getNextNode()) {
      if (auto fence = dyn_cast<LLVM::XPU::MfenceOp>(op)) {
        APInt mask;
        if (matchPattern(fence.getNum(), m_ConstantInt(&mask)) && mask[0])
          return op;
      }
    }
    return nullptr;
  }

  // getTotalElemsPerThread assumes a ranked tensor with a supported layout
  // for non-scalars. Unknown per-core widths cannot prove disjointness.
  static unsigned getTileWidth(Type type) {
    if (type.isF32() || isa<triton::PointerType>(type))
      return 1;
    auto tensor = dyn_cast<RankedTensorType>(type);
    if (!tensor || !tensor.hasStaticShape())
      return 0;
    auto layout = dyn_cast_or_null<ClusterLayoutAttr>(tensor.getEncoding());
    if (!layout || layout.getSizePerCore().size() != tensor.getShape().size())
      return 0;
    return getTotalElemsPerThread(type);
  }

  // GM2LM writes a prefix, clamped by the number of source elements per
  // core. A false mask can turn even a full-length transfer into zero bytes.
  template <typename CopyOp>
  static bool coversRefill(CopyOp copy, Value mask, Operation *read,
                           Operation *before, LoopLikeOpInterface loop,
                           DominanceInfo &dominance) {
    if (static_cast<OffsetState>(copy.getOffsetState()) !=
            OffsetState::Continuous ||
        copy.getFixedStride() != 1 || copy.getTensorColSize() != -1 ||
        copy.getRowLen() != -1 || copy.getRowStride() != -1)
      return false;
    Operation *done = getTransferEnd(copy);
    if (!done || !dominance.properlyDominates(done, before))
      return false;
    // With a single writer and an invariant prefix, no other bytes could
    // have been initialized on an earlier trip. A shrinking prefix or a
    // second writer invalidates that argument.
    if (copy.getBufPtr().hasOneUse() &&
        (!copy.getLen() || loop.isDefinedOutsideOfLoop(copy.getLen())) &&
        (!mask || loop.isDefinedOutsideOfLoop(mask)))
      return true;
    APInt enabled;
    if (mask &&
        (!matchPattern(mask, m_ConstantInt(&enabled)) || !enabled.isOne()))
      return false;

    Type src = copy.getPtr().getType(), dst = copy.getBufPtr().getType();
    Type element =
        cast<triton::PointerType>(getElementTypeOrSelf(src)).getPointeeType();
    if (cast<triton::PointerType>(getElementTypeOrSelf(dst)).getPointeeType() !=
        element)
      return false;
    uint64_t covered = getTileWidth(src);
    if (Value len = copy.getLen()) {
      APInt n;
      if (!matchPattern(len, m_ConstantInt(&n)) || n.isNegative())
        return false;
      covered = n.getLimitedValue(covered);
    }
    // A copy-out can consume the whole allocation.
    auto load = dyn_cast<LoadOp>(read);
    if (!load)
      return getTileWidth(dst) && covered >= getTileWidth(dst);
    Value ptr = load.getPtr();
    return (ptr == copy.getBufPtr() || ptr == copy.getResult()) &&
           coversLinearLoad(load, element, covered);
  }

  // Lowering indexes in units of the result tile, including vector lanes.
  static bool coversLinearLoad(LoadOp load, Type element, uint64_t covered) {
    if (load.getStride() != 1 || load.getTensorColSize() != -1 ||
        load.getIsDiscrete() || load.getSVOpt())
      return false;
    Type data = load.getResult().getType();
    uint64_t width = getTileWidth(data);
    Type scalar = getElementTypeOrSelf(data);
    if (auto vector = dyn_cast<VectorType>(scalar)) {
      width *= vector.getNumElements();
      scalar = vector.getElementType();
    }
    if (!width || scalar != element)
      return false;
    if (Value index = load.getIndex()) {
      auto i = getConstantIntValue(index);
      return i && *i >= 0 && uint64_t(*i) < covered / width;
    }
    return width <= covered;
  }

  // Dominance establishes when a write ran, not which elements it refreshed.
  // A scalar store to tile zero cannot kill the other lanes of a vector read.
  static bool coversDirectRead(Operation *write, Operation *read,
                               Operation *before, LoopLikeOpInterface loop,
                               DominanceInfo &dominance) {
    if (auto copy = dyn_cast<GM2LMOp>(write))
      return coversRefill(copy, {}, read, before, loop, dominance);
    if (auto copy = dyn_cast<GM2LMMaskOp>(write))
      return coversRefill(copy, copy.getMask(), read, before, loop, dominance);
    auto store = dyn_cast<StoreOp>(write);
    if (!store)
      return false;
    // The fallback before a masked DMA may itself be a tiled fill.
    // A complete logical tile need not cover the whole physical allocation:
    // a wider DMA can leave another vector live past the loop.
    if (!dominance.properlyDominates(write, before)) {
      auto fill = dyn_cast<scf::ForOp>(write->getParentOp());
      if (!fill || !loop->isProperAncestor(fill) ||
          !dominance.properlyDominates(fill, before) || !hasDisjointTiles(fill))
        return false;
      auto count = getConstantIntValue(fill.getUpperBound());
      uint64_t covered = *count * getTileWidth(store.getValue().getType());
      if (covered != getTileWidth(store.getPtr().getType()))
        return false;
      // A DMA result forwards the destination base. Derived addresses do
      // not establish the offset of the read in the refreshed prefix.
      auto sameBase = [&](Value ptr) {
        if (auto copy = ptr.getDefiningOp<GM2LMOp>())
          ptr = copy.getBufPtr();
        else if (auto copy = ptr.getDefiningOp<GM2LMMaskOp>())
          ptr = copy.getBufPtr();
        return ptr == store.getPtr();
      };
      Type element = getElementTypeOrSelf(store.getValue());
      if (auto load = dyn_cast<LoadOp>(read))
        return sameBase(load.getPtr()) &&
               coversLinearLoad(load, element, covered);
      auto coversOutput = [&](auto copy) {
        Type dst = copy.getPtr().getType();
        auto ptr = dyn_cast<triton::PointerType>(getElementTypeOrSelf(dst));
        return sameBase(copy.getBufPtr()) && ptr &&
               ptr.getPointeeType() == element && getTileWidth(dst) &&
               getTileWidth(dst) <= covered && copy.getTensorColSize() == -1;
      };
      if (auto copy = dyn_cast<LM2GMOp>(read))
        return coversOutput(copy);
      if (auto copy = dyn_cast<LM2GMMaskOp>(read))
        return coversOutput(copy);
      return false;
    }
    if (auto load = dyn_cast<LoadOp>(read))
      return store.getPtr() == load.getPtr() &&
             store.getValue().getType() == load.getResult().getType() &&
             store.getIndex() == load.getIndex() &&
             store.getTensorColSize() == load.getTensorColSize() &&
             load.getStride() == 1;
    // An output transfer can consume the entire per-core buffer.
    if (store.getIndex())
      return false;
    Type data = store.getValue().getType();
    uint64_t width = getTileWidth(data);
    if (auto vector = dyn_cast<VectorType>(getElementTypeOrSelf(data)))
      width *= vector.getNumElements();
    return width && width == getTileWidth(store.getPtr().getType());
  }

  // A tiled loop can still reuse an input after its last read in the body
  // when every iteration reads and writes only [i * width, (i + 1) * width).
  // Require one final store and same-type FP16 or FP32 accesses. A widening
  // FP16 load can convert the full buffer in place, outside the indexed tile.
  static bool hasDisjointTiles(Operation *op) {
    auto loop = dyn_cast<scf::ForOp>(op);
    if (!loop || getConstantIntValue(loop.getLowerBound()) != 0 ||
        getConstantIntValue(loop.getStep()) != 1)
      return false;
    auto count = getConstantIntValue(loop.getUpperBound());
    if (!count || *count <= 0 || *count > INT32_MAX)
      return false;

    Type tileType;
    auto matchesTile = [&](Value index, Value ptr, Value data) {
      if (!index || !index.getType().isInteger(32))
        return false;
      // A derived base can cancel the index or shift a read into a tile
      // already overwritten. Only the original local base proves i * width.
      Operation *base = ptr.getDefiningOp();
      if (!base || !isa<GM2LMOp, GM2LMMaskOp, AllocaOp>(base) ||
          loop->isAncestor(base))
        return false;
      auto cast = index.getDefiningOp<arith::IndexCastOp>();
      auto pointer = dyn_cast<triton::PointerType>(getElementTypeOrSelf(ptr));
      Type element = getElementTypeOrSelf(data);
      if (!cast || cast.getIn() != loop.getInductionVar() || !pointer ||
          pointer.getPointeeType() != element ||
          !(element.isF32() || element.isF16()))
        return false;
      if (!tileType)
        tileType = data.getType();
      unsigned width = getTileWidth(tileType);
      return data.getType() == tileType && width &&
             *count <= getTileWidth(ptr.getType()) / width;
    };

    bool stored = false;
    for (Operation &bodyOp : *loop.getBody()) {
      if (auto load = dyn_cast<LoadOp>(bodyOp)) {
        // Non-discrete negative strides describe unknown global addressing.
        // The corresponding local load uses contiguous elements.
        int32_t stride = load.getStride();
        if (stored || load.getIsDiscrete() || load.getSVOpt() ||
            load.getTensorColSize() != -1 || stride == 0 || stride > 1 ||
            !matchesTile(load.getIndex(), load.getPtr(), load.getResult()))
          return false;
      } else if (auto store = dyn_cast<StoreOp>(bodyOp)) {
        if (stored || store.getTensorColSize() != -1 ||
            !matchesTile(store.getIndex(), store.getPtr(), store.getValue()))
          return false;
        stored = true;
      } else if (bodyOp.getNumRegions() || !isMemoryEffectFree(&bodyOp)) {
        return false;
      }
    }
    return stored;
  }

  // A vector loop can mix unrelated scalar, vector and cached inputs. Prove
  // disjointness for one input/output pair only. This is not a proof that
  // every buffer in the loop is refilled (see coversDirectRead).
  struct VectorPair {
    Operation *input = nullptr;
    Operation *output = nullptr;
  };

  static VectorPair getVectorPair(scf::ForOp loop, DominanceInfo &dominance) {
    if (!loop || !isa<triton::FuncOp>(loop->getParentOp()) ||
        !llvm::hasSingleElement(*loop->getParentRegion()) ||
        loop.getNumRegionIterArgs() ||
        getConstantIntValue(loop.getLowerBound()) != 0 ||
        getConstantIntValue(loop.getStep()) != 1)
      return {};
    auto target = loop->getParentOfType<ModuleOp>()->getAttrOfType<StringAttr>(
        "triton_xpu.target");
    if (!target || target.getValue() != "xpu:3")
      return {};
    auto trips = getConstantIntValue(loop.getUpperBound());
    auto store = dyn_cast_or_null<StoreOp>(
        loop.getBody()->getTerminator()->getPrevNode());
    if (!trips || *trips < 2 || *trips > INT32_MAX || !store ||
        !store.getIndex() || !store.getIndex().getType().isInteger(32) ||
        store.getSyncMode() != MemorySyncMode::SYNC ||
        store.getTensorColSize() != -1 || store.getBf16Tofp32Unordered() ||
        store.getDtype() != Dtype::UNKNOWN)
      return {};
    auto index = store.getIndex().getDefiningOp<arith::IndexCastOp>();
    auto output = store.getPtr().getDefiningOp<AllocaOp>();
    Type tile = store.getValue().getType(), buffer = store.getPtr().getType();
    auto vec = dyn_cast<VectorType>(getElementTypeOrSelf(tile));
    auto ptr = dyn_cast<triton::PointerType>(getElementTypeOrSelf(buffer));
    // Lowering indexes in units of whole vectors. The ordinary XPU3 FP16
    // vector is 32 lanes; one such vector per core per trip must fill LM.
    if (!index || index.getIn() != loop.getInductionVar() || !output ||
        !vec || vec.isScalable() || vec.getRank() != 1 ||
        vec.getDimSize(0) != 32 || !vec.getElementType().isF16() || !ptr ||
        !ptr.getPointeeType().isF16() || getTileWidth(tile) != 1 ||
        getTileWidth(buffer) != *trips * vec.getNumElements())
      return {};
    auto layout = [](Type t) {
      return cast<ClusterLayoutAttr>(cast<RankedTensorType>(t).getEncoding());
    };
    auto a = layout(tile), b = layout(buffer);
    if (a.getOrder() != b.getOrder() ||
        a.getCoresPerGroup() != b.getCoresPerGroup() ||
        a.getGroupsPerCluster() != b.getGroupsPerCluster())
      return {};
    for (Operation *user : output->getUsers()) {
      if (user == store.getOperation())
        continue;
      auto copy = dyn_cast<LM2GMOp>(user);
      if (!copy || copy.getBufPtr() != store.getPtr() ||
          !dominance.properlyDominates(loop.getOperation(), user))
        return {};
    }

    // Follow register dataflow back from the value being written. A load
    // from an unrelated base does not have to use the output's tile type.
    llvm::SmallPtrSet<Value, 32> needed;
    needed.insert(store.getValue());
    GM2LMOp input;
    for (Operation *op = store->getPrevNode(); op; op = op->getPrevNode()) {
      // An intervening allocation or DMA could claim the released input
      // before the final store, clobbering the *next* iteration's tile.
      // These register operations lack the Pure trait on this backend.
      if (op->getNumRegions() ||
          (!isa<LoadOp, VConstOp, VExtFOp, VTruncFOp, VSplatOp, VSelectOp,
                VvaddFOp, VvmulFOp, VvsubFOp, SvmulFOp, VSinFOp, VCosFOp,
                VMacFOp>(op) && !isMemoryEffectFree(op)))
        return {};
      if (!llvm::any_of(op->getResults(),
                        [&](Value v) { return needed.count(v); }))
        continue;
      if (auto load = dyn_cast<LoadOp>(op)) {
        auto copy = load.getPtr().getDefiningOp<GM2LMOp>();
        if (copy && !copy.getCache() && copy.getFixedStride() == 1 &&
            copy.getBufPtr() && copy.getBufPtr().getType() == buffer &&
            load.getMask() == store.getMask() &&
            load.getResult().getType() == tile)
          input = copy;
        continue;
      }
      needed.insert(op->operand_begin(), op->operand_end());
    }
    if (!input || input.getResult().getType() != buffer ||
        input.getSVOpt() || input.getAtomicSim() ||
        input.getTensorColSize() != -1 || input.getRowLen() != -1 ||
        input.getRowStride() != -1)
      return {};
    auto src = input.getBufPtr().getDefiningOp<AllocaOp>();
    Operation *done = getTransferEnd(input);
    if (!src || src == output || src.getSize() != output.getSize() || !done ||
        !dominance.properlyDominates(done, loop.getOperation()))
      return {};
    // A masked DMA may have a preceding zero fill. Reject any other alias
    // of the raw buffer, including a second transfer or a derived address.
    for (Operation *user : src->getUsers()) {
      if (user == input.getOperation())
        continue;
      auto fill = dyn_cast<StoreOp>(user);
      auto *before = loop->getBlock()->findAncestorOpInBlock(*user);
      if (!fill || fill.getPtr() != src.getResult() || !before ||
          !dominance.properlyDominates(before, input.getOperation()))
        return {};
    }
    for (Operation *user : input->getUsers()) {
      auto load = dyn_cast<LoadOp>(user);
      if (!load || load.getPtr() != input.getResult())
        return {};
      if (!loop->isAncestor(user))
        continue; // External reads retain their normal whole-block lifetime.
      if (load.getIndex() != store.getIndex() ||
          load.getMask() != store.getMask() ||
          load.getResult().getType() != tile || load.getStride() != 1 ||
          load.getTensorColSize() != -1 || load.getIsDiscrete() ||
          load.getSVOpt() || load.getBf16Tofp32Unordered() ||
          load.getSyncMode() != MemorySyncMode::SYNC)
        return {};
    }
    return {src.getOperation(), output.getOperation()};
  }

  // Follow pointer values, not the data returned by a load. A branch can
  // forward either input and a derived pointer can have several readers.
  // Return false when the address escapes the set of known aliases.
  static bool walkInputReaders(
      Value input,
      llvm::function_ref<void(Value, Operation *, Operation *)> visit) {
    // A pointer may reach the same reader directly and on the next trip.
    // Keep the enclosing backedge until we reach an actual memory read.
    llvm::SmallSetVector<std::pair<Value, Operation *>, 8> aliases;
    aliases.insert({input, nullptr});
    for (unsigned i = 0; i < aliases.size(); ++i) {
      auto [ptr, carried] = aliases[i];
      for (OpOperand &use : ptr.getUses()) {
        Operation *user = use.getOwner();
        if (isa<LoadOp, LM2GMOp, LM2GMMaskOp>(user)) {
          visit(ptr, user, carried);
        } else if (auto bits = dyn_cast<triton::PtrToIntOp>(user)) {
          // Both casts preserve shape and encoding. Follow every lossless
          // round trip, but do not reuse a buffer whose bits escape or change.
          for (Operation *consumer : bits->getUsers()) {
            auto back = dyn_cast<triton::IntToPtrOp>(consumer);
            if (!back)
              return false;
            aliases.insert({back.getResult(), carried});
          }
        } else if (auto loop = dyn_cast<scf::ForOp>(user)) {
          // The initial pointer reaches the first trip or the zero-trip result.
          aliases.insert({loop.getTiedLoopRegionIterArg(&use), carried});
          aliases.insert({loop.getTiedLoopResult(&use), carried});
        } else if (auto loop = dyn_cast<scf::WhileOp>(user)) {
          // The before region runs even if the first condition is false.
          aliases.insert(
              {loop.getBeforeArguments()[use.getOperandNumber()], carried});
        } else if (auto cond = dyn_cast<scf::ConditionOp>(user)) {
          auto loop = cast<scf::WhileOp>(cond->getParentOp());
          // Operand zero is the predicate. The remaining operands flow to
          // the after region on true and to the loop results on false.
          unsigned pos = use.getOperandNumber() - 1;
          aliases.insert({loop.getAfterArguments()[pos], carried});
          aliases.insert({loop->getResult(pos), carried});
        } else if (auto yield = dyn_cast<scf::YieldOp>(user)) {
          Operation *parent = yield->getParentOp();
          unsigned pos = use.getOperandNumber();
          if (isa<scf::IfOp>(parent)) {
            aliases.insert({parent->getResult(pos), carried});
            continue;
          }
          Value next;
          if (auto loop = dyn_cast<scf::ForOp>(parent)) {
            aliases.insert({loop->getResult(pos), carried});
            auto trips = loop.getStaticTripCount();
            if (trips && trips->ule(1))
              continue;
            next = loop.getRegionIterArg(pos);
          } else if (auto loop = dyn_cast<scf::WhileOp>(parent)) {
            // A while yield feeds only the next before arguments. Its
            // operands need not even have the same types as the results.
            next = loop.getBeforeArguments()[pos];
          } else {
            return false;
          }
          // Retain the outermost backedge crossed by this particular
          // pointer, including a later yield to a loop result.
          Operation *loopScope = carried;
          if (parent->isAncestor(input.getDefiningOp()) &&
              (!carried || parent->isProperAncestor(carried)))
            loopScope = parent;
          aliases.insert({next, loopScope});
        } else {
          if (user->getNumRegions() || !isMemoryEffectFree(user))
            return false;
          bool forwarded = false;
          for (Value result : user->getResults()) {
            if (isa<triton::PointerType>(getElementTypeOrSelf(result))) {
              aliases.insert({result, carried});
              forwarded = true;
            }
          }
          if (!forwarded)
            return false;
        }
      }
    }
    return true;
  }

  void lmInplace(ModuleOp &m) {
    // 1. Get Alloca Life Time
    DenseMap<Operation *, unsigned> op2Line;
    getOpLine(m, op2Line);
    SmallVector<Operation *> byLine(op2Line.size());
    for (auto [op, line] : op2Line)
      byLine[line] = op;
    // Even when their line ranges are disjoint, different functions cannot
    // share SSA. Later transforms can also introduce nested allocations.
    using Group = std::tuple<Operation *, Type, int64_t>;
    DenseMap<Group, std::vector<MemoryBlock>> groups;
    DenseMap<Operation *, Operation *> allocaMaps;
    DominanceInfo dominance(m);
    DenseMap<Operation *, bool> disjointTiles;
    DenseMap<Operation *, VectorPair> vectorPairs;
    auto tilesAreDisjoint = [&](Operation *loop, Operation *allocation) {
      auto [it, inserted] = disjointTiles.try_emplace(loop, false);
      if (inserted)
        it->second = hasDisjointTiles(loop);
      if (it->second)
        return true;
      auto [pair, first] = vectorPairs.try_emplace(loop);
      if (first)
        pair->second = getVectorPair(dyn_cast<scf::ForOp>(loop), dominance);
      return pair->second.input == allocation ||
             pair->second.output == allocation;
    };
    m.walk([&](triton::xpu::AllocaOp allocaOp) {
      allocaMaps[allocaOp] = allocaOp;
      unsigned start = op2Line.size();
      unsigned end = 0;
      bool canReuse = true;
      // Eligibility must not depend on the candidate's position: removing a
      // pending transfer can move a cached or discrete buffer to index zero.
      auto isDiscrete = [](auto copy) {
        auto state = static_cast<OffsetState>(copy.getOffsetState());
        return state == OffsetState::DiscreteSame ||
               state == OffsetState::Discrete;
      };
      unsigned carriedStart = op2Line.size();
      unsigned extendedEnd = 0;
      SmallVector<Operation *, 4> readers;
      auto coverBackedge = [&](Operation *loop) {
        loop->walk<WalkOrder::PostOrder>([&](Operation *first) {
          carriedStart = std::min(carriedStart, op2Line.lookup(first));
          return WalkResult::interrupt();
        });
        extendedEnd = std::max(extendedEnd, op2Line.lookup(loop));
      };
      auto recordTransfer = [&](auto copy, unsigned &lastUse) {
        if (Operation *last = getTransferEnd(copy))
          lastUse = std::max(lastUse, op2Line[last]);
        else
          canReuse = false;
      };
      auto recordInput = [&](auto input) {
        if (input.getCache() || isDiscrete(input))
          canReuse = false;
        start = std::min(start, op2Line[input]);
        recordTransfer(input, extendedEnd);
        auto recordReader = [&](Value ptr, Operation *reader,
                                Operation *carried) {
          if (auto load = dyn_cast<LoadOp>(reader)) {
            if (load.getIsDiscrete())
              canReuse = false;
            end = std::max(end, op2Line[load]);
          } else if (auto copy = dyn_cast<LM2GMOp>(reader)) {
            // Alloca can eliminate a load/store pair and forward the GM2LM
            // result straight to LM2GM. Both paths read the same allocation.
            if (copy.getBufPtr() != ptr)
              return;
            recordTransfer(copy, extendedEnd);
          } else if (auto copy = dyn_cast<LM2GMMaskOp>(reader)) {
            if (copy.getBufPtr() != ptr)
              return;
            recordTransfer(copy, extendedEnd);
          }
          if (carried)
            coverBackedge(carried);
          // A DMA result aliases the destination, including any bytes
          // outside this transfer's prefix.
          readers.push_back(reader);
        };
        if (!walkInputReaders(input.getResult(), recordReader))
          canReuse = false;
      };
      for (Operation *user : allocaOp->getUsers()) {
        if (auto input = dyn_cast<GM2LMOp>(user)) {
          recordInput(input);
        } else if (auto input = dyn_cast<GM2LMMaskOp>(user)) {
          recordInput(input);
        } else if (auto load = dyn_cast<LoadOp>(user)) {
          readers.push_back(user);
          if (load.getIsDiscrete())
            canReuse = false;
          end = std::max(end, op2Line[load]);
        } else if (auto store = dyn_cast<StoreOp>(user)) {
          start = std::min(start, op2Line[store]);
          // Replacing the allocation redirects every physical write, even
          // a write after its last reader. Keep it out of the next owner's
          // interval without making write-only buffers new candidates.
          extendedEnd = std::max(extendedEnd, op2Line[store]);
        } else if (auto copy = dyn_cast<LM2GMOp>(user)) {
          if (isDiscrete(copy))
            canReuse = false;
          readers.push_back(user);
          recordTransfer(copy, end);
        } else if (auto copy = dyn_cast<LM2GMMaskOp>(user)) {
          if (isDiscrete(copy))
            canReuse = false;
          readers.push_back(user);
          recordTransfer(copy, end);
        } else {
          // An untracked use of the raw buffer may outlive every known use.
          canReuse = false;
        }
      }
      // Require a known transfer end and at least one tracked reader.
      if (canReuse && end > start) {
        // Start at the first write. A read after loop exit has no enclosing
        // loop of its own, but can still observe a value from the first trip.
        for (auto *loop = byLine[start]->getParentOp(); loop;
             loop = loop->getParentOp()) {
          auto scope = dyn_cast<LoopLikeOpInterface>(loop);
          if (!scope)
            continue;
          for (Operation *read : readers) {
            Operation *before = read;
            if (!loop->isAncestor(read)) {
              if (op2Line[read] < op2Line[loop])
                continue;
              auto forOp = dyn_cast<scf::ForOp>(loop);
              if (!forOp) {
                coverBackedge(loop);
                break;
              }
              auto trips = forOp.getStaticTripCount();
              if ((trips && trips->ule(1)) || tilesAreDisjoint(loop, allocaOp))
                continue;
              // Require a refill before every yield, using the actual
              // consumer's index and stride to determine the bytes needed.
              before = forOp.getBody()->getTerminator();
            }
            // Check each backedge: an inner invariant can shrink outside it.
            if (llvm::none_of(allocaOp->getUsers(), [&](Operation *write) {
                  return loop->isAncestor(write) &&
                         coversDirectRead(write, read, before, scope,
                                          dominance);
                })) {
              coverBackedge(loop);
              break;
            }
          }
        }
        // A value filled outside a loop can be read again on its backedge.
        // Postorder puts each loop just after its body. Extend to its exit,
        // stopping at the first loop that also contains the fill.
        start = std::min(start, carriedStart);
        end = std::max(end, extendedEnd);
        for (auto *parent = byLine[end]->getParentOp(); parent;
             parent = parent->getParentOp()) {
          if (!isa<LoopLikeOpInterface>(parent))
            continue;
          if (parent->isAncestor(byLine[start]))
            break;
          if (!tilesAreDisjoint(parent, allocaOp))
            end = op2Line.lookup(parent);
        }
        Operation *func = allocaOp->getParentOfType<triton::FuncOp>();
        Group key{func, allocaOp.getResult().getType(),
                  int64_t(allocaOp.getSize())};
        groups[key].push_back({start, end, allocaOp});
      }
    });

    // Reuse same-type, same-size buffers within each function.
    for (auto &group : groups) {
      auto &memoryBlocks = group.second;
      llvm::sort(memoryBlocks);
      // Several transfers can complete at one fence. Keep the buffer identity
      // with the interval instead of using the last-use line as a unique key.
      auto endsLater = [](const MemoryBlock &a, const MemoryBlock &b) {
        return a.end != b.end ? a.end > b.end : a.start > b.start;
      };
      std::priority_queue<MemoryBlock, std::vector<MemoryBlock>,
                          decltype(endsLater)>
          minHeap(endsLater);
      SmallVector<Operation *, 4> available;
      for (const auto &memoryBlock : memoryBlocks) {
        while (!minHeap.empty() && minHeap.top().end <= memoryBlock.start) {
          // Keep only final roots in the pool, even across multiple reuses.
          available.push_back(allocaMaps.lookup(minHeap.top().op));
          minHeap.pop();
        }
        // A free buffer defined inside a branch cannot serve users outside
        // it. Keep rejected roots available for later in-scope users.
        for (size_t i = available.size(); i > 0; --i) {
          Operation *root = available[i - 1];
          if (!llvm::all_of(memoryBlock.op->getUsers(), [&](Operation *user) {
                return dominance.properlyDominates(root->getResult(0), user);
              }))
            continue;
          allocaMaps[memoryBlock.op] = root;
          available.erase(available.begin() + i - 1);
          break;
        }
        minHeap.push(memoryBlock);
      }
    }

    // 3. Reuse Alloca
    // Replace All Uses of oriAlloca with reusedAlloca
    for (auto allocaMap : allocaMaps) {
      auto oriAlloca = cast<triton::xpu::AllocaOp>(allocaMap.first);
      auto reusedAlloca = cast<triton::xpu::AllocaOp>(allocaMap.second);
      if (oriAlloca != reusedAlloca) {
        oriAlloca.getResult().replaceAllUsesWith(reusedAlloca.getResult());
      }
    }
    // Erase Use Empty Alloca
    for (auto allocaMap : allocaMaps) {
      auto oriAlloca = allocaMap.first;
      if (oriAlloca->use_empty()) {
        oriAlloca->erase();
      }
    }
  }

  // Report-only LM accounting, third and last observation point (step 2.5).
  // This is the only one whose number is comparable to what XTDK sees: the
  // `[Alloca]` line runs before the tile decision, and the
  // `[UnrollControl][lm]` line runs before the reuse below folds aliasable
  // buffers together. Measured: tiling does not add buffers beyond the
  // pre-decision bound, it *defeats the reuse* -- once the row is split, two
  // buffers that were live on disjoint lines become live across the same loop,
  // so `lmInplace` can no longer alias them (findings.md 1.43). Never a veto:
  // no LM capacity check exists in this pipeline, and the ceiling
  // (KERNEL_STACK_SIZE, 8000 B) is enforced pipeline-level by the
  // buffer_size_limit halving in compiler.py, on a quantity that is not this
  // one.
  void reportLM(ModuleOp &m) {
    int64_t totalBytes = 0;
    int64_t inLoopBytes = 0;
    unsigned numAllocas = 0;
    m.walk([&](triton::xpu::AllocaOp allocaOp) {
      auto ty = allocaOp.getResult().getType();
      int64_t bytes =
          getTotalElemsPerThread(ty) * triton::getPointeeBitWidth(ty) / 8;
      bytes = (bytes + 63) / 64 * 64; // LM allocas are 64-byte aligned
      totalBytes += bytes;
      ++numAllocas;
      if (allocaOp->getParentOfType<scf::ForOp>())
        inLoopBytes += bytes;
    });
    llvm::errs() << "[MemoryInplace][lm] allocas=" << numAllocas
                 << " lmBytes=" << totalBytes << " inLoopBytes=" << inLoopBytes
                 << " (post-reuse, per core, 64B-aligned)\n";
  }

  void runOnOperation() override {
    ModuleOp m = getOperation();
    lmInplace(m);
    if (mlir::triton::tools::getBoolEnvXPU("TRITONXPU_LM_REPORT"))
      reportLM(m);
  }
};

} // namespace xpu
} // namespace triton
} // namespace mlir
