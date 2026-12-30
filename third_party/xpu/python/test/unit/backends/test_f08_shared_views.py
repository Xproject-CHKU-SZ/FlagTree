"""CPU-only XPU shared views and private TLE pointers after cluster tiling."""
import re
import tempfile

import pytest

from triton._C.libtriton import ir, passes, xpu

_IR = """
#layout = #triton_xpu.cluster<{sizePerCore = [1], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
#shared = #ttg.swizzled_shared<{vec = 1, perPhase = 1, maxPhase = 1, order = [0]}>
!tile = tensor<64xf32, #layout>
!out = tensor<64x!tt.ptr<f32>, #layout>
!ptr = tensor<64x!tt.ptr<f32, 0>, #layout>
!block = !ttg.memdesc<64xf32, #shared, #ttg.shared_memory, mutable>
!slots = !ttg.memdesc<SLOTSx64xf32, #shared, #ttg.shared_memory, mutable>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} {
  tt.func public @probe(%x: !tile, %y: !tile, %p: !out, %q: !out, %i: tensor<64xi32, #layout>) {
    %zero = arith.constant 0 : i32
    %one = arith.constant 1 : i32
    BODY
    tt.store %p, %read : !out
    tt.return
  }
}
"""


def _lower(tmp_path, body, *, slots=1, tle=False, split=False):
    src = tmp_path / "input.ttxir"
    text = _IR.replace("SLOTS", str(slots)).replace("BODY", body)
    if split:
        text = text.replace("maxPhase = 1", "maxPhase = 1, CGALayout = [[1]]")
    src.write_text(text)
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(src), ctx)
    mod.context = ctx
    assert mod.verify()
    xp = xpu.passes.ttxpuir
    pm = ir.pass_manager(ctx)
    if tle:
        xp.add_tritonxpu_tle_legalize_pass(pm)
    xp.add_allocate_xpu_shared_memory(pm)
    pm.run(mod, "allocate")
    assert mod.verify()
    path = tmp_path / "allocated.mlir"
    mod.create_location_snapshot(str(path))
    offsets = [int(n) for n in re.findall(r"allocation\.offset = (\d+)", path.read_text())]
    shared = mod.get_int_attr("ttg.shared")
    pm = ir.pass_manager(ctx)
    xp.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    passes.common.add_canonicalizer(pm)
    passes.common.add_cse(pm)
    pm.run(mod, "lower")
    assert mod.verify()
    path = tmp_path / "lowered.mlir"
    mod.create_location_snapshot(str(path))
    return shared, offsets, path.read_text()


def _parse_lowered(text):
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".mlir") as src:
        src.write(text)
        src.flush()
        mod = ir.parse_mlir_module(src.name, ctx)
    mod.context = ctx
    assert mod.verify()
    return mod


def _check_writebacks(mod, count, first_arg):
    # Use the operands of every global store, independent of volatile,
    # alignment and other assembly syntax. Ignore private TLE stores.
    args, reads, outputs = {}, [], []

    def visit(op):
        name = op.get_name()
        if name == "llvm.extractvalue":
            block = op.get_block()
            for i in range(block.get_num_arguments()):
                if op.get_operand(0).id() == block.get_argument(i).id():
                    args[op.get_result(0).id()] = i
        elif name == "llvm.load" and str(op.get_operand(0).get_type()) == "!llvm.ptr<2>":
            reads.append(op.get_result(0).id())
        elif name == "llvm.store":
            value, dst = op.get_operand(0), op.get_operand(1)
            if str(dst.get_type()) == "!llvm.ptr<1>":
                assert str(value.get_type()) == "f32" and dst.id() in args
                outputs.append((value.id(), args[dst.id()]))

    mod.walk(visit)
    assert len(reads) == count
    for i, value in enumerate(reads, first_arg):
        assert [dst for src, dst in outputs if src == value] == [i + 2]
        # A correct write can still be overwritten by an unrelated value.
        assert [src for src, dst in outputs if dst == i + 2] == [value]


def _check_accesses(text, bases, *, first_arg=0):
    # Follow typed GEPs from global_smem to the actual load/store operands.
    # Resolve the byte addresses of all 64 cores, including the slot stride.
    lanes = range(64)
    values = {v: [int(n)] * 64 for v, n in re.findall(r"(%\w+) = llvm\.mlir\.constant\((-?\d+) : i32\)", text)}
    values.update({v: lanes for v in re.findall(r"(%\w+) = llvm_xpu\.core_id", text)})
    roots = re.findall(r"(%\w+) = llvm\.mlir\.addressof @global_smem : !llvm\.ptr<2>", text)
    assert roots
    pointers = {v: [0] * 64 for v in roots}
    args = {v: int(i) for v, i in re.findall(r"(%\w+) = llvm\.extractvalue %arg(\d+)\[0\]", text)}
    events, reads = [], []
    for line in text.splitlines():
        if m := re.search(r"(%\w+) = llvm\.(add|mul) (%\w+), (%\w+) : i32", line):
            pairs = zip(values[m[3]], values[m[4]])
            values[m[1]] = [a + b if m[2] == "add" else a * b for a, b in pairs]
        elif m := re.search(r"(%\w+) = llvm\.bitcast (%\w+) : !llvm\.ptr<2> to !llvm\.ptr<2>", line):
            pointers[m[1]] = pointers[m[2]]
        elif m := re.search(
                r"(%\w+) = llvm\.getelementptr(?: inbounds)? (%\w+)\[(%\w+|-?\d+)\]"
                r" .* -> !llvm\.ptr<2>, (i8|f32)", line):
            dst, base, idx, ty = m.groups()
            assert base in pointers
            step = 1 if ty == "i8" else 4
            indices = values[idx] if idx.startswith("%") else [int(idx)] * 64
            pointers[dst] = [p + step * i for p, i in zip(pointers[base], indices)]
        elif m := re.search(r"llvm\.store (%\w+), (%\w+) : f32, !llvm\.ptr<2>", line):
            events.append(("W", args[m[1]], pointers[m[2]]))
        elif m := re.search(r"(%\w+) = llvm\.load (%\w+) : !llvm\.ptr<2> -> f32", line):
            events.append(("R", first_arg + len(reads), pointers[m[2]]))
            reads.append(m[1])
        elif "llvm_xpu.barrier" in line:
            events.append("barrier")

    # The probe maps x -> p and y -> q. When the same slot is reused, x
    # has to be read (and the read synchronized) before the write of y.
    expected = [[base + 4 * i for i in lanes] for base in bases]
    writes = [("W", i, addr) for i, addr in enumerate(expected, first_arg)]
    loads = [("R", i, addr) for i, addr in enumerate(expected, first_arg)]
    order = [writes[0], loads[0], writes[1], loads[1]] if bases == [0, 0] else writes + loads
    assert events == [item for access in order for item in (access, "barrier")]
    _check_writebacks(_parse_lowered(text), len(bases), first_arg)


def _view_body(case):
    # The last use of A is through %view. Deallocating A after B would hide
    # an analysis that stopped tracking A when the view was created.
    pair = case == "second_slot"
    read = "%read = ttg.local_load %view : !block -> !tile"
    other = "%b = ttg.memdesc_index %a[%one] : !slots -> !block" if pair else "%b = ttg.local_alloc : () -> !block"
    return f"""
    %a = ttg.local_alloc : () -> !slots
    %view = ttg.memdesc_index %a[%zero] : !slots -> !block
    ttg.local_store %x, %view : !tile -> !block
    {read if case == "early" else ""}
    {other}
    ttg.local_store %y, %b : !tile -> !block
    {read if case != "early" else ""}
    %other = ttg.local_load %b : !block -> !tile
    {"ttg.local_dealloc %a : !slots" if pair else "ttg.local_dealloc %b : !block"}
    tt.store %q, %other : !out
    """


@pytest.mark.parametrize("case", ["early", "late", "second_slot"])
def test_shared_view(tmp_path, case):
    pair = case == "second_slot"
    shared, offsets, text = _lower(tmp_path, _view_body(case), slots=2 if pair else 1)
    bases = [0, 0 if case == "early" else 256]
    assert offsets == ([0] if pair else bases)
    assert shared == bases[-1] + 256
    _check_accesses(text, bases)


def test_reject_split_shared_tile(tmp_path):
    # Two 128-byte slots cannot hold two full 64-core f32 accesses.
    with pytest.raises(RuntimeError, match="expected an unsplit XPU shared tile"):
        _lower(tmp_path, _view_body("second_slot"), slots=2, split=True)
    assert not (tmp_path / "lowered.mlir").exists()


@pytest.mark.parametrize("fault", ["order", "barrier", "base", "slot", "lane", "source", "consumer", "overwrite"])
def test_shared_view_checker(tmp_path, fault):
    # Mutate the actual lowering, without ever executing a corrupted program.
    late = fault == "slot"
    _, _, text = _lower(tmp_path, _view_body("late" if late else "early"))
    bases = [0, 256 if late else 0]
    _check_accesses(text, bases)
    if fault == "order":
        lines = text.splitlines()
        first, second = [i for i, s in enumerate(lines) if "llvm.load " in s]
        assert "llvm_xpu.barrier" in lines[first + 1]
        lines[first:second] = lines[first + 2:second] + lines[first:first + 2]
        broken = "\n".join(lines)
    elif fault == "barrier":
        broken = text.replace("llvm_xpu.barrier", "", 1)
    elif fault == "base":
        broken = text.replace("@global_smem", "@other")
    elif fault == "slot":
        broken = text.replace("[256]", "[128]")
    elif fault == "lane":
        broken = text.replace("llvm_xpu.core_id", "llvm.mlir.constant(0 : i32)")
    elif fault == "source":
        broken = text.replace("llvm.extractvalue %arg1[0]", "llvm.extractvalue %arg0[0]")
    elif fault == "overwrite":
        # Keep both correct stores, then overwrite p with the input y.
        y = re.search(r"(%\w+) = llvm\.extractvalue %arg1\[0\]", text)[1]
        p = re.search(r"(%\w+) = llvm\.extractvalue %arg2\[0\]", text)[1]
        store = re.search(rf"llvm\.store %\w+, {p} : f32, !llvm\.ptr<1>.*", text)[0]
        broken = text.replace(store, f"{store}\n    llvm.store {y}, {p} : f32, !llvm.ptr<1>")
    else:
        x, y = re.findall(r"(%\w+) = llvm\.load ", text)
        broken = text.replace(f"llvm.store {y},", f"llvm.store {x},")
    assert broken != text
    with pytest.raises(AssertionError):
        _check_accesses(broken, bases)


@pytest.mark.parametrize("arg", [2, 3])
@pytest.mark.parametrize("qualifier,attrs", [("volatile ", ""), ("", " {alignment = 4 : i64}"),
                                             ("volatile ", " {alignment = 4 : i64}")])
def test_shared_writeback_attributes(tmp_path, arg, qualifier, attrs):
    _, _, text = _lower(tmp_path, _view_body("late"))
    dst = re.search(rf"(%\w+) = llvm\.extractvalue %arg{arg}\[0\]", text)[1]
    wrong = re.search(rf"(%\w+) = llvm\.extractvalue %arg{3 - arg}\[0\]", text)[1]
    store = re.search(rf"llvm\.store (%\w+), {dst} : f32, !llvm\.ptr<1>", text)
    decorated = f"llvm.store {qualifier}{store[1]}, {dst}{attrs} : f32, !llvm.ptr<1>"
    _check_accesses(text.replace(store[0], decorated), [0, 256])
    local = f"""%one = llvm.mlir.constant(1 : i32) : i32
    %private = llvm.alloca %one x f32 : (i32) -> !llvm.ptr
    llvm.store {qualifier}{wrong}, %private{attrs} : f32, !llvm.ptr"""
    _check_accesses(text.replace(store[0], store[0] + "\n    " + local), [0, 256])
    bad = decorated.replace(store[1] + ",", wrong + ",")
    for replacement in (bad, store[0] + "\n    " + bad):
        # A parse or verifier failure must never satisfy the negative test.
        mod = _parse_lowered(text.replace(store[0], replacement))
        with pytest.raises(AssertionError):
            _check_writebacks(mod, 2, 0)


def test_shared_initializer(tmp_path):
    shared, offsets, text = _lower(
        tmp_path, """
    %a = ttg.local_alloc %x : (!tile) -> !block
    %read = ttg.local_load %a : !block -> !tile
    ttg.local_dealloc %a : !block
    """)
    assert (shared, offsets) == (256, [0])
    _check_accesses(text, [0])


def test_tle_private_pointer(tmp_path):
    # Same descriptor type, two different allocations in a single function.
    # Only the explicit TTG allocation should use global_smem.
    _, _, text = _lower(
        tmp_path, """
    %s = ttg.local_alloc %y : (!tile) -> !block
    %v = ttg.local_load %s : !block -> !tile
    tt.store %q, %v : !out
    ttg.local_dealloc %s : !block
    %a = ttg.local_alloc : () -> !block
    %ptr = "triton_xpu.tle_local_ptr"(%a, %i) : (!block, tensor<64xi32, #layout>) -> !ptr
    tt.store %ptr, %x : !ptr
    %read = tt.load %ptr : !ptr
    """, tle=True)
    _check_accesses(text, [0], first_arg=1)
    assert re.search(r"llvm\.alloca %\w+ x f32 : \(i32\) -> !llvm\.ptr\s", text)
    [dst] = re.findall(r"llvm\.store %\w+, (%\w+) : f32, !llvm\.ptr\s", text)
    assert re.findall(r"llvm\.load (%\w+) : !llvm\.ptr -> f32", text) == [dst]
    assert "llvm.addrspacecast" not in text
