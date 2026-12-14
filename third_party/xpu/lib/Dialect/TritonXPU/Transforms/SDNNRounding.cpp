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

void roundKL3SDNNToBF16(ModuleOp module) {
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
