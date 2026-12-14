// KL3 element-wise operations whose public storage semantics must survive
// type conversion. Run on TTIR, before either vendor conversion pipeline.
#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/Math/IR/Math.h"
#include "mlir/IR/BuiltinOps.h"
#include "triton/Dialect/Triton/IR/Dialect.h"
#include "llvm/ADT/STLExtras.h"

namespace mlir::triton {
namespace {

Value flip(OpBuilder &b, Location loc, Value input) {
  auto type = cast<RankedTensorType>(input.getType());
  unsigned width = type.getElementTypeBitWidth();
  auto bits = type.clone(b.getIntegerType(width));
  auto sign = arith::ConstantOp::create(
      b, loc, DenseElementsAttr::get(bits, APInt::getSignMask(width)));
  auto word = triton::BitcastOp::create(b, loc, bits, input);
  auto value = arith::XOrIOp::create(b, loc, word, sign);
  return triton::BitcastOp::create(b, loc, type, value);
}

bool negativeConstant(Value v, bool one) {
  auto c = v.getDefiningOp<arith::ConstantOp>();
  if (!c)
    return false;
  auto attribute = dyn_cast<DenseFPElementsAttr>(c.getValue());
  if (!attribute || !attribute.isSplat())
    return false;
  auto number = attribute.getSplatValue<APFloat>();
  return one ? number.isExactlyValue(-1.)
             : number.isNegative() && number.isZero();
}

// The marker alone is insufficient after a commutative rewrite or CSE.
Value timesNegativeOne(arith::MulFOp op) {
  if (!op)
    return {};
  if (negativeConstant(op.getRhs(), true))
    return op.getLhs();
  if (negativeConstant(op.getLhs(), true))
    return op.getRhs();
  return {};
}

Value minusSource(Value value) {
  auto *op = value.getDefiningOp();
  if (!op || !op->hasAttr("flagtree.unary_minus"))
    return {};
  if (auto trunc = dyn_cast<arith::TruncFOp>(op)) {
    auto mul = trunc.getIn().getDefiningOp<arith::MulFOp>();
    auto promoted = timesNegativeOne(mul);
    if (!promoted)
      return {};
    auto ext = promoted.getDefiningOp<arith::ExtFOp>();
    if (ext && ext.getIn().getType() == value.getType())
      return ext.getIn();
    return {};
  }
  if (auto sub = dyn_cast<arith::SubFOp>(op))
    return negativeConstant(sub.getLhs(), false) ? sub.getRhs() : Value();
  if (auto mul = dyn_cast<arith::MulFOp>(op))
    return timesNegativeOne(mul);
  return {};
}

// BF16 registers widen in both KL3 pipelines. For raw load -> bitcast
// and bitcast -> store chains use a 16-bit carrier throughout, including
// all address users. Never retype an argument that also carries arithmetic.
bool rawWords(FuncOp fn) {
  if (!fn.isPublic() || !llvm::hasSingleElement(fn.getBody()))
    return false;
  SmallVector<Value> ptrs;
  SmallVector<LoadOp> loads;
  SmallVector<StoreOp> stores;
  SmallVector<Operation *> erase;
  for (auto arg : fn.getArguments()) {
    auto p = dyn_cast<PointerType>(arg.getType());
    if (p && p.getAddressSpace() == 1 && p.getPointeeType().isBF16())
      ptrs.push_back(arg);
  }
  for (size_t i = 0; i < ptrs.size(); ++i) {
    for (auto &use : ptrs[i].getUses()) {
      Operation *op = use.getOwner();
      if (use.getOperandNumber() != 0 || op->getBlock() != &fn.front())
        return false;
      if (isa<SplatOp, AddPtrOp, BroadcastOp, ExpandDimsOp>(op))
        ptrs.push_back(op->getResult(0));
      else if (auto load = dyn_cast<LoadOp>(op)) {
        if (!isa<RankedTensorType>(load.getType()))
          return false;
        if (Value other = load.getOther()) {
          auto c = other.getDefiningOp<arith::ConstantOp>();
          if (!c || !isa<DenseFPElementsAttr>(c.getValue()) ||
              !cast<DenseFPElementsAttr>(c.getValue()).isSplat())
            return false;
        }
        loads.push_back(load);
      } else if (auto store = dyn_cast<StoreOp>(op))
        stores.push_back(store);
      else
        return false;
    }
  }
  if (loads.empty() && stores.empty())
    return false;
  auto wordType = [](Type type) {
    auto t = dyn_cast<RankedTensorType>(type);
    return t && t.getElementType().isInteger(16);
  };
  for (auto store : stores) {
    Value v = store.getValue();
    if (auto bit = v.getDefiningOp<triton::BitcastOp>()) {
      if (!wordType(bit.getSrc().getType()) || !bit->hasOneUse())
        return false;
      continue;
    }
    Value src = minusSource(v);
    if (!src || !llvm::is_contained(loads, src.getDefiningOp<LoadOp>()))
      return false;
    while (v != src) {
      auto *op = v.getDefiningOp();
      if (!op || !op->hasOneUse())
        return false;
      erase.push_back(op);
      if (auto mul = dyn_cast<arith::MulFOp>(op))
        v = timesNegativeOne(mul);
      else
        v = op->getOperand(isa<arith::SubFOp>(op) ? 1 : 0);
    }
  }
  for (auto load : loads)
    for (auto *user : load->getUsers()) {
      if (llvm::is_contained(erase, user))
        continue;
      auto bit = dyn_cast<triton::BitcastOp>(user);
      if (!bit || !wordType(bit.getType()))
        return false;
    }
  OpBuilder b(fn);
  auto half = b.getF16Type();
  auto raw = PointerType::get(half, 1);
  for (Value v : ptrs) {
    if (auto t = dyn_cast<RankedTensorType>(v.getType()))
      v.setType(t.clone(raw));
    else
      v.setType(raw);
  }
  fn.setType(b.getFunctionType(llvm::to_vector(fn.front().getArgumentTypes()),
                               fn.getFunctionType().getResults()));
  for (auto store : stores) {
    auto v = store.getValue();
    if (auto bit = v.getDefiningOp<triton::BitcastOp>()) {
      v.setType(cast<RankedTensorType>(v.getType()).clone(half));
      continue;
    }
    // Save the operand before replacing the input carrier type.
    store.getValueMutable().set(minusSource(v));
  }
  for (auto *op : erase)
    op->erase();
  for (auto load : loads) {
    auto type = cast<RankedTensorType>(load.getType()).clone(half);
    if (Value other = load.getOther()) {
      b.setInsertionPoint(load);
      auto c = cast<DenseFPElementsAttr>(
          other.getDefiningOp<arith::ConstantOp>().getValue());
      APFloat bits(APFloat::IEEEhalf(),
                   c.getSplatValue<APFloat>().bitcastToAPInt());
      auto payload = arith::ConstantOp::create(
          b, load.getLoc(), DenseElementsAttr::get(type, bits));
      load.getOtherMutable().assign(payload);
    }
    load.getResult().setType(type);
  }
  for (auto store : stores) {
    if (!store.getValue().getDefiningOp<LoadOp>())
      continue;
    b.setInsertionPoint(store);
    store.getValueMutable().set(flip(b, store.getLoc(), store.getValue()));
  }
  return true;
}

bool stored(Value v) {
  if (v.use_empty())
    return false;
  for (auto *op : v.getUsers()) {
    if (isa<StoreOp>(op))
      continue;
    if (!isa<arith::TruncFOp, arith::ExtFOp>(op) || !stored(op->getResult(0)))
      return false;
  }
  return true;
}
} // namespace

// Imported TTIR may use arith.bitcast instead of tt.bitcast around IEEE
// arithmetic. Canonicalize tensors before recognizing raw BF16 word paths.
// A later rewrite would allow promotion of the BF16 argument to FP32.
static void canonicalizeTensorBitcasts(ModuleOp mod) {
  SmallVector<arith::BitcastOp> casts;
  mod.walk([&](arith::BitcastOp op) {
    auto src = dyn_cast<RankedTensorType>(op.getIn().getType());
    auto dst = dyn_cast<RankedTensorType>(op.getType());
    if (src && dst && src.getShape() == dst.getShape() &&
        src.getEncoding() == dst.getEncoding() &&
        src.getElementType().isIntOrFloat() &&
        dst.getElementType().isIntOrFloat() &&
        src.getElementTypeBitWidth() == dst.getElementTypeBitWidth())
      casts.push_back(op);
  });
  for (auto op : casts) {
    OpBuilder b(op);
    auto cast =
        triton::BitcastOp::create(b, op.getLoc(), op.getType(), op.getIn());
    cast->setAttrs(op->getAttrDictionary());
    op.getResult().replaceAllUsesWith(cast.getResult());
    op.erase();
  }
}

void preserveKL3Words(ModuleOp mod) {
  canonicalizeTensorBitcasts(mod);
  for (auto fn : mod.getOps<FuncOp>())
    rawWords(fn);
  mod.walk([&](StoreOp store) {
    auto v = store.getValue();
    auto t = dyn_cast<RankedTensorType>(v.getType());
    if (!t || (!t.getElementType().isF32() && !t.getElementType().isF16()))
      return;
    if (Value src = minusSource(v)) {
      OpBuilder b(store);
      store.getValueMutable().set(flip(b, store.getLoc(), src));
    }
  });
  mod.walk([](Operation *op) { op->removeAttr("flagtree.unary_minus"); });
}

// The vendor window option applies to natural exp only. Converting the
// argument before exponentiation lets exp2 share that same window. For an
// unrestricted stored exponential evaluate a smaller argument and square
// back; the 1024-knot table cannot directly span FP32 with sufficient accuracy.
bool normalizeKL3Exponentials(ModuleOp mod, bool broad) {
  SmallVector<Operation *> exps;
  bool allStores = true;
  mod.walk([&](Operation *op) {
    if (!isa<math::Exp2Op, math::ExpOp>(op))
      return;
    auto t = dyn_cast<RankedTensorType>(op->getResult(0).getType());
    if (!t || !t.getElementType().isF32() || !stored(op->getResult(0)))
      allStores = false;
    else
      exps.push_back(op);
  });
  if (exps.empty() || (broad && !allStores))
    return false;
  bool normalize = broad && allStores;
  for (auto *op : exps) {
    if (!normalize && !isa<math::Exp2Op>(op))
      continue;
    OpBuilder b(op);
    Location loc = op->getLoc();
    auto type = cast<RankedTensorType>(op->getResult(0).getType());
    float scale = isa<math::Exp2Op>(op) ? 0.6931471805599453f : 1.f;
    if (normalize)
      scale /= 64.f;
    auto factor = arith::ConstantOp::create(
        b, loc, DenseElementsAttr::get(type, b.getF32FloatAttr(scale)));
    Value input = arith::MulFOp::create(b, loc, op->getOperand(0), factor);
    Value y = math::ExpOp::create(b, loc, input);
    if (normalize)
      for (unsigned i = 0; i < 6; ++i)
        y = arith::MulFOp::create(b, loc, y, y);
    op->getResult(0).replaceAllUsesWith(y);
    op->erase();
  }
  return normalize;
}
} // namespace mlir::triton
