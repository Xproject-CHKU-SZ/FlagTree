"""CPU-only XPU Reduce and Scan scratch tests. No device or launcher required."""
import re

import pytest

from triton._C.libtriton import ir, passes, xpu


# Two reductions from the Softmax TTIR after XPU legalization and vectorization.
_IR = """
#layout = #triton_xpu.cluster<{sizePerCore = [1], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
!tile = tensor<64xvector<16xf32>, #layout>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} {
  tt.func public @two_reductions(%x: !tile, %y: !tile, %i: i32) {
    %zero = arith.constant 0 : i32
    %bound = arith.constant 260 : i32
    %ok = arith.cmpi slt, %i, %bound : i32
    %idx = arith.select %ok, %i, %zero : i32
    %max = "triton_xpu.reduce"(%x, %idx) <{axis = 0 : i32, loopNum = 2 : i32}> ({
    ^bb0(%a: vector<16xf32>, %b: vector<16xf32>):
      %m = arith.maxnumf %a, %b : vector<16xf32>
      triton_xpu.reduce.return %m : vector<16xf32>
    }) : (!tile, i32) -> f32
    %sum = "triton_xpu.reduce"(%y, %idx) <{axis = 0 : i32, loopNum = 2 : i32}> ({
    ^bb0(%a: vector<16xf32>, %b: vector<16xf32>):
      %s = arith.addf %a, %b : vector<16xf32>
      triton_xpu.reduce.return %s : vector<16xf32>
    }) : (!tile, i32) -> f32
    tt.return
  }
}
"""


def _scratch_indices(mod, *, core_stores=False):
    # CSE gives equal integer constants a common SSA value. Compare values
    # within this module only, even on builds without textual IR printing.
    roots, geps = set(), {}
    core_ids, stores = set(), []

    def visit(op):
        if op.get_name() == "llvm.mlir.addressof" and op.get_flat_symbol_ref_attr("global_name") == "global_smem":
            roots.add(op.get_result(0).id())
        elif op.get_name() == "llvm.getelementptr" and op.get_num_operands() == 2:
            geps[op.get_result(0).id()] = (op.get_operand(0).id(), op.get_operand(1).id())
        elif op.get_name() == "llvm_xpu.core_id":
            core_ids.add(op.get_result(0).id())
        elif op.get_name() == "llvm.store":
            stores.append(op.get_operand(1).id())

    mod.walk(visit)
    scratch = {p: idx for p, (base, idx) in geps.items() if base in geps and geps[base][0] in roots}
    if core_stores:
        # CSE can merge equal pointers. Keep the order and multiplicity
        # of the per-core stores to scratch[core_id].
        addresses = (geps[ptr] for ptr in stores if ptr in geps)
        return [(geps[geps[base][0]][1], scratch[base]) for base, idx in addresses
                if base in scratch and idx in core_ids]
    return set(scratch.values())


def _known_indices(mod):
    # The select keeps both constants observable without printing IR.
    # Compare GEP indices with the reference path, not byte addresses.
    comparisons, selects = {}, []

    def visit(op):
        if op.get_name() == "llvm.icmp":
            comparisons[op.get_result(0).id()] = (op.get_operand(0).id(), op.get_operand(1).id())
        elif op.get_name() == "llvm.select":
            selects.append(tuple(op.get_operand(i).id() for i in range(3)))

    mod.walk(visit)
    # Scan also emits selects for carry values. Only match the fixture's
    # select(cmp(i, bound), i, zero) by following its shared operand.
    [(zero, bound)] = [(z, comparisons[c][1]) for c, i, z in selects if c in comparisons and comparisons[c][0] == i]
    assert zero != bound
    return zero, bound


def _allocated_module(tmp_path, text, *, flatten=False):
    path = tmp_path / "sizes.ttxir"
    path.write_text(text)
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    assert mod.verify()
    pm = ir.pass_manager(ctx)
    if flatten:
        passes.convert.add_scf_to_cf(pm)
    xpu.passes.ttxpuir.add_allocate_xpu_shared_memory(pm)
    pm.run(mod, "test-allocation-scope")
    assert mod.verify()
    return mod


def _allocated_bytes(tmp_path, text):
    return _allocated_module(tmp_path, text).get_int_attr("ttg.shared")


def _snapshot(mod, path):
    mod.create_location_snapshot(str(path))
    return path.read_text()


def _half_input(text, arg):
    # Retype one independent input and its combine region together.
    tile, = [line for line in text.splitlines() if line.startswith("!tile =")]
    half = tile.replace("!tile", "!half").replace("f32", "f16")
    text = text.replace(tile, tile + "\n" + half).replace(f"{arg}: !tile", f"{arg}: !half")
    start = text.index(f'"({arg},')
    end = text.index("\n", text.index("    }) :", start))
    return text[:start] + text[start:end].replace("!tile", "!half").replace("f32", "f16") + text[end:]


@pytest.mark.parametrize("case", ["reparsed", "legalized", "core_first", "only_sum", "reversed_blocks", "mask_zero",
                                  "half_first", "half_second"])
def test_reparsed_reduce_scratch(tmp_path, case):
    src = _IR
    if case == "core_first":
        # A core-local reduction never publishes a shared-memory footprint.
        src = src.replace("!tile =", """#one = #triton_xpu.cluster<{sizePerCore = [1], coresPerGroup = [1], groupsPerCluster = [1], order = [0]}>
!local = tensor<1xvector<16xf32>, #one>
!tile =""")
        src = src.replace("%x: !tile", "%x: !local").replace("(!tile, i32)", "(!local, i32)", 1)
    elif case == "half_first":
        src = _half_input(src, "%x").replace("260 : i32", "130 : i32")
    elif case == "half_second":
        src = _half_input(src, "%y")
    elif case == "only_sum":
        src = src[:src.index("    %max =")] + src[src.index("    %sum ="):]
    elif case == "reversed_blocks":
        # The first block written below executes last. Numbering by text
        # order would try to read the footprint of an unconverted reduction.
        src = src.replace("    %max =", "    cf.br ^first\n  ^last:\n    %max =")
        src = src.replace("    tt.return", "    cf.br ^last")
        src = src.replace("    %sum =", "    tt.return\n  ^first:\n    %sum =")
    path = tmp_path / "reduce.ttxir"
    path.write_text(src)
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    assert mod.verify()
    pm = ir.pass_manager(ctx)
    if case == "legalized":
        xpu.passes.ttxpuir.add_tritonxpu_tle_legalize_pass(pm)
    xpu.passes.ttxpuir.add_allocate_xpu_shared_memory(pm)
    pm.run(mod, "test-reduce-allocation")
    # The preceding 65 slots give a byte count used as the GEP index
    # for the next reduction, whose own element width sets the stride.
    prior = 0 if case in ("core_first", "only_sum") else (130 if case == "half_first" else 260)
    width = 2 if case == "half_second" else 4
    assert mod.get_int_attr("ttg.shared") == (prior + 65) * width
    pm = ir.pass_manager(ctx)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, case == "mask_zero")
    passes.common.add_cse(pm)
    pm.run(mod, "test-reduce-scratch")
    assert mod.verify()
    zero, bound = _known_indices(mod)
    assert _scratch_indices(mod) == ({zero} if case in ("core_first", "only_sum") else {zero, bound})


@pytest.mark.parametrize("first, second", [("bf16", "bf16"), ("bf16", "f16"), ("bf16", "f32"), ("bf16", "f64"),
                                           ("f16", "bf16"), ("f32", "bf16"), ("f64", "bf16")])
def test_raw_bf16_reduce(tmp_path, first, second):
    # Keep the original BF16 combine block. Default promotion to FP32 would
    # leave the initialization and addressing of the BF16 slots untested.
    width = {"bf16": 2, "f16": 2, "f32": 4, "f64": 8}
    prior = 65 * width[first]
    arg, other = ("%x", second) if first == "bf16" else ("%y", first)
    src = _half_input(_IR, arg).replace("f16", "bf16").replace("f32", other)
    src = src.replace("260 : i32", f"{prior} : i32")
    mod = _allocated_module(tmp_path, src)
    assert mod.get_int_attr("ttg.shared") == (prior + 65) * width[second]
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    passes.common.add_cse(pm)
    pm.run(mod, "test-raw-bf16-reduce")
    assert mod.verify()
    assert _scratch_indices(mod) == set(_known_indices(mod))
    text = _snapshot(mod, tmp_path / "raw-bf16.mlir")
    assert re.search(r"llvm\.store .* : i16, !llvm\.ptr<2>", text)
    assert not re.search(r"llvm\.store .* : bf16, !llvm\.ptr<2>", text)
    assert not re.search(r"llvm\.(?:fadd|intr\.maxnum).*bf16", text)


# Addition scan from test/Analysis/test-allocation.mlir, with the post-legalize
# XPU loop index. Every scan feeds the next one in the same function.
def _scan_ir(count, axis):
    if axis == 0:
        layout = "sizePerCore = [1], coresPerGroup = [64], groupsPerCluster = [1], order = [0]"
        shape = "64xf32"
    else:
        layout = "sizePerCore = [1, 1], coresPerGroup = [1, 64], groupsPerCluster = [1, 1], order = [1, 0]"
        shape = "1x64xf32"
    # Match existing GEP indices. Only the 1-D scan carries between tiles.
    bound = (64 + 64 + int(axis == 0)) * 4
    src = f"""
#layout = #triton_xpu.cluster<{{{layout}}}>
!tile = tensor<{shape}, #layout>
module attributes {{triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32}} {{
  tt.func public @scans(%s0: !tile, %i: i32) {{
    %zero = arith.constant 0 : i32
    %bound = arith.constant {bound} : i32
    %ok = arith.cmpi slt, %i, %bound : i32
    %idx = arith.select %ok, %i, %zero : i32
"""
    for i in range(count):
        src += f"""
    %s{i + 1} = "triton_xpu.scan"(%s{i}, %idx) <{{axis = {axis} : i32, reverse = false}}> ({{
    ^bb0(%a: f32, %b: f32):
      %sum = arith.addf %a, %b : f32
      triton_xpu.scan.return %sum : f32
    }}) : (!tile, i32) -> !tile
"""
    if axis == 1:
        # A per-row scan ignores the loop index. Keep the comparison constants
        # live across CSE without changing either scan operand.
        src += "    cf.br ^end(%idx : i32)\n  ^end(%unused: i32):\n"
    return src + "    tt.return\n  }\n}\n"


@pytest.mark.parametrize("count, axis", [(1, 0), (2, 0), (3, 0), (1, 1), (2, 1)])
def test_reparsed_scan_scratch(tmp_path, count, axis):
    path = tmp_path / "scans.ttxir"
    path.write_text(_scan_ir(count, axis))
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    # Keep the original alive to exclude accidental reuse of Operation pointers.
    original = ir.parse_mlir_module(str(path), ctx)
    original.context = ctx
    pm = ir.pass_manager(ctx)
    xpu.passes.ttxpuir.add_tritonxpu_tle_legalize_pass(pm)
    pm.run(original, "test-legalize-scans")
    assert original.verify()
    for mod in (original, ir.parse_mlir_module(str(path), ctx)):
        mod.context = ctx
        assert mod.verify()
        pm = ir.pass_manager(ctx)
        xpu.passes.ttxpuir.add_allocate_xpu_shared_memory(pm)
        pm.run(mod, "test-scan-allocation")
        local = (128 + int(axis == 0)) * 4
        assert mod.get_int_attr("ttg.shared") == local + (local * 4 if count > 1 else 0)
        pm = ir.pass_manager(ctx)
        xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
        passes.common.add_cse(pm)
        pm.run(mod, "test-scan-scratch")
        assert mod.verify()
        zero, bound = _known_indices(mod)
        assert _scratch_indices(mod, core_stores=True) == [(zero, zero)] + [(zero, bound)] * (count - 1)


@pytest.mark.parametrize("kind, expected", [("f16", 774), ("f64", 9288), ("functions", 516)])
def test_scan_allocation_scope(tmp_path, kind, expected):
    if kind == "functions":
        # Independent functions each start at zero, even in the same module.
        text = _scan_ir(1, 0)
        function = text[text.index("  tt.func"):text.rindex("}")]
        text = text[:text.rindex("}")] + function.replace("@scans", "@other") + "}\n"
    else:
        text = _scan_ir(2, 0).replace("f32", kind)
    assert _allocated_bytes(tmp_path, text) == expected


@pytest.mark.parametrize("layout", ["none", "blocked"])
@pytest.mark.parametrize("kind, expected", [("reduce", 256), ("scan", 512)])
def test_before_cluster_layout(tmp_path, layout, kind, expected):
    # The standalone pass used to handle these inputs before the backend
    # assigned an XPU cluster layout. Neither encoding supports a core query.
    text = _IR if kind == "reduce" else _scan_ir(2, 0)
    if layout == "none":
        text = text.replace(", #layout>", ">")
    else:
        text = text.replace("#triton_xpu.cluster", "#ttg.blocked")
        text = text.replace("sizePerCore", "sizePerThread")
        text = text.replace("coresPerGroup", "threadsPerWarp")
        text = text.replace("groupsPerCluster", "warpsPerCTA")
    assert _allocated_bytes(tmp_path, text) == expected


@pytest.mark.parametrize("element, cluster, expected", [
    ("f32", True, 516),
    ("!tt.ptr<f32>", True, None),
    ("!tt.ptr<f32>", False, 512),
])
def test_scan_scratch_element_type(tmp_path, element, cluster, expected):
    # Forwarding an element is valid for a pointer too. The cluster scratch
    # size calculation must diagnose this type before querying its bit width.
    text = """
#layout = #triton_xpu.cluster<{sizePerCore = [1], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}>
!t0 = tensor<64xf32, #layout>
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} {
  tt.func public @probe(%x0: !t0) {
    %zero = arith.constant 0 : i32
    %s = "triton_xpu.scan"(%x0, %zero) <{axis = 0 : i32, reverse = false}> ({
    ^bb0(%a0: f32, %b0: f32):
      triton_xpu.scan.return %a0 : f32
    }) : (!t0, i32) -> !t0
    tt.return
  }
}
""".replace("f32", element)
    if not cluster:
        text = text.replace(", #layout>", ">")
    if expected is not None:
        assert _allocated_bytes(tmp_path, text) == expected
        return
    with pytest.raises(RuntimeError) as error:
        _allocated_module(tmp_path, text)
    message = str(error.value)
    assert "triton_xpu.scan" in message and "operand 0" in message and element in message


@pytest.mark.parametrize("size", [256, 1024])
@pytest.mark.parametrize("late", [False, True])
def test_scan_with_explicit_buffer(tmp_path, size, late):
    # A live 256-byte block starting at 512 would alias the scan carry.
    text = _scan_ir(1, 0)
    layout = "#shared = #ttg.swizzled_shared<{vec = 2, perPhase = 2, maxPhase = 4, order = [1, 0]}>"
    shape = "1x8x16" if size == 256 else "2x16x16"
    desc = f"!ttg.memdesc<{shape}xf16, #shared, #ttg.shared_memory, mutable>"
    alloc = f"    %block = ttg.local_alloc : () -> {desc}\n"
    end = f"    ttg.local_dealloc %block : {desc}\n"
    start = text.index("    %s1 =")
    stop = text.index("    tt.return")
    scan = text[start:stop]
    body = scan + end if late else end + scan
    mod = _allocated_module(tmp_path, layout + text[:start] + alloc + body + text[stop:])
    allocated = _snapshot(mod, tmp_path / "explicit.mlir")
    assert (allocated.index('"triton_xpu.scan"') < allocated.index("ttg.local_dealloc")) == late
    block, scratch = map(int, re.findall(r"allocation\.offset = (\d+)", allocated))
    assert (block, scratch) == ({256: (528, 0), 1024: (0, 1024)}[size] if late else (0, 0))
    assert mod.get_int_attr("ttg.shared") == max(block + size, scratch + 516)
    assert (block + size <= scratch or scratch + 516 <= block) == late


def _loop_fixture(kind, reset):
    if kind == "scan":
        text = _scan_ir(3, 0)
        start = text.index("    %s1 =")
    else:
        text = _IR
        first_sum = text.index("    %sum =")
        third = text[first_sum:text.index("    tt.return")].replace("%sum =", "%third =")
        text = text.replace("    tt.return", third + "    tt.return")
        start = text.index("    %max =")
    body = text[start:text.index("    tt.return")]
    body = body.replace(", %idx)", ", %zero)" if reset else ", %iter)")
    return text[:start] + """
    %one = arith.constant 1 : i32
    %two = arith.constant 2 : i32
    cf.br ^loop(%zero : i32)
  ^loop(%iter: i32):
""" + body + """
    %next = arith.addi %iter, %one : i32
    %again = arith.cmpi slt, %next, %two : i32
    cf.cond_br %again, ^loop(%next : i32), ^end(%idx : i32)
  ^end(%unused: i32):
    tt.return
  }
}
"""


@pytest.mark.parametrize("kind, reset, expected", [("scan", False, 3220), ("scan", True, 2580),
                                                  ("reduce", False, 1684), ("reduce", True, 1300)])
def test_loop_carried_scratch(tmp_path, kind, reset, expected):
    # A third carry must outlive the second one's write until the next
    # iteration. Always selecting iteration zero removes this dependence.
    assert _allocated_bytes(tmp_path, _loop_fixture(kind, reset)) == expected


def test_loop_carry_in_nested_region(tmp_path):
    # Allocation can also run standalone before the remaining scf.if is
    # flattened. Its body shares the lifetime of the enclosing cyclic block.
    text = _loop_fixture("scan", False)
    text = text.replace("    %s1 =", "    scf.if %ok {\n    %s1 =")
    text = text.replace("    %next =", "    }\n    %next =")
    assert _allocated_bytes(tmp_path, text) == 3220


@pytest.mark.parametrize("flatten", [False, True], ids=["standalone", "scf-to-cf"])
@pytest.mark.parametrize("reset", [False, True], ids=["dynamic", "zero"])
@pytest.mark.parametrize("kind, base, gap", [("scan", 2580, 640), ("reduce", 1300, 384)])
def test_loop_carry_in_inner_cfg(tmp_path, kind, base, gap, reset, flatten):
    # Only the inner CFG cycles. Its second carry must survive the third
    # operation even when the standalone pass runs before SCF conversion.
    text = _loop_fixture(kind, reset)
    text = text.replace("    cf.br ^loop", "    scf.execute_region {\n    cf.br ^loop")
    text = text.replace("    tt.return", "    scf.yield\n    }\n    tt.return")
    mod = _allocated_module(tmp_path, text, flatten=flatten)
    allocated = _snapshot(mod, tmp_path / "inner.mlir")
    assert ("scf.execute_region" in allocated) == (not flatten)
    assert "cf.cond_br" in allocated and allocated.count(f'"triton_xpu.{kind}"') == 3
    third = 0 if reset else gap
    assert [int(n) for n in re.findall(r"allocation\.offset = (\d+)", allocated)] == [0, 0, third]
    assert mod.get_int_attr("ttg.shared") == base + third


def test_loop_carry_in_callee(tmp_path):
    # The caller's explicit buffer stays live across the call. The leaf's
    # expanded frame must be included in the root's shared-memory size.
    text = _loop_fixture("scan", False).replace("public @scans", "private @scans")
    layout = "#shared = #ttg.swizzled_shared<{vec = 2, perPhase = 2, maxPhase = 4, order = [1, 0]}>"
    desc = "!ttg.memdesc<1x16x16xf16, #shared, #ttg.shared_memory, mutable>"
    caller = f"""
  tt.func public @caller(%x: !tile, %i: i32) {{
    %buf = ttg.local_alloc : () -> {desc}
    tt.call @scans(%x, %i) : (!tile, i32) -> ()
    ttg.local_dealloc %buf : {desc}
    tt.return
  }}
"""
    src = layout + text.replace("  tt.func private", caller + "  tt.func private")
    assert _allocated_bytes(tmp_path, src) == 512 + 3220


def test_private_scan_frame(tmp_path):
    # The caller needs 516 bytes, rounded up to a 640-byte frame offset.
    # This exercises device calls independently of explicit shared views.
    caller = _scan_ir(1, 0).replace("public @scans", "public @caller")
    call = "    tt.call @scans(%s1, %i) : (!tile, i32) -> ()"
    caller = caller.replace("    tt.return", call + "\n    tt.return")
    leaf = _loop_fixture("scan", False).split("  tt.func public @scans", 1)[1]
    src = caller.rsplit("}", 1)[0] + "  tt.func private @scans" + leaf
    mod = _allocated_module(tmp_path, src)
    assert mod.get_int_attr("ttg.shared") == 640 + 3220
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    passes.common.add_cse(pm)
    pm.run(mod, "test-callee-frame")
    assert mod.verify()
    caller, leaf = _snapshot(mod, tmp_path / "callee.mlir").split("llvm.func internal @scans(")
    # Check the actual call operand as well as the size of the allocation.
    root = re.search(r"(%\w+) = llvm\.mlir\.addressof @global_smem", caller)[1]
    shift = re.search(r"(%\w+) = llvm\.mlir\.constant\(640 : i32\)", caller)[1]
    frame = re.search(rf"(%\w+) = llvm\.getelementptr {root}\[{shift}\].*>, i8", caller)[1]
    assert re.search(rf"llvm\.call @scans\(%\w+, %\w+, {frame}, ", caller)
    formal = re.search(r"(%\w+): !llvm\.ptr<2>", leaf)[1]
    assert "@global_smem" not in leaf
    assert re.search(rf"llvm\.getelementptr {formal}\[", leaf)


def _scratch_accesses(text, shared, *, scalar_chain=False):
    # Follow the actual typed GEP chain from global_smem. The byte allocation
    # offset and the previous operation's typed index are separate operands.
    widths = {"i8": 1, "f16": 2, "f32": 4, "i32": 4}
    constants = {v: int(n) for v, n in re.findall(r"(%\w+) = llvm\.mlir\.constant\((-?\d+) : i32\)", text)}
    cores = set(re.findall(r"(%\w+) = llvm_xpu\.core_id", text))
    paths = {v: [] for v in re.findall(r"(%\w+) = llvm\.mlir\.addressof @global_smem", text)}
    gep = r"(%\w+) = llvm\.getelementptr(?: inbounds)? (%\w+)\[(%\w+)\] .*? -> !llvm\.ptr<2>, (\w+)"
    for dst, src, idx, ty in re.findall(gep, text):
        paths[dst] = paths[src] + [(ty, constants.get(idx, idx))]

    def accesses(uses):
        for ptr, ty in uses:
            (unit, base), (scalar, index), *tail = paths[ptr]
            assert unit == "i8" and base % 128 == 0
            if scalar_chain:
                assert scalar == ty
            elif index:
                assert scalar == "f32"
            else:
                assert base == 0
            core = bool(tail and tail[-1][1] in cores)
            if core:
                assert tail.pop()[0] == ty
            if any(not isinstance(n, int) for _, n in tail):
                continue  # Reduce's dynamic group-local accesses.
            offset = sum(widths[t] * n for t, n in tail)
            start = base + widths[scalar] * index + offset
            assert 0 <= start and start + (64 if core else 1) * widths[ty] <= shared
            assert start % widths[ty] == 0
            yield core, base, index, ty, offset

    loads = re.findall(r"llvm\.load (%\w+) : !llvm\.ptr<2> -> (\w+)", text)
    stores = re.findall(r"llvm\.store %\w+, (%\w+) : (\w+), !llvm\.ptr<2>", text)
    return list(accesses(loads)), list(accesses(stores))


def _loop_stores(tmp_path, text, expected, kind, reset, middle, third):
    mod = _allocated_module(tmp_path, text)
    assert mod.get_int_attr("ttg.shared") == expected
    allocated = _snapshot(mod, tmp_path / "allocated.mlir")
    offsets = [int(n) for n in re.findall(r"allocation\.offset = (\d+)", allocated)]
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    passes.common.add_cse(pm)
    pm.run(mod, "test-loop-stores")
    assert mod.verify()
    llvm = _snapshot(mod, tmp_path / "stores.mlir")
    _check_loop_llvm(llvm, offsets, expected, kind, reset, middle, third)


def _check_loop_llvm(llvm, offsets, expected, kind, reset, middle, third):
    loads, writes = _scratch_accesses(llvm, expected, scalar_chain=True)
    stores = [(base, index, ty) for core, base, index, ty, _ in writes if core]
    assert all(off == 0 for core, _, _, _, off in writes if core)
    if kind == "scan":
        prefixes = [(base, index, ty, off) for core, base, index, ty, off in loads if core]
        assert prefixes == [(base, index, ty, 64 * (2 if ty == "f16" else 4)) for base, index, ty in stores]
    _check_loop_addresses(offsets, stores, expected, kind, reset, middle, third)
    # Check the actual load and store of each carry, including repeated
    # addresses after CSE. Reduce also emits initialization stores.
    carry_slot = 128 if kind == "scan" else 64
    for uses in (loads, writes):
        carries = [(base, index, ty) for core, base, index, ty, off in uses
                   if not core and off == carry_slot * (2 if ty == "f16" else 4)]
        assert carries == stores[-3:]


def _check_loop_addresses(offsets, stores, expected, kind, reset, middle, third):
    assert offsets == [0, 0, 0 if reset else third]
    if kind == "reduce":
        # The three initialization stores precede the loop.
        assert sorted(stores[:3]) == sorted(stores[3:])
        stores = stores[3:]
    slots = 129 if kind == "scan" else 65
    widths = {"f16": 2, "f32": 4}
    assert stores == [(0, 0, "f32"), (0, slots * 4, middle), (offsets[2], slots * widths[middle], "f32")]
    spans = []
    for offset, index, ty in stores:
        width = widths[ty]
        lo = offset + index * width
        hi = lo + slots * width
        assert lo % width == 0 and 0 <= lo < hi <= expected
        spans.append((lo, hi, hi - width))
    # In the dynamic loop each final scalar must survive all other writes.
    if not reset:
        for i, (_, end, carry) in enumerate(spans):
            for j, (lo, hi, _) in enumerate(spans):
                if i != j:
                    assert hi <= carry or end <= lo, (i, j, spans)


@pytest.mark.parametrize("reset", [False, True])
def test_loop_scan_stores(tmp_path, reset):
    _loop_stores(tmp_path, _loop_fixture("scan", reset), 2580 if reset else 3220, "scan", reset, "f32", 640)


@pytest.mark.parametrize("kind, reset, expected", [("reduce", False, 1036), ("reduce", True, 780),
                                                  ("scan", False, 1932), ("scan", True, 1548)])
def test_mixed_loop_stores(tmp_path, kind, reset, expected):
    # FP32 -> FP16 -> FP32. With a common base, the third write covers
    # the second carry at byte 648 (Reduce) or 1288 (Scan).
    text = _loop_fixture(kind, reset)
    if kind == "scan":
        text = text.replace("%s0: !tile", "%s0: !tile, %y: !tile, %z: !tile")
        text = text.replace("(%s1,", "(%y,").replace("(%s2,", "(%z,")
    else:
        text = text.replace("%y: !tile", "%y: !tile, %z: !tile")
        text = text.replace('%third = "triton_xpu.reduce"(%y,', '%third = "triton_xpu.reduce"(%z,')
    _loop_stores(tmp_path, _half_input(text, "%y"), expected, kind, reset, "f16", 384 if kind == "scan" else 256)


def test_tle_reduction_allocation(tmp_path):
    # Exercise a real tt.reduce -> triton_xpu.reduce legalization before
    # allocating. This fixture only covers the TLE pass, not a TLE launch.
    src = _IR.replace("vector<16xf32>", "f32").replace("triton_xpu.reduce", "tt.reduce")
    src = src.replace(", loopNum = 2 : i32", "").replace(", %idx)", ")").replace("(!tile, i32)", "(!tile)")
    path = tmp_path / "tle.ttxir"
    path.write_text(src)
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    assert mod.verify()
    pm = ir.pass_manager(ctx)
    xpu.passes.ttxpuir.add_tritonxpu_tle_legalize_pass(pm)
    xpu.passes.ttxpuir.add_allocate_xpu_shared_memory(pm)
    pm.run(mod, "test-tle-reduce-allocation")
    names = []
    mod.walk(lambda op: names.append(op.get_name()))
    assert "tt.reduce" not in names and names.count("triton_xpu.reduce") == 2
    assert mod.verify() and mod.get_int_attr("ttg.shared") == 1300


def _tuple_ir(kind, a, b):
    if kind == "reduce":
        attrs, result, single = "loopNum = 2 : i32", f"({a}, {b})", "f32"
        # Indexed maximum with the smallest index winning ties.
        combine = f"""%eq = arith.cmpf oeq, %a, %c : {a}
      %lt = arith.cmpi slt, %b, %d : i32
      %tie = arith.andi %eq, %lt : i1
      %gt = arith.cmpf ogt, %a, %c : {a}
      %left = arith.ori %gt, %tie : i1
      %v = arith.select %left, %a, %c : {a}
      %w = arith.select %left, %b, %d : i32"""
    else:
        attrs, result, single = "reverse = false", "(!t0, !t1)", "!t2"
        combine = f"""%v = arith.addf %a, %c : {a}
      %w = arith.addf %b, %d : {b}"""
    return f"""
#layout = #triton_xpu.cluster<{{sizePerCore = [1], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}}>
!t0 = tensor<64x{a}, #layout>
!t1 = tensor<64x{b}, #layout>
!t2 = tensor<64xf32, #layout>
module attributes {{triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32}} {{
  tt.func public @pair(%x: !t0, %y: !t1, %z: !t2) {{
    %zero = arith.constant 0 : i32
    %one = arith.constant 1 : i32
    %two = arith.constant 2 : i32
    cf.br ^loop(%zero : i32)
  ^loop(%iter: i32):
    %r:2 = "triton_xpu.{kind}"(%x, %y, %iter) <{{axis = 0 : i32, {attrs}}}> ({{
    ^bb0(%a: {a}, %b: {b}, %c: {a}, %d: {b}):
      {combine}
      triton_xpu.{kind}.return %v, %w : {a}, {b}
    }}) : (!t0, !t1, i32) -> {result}
    %s = "triton_xpu.{kind}"(%z, %iter) <{{axis = 0 : i32, {attrs}}}> ({{
    ^bb0(%u: f32, %v: f32):
      %sum = arith.addf %u, %v : f32
      triton_xpu.{kind}.return %sum : f32
    }}) : (!t2, i32) -> {single}
    %next = arith.addi %iter, %one : i32
    %again = arith.cmpi slt, %next, %two : i32
    cf.cond_br %again, ^loop(%next : i32), ^end
  ^end:
    tt.return
  }}
}}
"""


@pytest.mark.parametrize("kind, a, b, data, cache, carry, end", [
    ("reduce", "f16", "i32", (256, 0), (), (388, 384), 390),
    ("reduce", "f32", "i32", (0, 256), (), (512, 516), 520),
    ("scan", "f32", "f16", (0, 256), (384, 640), (768, 772), 774),
    ("scan", "f16", "f32", (256, 0), (640, 384), (772, 768), 774),
    ("scan", "f32", "f32", (0, 256), (512, 768), (1024, 1028), 1032),
])
def test_tuple_scratch(tmp_path, kind, a, b, data, cache, carry, end):
    mod = _allocated_module(tmp_path, _tuple_ir(kind, a, b))
    shared = mod.get_int_attr("ttg.shared")
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    passes.common.add_cse(pm)
    pm.run(mod, "test-tuple-stores")
    assert mod.verify()
    loads, stores = _scratch_accesses(_snapshot(mod, tmp_path / "tuple.mlir"), shared)
    # Logical operand order must survive the physical width sort. Reduce
    # emits additional initialization stores before entering the loop.
    assert [s[2:] for s in stores if s[0]][-3:] == [(0, a, data[0]), (0, b, data[1]), (end, "f32", 0)]
    assert [(t, n) for core, _, i, t, n in loads if core and i == 0] == list(zip((a, b), cache))
    for uses in (loads, stores):
        actual = [(t, n) for core, _, i, t, n in uses if not core and i == 0 and n >= min(carry)]
        assert actual == list(zip((a, b), carry))
    if kind == "scan":
        # Each of the 64 lanes must read its input and write its prefix to
        # the same field layout used by the corresponding per-core accesses.
        for uses, offsets in ((loads, data), (stores, cache)):
            fixed = {(t, n) for core, _, i, t, n in uses if not core and i == 0 and n < min(carry)}
            assert fixed == {(t, off + lane * (2 if t == "f16" else 4))
                             for t, off in zip((a, b), offsets) for lane in range(64)}
