#include "triton/Conversion/TritonXPUToLLVM/Passes.h"
// clang-format off
#include "mlir/Conversion/MathToLLVM/MathToLLVM.h"
#include "mlir/Conversion/ArithToLLVM/ArithToLLVM.h"
#include "mlir/Conversion/ControlFlowToLLVM/ControlFlowToLLVM.h"
// DLTI: pulled in by the `triton_xpu.raw` payload import (see Passes.td).
#include "mlir/Dialect/DLTI/DLTI.h"
#include "triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h"
#include "triton/Dialect/TritonGPU/IR/Dialect.h"
#include "PatternTritonXPUOpToLLVM.h"

// #include "triton/Conversion/TritonGPUToLLVM/TypeConverter.h"

// clang-format on

namespace mlir {
namespace triton {

#define GEN_PASS_DEF_CONVERTTRITONXPUTOLLVM
#include "triton/Conversion/TritonXPUToLLVM/LegacyLLVMHelpers.h" // LLVM22 dragon-style macros for XPU only
#include "triton/Conversion/TritonXPUToLLVM/Passes.h.inc"

} // namespace triton
} // namespace mlir

using namespace mlir;

namespace {

// TLE uses the same memdesc type for private per-core allocations. Select
// shared storage by the explicit TTG consumers of each SSA root, never by
// type alone. Index views use the existing shared-object conversion.
static LogicalResult registerSharedDescriptors(ModuleOp mod,
                                               LLVMTypeConverter &converter) {
  namespace ttg = mlir::triton::gpu;
  DenseSet<Value> shared;
  WalkResult result = mod.walk([&](ttg::LocalAllocOp op) {
    bool explicitAccess = false;
    bool otherUse = false;
    SmallVector<Value> views{op.getResult()};
    for (unsigned i = 0; i < views.size(); ++i) {
      for (Operation *user : views[i].getUsers()) {
        if (auto index = dyn_cast<ttg::MemDescIndexOp>(user)) {
          views.push_back(index.getResult());
          explicitAccess = true;
        } else if (isa<ttg::LocalStoreOp, ttg::LocalLoadOp>(user)) {
          explicitAccess = true;
        } else if (!isa<ttg::LocalDeallocOp>(user)) {
          otherUse = true;
        }
      }
    }
    if (!explicitAccess && (otherUse || !op.getSrc()))
      return WalkResult::advance();
    if (otherUse) {
      op.emitError("cannot mix XPU shared accesses and private or unknown users");
      return WalkResult::interrupt();
    }
    shared.insert(views.begin(), views.end());
    return WalkResult::advance();
  });
  if (result.wasInterrupted())
    return failure();
  if (!shared.empty()) {
    converter.addConversion(
        [shared = std::move(shared)](Value value) -> std::optional<Type> {
          if (!shared.contains(value))
            return std::nullopt;
          auto desc = cast<ttg::MemDescType>(value.getType());
          auto *ctx = desc.getContext();
          SmallVector<Type> fields{LLVM::LLVMPointerType::get(ctx, 2)};
          fields.append(desc.getRank(), IntegerType::get(ctx, 32));
          return LLVM::LLVMStructType::getLiteral(ctx, fields);
        });
  }
  return success();
}

class TritonLLVMConversionTarget : public ConversionTarget {
public:
  explicit TritonLLVMConversionTarget(MLIRContext &ctx)
      : ConversionTarget(ctx) {
    addLegalDialect<LLVM::LLVMDialect>();
    addLegalDialect<LLVM::XPU::LLVMXPUDialect>();
    addIllegalDialect<triton::TritonDialect>();
    addIllegalDialect<triton::xpu::TritonXPUDialect>();
    addIllegalDialect<triton::gpu::TritonGPUDialect>();
    addIllegalDialect<mlir::gpu::GPUDialect>();
    addLegalOp<mlir::UnrealizedConversionCastOp>();
  }
};

class TritonLLVMFunctionConversionTarget : public ConversionTarget {
public:
  explicit TritonLLVMFunctionConversionTarget(MLIRContext &ctx)
      : ConversionTarget(ctx) {
    // addLegalDialect<index::IndexDialect>(); // TODO[dyq]: necessary?
    addLegalDialect<LLVM::LLVMDialect>();
    addLegalDialect<LLVM::XPU::LLVMXPUDialect>();
    addLegalOp<mlir::UnrealizedConversionCastOp>();
  }
};

// XPU3 cannot select scalar BF16 add/min/max. Widen one operation at
// a time and round at the original BF16 boundary, including backedges.
static void legalizeBF16Reduction(Operation *func) {
  func->walk([](Operation *op) {
    // The final AS2 load feeds both the carry and the local result.
    // Keep both copies as i16 or LLVM recreates a BF16 AS2 transfer.
    if (auto store = dyn_cast<LLVM::StoreOp>(op)) {
      Value value = store.getValue();
      if (!value.getType().isBF16())
        return;
      auto shared = [](Value addr) {
        auto ptr = dyn_cast<LLVM::LLVMPointerType>(addr.getType());
        return ptr && ptr.getAddressSpace() == 2;
      };
      auto source = value.getDefiningOp<LLVM::LoadOp>();
      if (shared(store.getAddr()) || (source && shared(source.getAddr()))) {
        OpBuilder b(op);
        store.getValueMutable().assign(b.create<LLVM::BitcastOp>(
            op->getLoc(), b.getI16Type(), value));
      }
      return;
    }
    if (!isa<LLVM::FAddOp, LLVM::MaxNumOp, LLVM::MinNumOp,
             LLVM::MaximumOp, LLVM::MinimumOp>(op) ||
        !op->getResult(0).getType().isBF16())
      return;
    auto loc = op->getLoc();
    IRRewriter b(op);
    auto c = [&](int32_t value) -> Value {
      return LLVM::createConstantI32(loc, b, value);
    };
    // BF16 occupies the high half of the corresponding FP32 bit pattern.
    // Widen the high bits explicitly, including operands loaded from AS2.
    IRMapping operands;
    for (Value v : op->getOperands()) {
      Value word = b.create<LLVM::BitcastOp>(loc, b.getI16Type(), v);
      Value ext = b.create<LLVM::ZExtOp>(loc, b.getI32Type(), word);
      Value high = b.create<LLVM::ShlOp>(loc, ext, c(16));
      operands.map(v, b.create<LLVM::BitcastOp>(loc, b.getF32Type(), high));
    }
    auto *wide = b.clone(*op, operands);
    wide->getResult(0).setType(b.getF32Type());
    // A plain fptrunc lets LLVM fold the entire expression back to the
    // unsupported operation. Round to nearest, ties to even, in integer
    // space. Preserve the sign and high payload of NaNs and quiet them.
    Value bits = b.create<LLVM::BitcastOp>(loc, b.getI32Type(),
                                           wide->getResult(0));
    Value high = b.create<LLVM::LShrOp>(loc, bits, c(16));
    Value lowBit = b.create<LLVM::AndOp>(loc, high, c(1));
    Value bias = b.create<LLVM::AddOp>(loc, lowBit, c(0x7fff));
    Value biased = b.create<LLVM::AddOp>(loc, bits, bias);
    Value rounded = b.create<LLVM::LShrOp>(loc, biased, c(16));
    Value mag = b.create<LLVM::AndOp>(loc, bits, c(0x7fffffff));
    Value nan = b.create<LLVM::ICmpOp>(loc, LLVM::ICmpPredicate::ugt, mag,
                                       c(0x7f800000));
    Value quiet = b.create<LLVM::OrOp>(loc, high, c(0x40));
    Value value = b.create<LLVM::SelectOp>(loc, nan, quiet, rounded);
    Value result = b.create<LLVM::TruncOp>(loc, b.getI16Type(), value);
    b.replaceOpWithNewOp<LLVM::BitcastOp>(op, b.getBF16Type(), result);
  });
}

struct ConvertTritonXPUToLLVM
    : public triton::impl::ConvertTritonXPUToLLVMBase<ConvertTritonXPUToLLVM> {
  using ConvertTritonXPUToLLVMBase::ConvertTritonXPUToLLVMBase;

  ConvertTritonXPUToLLVM(uint32_t xpu_arch, uint32_t buffer_size,
                         bool isUseMaskZero)
      : ConvertTritonXPUToLLVMBase({xpu_arch, buffer_size, isUseMaskZero}) {}

  void runOnOperation() override {
    MLIRContext *context = &getContext();
    ModuleOp mod = getOperation();

    // XPU has no warp concept, but upstream conversion patterns
    // (e.g. for llvm.mlir.addressof / shared memory base) call
    // triton::gpu::lookupNumWarps(op), which fatal-errors when the
    // surrounding module lacks the "ttg.num-warps" attribute. Set it to 1
    // here so those patterns succeed.
    if (!mod->hasAttr(mlir::triton::gpu::AttrNumWarpsName)) {
      OpBuilder b(mod);
      mod->setAttr(mlir::triton::gpu::AttrNumWarpsName, b.getI32IntegerAttr(1));
    }

    mlir::LowerToLLVMOptions option(context);
    option.overrideIndexBitwidth(32);
    TritonXPUToLLVMTypeConverter typeConverter(context,
                                               option); // we can reuse it
    if (failed(registerSharedDescriptors(mod, typeConverter)))
      return signalPassFailure();
    TritonLLVMConversionTarget convTarget(*context);

    // Allocate shared memory and set barrier
    // TODO[dyq]: necessary to open?
    // ModuleAllocation allocation(mod);
    // ModuleMembarAnalysis membarPass(&allocation);
    // membarPass.run();

    // Lower functions
    {
      mlir::LowerToLLVMOptions option(context);
      option.overrideIndexBitwidth(32);
      TritonXPUToLLVMTypeConverter typeConverter(context, option);
      TritonLLVMFunctionConversionTarget funcTarget(*context);
      RewritePatternSet funcPatterns(context);
      // TODO[dyq]: add [nvvm.maxntid, nvvm.kernel] attr
      mlir::triton::xpu::populateFuncOpConversionPattern(
          typeConverter, funcPatterns, patternBenefitDefault);
      mlir::cf::populateControlFlowToLLVMConversionPatterns(typeConverter,
                                                            funcPatterns);
      if (failed(
              applyPartialConversion(mod, funcTarget, std::move(funcPatterns))))
        return signalPassFailure();
    }

    // LLVM_DEBUG(llvm::dbgs() << "\nAfter Lower Functions:\n" << mod << "\n");

    // Both the tiled accumulator and the inlined combine block can produce
    // scalar BF16 arithmetic. Leave normally promoted functions untouched.
    llvm::SmallSetVector<Operation *, 4> rawBF16;
    if (xpu_arch == static_cast<uint32_t>(XPUArch::XPU3)) {
      mod.walk([&](triton::xpu::ReduceOp op) {
        for (auto type : op.getInputTypes())
          if (getElementTypeOrSelf(type.getElementType()).isBF16())
            rawBF16.insert(op->getParentOfType<LLVM::LLVMFuncOp>());
      });
    }

    // initSharedMemory is run before the conversion of call and ret ops,
    // because the call op has to know the shared memory base address of
    // each function
    initSharedMemory(typeConverter);
    ModuleAxisInfoAnalysis axisInfoAnalysis(mod);
    OpBuilder::InsertPoint indexInsertPoint;

    RewritePatternSet patterns(context);
    triton::xpu::TargetInfo targetInfo(xpu_arch, buffer_size, isUseMaskZero);
    int benefit = patternBenefitPrioritizeOverLLVMConversions;
    // Make benefit for XPU specific patterns higher so they apply before common
    // patterns
    int xpuBenefit = benefit + 1;

    // TODO[dyq]: Open allToLLVMPatterns
    mlir::triton::xpu::populateConvertLayoutOpToLLVMPatterns(
        typeConverter, targetInfo, patterns, benefit);

    // TODO[dyq]: XPUSDNN-CHECK add DotOp Lowering Pattern
    // mlir::triton::xpu::populateDotOpToLLVMPatterns(typeConverter, patterns,
    //                                                benefit);
    mlir::triton::xpu::populateElementwiseOpToLLVMPatterns(
        typeConverter, patterns, axisInfoAnalysis, targetInfo, benefit);

    mlir::triton::populateElementwiseOpToLLVMPatterns(
        typeConverter, patterns, axisInfoAnalysis, targetInfo, benefit);

    mlir::triton::xpu::populateTTXPUVectorizedOpToLLVMConversionPatterns(
        typeConverter, targetInfo, patterns, benefit);

    // TODO[dyq]:
    mlir::triton::xpu::populateTTXPUUtilityOpToLLVMConversionPatterns(
        typeConverter, targetInfo, patterns, axisInfoAnalysis, benefit);

    mlir::triton::xpu::populateLoadStoreOpToLLVMPatterns(
        typeConverter, targetInfo, patterns, axisInfoAnalysis, benefit);

    mlir::triton::xpu::populateGPUToXPUConversionPatterns(
        typeConverter, patterns, targetInfo, benefit);

    mlir::triton::xpu::populateReduceOpToLLVMPatterns(typeConverter, patterns,
                                                      targetInfo, benefit);

    mlir::triton::xpu::populateScanOpToLLVMPatterns(typeConverter, patterns,
                                                    targetInfo, benefit);

    // mlir::triton::populateHistogramOpToLLVMPatterns(typeConverter, patterns,
    //                                                 targetInfo, benefit);
    mlir::triton::populatePrintOpToLLVMPattern(typeConverter, patterns,
                                               targetInfo, benefit);
    mlir::triton::xpu::populateXPUPrintOpToLLVMPattern(typeConverter, patterns,
                                                       targetInfo, benefit);
    mlir::triton::xpu::populateCallOpConversionPattern(
        typeConverter, patterns, targetInfo, xpuBenefit);
    mlir::triton::populateControlFlowOpToLLVMPattern(typeConverter, patterns,
                                                     targetInfo, benefit);
    mlir::triton::xpu::populateSPMDOpToLLVMPattern(typeConverter, patterns,
                                                   benefit);
    mlir::triton::populateSPMDOpToLLVMPattern(typeConverter, patterns,
                                              targetInfo, benefit);

    mlir::triton::xpu::populateViewOpToLLVMPatterns(typeConverter, patterns,
                                                    xpuBenefit);
    mlir::triton::populateViewOpToLLVMPatterns(typeConverter, patterns,
                                               benefit);
    mlir::triton::populateAssertOpToLLVMPattern(typeConverter, patterns,
                                                targetInfo, benefit);
    // mlir::triton::populateMemoryOpToLLVMPattern(typeConverter, targetInfo,
    //                                             patterns, benefit);
    mlir::triton::xpu::populateMakeRangeOpToLLVMPattern(
        typeConverter, targetInfo, patterns, benefit);

    // tle.raw on the cluster path: splice the payload in and call it.
    mlir::triton::xpu::populateRawOpToLLVMPatterns(typeConverter, patterns,
                                                   benefit);

    // TODO(thomas): this should probably be done in a separate step to not
    // interfere with our own lowering of arith ops. Add arith/math's patterns
    // to help convert scalar expression to LLVM.
    mlir::arith::populateArithToLLVMConversionPatterns(typeConverter, patterns);
    mlir::populateMathToLLVMConversionPatterns(typeConverter, patterns);
    mlir::cf::populateControlFlowToLLVMConversionPatterns(typeConverter,
                                                          patterns);
    if (failed(applyPartialConversion(mod, convTarget, std::move(patterns))))
      return signalPassFailure();
    for (Operation *func : rawBF16)
      legalizeBF16Reduction(func);
  }

private:
  void initSharedMemory(LLVMTypeConverter &typeConverter) {
    ModuleOp mod = getOperation();
    OpBuilder b(mod.getBodyRegion());
    auto loc = mod.getLoc();
    auto elemTy = typeConverter.convertType(b.getIntegerType(8));
    // Entries use this symbol for dynamic AS2 storage. A private function
    // receives its slice as a trailing argument, including in nested calls.
    auto arrayTy = LLVM::LLVMArrayType::get(elemTy, 0);
    b.create<LLVM::GlobalOp>(
        loc, arrayTy, /*isConstant=*/false, LLVM::Linkage::Internal,
        "global_smem", /*value=*/Attribute(), /*alignment=*/8, 2);
  }
};

} // namespace

namespace mlir {
namespace triton {

std::unique_ptr<OperationPass<ModuleOp>> createConvertTritonXPUToLLVMPass() {
  return std::make_unique<ConvertTritonXPUToLLVM>();
}

std::unique_ptr<OperationPass<ModuleOp>>
createConvertTritonXPUToLLVMPass(uint32_t xpu_arch, uint32_t buffer_size,
                                 bool isUseMaskZero) {
  return std::make_unique<ConvertTritonXPUToLLVM>(xpu_arch, buffer_size,
                                                  isUseMaskZero);
}

} // namespace triton
} // namespace mlir
