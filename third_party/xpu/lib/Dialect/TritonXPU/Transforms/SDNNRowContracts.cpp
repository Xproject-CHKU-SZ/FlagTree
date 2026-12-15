// Reconcile compressed FP32 reductions and row-padded elementwise buffers.
// Run after SDNN bufferization and before pipeline scheduling.
#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/Func/IR/FuncOps.h"
#include "mlir/Dialect/MemRef/IR/MemRef.h"
#include "mlir/Dialect/SCF/IR/SCF.h"
#include "mlir/IR/BuiltinOps.h"
#include "mlir/IR/Verifier.h"
#include "mlir/Pass/Pass.h"
#include <map>
#include <tuple>
using namespace mlir;
namespace {
bool named(Operation *op, StringRef name) {
  return op && op->getName().getStringRef() == name;
}
bool matrix(MemRefType ty) {
  return ty && ty.getRank() == 2 && ty.hasStaticShape() &&
         ty.getDimSize(0) > 0 && ty.getDimSize(1) > 0;
}
// Recognize only direct, same-block buffer effects. Reject aliases/escapes;
// an unknown or fallback write stops the backward proof at this use.
bool uniformFilledAt(Value value, Operation *use) {
  for (Operation *u : value.getUsers())
    if (u->getBlock() != use->getBlock() ||
        (!named(u, "sdnn.ew") && !named(u, "sdnn.dma") &&
         !named(u, "sdnn.core_specialize")))
      return false;
  for (Operation *p = use->getPrevNode(); p; p = p->getPrevNode()) {
    if (!llvm::is_contained(p->getOperands(), value))
      continue;
    if (named(p, "sdnn.ew")) {
      if (p->getOperand(0) != value)
        continue;
      auto f = p->getAttrOfType<IntegerAttr>("funct");
      return f && f.getInt() == 0;
    }
    if (named(p, "sdnn.dma") && p->getOperand(1) != value)
      continue;
    return false;
  }
  return false;
}
bool onlyEarlierWritersAndView(memref::ExpandShapeOp view) {
  // A reduction immediately written out already has the expected linear
  // order. Only materialize a padded row buffer for users that need it.
  if (llvm::all_of(view.getResult().getUsers(),
                   [](Operation *user) { return named(user, "sdnn.dma"); }))
    return false;
  // Batch DS treats this singleton view as packed row-broadcast input. Its
  // consumers already materialize a full matrix; do not repack its source.
  for (Operation *user : view.getResult().getUsers()) {
    if (named(user, "sdnn.ds") && user->hasAttr("batch") &&
        (user->getOperand(0) != view.getResult() ||
         user->getBlock() != view->getBlock()))
      return false;
    // An explicit reinterpret cast retains physical strides independently of
    // its source type. Repacking that source would change the values it reads.
    if (isa<memref::ReinterpretCastOp>(user))
      return false;
  }
  Value src = view.getSrc();
  for (Operation *user : src.getUsers()) {
    if (user == view.getOperation())
      continue;
    if (user->getBlock() != view->getBlock() || !user->isBeforeInBlock(view))
      return false;
    if (named(user, "sdnn.dma") && user->getOperand(1) == src &&
        user->getOperand(0) != src)
      continue;
    if (named(user, "sdnn.ew") && user->getNumResults() == 0)
      continue;
    return false;
  }
  return true;
}

// A one-element source does not provide a full vector for the batch
// mover. Write each destination lane from the one proven source element.
static void expandScalarRows(ModuleOp module) {
  SmallVector<Operation *> moves;
  module.walk([&](Operation *op) {
    if (!named(op, "sdnn.ds") || !op->hasAttr("batch") ||
        op->getNumOperands() < 2 || op->getNumResults())
      return;
    auto in = dyn_cast<MemRefType>(op->getOperand(0).getType());
    auto out = dyn_cast<MemRefType>(op->getOperand(1).getType());
    if (!matrix(in) || !matrix(out) || in.getNumElements() != 1 ||
        !in.getElementType().isF32() ||
        out.getElementType() != in.getElementType() || out.getDimSize(0) != 1 ||
        out.getDimSize(1) < 2 ||
        (!op->getOperand(0).getDefiningOp<memref::ExpandShapeOp>() &&
         !op->getOperand(0).getDefiningOp<memref::AllocOp>()) ||
        !op->getOperand(1).getDefiningOp<memref::AllocOp>())
      return;
    for (Value mask : op->getOperands().drop_front(2)) {
      auto value = mask.getDefiningOp<arith::ConstantIndexOp>();
      if (!value || value.value() != 0)
        return;
    }
    moves.push_back(op);
  });
  for (Operation *op : moves) {
    OpBuilder b(op);
    Location loc = op->getLoc();
    auto t0 = op->getOperand(0).getType();
    auto t1 = cast<MemRefType>(op->getOperand(1).getType());
    OperationState state(loc, "sdnn.core_specialize");
    state.addOperands({op->getOperand(0), op->getOperand(1)});
    state.addAttribute("operandSegmentSizes", b.getDenseI32ArrayAttr({1, 1}));
    state.addRegion();
    Operation *body = b.create(state);
    Block *entry = b.createBlock(&body->getRegion(0), {}, {t0, t1}, {loc, loc});
    b.setInsertionPointToStart(entry);
    Value zero = arith::ConstantIndexOp::create(b, loc, 0);
    Value one = arith::ConstantIndexOp::create(b, loc, 1);
    Value count = arith::ConstantIndexOp::create(b, loc, t1.getDimSize(1));
    Value scalar = memref::LoadOp::create(b, loc, entry->getArgument(0),
                                          ValueRange{zero, zero});
    auto loop = scf::ForOp::create(b, loc, zero, count, one);
    b.setInsertionPointToStart(loop.getBody());
    memref::StoreOp::create(b, loc, scalar, entry->getArgument(1),
                            ValueRange{zero, loop.getInductionVar()});
    b.setInsertionPointAfter(loop);
    b.create(OperationState(loc, "sdnn.core_specialize_return"));
    op->erase();
  }
}

// Eliminate redundant waits while the ordering within each issuing core
// is still explicit. Never use a feedback, cached or initially seeded token
// to prove a forward dependence. The graph is confined to one basic block;
// each edge is either core order or a unique post followed by its wait.
// KL3 SDNN DMA accepts 32-bit storage but has no i64 element encoding.
// Change the storage unit of both endpoints together after scheduling, so
// byte addresses, allocation sizes, event edges and logical arithmetic stay
// intact. Little-core scalar arithmetic still consumes full 64-bit values.
bool i64Storage(Type t) {
  auto m = dyn_cast<BaseMemRefType>(t);
  return m && m.getElementType().isInteger(64);
}

LogicalResult lowerWideStorage(ModuleOp module) {
  SmallVector<Value> memrefs;
  SmallVector<Operation *> affected;
  bool needed = false;
  module.walk([&](Operation *op) {
    if (!named(op, "sdnn.dma"))
      return;
    for (auto v : op->getOperands())
      needed |= i64Storage(v.getType());
  });
  if (!needed)
    return success();
  module.walk([&](Operation *op) {
    for (Region &r : op->getRegions())
      for (Block &block : r)
        for (Value arg : block.getArguments())
          if (i64Storage(arg.getType()))
            memrefs.push_back(arg);
    for (Value v : op->getResults())
      if (i64Storage(v.getType()))
        memrefs.push_back(v);
    if (llvm::any_of(op->getOperandTypes(), i64Storage))
      affected.push_back(op);
  });
  // A converting transfer or a reshaped view cannot simply double its
  // logical length. Keep it out of the raw-word path.
  for (Operation *op : affected) {
    if (named(op, "sdnn.dma") &&
        (op->getNumOperands() < 2 || !i64Storage(op->getOperand(0).getType()) ||
         !i64Storage(op->getOperand(1).getType())))
      return op->emitError(
          "cannot reinterpret a converting i64 DMA as a bit copy");
    if (isa<memref::AtomicRMWOp, memref::GenericAtomicRMWOp>(op))
      return op->emitError("cannot split atomic i64 storage");
  }

  OpBuilder b(module.getContext());
  bool overflow = false;
  auto words = [&](int64_t n) {
    if (ShapedType::isDynamic(n))
      return n;
    if (n > INT64_MAX / 2 || n <= INT64_MIN / 2) {
      overflow = true;
      return n;
    }
    return 2 * n;
  };
  for (Value v : memrefs) {
    auto t = cast<BaseMemRefType>(v.getType());
    if (auto u = dyn_cast<UnrankedMemRefType>(t)) {
      if (!isa<BlockArgument>(v))
        return emitError(v.getLoc(), "expected unranked i64 kernel argument");
      v.setType(UnrankedMemRefType::get(b.getI32Type(), u.getMemorySpace()));
      continue;
    }
    auto m = cast<MemRefType>(t);
    SmallVector<int64_t> strides;
    int64_t offset;
    if (m.getRank() == 0 || failed(m.getStridesAndOffset(strides, offset)) ||
        strides.back() != 1)
      return emitError(
          v.getLoc(),
          "expected contiguous innermost dimension for KL3 i64 DMA");
    auto layout = m.getLayout();
    SmallVector<int64_t> shape(m.getShape());
    shape.back() = words(shape.back());
    if (!layout.isIdentity()) {
      for (int64_t &stride : llvm::drop_end(strides))
        stride = words(stride);
      layout = StridedLayoutAttr::get(b.getContext(), words(offset), strides);
    }
    v.setType(
        MemRefType::get(shape, b.getI32Type(), layout, m.getMemorySpace()));
  }
  module.walk([&](func::FuncOp f) {
    if (!f.isExternal())
      f.setType(
          b.getFunctionType(f.front().getArgumentTypes(), f.getResultTypes()));
  });
  for (Operation *op : affected) {
    b.setInsertionPoint(op);
    Location loc = op->getLoc();
    auto twice = [&](Value v) -> Value {
      return arith::AddIOp::create(b, loc, v, v);
    };
    auto scale = [&](ArrayRef<int64_t> fixed, auto range,
                     bool strides = false) {
      SmallVector<int64_t> vals(fixed);
      OperandRange original = range;
      SmallVector<Value> vars(original);
      unsigned i = 0;
      for (auto [n, v] : llvm::enumerate(vals)) {
        bool selected = (n + 1 == vals.size()) != strides;
        if (ShapedType::isDynamic(v)) {
          if (selected)
            vars[i] = twice(vars[i]);
          ++i;
        } else if (selected)
          v = words(v);
      }
      if (!vars.empty())
        range.assign(vars);
      return vals;
    };
    auto changeView = [&](auto view) {
      view.setStaticOffsets(
          scale(view.getStaticOffsets(), view.getOffsetsMutable()));
      view.setStaticSizes(scale(view.getStaticSizes(), view.getSizesMutable()));
    };
    if (auto view = dyn_cast<memref::ReinterpretCastOp>(op)) {
      changeView(view);
      view.setStaticStrides(
          scale(view.getStaticStrides(), view.getStridesMutable(), true));
      continue;
    }
    if (auto view = dyn_cast<memref::SubViewOp>(op)) {
      if (view.getSourceType().getRank() != view.getType().getRank())
        return op->emitError("rank-reducing i64 DMA view");
      changeView(view);
      continue;
    }
    if (named(op, "sdnn.dma") || named(op, "sdnn.core_specialize") ||
        isa<memref::DeallocOp>(op))
      continue;
    if (named(op, "linalg.fill")) {
      auto c = op->getOperand(0).getDefiningOp<arith::ConstantOp>();
      if (!c || !isa<IntegerAttr>(c.getValue()))
        return op->emitError("expected a constant for i64 DMA padding");
      auto bits = cast<IntegerAttr>(c.getValue()).getValue();
      if (bits.getBitWidth() != 64 || bits.trunc(32) != bits.lshr(32).trunc(32))
        return op->emitError(
            "i64 DMA padding needs matching upper and lower words");
      op->setOperand(0, arith::ConstantIntOp::create(
                            b, loc, bits.trunc(32).getSExtValue(), 32));
      for (Value arg : op->getRegion(0).front().getArguments())
        arg.setType(b.getI32Type());
      continue;
    }
    if (!isa<memref::LoadOp, memref::StoreOp>(op))
      return op->emitError("unsupported KL3 i64 DMA use");
    auto load = dyn_cast<memref::LoadOp>(op);
    auto store = dyn_cast<memref::StoreOp>(op);
    SmallVector<Value> indices(load ? load.getIndices() : store.getIndices());
    Value idx = twice(indices.back());
    Value next = arith::AddIOp::create(
        b, loc, idx, arith::ConstantIndexOp::create(b, loc, 1));
    Value shift = arith::ConstantIntOp::create(b, loc, 32, 64);
    if (load) {
      auto read = [&](Value i) -> Value {
        indices.back() = i;
        auto val = memref::LoadOp::create(b, loc, load.getMemRef(), indices);
        return arith::ExtUIOp::create(b, loc, b.getI64Type(), val);
      };
      Value lo = read(idx),
            hi = arith::ShLIOp::create(b, loc, read(next), shift);
      load.getResult().replaceAllUsesWith(arith::OrIOp::create(b, loc, lo, hi));
    } else {
      auto write = [&](Value i, Value val) {
        auto word = arith::TruncIOp::create(b, loc, b.getI32Type(), val);
        indices.back() = i;
        memref::StoreOp::create(b, loc, word, store.getMemRef(), indices);
      };
      auto v = store.getValue();
      write(idx, v);
      write(next, arith::ShRUIOp::create(b, loc, v, shift));
    }
    op->erase();
  }
  if (overflow)
    return module.emitError("i64 DMA layout exceeds index range");
  return verify(module);
}

struct SDNNEventOrder
    : PassWrapper<SDNNEventOrder, OperationPass<ModuleOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(SDNNEventOrder)
  StringRef getArgument() const final { return "tritonxpu-sdnn-event-order"; }

  void runOnOperation() final {
    if (failed(lowerWideStorage(getOperation())))
      return signalPassFailure();
    struct Pair {
      Operation *post = nullptr;
      Operation *wait = nullptr;
      bool pinned = false;
    };
    std::map<int32_t, Pair> pairs;
    llvm::SmallPtrSet<Operation *, 16> tokens;
    DenseMap<Operation *, int64_t> core;
    SmallVector<Operation *> ops;
    bool unknown = false;
    auto capture = [&](int32_t n, Operation *op, bool post) {
      auto &pair = pairs[n];
      auto &prev = post ? pair.post : pair.wait;
      if (prev)
        pair.pinned = true;
      prev = op;
    };
    getOperation().walk([&](Operation *op) {
      if (named(op, "sdnn.init")) {
        if (auto signals = op->getAttrOfType<ArrayAttr>("signal"))
          for (auto item : signals) {
            auto ids = dyn_cast<DenseI32ArrayAttr>(item);
            if (!ids) {
              unknown = true;
              return;
            }
            for (int32_t id : ids.asArrayRef())
              pairs[id].pinned = true;
          }
        else
          unknown = true;
        return;
      }
      if (auto seed = op->getAttrOfType<IntegerAttr>("init_signal"))
        pairs[seed.getInt()].pinned = true;
      auto id = op->getAttrOfType<IntegerAttr>("core_id");
      if (!id || op->getName().getDialectNamespace() != "sdnn")
        return;
      core[op] = id.getInt();
      ops.push_back(op);
      if (named(op, "sdnn.core_wait") || named(op, "sdnn.core_arrive")) {
        // Core event operations carry a scalar event, unlike the array
        // attributes on DMA, EW and transpose commands.
        IntegerAttr event;
        for (auto attr : op->getAttrs()) {
          if (attr.getName().getValue() == "core_id")
            continue;
          if (auto value = dyn_cast<IntegerAttr>(attr.getValue())) {
            if (event)
              unknown = true;
            event = value;
          }
        }
        if (!event) {
          unknown = true;
          return;
        }
        tokens.insert(op);
        capture(event.getInt(), op, named(op, "sdnn.core_arrive"));
        return;
      }
      for (StringRef key : {"signal", "wait", "signal_cached", "wait_cached"}) {
        auto ids = op->getAttrOfType<DenseI32ArrayAttr>(key);
        if (!ids)
          continue;
        for (auto n : ids.asArrayRef()) {
          if (key.ends_with("_cached"))
            pairs[n].pinned = true;
          else
            capture(n, op, key == "signal");
        }
      }
    });
    if (unknown || pairs.empty() || pairs.rbegin()->first < 64)
      return;
    struct Edge {
      Operation *next;
      int32_t id;
    };
    DenseMap<Operation *, SmallVector<Edge, 4>> successors;
    // EW fill and DMA can issue from one core, yet execute asynchronously.
    // Keep order edges within a single engine. Core event instructions
    // name the engine they synchronize. Do not bridge an unknown engine.
    auto engine = [&](Operation *op) -> StringRef {
      if (!tokens.contains(op))
        return op->getName().getStringRef();
      auto attr = op->getAttrOfType<StringAttr>("core_name");
      if (attr) {
        if (attr.getValue() == "ew")
          return "sdnn.ew";
        if (attr.getValue() == "ds")
          return "sdnn.ds";
      }
      return {};
    };
    std::map<std::tuple<Block *, int64_t, StringRef>, Operation *> last;
    for (Operation *op : ops) {
      StringRef kind = engine(op);
      if (kind.empty())
        continue;
      auto &prev = last[{op->getBlock(), core.lookup(op), kind}];
      if (prev)
        successors[prev].push_back({op, -1});
      prev = op;
    }
    for (auto &[id, p] : pairs) {
      if (id < 2 || p.pinned || !p.post || !p.wait ||
          p.post->getBlock() != p.wait->getBlock() ||
          !p.post->isBeforeInBlock(p.wait)) {
        p.pinned = true;
        continue;
      }
      successors[p.post].push_back({p.wait, id});
    }
    llvm::SmallDenseSet<int32_t, 16> drop;
    for (auto &[id, p] : pairs) {
      if (p.pinned)
        continue;
      SmallVector<Operation *> todo{p.post};
      llvm::SmallPtrSet<Operation *, 32> seen;
      while (!todo.empty()) {
        Operation *node = todo.pop_back_val();
        if (!seen.insert(node).second)
          continue;
        if (node == p.wait) {
          drop.insert(id);
          break;
        }
        for (auto e : successors[node])
          if (e.id != id && !drop.contains(e.id))
            todo.push_back(e.next);
      }
    }
    for (auto id : drop) {
      auto &p = pairs[id];
      auto remove = [&](Operation *op, StringRef key) {
        if (tokens.contains(op)) {
          op->erase();
          return;
        }
        auto ids = op->getAttrOfType<DenseI32ArrayAttr>(key);
        SmallVector<int32_t> keep;
        for (int32_t n : ids.asArrayRef())
          if (n != id)
            keep.push_back(n);
        if (keep.empty())
          op->removeAttr(key);
        else
          op->setAttr(key, DenseI32ArrayAttr::get(&getContext(), keep));
      };
      remove(p.post, "signal");
      remove(p.wait, "wait");
    }
  }
};

struct SDNNRowContracts
    : PassWrapper<SDNNRowContracts, OperationPass<ModuleOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(SDNNRowContracts)
  StringRef getArgument() const final { return "tritonxpu-sdnn-row-contracts"; }
  void getDependentDialects(DialectRegistry &registry) const final {
    registry.insert<arith::ArithDialect, memref::MemRefDialect, scf::SCFDialect,
                    func::FuncDialect>();
  }
  void runOnOperation() final {
    ModuleOp module = getOperation();
    {
      SmallVector<memref::ExpandShapeOp> views;
      module.walk([&](memref::ExpandShapeOp view) {
        auto src = view.getSrcType();
        auto dst = view.getResultType();
        // The prebuilt P800 floating point compute path is f32. A packed
        // rank-1 reduction viewed as rows needs the same 128-byte row storage
        // that Bufferize assigns to its other f32 EW matrices.
        if (src.getRank() == 1 && matrix(dst) && dst.getDimSize(0) > 1 &&
            dst.getDimSize(1) == 1 && dst.getElementType().isF32() &&
            dst.getLayout().isIdentity() && onlyEarlierWritersAndView(view))
          views.push_back(view);
      });
      for (auto view : views) {
        OpBuilder b(view);
        b.setInsertionPointAfter(view);
        auto ty = view.getResultType();
        auto map = AffineMap::get(2, 0,
                                  getAffineDimExpr(0, &getContext()) * 32 +
                                      getAffineDimExpr(1, &getContext()));
        auto padded = MemRefType::get(ty.getShape(), ty.getElementType(), map,
                                      ty.getMemorySpace());
        auto alloc = b.create<memref::AllocOp>(view.getLoc(), padded);
        alloc->setAttr("sram", b.getStringAttr("uni_sram"));
        OperationState state(view.getLoc(), "sdnn.dma");
        state.addOperands({view.getResult(), alloc.getResult()});
        state.addAttribute("direction", b.getI32IntegerAttr(0));
        Operation *copy = b.create(state);
        view.getResult().replaceAllUsesExcept(alloc.getResult(), copy);
        // Bufferization has already converted fallback bodies to scalar loads
        // and stores. Their memref arguments must track the new physical view.
        for (Operation *user : alloc->getUsers()) {
          if (!named(user, "sdnn.core_specialize") ||
              user->getNumRegions() != 1)
            continue;
          Block &block = user->getRegion(0).front();
          if (block.getNumArguments() != user->getNumOperands()) {
            user->emitError("unexpected fallback buffer contract");
            return signalPassFailure();
          }
          for (auto [arg, operand] :
               llvm::zip(block.getArguments(), user->getOperands()))
            if (operand == alloc.getResult())
              arg.setType(padded);
        }
      }
    }
    {
      module.walk([&](Operation *op) {
        if (!named(op, "sdnn.ew") || op->getNumResults() ||
            op->getNumOperands() < 3 || op->getOperand(0) != op->getOperand(1))
          return;
        auto view = op->getOperand(0).getDefiningOp<memref::ExpandShapeOp>();
        if (!view || view.getSrcType().getRank() != 1 ||
            !matrix(view.getResultType()) ||
            view.getResultType().getDimSize(1) != 1 ||
            !view.getResultType().getElementType().isF32() ||
            !view.getResultType().getLayout().isIdentity())
          return;
        auto f = op->getAttrOfType<IntegerAttr>("funct");
        if (!f || (f.getInt() != 1 && f.getInt() != 2))
          return;
        for (auto v : op->getOperands().drop_front(2))
          if (!v.getType().isF32())
            return;
        // The in-place scalar affine EW operation can address the original
        // compact 1D buffer without changing any subsequent broadcast.
        op->setOperand(0, view.getSrc());
        op->setOperand(1, view.getSrc());
      });
    }
    {
      SmallVector<Operation *> divs;
      module.walk([&](Operation *op) {
        if (!named(op, "sdnn.ew") || op->getNumOperands() != 3 ||
            op->getNumResults())
          return;
        auto funct = op->getAttrOfType<IntegerAttr>("funct");
        if (!funct || funct.getInt() != 3)
          return;
        auto dst = dyn_cast<MemRefType>(op->getOperand(0).getType());
        auto rhs = dyn_cast<MemRefType>(op->getOperand(2).getType());
        if (matrix(dst) && matrix(rhs) && dst.getDimSize(0) > 1 &&
            rhs.getDimSize(0) > 1)
          divs.push_back(op);
      });
      for (Operation *op : divs) {
        if (uniformFilledAt(op->getOperand(2), op))
          continue;
        auto dst = cast<MemRefType>(op->getOperand(0).getType());
        bool compatible = true;
        for (Value v : op->getOperands()) {
          auto t = dyn_cast<MemRefType>(v.getType());
          compatible &= matrix(t) && t.getElementType() == dst.getElementType();
          if (matrix(t))
            for (unsigned i = 0; i < 2; ++i)
              compatible &=
                  t.getDimSize(i) == 1 || t.getDimSize(i) == dst.getDimSize(i);
        }
        if (!compatible || !dst.getElementType().isF32())
          continue;
        OpBuilder b(op);
        Location loc = op->getLoc();
        Value zero = b.create<arith::ConstantIndexOp>(loc, 0);
        Value one = b.create<arith::ConstantIndexOp>(loc, 1);
        Value count = b.create<arith::ConstantIndexOp>(loc, dst.getDimSize(0));
        auto loop = b.create<scf::ForOp>(loc, zero, count, one);
        b.setInsertionPointToStart(loop.getBody());
        SmallVector<Value> operands;
        for (Value v : op->getOperands()) {
          auto t = cast<MemRefType>(v.getType());
          OpFoldResult row = t.getDimSize(0) == 1
                                 ? OpFoldResult(b.getIndexAttr(0))
                                 : OpFoldResult(loop.getInductionVar());
          auto view = b.create<memref::SubViewOp>(
              loc, v, ArrayRef<OpFoldResult>{row, b.getIndexAttr(0)},
              ArrayRef<OpFoldResult>{b.getIndexAttr(1),
                                     b.getIndexAttr(t.getDimSize(1))},
              ArrayRef<OpFoldResult>{b.getIndexAttr(1), b.getIndexAttr(1)});
          operands.push_back(view.getResult());
        }
        Operation *perRow = op->clone();
        perRow->setOperands(operands);
        b.insert(perRow);
        op->erase();
      }
    }
    // Batch DS reads one tightly packed scalar per logical row. A
    // non-inplace EW producer (e.g. scale by a reciprocal) can allocate
    // a padded output even when the initial reduction was already packed.
    // Check the actual consumer input after all layout changes.
    SmallVector<Operation *> batches;
    module.walk([&](Operation *op) {
      if (named(op, "sdnn.ds") && op->hasAttr("batch") &&
          op->getNumOperands() >= 2)
        batches.push_back(op);
    });
    for (Operation *op : batches) {
      Value input = op->getOperand(0);
      auto in = dyn_cast<MemRefType>(input.getType());
      auto out = dyn_cast<MemRefType>(op->getOperand(1).getType());
      if (!matrix(in) || !matrix(out) || in.getDimSize(1) != 1 ||
          in.getDimSize(0) < 2 || in.getDimSize(0) != out.getDimSize(0) ||
          !in.getElementType().isF32() ||
          out.getElementType() != in.getElementType() ||
          !input.getDefiningOp<memref::AllocOp>())
        continue;
      auto lanes = AffineMap::get(2, 0,
                                  getAffineDimExpr(0, &getContext()) * 32 +
                                      getAffineDimExpr(1, &getContext()));
      if (in.getLayout().getAffineMap() != lanes)
        continue;
      OpBuilder b(op);
      auto ty = MemRefType::get(in.getShape(), in.getElementType(),
                                MemRefLayoutAttrInterface{}, in.getMemorySpace());
      auto packed = memref::AllocOp::create(b, op->getLoc(), ty);
      packed->setAttr("sram", b.getStringAttr("uni_sram"));
      OperationState state(op->getLoc(), "sdnn.dma");
      state.addOperands({input, packed.getResult()});
      state.addAttribute("direction", b.getI32IntegerAttr(0));
      b.create(state);
      op->setOperand(0, packed.getResult());
    }
    expandScalarRows(module);
    if (failed(verify(module)))
      signalPassFailure();
  }
};
} // namespace
namespace mlir::triton::xpu {
std::unique_ptr<Pass> createSDNNEventOrderPass() {
  return std::make_unique<SDNNEventOrder>();
}
std::unique_ptr<Pass> createSDNNRowContractsPass() {
  return std::make_unique<SDNNRowContracts>();
}
} // namespace mlir::triton::xpu
