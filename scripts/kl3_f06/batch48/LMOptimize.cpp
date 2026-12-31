// FlagTree XPU3. Run on the final LLVM 19 module supplied to both llc invocations.
// No program names, model identifiers or reference shapes are used here.
#include <llvm/Analysis/ValueTracking.h>
#include <llvm/AsmParser/Parser.h>
#include <llvm/IR/IRBuilder.h>
#include <llvm/IR/Module.h>
#include <llvm/IR/InstIterator.h>
#include <llvm/IR/Verifier.h>
#include <llvm/IR/ValueHandle.h>
#include <llvm/Support/KnownBits.h>
#include <llvm/Support/MemoryBuffer.h>
#include <llvm/Support/SourceMgr.h>
#include <llvm/Transforms/Utils/Local.h>
#include <algorithm>
#include <cstdint>
#include <string>
using namespace llvm;
namespace {
bool isInt(const Value *V, uint64_t n) {
  auto *K = dyn_cast<ConstantInt>(V);
  return K && K->getValue() == n;
}
bool isCall(const Instruction *I, StringRef name) {
  auto *C = dyn_cast<CallInst>(I);
  return C && C->getCalledFunction() && C->getCalledFunction()->getName()==name;
}
uint64_t bytes(AllocaInst *A, const DataLayout &DL) {
  if (!A || A->getAddressSpace()!=0 || A->isArrayAllocation() || A->isUsedWithInAlloca() ||
      A->isSwiftError() || !A->getAllocatedType()->isSized()) return 0;
  auto size = DL.getTypeAllocSize(A->getAllocatedType());
  return size.isScalable()?0:size.getFixedValue();
}
// An address must remain private to local loads/stores and the known XPU DMA
// intrinsics. E.g. do not strengthen alignment for a ptrtoint or unknown call.
bool privateLM(AllocaInst *A) {
  SmallVector<Value *> work{A};
  SmallPtrSet<Value *,32> seen;
  while (!work.empty()) {
    auto *V=work.pop_back_val();
    if (!seen.insert(V).second) continue;
    for (User *U:V->users()) {
      if (isa<GetElementPtrInst>(U)) {work.push_back(U);continue;}
      if (auto *L=dyn_cast<LoadInst>(U); L && L->isSimple()) continue;
      if (auto *S=dyn_cast<StoreInst>(U); S && S->isSimple() && S->getPointerOperand()==V && S->getValueOperand()!=V) continue;
      auto *C=dyn_cast<CallInst>(U);
      if (C && isCall(C,"llvm.xpu.gm2lm_v3") && C->arg_size()==4 && C->getArgOperand(0)==V) continue;
      if (C && isCall(C,"llvm.xpu.lm2gm_v3") && C->arg_size()==4 && C->getArgOperand(1)==V) continue;
      return false;
    }
  }
  return true;
}
// A single counted zero-fill loop followed immediately by a non-predicated,
// full-length GM->LM DMA. Keep one fence so prior traffic stays ordered.
// Reject dynamic/tail sizes, unknown effects, extra users or other CFG shapes.
bool eliminateFill(BasicBlock &B,const DataLayout &DL) {
  auto *Br=dyn_cast<BranchInst>(B.getTerminator());
  if (!Br || !Br->isConditional() || Br->getSuccessor(1)!=&B || Br->getSuccessor(0)==&B) return false;
  auto *exit=Br->getSuccessor(0);
  if (exit->getSinglePredecessor()!=&B || !exit->phis().empty()) return false;
  auto *cmp=dyn_cast<ICmpInst>(Br->getCondition());
  if (!cmp || cmp->getPredicate()!=ICmpInst::ICMP_EQ) return false;
  auto *count=dyn_cast<ConstantInt>(cmp->getOperand(1));
  auto *next=dyn_cast<BinaryOperator>(cmp->getOperand(0));
  if (!count || !count->getType()->isIntegerTy(32) || !count->getZExtValue() ||
      !next || next->getOpcode()!=Instruction::Add || !isInt(next->getOperand(1),1)) return false;
  auto *iv=dyn_cast<PHINode>(next->getOperand(0));
  if (!iv || iv->getParent()!=&B || iv->getNumIncomingValues()!=2) return false;
  int back=iv->getBasicBlockIndex(&B);
  if (back<0 || iv->getIncomingValue(back)!=next || !isInt(iv->getIncomingValue(1-back),0)) return false;
  CallInst *DMA=nullptr;
  for (Instruction &I:*exit) {
    if (isCall(&I,"llvm.xpu.gm2lm_v3")) { DMA=cast<CallInst>(&I);break; }
    if (I.mayReadOrWriteMemory() || I.mayHaveSideEffects() || isa<CallBase>(I)) return false;
  }
  if (!DMA || DMA->arg_size()!=4 || !isInt(DMA->getArgOperand(2),0) ||
      !DMA->getArgOperand(1)->getType()->isPointerTy() || DMA->getArgOperand(1)->getType()->getPointerAddressSpace()!=1) return false;
  auto *A=dyn_cast<AllocaInst>(DMA->getArgOperand(0));
  uint64_t size=bytes(A,DL);
  if (!size || size>8192 || !isInt(DMA->getArgOperand(3),size) ||
      size%count->getZExtValue() || !privateLM(A)) return false;
  uint64_t stride=size/count->getZExtValue(), covered=0;
  CallInst *fence=nullptr;
  for (Instruction &I:B) {
    if (&I==Br) continue;
    for (User *U:I.users()) if (!isa<Instruction>(U) || cast<Instruction>(U)->getParent()!=&B) return false;
    if (&I==iv || &I==cmp || &I==next || isa<GetElementPtrInst>(I) || I.getOpcode()==Instruction::Shl) continue;
    if (isCall(&I,"llvm.xpu.mfence.v2")) {
      auto *C=cast<CallInst>(&I);
      if (fence || C->arg_size()!=1 || !isInt(C->getArgOperand(0),1)) return false;
      fence=C;continue;
    }
    auto *S=dyn_cast<StoreInst>(&I);
    if (!S || fence || !S->isSimple() || !isa<Constant>(S->getValueOperand()) ||
        !cast<Constant>(S->getValueOperand())->isNullValue()) return false;
    int64_t off=0;
    auto *G=dyn_cast<GetElementPtrInst>(GetPointerBaseWithConstantOffset(S->getPointerOperand(),off,DL));
    if (!G || off!=int64_t(covered) || G->getPointerOperand()!=A || !G->getSourceElementType()->isIntegerTy(8) || G->getNumIndices()!=1) return false;
    auto *shift=dyn_cast<BinaryOperator>(G->getOperand(1));
    if (!shift || shift->getOpcode()!=Instruction::Shl || shift->getOperand(0)!=iv ||
        !isPowerOf2_64(stride) || !isInt(shift->getOperand(1),Log2_64(stride))) return false;
    auto n=DL.getTypeStoreSize(S->getValueOperand()->getType());
    if (n.isScalable()) return false;
    covered+=n.getFixedValue();
  }
  if (!fence || covered!=stride) return false;
  SmallVector<Instruction *> dead;
  for (Instruction &I:B) if (&I!=fence) dead.push_back(&I);
  BranchInst::Create(exit,&B);
  for (auto *I:dead) I->dropAllReferences();
  for (auto *I:dead) I->eraseFromParent();
  return true;
}

// Collapse a complete lane-ordered chain to a single naturally aligned vector
// load. Read exactly the original addresses in the same local memory epoch.
bool pack(InsertElementInst *last,const DataLayout &DL) {
  auto *ty=dyn_cast<FixedVectorType>(last->getType());
  if (!ty || !ty->getElementType()->isFloatTy() || DL.getTypeStoreSize(ty)!=64 ||
      !isInt(last->getOperand(2),ty->getNumElements()-1) || last->use_empty()) return false;
  SmallVector<LoadInst *> lanes(ty->getNumElements());
  auto *cur=last;
  for (int j=lanes.size()-1;j>=0;--j) {
    if (!cur || cur->getParent()!=last->getParent() || !isInt(cur->getOperand(2),j) ||
        (cur!=last && !cur->hasOneUse())) return false;
    auto *L=dyn_cast<LoadInst>(cur->getOperand(1));
    if (!L || !L->isSimple() || !L->hasOneUse() || L->getParent()!=last->getParent() ||
        L->getPointerAddressSpace()!=0 || L->hasMetadataOtherThanDebugLoc()) return false;
    if (!j && !isa<Constant>(cur->getOperand(0))) return false;
    lanes[j]=L;
    cur=dyn_cast<InsertElementInst>(cur->getOperand(0));
  }
  int64_t base=0;
  auto *first=lanes.front();
  Value *origin=GetPointerBaseWithConstantOffset(first->getPointerOperand(),base,DL);
  if (base<0 || base%64) return false;
  Value *root=origin;
  if (auto *G=dyn_cast<GetElementPtrInst>(origin)) {
    if (G->getNumIndices()!=1 || !G->getSourceElementType()->isFloatTy()) return false;
    auto *idx=G->getOperand(1);
    if (!idx->getType()->isIntegerTy(32) || computeKnownBits(idx,DL).countMinTrailingZeros()<4) return false;
    root=G->getPointerOperand();
  }
  auto *A=dyn_cast<AllocaInst>(root);
  uint64_t size=bytes(A,DL);
  if (size<64 || size>8192 || size%64 || uint64_t(base)>size-64 || !privateLM(A)) return false;
  for (size_t j=0;j<lanes.size();j++) {
    int64_t off=0;
    if (GetPointerBaseWithConstantOffset(lanes[j]->getPointerOperand(),off,DL)!=origin ||
        off!=base+int64_t(4*j) || (j && !lanes[j-1]->comesBefore(lanes[j]))) return false;
  }
  for (Instruction *I=first; I!=lanes.back(); I=I->getNextNode())
    if (I->mayWriteToMemory() || isa<CallBase>(I) || I->mayHaveSideEffects()) return false;
  A->setAlignment(std::max(A->getAlign(),Align(64)));
  IRBuilder<> builder(first);
  auto *wide=builder.CreateAlignedLoad(ty,first->getPointerOperand(),Align(64),"lm.packed");
  wide->setDebugLoc(first->getDebugLoc());
  last->replaceAllUsesWith(wide);
  RecursivelyDeleteTriviallyDeadInstructions(last);
  return true;
}
} // namespace
int main(int argc,char **argv) {
  if (argc!=2) return 2;
  StringRef mode(argv[1]);
  if (mode!="clear" && mode!="pack" && mode!="both") return 2;
  auto buf=MemoryBuffer::getSTDIN();
  if (!buf) return 3;
  LLVMContext ctx;
  SMDiagnostic error;
  auto M=parseAssembly((*buf)->getMemBufferRef(),error,ctx);
  if (!M) {error.print("lm-opt",errs());return 4;}
  if (M->getTargetTriple()!="xpu3-baidu-none-gnu" || verifyModule(*M,&errs())) return 5;
  unsigned cleared=0,packed=0;
  const auto &DL=M->getDataLayout();
  for (Function &F:*M) {
    if (F.isDeclaration()) continue;
    if (mode!="pack") for (BasicBlock &B:F) cleared+=eliminateFill(B,DL);
    if (mode!="clear") {
      SmallVector<WeakTrackingVH> ends;
      for (Instruction &I:instructions(F)) if (auto *P=dyn_cast<InsertElementInst>(&I))
        if (auto *T=dyn_cast<FixedVectorType>(P->getType());T && isInt(P->getOperand(2),T->getNumElements()-1)) ends.push_back(P);
      for (auto V:ends) if (auto *P=dyn_cast_or_null<InsertElementInst>(V)) packed+=pack(P,DL);
    }
  }
  if (verifyModule(*M,&errs())) return 6;
  errs()<<cleared<<" "<<packed<<"\n";
  if (cleared || packed) M->print(outs(),nullptr);
  return 0;
}

