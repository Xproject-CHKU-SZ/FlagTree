// KL3 SDNN DMA drops the low 16 bits on an f32 -> bf16 transfer.
#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/Math/IR/Math.h"
#include "mlir/IR/BuiltinOps.h"
#include "mlir/IR/IRMapping.h"
#include "triton/Dialect/Triton/IR/Dialect.h"

namespace mlir::triton {

// A BF16 load shared between a wide accumulator and a BF16 binary
// expression is promoted by the KL3 converter. Its binary result can retain
// the old type. Make the promotion explicit and keep the original rounding
// point before any FP32 consumer (including the sum of squares).
static void normalizeSharedBF16(ModuleOp module) {
  SmallVector<Operation *> ops;
  module.walk([&](Operation *op) {
    if (!isa<arith::MulFOp, arith::AddFOp, arith::SubFOp>(op))
      return;
    auto ty = dyn_cast<RankedTensorType>(op->getResult(0).getType());
    if (!ty || !ty.getElementType().isBF16())
      return;
    bool shared = llvm::any_of(op->getOperands(), [](Value input) {
      return input.getDefiningOp<LoadOp>() &&
             llvm::any_of(input.getUsers(), [](Operation *user) {
               return isa<arith::ExtFOp>(user);
             });
    });
    if (shared)
      ops.push_back(op);
  });
  for (Operation *op : ops) {
    OpBuilder b(op);
    Location loc = op->getLoc();
    auto ty = cast<RankedTensorType>(op->getResult(0).getType());
    auto wide = ty.clone(b.getF32Type());
    IRMapping map;
    for (Value input : op->getOperands())
      if (!map.contains(input))
        map.map(input, arith::ExtFOp::create(b, loc, wide, input));
    Operation *math = b.clone(*op, map);
    math->getResult(0).setType(wide);
    Value rounded = arith::TruncFOp::create(b, loc, ty, math->getResult(0));
    op->getResult(0).replaceAllUsesWith(rounded);
    op->erase();
  }
}

// The KL3 SDNN select combiner cannot swap a literal true branch once
// a row guard has become a scalar EW op. Normalize the guard before lowering.
// Invert the ordered/unordered bit as well, so NaNs select the same arm.
static void canonicalizeRowGuards(ModuleOp module) {
  module.walk([&](arith::SelectOp op) {
    auto cmp = op.getCondition().getDefiningOp<arith::CmpFOp>();
    auto type = dyn_cast<RankedTensorType>(op.getType());
    if (!cmp || !type || !type.hasStaticShape() || type.getNumElements() != 1 ||
        !type.getElementType().isIntOrFloat() ||
        !op.getTrueValue().getDefiningOp<arith::ConstantOp>() ||
        (op.getFalseValue() != cmp.getLhs() &&
         op.getFalseValue() != cmp.getRhs()))
      return;
    using P = arith::CmpFPredicate;
    P inverse;
    switch (cmp.getPredicate()) {
    case P::OEQ:
      inverse = P::UNE;
      break;
    case P::OGT:
      inverse = P::ULE;
      break;
    case P::OGE:
      inverse = P::ULT;
      break;
    case P::OLT:
      inverse = P::UGE;
      break;
    case P::OLE:
      inverse = P::UGT;
      break;
    case P::ONE:
      inverse = P::UEQ;
      break;
    case P::ORD:
      inverse = P::UNO;
      break;
    case P::UEQ:
      inverse = P::ONE;
      break;
    case P::UGT:
      inverse = P::OLE;
      break;
    case P::UGE:
      inverse = P::OLT;
      break;
    case P::ULT:
      inverse = P::OGE;
      break;
    case P::ULE:
      inverse = P::OGT;
      break;
    case P::UNE:
      inverse = P::OEQ;
      break;
    case P::UNO:
      inverse = P::ORD;
      break;
    default:
      return;
    }
    OpBuilder b(op);
    auto test = cast<arith::CmpFOp>(b.clone(*cmp.getOperation()));
    test.setPredicate(inverse);
    Value a = op.getTrueValue(), bVal = op.getFalseValue();
    op.setOperand(0, test.getResult());
    op.setOperand(1, bVal);
    op.setOperand(2, a);
    if (cmp->use_empty())
      cmp.erase();
  });
}

// Keep a broadcast row scale on the same SDNN scalar fallback as sqrt.
// The KL3 math path can consume the wrong lanes for a transposed row.
static void normalizeRowRsqrt(ModuleOp module) {
  SmallVector<math::RsqrtOp> ops;
  module.walk([&](math::RsqrtOp op) {
    auto t = dyn_cast<RankedTensorType>(op.getType());
    if (!t || !t.hasStaticShape() || t.getRank() != 2 ||
        t.getDimSize(1) != 1 || !t.getElementType().isF32() ||
        !op->hasOneUse() ||
        !isa<mlir::triton::BroadcastOp>(*op->getUsers().begin()))
      return;
    ops.push_back(op);
  });
  for (auto op : ops) {
    OpBuilder b(op);
    auto t = cast<RankedTensorType>(op.getType());
    auto loc = op.getLoc();
    auto one = arith::ConstantOp::create(
        b, loc, t, DenseElementsAttr::get(t, b.getF32FloatAttr(1.0)));
    auto root = math::SqrtOp::create(b, loc, op.getOperand());
    auto scale = arith::DivFOp::create(b, loc, one, root);
    op.replaceAllUsesWith(scale.getResult());
    op.erase();
  }
}

// Match the point-sample form of a masked Welford combine. In particular,
// do not change reductions merging arbitrary moments or non-unit weights.
namespace {
bool isFloatConstant(Value value, double expected) {
  auto op = value.getDefiningOp<arith::ConstantOp>();
  if (!op)
    return false;
  if (auto fp = dyn_cast<FloatAttr>(op.getValue()))
    return fp.getValueAsDouble() == expected;
  auto dense = dyn_cast<DenseFPElementsAttr>(op.getValue());
  return dense && dense.isSplat() &&
         dense.getSplatValue<APFloat>().convertToDouble() == expected;
}
bool isPointCombine(ReduceOp reduce) {
  if (reduce.getNumOperands() != 3 || reduce.getAxis() != 1)
    return false;
  auto ty = dyn_cast<RankedTensorType>(reduce.getOperand(0).getType());
  if (!ty || ty.getRank() != 2 || !ty.hasStaticShape() ||
      ty.getDimSize(0) < 1 || ty.getDimSize(1) < 2 ||
      ty.getDimSize(1) > (1 << 24) || !ty.getElementType().isF32() ||
      ty.getEncoding() || reduce.getOperand(1).getType() != ty ||
      reduce.getOperand(2).getType() != ty ||
      !isFloatConstant(reduce.getOperand(1), 0))
    return false;
  auto x = reduce.getOperand(0).getDefiningOp<arith::SelectOp>();
  auto w = reduce.getOperand(2).getDefiningOp<arith::SelectOp>();
  if (!x || !w || x.getCondition() != w.getCondition() ||
      !isFloatConstant(x.getFalseValue(), 0) ||
      !isFloatConstant(w.getTrueValue(), 1) ||
      !isFloatConstant(w.getFalseValue(), 0))
    return false;
  Block &block = reduce.getCombineOp().front();
  if (block.getNumArguments() != 6 || block.getOperations().size() != 13)
    return false;
  auto it = block.begin();
  auto next = [&](StringRef name, Value a, Value b) -> Value {
    Operation *op = &*it++;
    if (op->getName().getStringRef() != name || !a || !b ||
        op->getOperand(0) != a || op->getOperand(1) != b)
      return {};
    return op->getResult(0);
  };
  auto args = block.getArguments();
  Value d = next(arith::SubFOp::getOperationName(), args[3], args[0]);
  Value n = next(arith::AddFOp::getOperationName(), args[2], args[5]);
  auto cmp = dyn_cast<arith::CmpFOp>(&*it++);
  if (!d || !n || !cmp || cmp.getPredicate() != arith::CmpFPredicate::OEQ ||
      cmp.getLhs() != n || !isFloatConstant(cmp.getRhs(), 0))
    return false;
  Value r = next(arith::DivFOp::getOperationName(), args[5], n);
  auto select = dyn_cast<arith::SelectOp>(&*it++);
  if (!select || select.getCondition() != cmp.getResult() ||
      !isFloatConstant(select.getTrueValue(), 0) || select.getFalseValue() != r)
    return false;
  auto mul = [&](Value a, Value b) {
    return next(arith::MulFOp::getOperationName(), a, b);
  };
  auto add = [&](Value a, Value b) {
    return next(arith::AddFOp::getOperationName(), a, b);
  };
  Value ratio = select.getResult();
  Value mean = add(args[0], mul(d, ratio));
  Value m2 = add(args[1], args[4]);
  Value delta = mul(mul(mul(d, d), args[2]), ratio);
  m2 = add(m2, delta);
  auto ret = dyn_cast<ReduceReturnOp>(&*it);
  return ret && mean && m2 && ret->getNumOperands() == 3 &&
         ret->getOperand(0) == mean && ret->getOperand(1) == m2 &&
         ret->getOperand(2) == n;
}
} // namespace

// A zero in a masked lane is observable when a consumer changes its
// layout or reads it under another predicate. Prove the whole use chain
// before forwarding the centered value produced by the reduction.
static bool onlyStoredUnder(Value value, Value mask) {
  if (!value.hasOneUse())
    return false;
  Operation *user = *value.getUsers().begin();
  if (auto st = dyn_cast<StoreOp>(user))
    return st.getValue() == value && st.getMask() == mask;
  if (!isa<arith::MulFOp, arith::AddFOp, arith::SubFOp, arith::DivFOp,
           arith::TruncFOp, arith::ExtFOp>(user))
    return false;
  return onlyStoredUnder(user->getResult(0), mask);
}

// SDNN only implements scalar reductions. Keep the mask at both reductions,
// clamp only the empty divisor and return its true (zero) count to consumers.
static void lowerRowMoments(ModuleOp module) {
  SmallVector<ReduceOp> work;
  module.walk([&](ReduceOp op) {
    if (isPointCombine(op))
      work.push_back(op);
  });
  for (ReduceOp op : work) {
    OpBuilder b(op);
    auto loc = op.getLoc();
    auto sum = [&](Value x) -> Value {
      auto reduce = ReduceOp::create(b, loc, ValueRange{x}, 1);
      OpBuilder::InsertionGuard guard(b);
      auto *block = b.createBlock(&reduce.getCombineOp(), {},
                                  {b.getF32Type(), b.getF32Type()}, {loc, loc});
      auto added = arith::AddFOp::create(b, loc, block->getArgument(0),
                                         block->getArgument(1));
      ReduceReturnOp::create(b, loc, ValueRange{added.getResult()});
      return reduce->getResult(0);
    };
    auto row = [&](Value v) -> Value {
      return ExpandDimsOp::create(b, loc, v, 1);
    };
    Value x = op.getOperand(0);
    auto ty = cast<RankedTensorType>(x.getType());
    // Scale by a power of two before the first sum. The naive unscaled
    // mean overflows even on rows of identical finite high-exponent values.
    double scale = 1;
    for (int64_t n = 1; n < ty.getDimSize(1); n *= 2)
      scale *= 0.5;
    auto splat = [&](RankedTensorType t, double value) -> Value {
      return arith::ConstantOp::create(
          b, loc, DenseElementsAttr::get(t, b.getF32FloatAttr(value)));
    };
    Value total = sum(arith::MulFOp::create(b, loc, x, splat(ty, scale)));
    // A mask used only by a column reduction can be selected in the
    // transposed layout while its row/column limits are still logical.
    // Keep it in the same elementwise path as the samples before reducing.
    // All entries are zero or one. A power of two is exact through the
    // entire sum (the bound above limits it to 2^24 unit samples).
    Value weights =
        arith::MulFOp::create(b, loc, op.getOperand(2), splat(ty, scale));
    auto rowType = cast<RankedTensorType>(total.getType());
    Value count =
        arith::MulFOp::create(b, loc, sum(weights), splat(rowType, 1. / scale));
    Value denom = arith::MaxNumFOp::create(b, loc, count, splat(rowType, 1));
    Value scaled = arith::MulFOp::create(b, loc, denom, splat(rowType, scale));
    Value initial = arith::DivFOp::create(b, loc, total, scaled);
    auto values = x.getDefiningOp<arith::SelectOp>();
    Value mask = values.getCondition();
    auto broadcast = [&](Value v) -> Value {
      return BroadcastOp::create(b, loc, ty, row(v));
    };
    auto sub = [&](Value tensor, Value offset) -> Value {
      Value delta = arith::SubFOp::create(b, loc, tensor, broadcast(offset));
      return arith::SelectOp::create(b, loc, mask, delta, op.getOperand(1));
    };
    Value shifted = sub(x, initial);
    Value correction = arith::DivFOp::create(b, loc, sum(shifted), denom);
    Value d = sub(shifted, correction);
    Value m2 = sum(arith::MulFOp::create(b, loc, d, d));
    // Reuse a compensated deviation only for the identical sample under
    // the same mask. Unmasked consumers must retain their original lanes.
    SmallVector<arith::SubFOp> users;
    for (auto expand : op->getResult(0).getUsers())
      if (isa<ExpandDimsOp>(expand))
        for (auto bc : expand->getResult(0).getUsers())
          if (isa<BroadcastOp>(bc) && bc->getResult(0).getType() == ty)
            for (auto consumer : bc->getResult(0).getUsers())
              if (auto s = dyn_cast<arith::SubFOp>(consumer))
                if (s.getRhs() == bc->getResult(0) &&
                    (s.getLhs() == x || s.getLhs() == values.getTrueValue()) &&
                    cast<ExpandDimsOp>(expand).getAxis() == 1)
                  users.push_back(s);
    for (auto s : users) {
      // Keep the output subtraction independent of the masked sum.
      // SDNN may otherwise update that source in place before reducing.
      Value source = s.getLhs();
      if (source == x && onlyStoredUnder(s.getResult(), mask))
        source = values.getTrueValue();
      Value shifted =
          arith::SubFOp::create(b, loc, source, broadcast(initial));
      Value delta =
          arith::SubFOp::create(b, loc, shifted, broadcast(correction));
      s.getResult().replaceAllUsesWith(delta);
      s.erase();
    }
    Value mean = arith::AddFOp::create(b, loc, initial, correction);
    op->replaceAllUsesWith(ValueRange{mean, m2, count});
    op.erase();
  }
}

void roundKL3SDNNToBF16(ModuleOp module) {
  lowerRowMoments(module);
  normalizeRowRsqrt(module);
  canonicalizeRowGuards(module);
  normalizeSharedBF16(module);
  module.walk([&](arith::TruncFOp trunc) {
    auto type = dyn_cast<RankedTensorType>(trunc.getIn().getType());
    if (!type || !type.getElementType().isF32() ||
        !cast<RankedTensorType>(trunc.getType()).getElementType().isBF16() ||
        (trunc.getRoundingmode() &&
         *trunc.getRoundingmode() != arith::RoundingMode::to_nearest_even))
      return;
    OpBuilder b(trunc);
    Location loc = trunc.getLoc();
    auto i32 = type.clone(b.getI32Type());
    auto constant = [&](uint32_t value) -> Value {
      return arith::ConstantOp::create(
          b, loc, DenseElementsAttr::get(i32, b.getI32IntegerAttr(value)));
    };
    Value bits = triton::BitcastOp::create(b, loc, i32, trunc.getIn());
    Value high = arith::ShRSIOp::create(b, loc, bits, constant(16));
    Value tie = arith::AndIOp::create(b, loc, high, constant(1));
    Value bias = arith::AddIOp::create(b, loc, tie, constant(0x7fff));
    Value rounded = arith::AddIOp::create(b, loc, bits, bias);
    // abs(bits) + 0x7fffff has bit 31 set exactly for NaNs. Keep their
    // payload and set the quiet bit instead of rounding to infinity or zero.
    Value abs = arith::AndIOp::create(b, loc, bits, constant(0x7fffffff));
    Value flags = arith::AddIOp::create(b, loc, abs, constant(0x007fffff));
    Value nan = arith::ShRSIOp::create(b, loc, flags, constant(31));
    Value quiet = arith::OrIOp::create(b, loc, bits, constant(0x00400000));
    Value diff = arith::XOrIOp::create(b, loc, quiet, rounded);
    Value mask = arith::AndIOp::create(b, loc, diff, nan);
    Value result = arith::XOrIOp::create(b, loc, rounded, mask);
    // Present an exact BF16 value to any consumer of this conversion, even
    // if the backend later eliminates an adjoining extension.
    Value exact = arith::AndIOp::create(b, loc, result, constant(0xffff0000));
    trunc->setOperand(0, triton::BitcastOp::create(b, loc, type, exact));
  });
}
} // namespace mlir::triton
