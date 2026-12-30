#include "PatternTritonXPUOpToLLVM.h"
#include "mlir/Conversion/FuncToLLVM/ConvertFuncToLLVM.h"
#include "triton/Conversion/TritonGPUToLLVM/Utility.h"
#include "triton/Conversion/TritonXPUToLLVM/LegacyLLVMHelpers.h" // LLVM22 dragon-style macros for XPU only

namespace {

using namespace mlir;
using namespace mlir::triton;

/// FuncOp legalization pattern that converts MemRef arguments to pointers to
/// MemRef descriptors (LLVM struct data types) containing all the MemRef type
/// information.
struct FuncOpConversion : public ConvertOpToLLVMPattern<triton::FuncOp> {
  FuncOpConversion(LLVMTypeConverter &converter, PatternBenefit benefit)
      : ConvertOpToLLVMPattern(converter, benefit) {}

  /// Only retain those attributes that are not constructed by
  /// `LLVMFuncOp::build`. If `filterArgAttrs` is set, also filter out argument
  /// attributes.
  static void filterFuncAttributes(triton::FuncOp op, bool filterArgAttrs,
                                   SmallVectorImpl<NamedAttribute> &result) {

    for (const auto &attr : op->getAttrs()) {
      if (attr.getName() == SymbolTable::getSymbolAttrName() ||
          attr.getName() == op.getFunctionTypeAttrName() ||
          attr.getName() == "std.varargs" ||
          (filterArgAttrs && attr.getName() == op.getArgAttrsAttrName()))
        continue;
      result.push_back(attr);
    }
  }

  LogicalResult
  matchAndRewrite(triton::FuncOp funcOp, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    bool kernel = LLVM::isKernel(funcOp);
    auto *ctx = funcOp.getContext();
    if (!kernel) {
      auto loc = funcOp.getLoc();
      auto shared = LLVM::LLVMPointerType::get(ctx, 2);
      auto global = LLVM::LLVMPointerType::get(ctx, 1);
      unsigned n = funcOp.getNumArguments();
      rewriter.startOpModification(funcOp);
      if (failed(funcOp.insertArguments({n, n, n}, {shared, global, global},
                                        {}, {loc, loc, loc}))) {
        rewriter.cancelOpModification(funcOp);
        return failure();
      }
      rewriter.finalizeOpModification(funcOp);
    }
    auto converted = mlir::convertFuncOpToLLVMFuncOp(
        funcOp, rewriter, *getTypeConverter());
    if (failed(converted))
      return failure();
    LLVM::LLVMFuncOp newFuncOp = *converted;
    if (kernel) {
      // Set an attribute to indicate this function is a kernel entry.
      newFuncOp->setAttr("xpu.kernel",
                         rewriter.getIntegerAttr(type::u1Ty(ctx), 1));
      newFuncOp.setLinkage(LLVM::Linkage::External);
    } else {
      // The noinline attribute will be used by the LLVM codegen to prevent
      // inlining.
      // https://github.com/llvm/llvm-project/blob/main/mlir/lib/Dialect/LLVMIR/IR/LLVMInlining.cpp#L267
      newFuncOp.setPassthroughAttr(
          ArrayAttr::get(ctx, rewriter.getStringAttr("noinline")));
      newFuncOp.setLinkage(LLVM::Linkage::Internal);
    }
    rewriter.eraseOp(funcOp);
    return success();
  }
};

// The public XPU ABI ends in grid dimensions, not scratch pointers. Device
// functions keep Triton's three trailing pointers so getStackPointer() can
// resolve nested allocations relative to the caller's assigned frame.
struct XPUCallOpConversion : public ConvertOpToLLVMPattern<triton::CallOp> {
  XPUCallOpConversion(LLVMTypeConverter &converter, const xpu::TargetInfo &target,
                      PatternBenefit benefit)
      : ConvertOpToLLVMPattern(converter, benefit), target(target) {}

  LogicalResult
  matchAndRewrite(triton::CallOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto loc = op.getLoc();
    auto caller = op->getParentOfType<LLVM::LLVMFuncOp>();
    auto callee = op->getParentOfType<ModuleOp>().lookupSymbol<LLVM::LLVMFuncOp>(
        op.getCallee());
    if (!callee || LLVM::isKernel(callee))
      return op.emitError("expected a private XPU callee");
    auto args = getTypeConverter()->promoteOperands(
        loc, op->getOperands(), adaptor.getOperands(), rewriter);
    Value frame = op->hasAttr("allocation.offset")
                      ? LLVM::getSharedMemoryBase(loc, rewriter, target, op)
                      : LLVM::getStackPointer(rewriter, caller);
    args.push_back(frame);
    if (LLVM::isKernel(caller)) {
      // No global scratch or profile buffers are part of the cluster ABI.
      auto ptr = LLVM::LLVMPointerType::get(op.getContext(), 1);
      Value unused = rewriter.create<LLVM::ZeroOp>(loc, ptr);
      args.append(2, unused);
    } else {
      unsigned n = caller.getNumArguments();
      args.push_back(caller.getArgument(n + kGlobalScratchBufferOffset));
      args.push_back(caller.getArgument(n + kProfileScratchBufferOffset));
    }
    auto call = rewriter.create<LLVM::CallOp>(loc, callee, args);
    if (op.getNumResults() < 2) {
      rewriter.replaceOp(op, call.getResults());
    } else {
      SmallVector<Value> results;
      for (unsigned i = 0; i < op.getNumResults(); ++i)
        results.push_back(rewriter.create<LLVM::ExtractValueOp>(
            loc, call->getResult(0), i));
      rewriter.replaceOp(op, results);
    }
    return success();
  }

  const xpu::TargetInfo &target;
};

} // namespace

void mlir::triton::xpu::populateFuncOpConversionPattern(
    LLVMTypeConverter &typeConverter, RewritePatternSet &patterns,
    PatternBenefit benefit) {
  patterns.add<FuncOpConversion>(typeConverter, benefit);
}

void mlir::triton::xpu::populateCallOpConversionPattern(
    LLVMTypeConverter &typeConverter, RewritePatternSet &patterns,
    const TargetInfo &targetInfo, PatternBenefit benefit) {
  patterns.add<XPUCallOpConversion>(typeConverter, targetInfo, benefit);
}
