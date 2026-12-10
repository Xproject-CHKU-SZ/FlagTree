// Reuse a full GM packet across grid iterations. A masked or scalar fallback
// keeps its original reads and invalidates the resident packet.
static unsigned InvariantPackets = 0;
using namespace llvm::PatternMatch;

static bool addressOnly(Instruction &I) {
  // A memory operand need not carry a memory clobber. Only register-only
  // vector arithmetic is transparent when delaying a completion fence.
  if (auto *C = dyn_cast<CallInst>(&I)) {
    if (auto *A = dyn_cast<InlineAsm>(C->getCalledOperand())) {
      StringRef K = A->getConstraintString();
      if (K.contains('*') || K.contains('m') ||
          llvm::any_of(C->args(), [](Use &U) { return U->getType()->isPointerTy(); }))
        return false;
    }
  }
  return pure(&I) || isa<BranchInst, PHINode, AllocaInst>(I) ||
         named(&I, "llvm.xpu.core_id") || named(&I, "llvm.xpu.load_param");
}

// Moving a wait later must not expose a pending store to the following reads.
static bool drainedBefore(Instruction *At) {
  SmallVector<Instruction *> Work{At};
  SmallPtrSet<Instruction *, 16> Seen;
  while (!Work.empty()) {
    Instruction *I = Work.pop_back_val();
    if (!Seen.insert(I).second) continue;
    BasicBlock *BB = I->getParent();
    while ((I = I->getPrevNode())) {
      if (fence(I)) break;
      if (!addressOnly(*I)) return false;
    }
    if (!I)
      for (BasicBlock *Pred : predecessors(BB)) {
        if (!isa<BranchInst>(Pred->getTerminator())) return false;
        Work.push_back(Pred->getTerminator());
      }
  }
  return true;
}

// Meet independent GM reads at the existing completion fence in the join.
// A branch may split a whole-packet DMA into a predicated sequence of reads.
static bool joinPacketWaits(Loop *L, CallInst *Packet, BasicBlock *Join,
                            PostDominatorTree &PDT) {
  BasicBlock *Head = Packet->getParent()->getSinglePredecessor();
  if (!Head || !PDT.dominates(Join, Head)) return false;
  Instruction *FirstWait = Head->getTerminator()->getPrevNode();
  while (FirstWait && pure(FirstWait) && addressOnly(*FirstWait)) FirstWait = FirstWait->getPrevNode();
  if (!FirstWait || !fence(FirstWait)) return false;
  auto *First = dyn_cast_or_null<CallInst>(FirstWait->getPrevNode());
  if (!First || !named(First, "llvm.xpu.gm2lm_v3") || !drainedBefore(First)) return false;
  auto *Middle = &*Join->getFirstNonPHIOrDbg();
  if (!fence(Middle)) return false;
  Instruction *Last = Middle->getNextNode();
  while (Last && pure(Last) && addressOnly(*Last)) Last = Last->getNextNode();
  if (!Last || !named(Last, "llvm.xpu.gm2lm_v3") || !Last->getNextNode() ||
      !fence(Last->getNextNode())) return false;
  auto *A = local(First->getArgOperand(0));
  auto *B = local(Packet->getArgOperand(0));
  auto *C = local(cast<CallInst>(Last)->getArgOperand(0));
  if (!A || !B || !C || A == B || B == C || A == C) return false;
  SmallVector<BasicBlock *> Work(successors(Head));
  SmallPtrSet<BasicBlock *, 8> Seen;
  while (!Work.empty()) {
    BasicBlock *BB = Work.pop_back_val();
    if (BB == Join || !Seen.insert(BB).second) continue;
    if (BB == Head || !L->contains(BB)) return false;
    for (Instruction &I : *BB) {
      if (addressOnly(I)) continue;
      if (!named(&I, "llvm.xpu.gm2lm_v3") ||
          local(cast<CallInst>(I).getArgOperand(0)) != B) return false;
    }
    llvm::append_range(Work, successors(BB));
  }
  FirstWait->eraseFromParent();
  Middle->eraseFromParent();
  stats.loads += 2;
  return true;
}

// A flat KL3 store covers a tile of a projected program ID, with one
// contiguous slice per core. Bound the writes of *all* cores and programs.
// Different pointer arguments alone say nothing about aliasing.
struct GridWrite {
  Value *base;
  uint64_t tileElements, elemBytes;
  SmallVector<Value *, 2> divisors;
};

static uint64_t splitScale(Value *&V) {
  auto *Op = dyn_cast<BinaryOperator>(V);
  if (!Op) return 1;
  auto *K = dyn_cast<ConstantInt>(Op->getOperand(1));
  if (!K || K->getValue().getActiveBits() > 30) return 1;
  if (Op->getOpcode() == Instruction::Shl && K->getZExtValue() < 30) {
    V = Op->getOperand(0);
    return 1ULL << K->getZExtValue();
  }
  if (Op->getOpcode() == Instruction::Mul && !K->isZero()) {
    V = Op->getOperand(0);
    return K->getZExtValue();
  }
  return 1;
}

static std::optional<GridWrite> gridWrite(CallInst *Store, PHINode *IV,
                                          const DataLayout &DL) {
  auto *G = dyn_cast<GetElementPtrInst>(Store->getArgOperand(0));
  auto *Size = dyn_cast<ConstantInt>(Store->getArgOperand(3));
  if (!G || !isa<Argument>(G->getPointerOperand()) || G->getNumIndices() != 1 ||
      !Size || Size->isZero() || Size->getValue().getActiveBits() > 16 ||
      !match(Store->getArgOperand(2), m_Zero())) return {};
  auto TySize = DL.getTypeAllocSize(G->getSourceElementType());
  if (TySize.isScalable() || !TySize.getFixedValue() || TySize.getFixedValue() > 16) return {};
  Value *Index = G->idx_begin()->get();
  if (isa<SExtInst, ZExtInst>(Index)) Index = cast<CastInst>(Index)->getOperand(0);
  Value *X, *Y;
  if (!Index->getType()->isIntegerTy(32) || !match(Index, m_Add(m_Value(X), m_Value(Y)))) return {};
  for (unsigned Order : {0u, 1u}) {
    Value *Pid = Order ? X : Y, *Core = Order ? Y : X;
    uint64_t Tile = splitScale(Pid), Slice = splitScale(Core);
    if (!isa<CallInst>(Core) || !named(cast<CallInst>(Core), "llvm.xpu.core_id") ||
        Tile < 64 * Slice || Size->getZExtValue() > Slice * TySize.getFixedValue()) continue;
    GridWrite W{G->getPointerOperand(), Tile, TySize.getFixedValue(), {}};
    while (auto *Div = dyn_cast<BinaryOperator>(Pid)) {
      if (Div->getOpcode() != Instruction::SDiv && Div->getOpcode() != Instruction::UDiv) break;
      Value *D = Div->getOperand(1);
      if (!isa<Argument, ConstantInt>(D)) break;
      W.divisors.push_back(D);
      Pid = Div->getOperand(0);
    }
    if (Pid == IV) return W;
  }
  return {};
}

static bool privateReadBuffer(Value *V, CallInst *Full, BasicBlock *Join, BasicBlock *Slow,
                              DominatorTree &DT) {
  for (User *U : V->users()) {
    if (auto *G = dyn_cast<GetElementPtrInst>(U)) {
      if (!privateReadBuffer(G, Full, Join, Slow, DT)) return false;
    } else if (auto *R = dyn_cast<LoadInst>(U)) {
      if (R->isVolatile() || R->isAtomic() || !DT.dominates(Join, R->getParent())) return false;
    } else if (auto *C = dyn_cast<CallInst>(U)) {
      if (!named(C, "llvm.xpu.gm2lm_v3") || C->getArgOperand(0) != V ||
          (C != Full && (!DT.dominates(Slow, C->getParent()) ||
                         DT.dominates(Join, C->getParent())))) return false;
    } else return false;
  }
  return true;
}

static bool uniformGridBound(Value *V) {
  if (isa<Argument, ConstantInt>(V)) return true;
  auto *I = dyn_cast<BinaryOperator>(V);
  return I && I->getOpcode() == Instruction::Mul &&
         uniformGridBound(I->getOperand(0)) && uniformGridBound(I->getOperand(1));
}

static bool cacheInvariantPacket(Function &F, FunctionAnalysisManager &AM) {
  auto &LI = AM.getResult<LoopAnalysis>(F);
  auto &DT = AM.getResult<DominatorTreeAnalysis>(F);
  auto &PDT = AM.getResult<PostDominatorTreeAnalysis>(F);
  auto &DL = F.getParent()->getDataLayout();
  for (Loop *L : LI) {
    auto *Pre = L->getLoopPreheader(), *Latch = L->getLoopLatch(), *Header = L->getHeader();
    if (!Pre || !Latch || !Pre->getSinglePredecessor()) continue;
    auto *Enter = dyn_cast<BranchInst>(Pre->getSinglePredecessor()->getTerminator());
    auto *Back = dyn_cast<BranchInst>(Latch->getTerminator());
    if (!Enter || !Back || !Enter->isConditional() || !Back->isConditional() ||
        Enter->getSuccessor(0) != Pre || Back->getSuccessor(0) != Header) continue;
    auto *FirstTest = dyn_cast<ICmpInst>(Enter->getCondition());
    auto *NextTest = dyn_cast<ICmpInst>(Back->getCondition());
    if (!FirstTest || !NextTest || FirstTest->getPredicate() != ICmpInst::ICMP_SLT ||
        NextTest->getPredicate() != ICmpInst::ICMP_SLT) continue;
    Value *Start = FirstTest->getOperand(0), *Bound = FirstTest->getOperand(1), *Next = NextTest->getOperand(0);
    if (!Bound->getType()->isIntegerTy(32) || Bound != NextTest->getOperand(1) || !uniformGridBound(Bound)) continue;
    PHINode *IV = nullptr;
    for (auto &Phi : Header->phis())
      if (Phi.getIncomingValueForBlock(Pre) == Start && Phi.getIncomingValueForBlock(Latch) == Next) IV = &Phi;
    Value *Step;
    if (!IV || !match(Next, m_c_Add(m_Specific(IV), m_Value(Step))) ||
        !isa<CallInst>(Step) || !named(cast<CallInst>(Step), "llvm.xpu.load_param") ||
        !match(cast<CallInst>(Step)->getArgOperand(0), m_One()) ||
        !DT.dominates(cast<CallInst>(Step), Pre->getTerminator()) ||
        !isa<CallInst>(Start) || !named(cast<CallInst>(Start), "llvm.xpu.load_param") ||
        !match(cast<CallInst>(Start)->getArgOperand(0), m_Zero())) continue;
    SmallVector<GridWrite> Writes;
    SmallVector<CallInst *> Packets;
    bool Valid = true;
    for (BasicBlock *BB : L->blocks()) for (Instruction &I : *BB) {
      if (named(&I, "llvm.xpu.lm2gm_v3")) {
        auto W = gridWrite(cast<CallInst>(&I), IV, DL);
        if (W) Writes.push_back(*W); else Valid = false;
      } else if (named(&I, "llvm.xpu.gm2lm_v3")) {
        auto *C = cast<CallInst>(&I);
        if (L->isLoopInvariant(C->getArgOperand(1)) && LI.getLoopFor(BB) == L)
          Packets.push_back(C);
      } else if (auto *R = dyn_cast<LoadInst>(&I)) {
        Valid &= !R->isVolatile() && !R->isAtomic() && local(R->getPointerOperand());
      } else if (auto *S = dyn_cast<StoreInst>(&I)) {
        Valid &= !S->isVolatile() && !S->isAtomic() && local(S->getPointerOperand());
      } else if (!fence(&I) && !addressOnly(I)) Valid = false;
    }
    if (!Valid || Writes.empty()) continue;
    for (auto *C : Packets) {
      BasicBlock *Fast = C->getParent(), *Join = Fast->getSingleSuccessor();
      AllocaInst *Buf = dyn_cast<AllocaInst>(C->getArgOperand(0));
      auto *Bytes = dyn_cast<ConstantInt>(C->getArgOperand(3));
      auto *Split = dyn_cast<BranchInst>(Header->getTerminator());
      if (!Split || !Split->isConditional() || Fast->getSinglePredecessor() != Header) continue;
      auto *Slow = Split->getSuccessor(Split->getSuccessor(0) == Fast ? 1 : 0);
      if (!Bytes || Bytes->getValue().getActiveBits() > 13 || Bytes->isZero() ||
          !match(C->getArgOperand(2), m_Zero()) || !Buf || Buf->getParent() != Header ||
          !match(Buf->getArraySize(), m_One()) || Buf->getAllocationSize(DL) != Bytes->getZExtValue() ||
          !Join || Join == Header || !DT.dominates(Join, Latch) || !Fast->getSinglePredecessor() ||
          !L->contains(Join) || !PDT.dominates(Join, Header) ||
          !privateReadBuffer(Buf, C, Join, Slow, DT)) continue;
      // The fast arm can be skipped altogether on a masked iteration. Never
      // speculate its DMA in the preheader. Only a previously taken arm is ready.
      joinPacketWaits(L, C, Join, PDT);
      IRBuilder<> B(Pre->getTerminator());
      Value *Count = B.CreateZExt(Bound, B.getInt64Ty());
      Value *Safe = B.CreateICmpULE(B.CreateAdd(Count, B.CreateZExt(Step, B.getInt64Ty())), B.getInt64(INT32_MAX));
      Value *Src = B.CreatePtrToInt(C->getArgOperand(1), B.getInt64Ty());
      Value *End = B.CreateAdd(Src, B.getInt64(Bytes->getZExtValue()));
      Safe = B.CreateAnd(Safe, B.CreateICmpUGE(End, Src));
      for (const auto &W : Writes) {
        for (Value *D : W.divisors)
          Safe = B.CreateAnd(Safe, B.CreateICmpSGT(D, B.getInt32(0)));
        Value *Elements = B.CreateMul(Count, B.getInt64(W.tileElements));
        Safe = B.CreateAnd(Safe, B.CreateICmpULE(Elements, B.getInt64(INT32_MAX)));
        Value *Lo = B.CreatePtrToInt(W.base, B.getInt64Ty());
        Value *Hi = B.CreateAdd(Lo, B.CreateMul(Elements, B.getInt64(W.elemBytes)));
        Safe = B.CreateAnd(Safe, B.CreateAnd(B.CreateICmpUGE(Hi, Lo),
                      B.CreateOr(B.CreateICmpULE(Hi, Src), B.CreateICmpULE(End, Lo))));
      }
      Buf->moveBefore(Pre->getTerminator()->getIterator());
      auto *Used = PHINode::Create(B.getInt1Ty(), pred_size(Join), "dma.used.packet", &*Join->begin());
      for (BasicBlock *Pred : predecessors(Join)) Used->addIncoming(B.getInt1(Pred == Fast), Pred);
      auto *Ready = PHINode::Create(B.getInt1Ty(), 2, "dma.packet.ready", &*Header->begin());
      Ready->addIncoming(B.getFalse(), Pre);
      Ready->addIncoming(Used, Latch);
      IRBuilder<> Issue(C);
      auto *Then = SplitBlockAndInsertIfThen(Issue.CreateNot(Issue.CreateAnd(Ready, Safe)), C, false);
      C->moveBefore(Then->getIterator());
      ++InvariantPackets;
      return true;
    }
  }
  return false;
}
