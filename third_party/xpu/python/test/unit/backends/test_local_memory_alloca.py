"""CPU-only local memory checks for the regular XPU cluster path."""
import os
import re
from pathlib import Path

import pytest
import triton

from triton._C.libtriton import ir, passes, xpu
from triton.backends.compiler import GPUTarget
from triton.compiler.compiler import IRSource, make_backend

_SOFTMAX = Path(__file__).resolve().parents[6] / "python/tutorials/hints/02/base/softmax_kernel.ttir"


def _before_pass(path, monkeypatch, name, **overrides):
    # Capture the backend's actual prefix without rebuilding its pipeline.
    class ReachedPass(Exception):
        pass

    def stop(pm, buffer_len, core_num):
        raise ReachedPass(pm, buffer_len, core_num)

    ctx = ir.context()
    target = GPUTarget("xpu", 3, 1)
    backend = make_backend(target)
    src = IRSource(str(path), ctx, backend)
    if name == "add_tritonxpu_memory_inplace_pass":
        overrides.setdefault("enable_lm_reuse", True)
    options = backend.parse_options({**src.parse_options(), **overrides})
    mod = src.module
    mod.context = ctx
    with monkeypatch.context() as patch:
        # make_ttxir sets this class attribute. Restore its previous state.
        patch.setattr(type(backend), "buffer_len", None, raising=False)
        patch.setattr(xpu.passes.ttxpuir, name, stop)
        with pytest.raises(ReachedPass) as captured:
            backend.make_ttxir(mod, dict(vars(options), target=target), options)
    pm, buffer_len, core_num = captured.value.args
    pm.run(mod, "test-before-" + name)
    assert mod.verify()
    return mod, buffer_len, core_num


def _collect(mod, *names):
    # Compare values only within one module. Some builds omit IR printing.
    found = {name: [] for name in names}

    def visit(op):
        name = op.get_name()
        if name in found:
            result = op.get_result(0).id() if op.get_num_results() else None
            args = tuple(op.get_operand(i).id() for i in range(op.get_num_operands()))
            found[name].append((result, args))

    mod.walk(visit)
    return found


@pytest.mark.parametrize("masked_output", [True, False], ids=["masked-output", "full-output"])
def test_softmax_local_alloca(tmp_path, monkeypatch, masked_output):
    path = _SOFTMAX
    if not masked_output:
        # A full-width output must not inherit the input's tail predicate.
        path = tmp_path / "full_output.ttir"
        path.write_text(_SOFTMAX.read_text().replace("tt.store %20, %16, %8", "tt.store %20, %16"))
    mod, buffer_len, cores = _before_pass(path, monkeypatch, "add_tritonxpu_alloca_pass")
    names = ("triton_xpu.alloca", "triton_xpu.gm2lm", "triton_xpu.load", "triton_xpu.store", "triton_xpu.lm2gm")
    before = _collect(mod, *names, "arith.cmpi", "arith.subi")
    assert not before["triton_xpu.alloca"]
    [(mask, (index, end))] = before["arith.cmpi"]
    [(length, distance)] = before["arith.subi"]
    assert distance == (end, index)
    [(transfer, (src, bound, fallback))] = before["triton_xpu.gm2lm"]
    assert bound == length
    [(_, (dst, value, *tail))] = before["triton_xpu.store"]
    assert tail == ([mask] if masked_output else [])
    [(_, outbound)] = before["triton_xpu.lm2gm"]
    assert outbound == ((dst, value, length) if masked_output else (dst, value))

    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_tritonxpu_alloca_pass(pm, buffer_len, cores)
    pm.run(mod, "test-alloca")
    assert mod.verify()
    after = _collect(mod, *names)
    [(result, (base, remaining, other, lm_in))] = after["triton_xpu.gm2lm"]
    assert (result, base, remaining, other) == (transfer, src, length, fallback)
    [(_, load)] = after["triton_xpu.load"]
    assert load == (transfer, mask, fallback)
    [(_, (lm_out, stored, *out_tail))] = after["triton_xpu.store"]
    assert stored == value and out_tail == tail
    assert lm_in != lm_out
    assert {buf for buf, _ in after["triton_xpu.alloca"]} == {lm_in, lm_out}
    [(_, write)] = after["triton_xpu.lm2gm"]
    assert write == ((dst, length, lm_out) if masked_output else (dst, lm_out))

    _check_lowering(mod, buffer_len, masked_output)


def test_softmax_local_reuse(monkeypatch):
    mod, buffer_len, cores = _before_pass(_SOFTMAX, monkeypatch, "add_tritonxpu_memory_inplace_pass")
    names = ("triton_xpu.alloca", "triton_xpu.gm2lm", "triton_xpu.load", "triton_xpu.store", "triton_xpu.lm2gm")
    before = _collect(mod, *names)
    [(transfer, src)] = before["triton_xpu.gm2lm"]
    [(_, dst)] = before["triton_xpu.lm2gm"]
    assert src[-1] != dst[-1]
    assert {p for p, _ in before["triton_xpu.alloca"]} == {src[-1], dst[-1]}
    [(value, load)] = before["triton_xpu.load"]
    assert load[0] == transfer

    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_tritonxpu_memory_inplace_pass(pm, buffer_len, cores)
    pm.run(mod, "test-local-reuse")
    assert mod.verify()
    after = _collect(mod, *names)
    [(shared, _)] = after["triton_xpu.alloca"]
    assert after["triton_xpu.gm2lm"] == [(transfer, (*src[:-1], shared))]
    assert after["triton_xpu.lm2gm"] == [(None, (*dst[:-1], shared))]
    assert after["triton_xpu.load"] == [(value, load)]
    # The pipeline can insert a separate fallback store for the input.
    stores = before["triton_xpu.store"]
    assert sum(args[0] == dst[-1] for _, args in stores) == 1
    assert after["triton_xpu.store"] == [(op, (shared, *args[1:])) for op, args in stores]


def test_lm_reuse_switch(monkeypatch):
    # Keep the allocation and the full downstream pipeline in both variants.
    monkeypatch.delenv("TRITONXPU_CLOSE_OPTIMIZE", raising=False)
    backend = make_backend(GPUTarget("xpu", 3, 1))
    monkeypatch.setattr(type(backend), "buffer_len", None, raising=False)
    keys = []
    for enabled, expected in ((True, 1), (False, 2), (True, 1)):
        ctx = ir.context()
        src = IRSource(str(_SOFTMAX), ctx, backend)
        opts = backend.parse_options({**src.parse_options(), "enable_lm_reuse": enabled})
        keys.append(opts.hash())
        mod = src.module
        mod.context = ctx
        backend.make_ttxir(mod, dict(vars(opts), target=backend.target), opts)
        assert mod.verify()
        ops = _collect(mod, "triton_xpu.alloca", "triton_xpu.gm2lm", "triton_xpu.lm2gm")
        assert len(ops["triton_xpu.alloca"]) == expected
        [(_, src_args)] = ops["triton_xpu.gm2lm"]
        [(_, dst_args)] = ops["triton_xpu.lm2gm"]
        assert (src_args[-1] == dst_args[-1]) == enabled
    assert keys[0] == keys[2] != keys[1]


@pytest.mark.parametrize("closed", [False, True])
def test_lm_reuse_default_and_priority(monkeypatch, closed):
    monkeypatch.setenv("TRITONXPU_CLOSE_OPTIMIZE", str(int(closed)))
    backend = make_backend(GPUTarget("xpu", 3, 1))
    monkeypatch.setattr(type(backend), "buffer_len", None, raising=False)
    default = bool(int(os.getenv("TRITONXPU_LM_REUSE", "1")))
    for overrides, enabled in (({}, default), ({"enable_lm_reuse": not default}, not default)):
        ctx = ir.context()
        src = IRSource(str(_SOFTMAX), ctx, backend)
        opts = backend.parse_options({**src.parse_options(), **overrides})
        assert opts.enable_lm_reuse is enabled
        assert opts.close_optimize is closed
        mod = src.module
        mod.context = ctx
        # Assembly must use the same snapshot as the option hash.
        key = opts.hash()
        with monkeypatch.context() as patch:
            patch.setenv("TRITONXPU_CLOSE_OPTIMIZE", str(int(not closed)))
            backend.make_ttxir(mod, dict(vars(opts), target=backend.target), opts)
        assert mod.verify() and opts.hash() == key
        ops = _collect(mod, "triton_xpu.alloca", "triton_xpu.gm2lm", "triton_xpu.lm2gm")
        reuse = enabled and not closed
        assert len(ops["triton_xpu.alloca"]) == (1 if reuse else 2)
        [(_, src_args)] = ops["triton_xpu.gm2lm"]
        [(_, dst_args)] = ops["triton_xpu.lm2gm"]
        assert (src_args[-1] == dst_args[-1]) == reuse


def test_lm_reuse_requires_bool():
    backend = make_backend(GPUTarget("xpu", 3, 1))
    with pytest.raises(TypeError, match="enable_lm_reuse must be a bool"):
        backend.parse_options({"enable_lm_reuse": "False"})


@pytest.mark.parametrize("first", [False, True])
def test_lm_reuse_cache(tmp_path, monkeypatch, first):
    hits = []
    monkeypatch.setattr(triton.knobs.compilation, "listener", lambda **kw: hits.append(kw["cache_hit"]))
    monkeypatch.setattr(triton.knobs.compilation, "always_compile", False)
    monkeypatch.setattr(triton.knobs.cache, "dir", str(tmp_path))
    target = GPUTarget("xpu", 3, 1)

    def compile_one(closed, enabled, **extra):
        monkeypatch.setenv("TRITONXPU_CLOSE_OPTIMIZE", str(int(closed)))
        kernel = triton.compile(str(_SOFTMAX), target=target, options={"enable_lm_reuse": enabled, **extra})
        assert kernel.metadata.enable_lm_reuse is enabled
        assert kernel.metadata.close_optimize is closed
        return kernel.hash, kernel.kernel

    # Switching either flag must miss. Returning to each choice must hit
    # exactly its own binary, including when global optimizations are off.
    states = [(first, True), (not first, True), (False, False)]
    cold = [compile_one(*state) for state in states]
    assert len({key for key, _ in cold}) == len(states)
    assert [compile_one(*state) for state in states] == cold
    assert hits == [False, False, False, True, True, True]
    assert compile_one(True, True, close_optimize=False) == cold[states.index((True, True))]
    assert hits[-1] is True


@pytest.mark.parametrize("schedule", [False, True])
def test_async_store_across_rows(tmp_path, monkeypatch, schedule):
    # The next row writes the fallback into its input before the first LM
    # fence. Reusing that buffer for an outstanding output would race the DMA.
    src = _SOFTMAX.read_text()
    store = "tt.store %20, %16, %8"
    assert src.count(store) == 1
    path = tmp_path / "async_store.ttir"
    path.write_text(src.replace(store, store + ' {xpu.mem_sync_mode = "async"}'))
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass",
                                   isCloseMemoryAsync=not schedule)
    names = ("triton_xpu.gm2lm", "triton_xpu.store", "triton_xpu.lm2gm")
    before = _collect(mod, *names)
    [(_, src_args)] = before["triton_xpu.gm2lm"]
    [(_, dst_args)] = before["triton_xpu.lm2gm"]
    assert src_args[-1] != dst_args[-1]
    assert [args[0] for _, args in before["triton_xpu.store"]] == [src_args[-1], dst_args[-1]]
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_tritonxpu_memory_inplace_pass(pm, buf, cores)
    pm.run(mod, "test-async-store")
    assert mod.verify()
    after = _collect(mod, *names)
    [(_, inbound)] = after["triton_xpu.gm2lm"]
    [(_, outbound)] = after["triton_xpu.lm2gm"]
    assert inbound[-1] != outbound[-1]
    assert [args[0] for _, args in after["triton_xpu.store"]] == [inbound[-1], outbound[-1]]


@pytest.mark.parametrize("schedule", [False, True])
def test_async_input_lifetime(monkeypatch, schedule):
    # With scheduling on both input transfers precede the first load. The
    # output may still reuse an input after the last reader.
    path = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass",
                                   isCloseMemoryAsync=not schedule)
    names = ("triton_xpu.gm2lm", "triton_xpu.load", "triton_xpu.store", "triton_xpu.lm2gm")
    trace = []
    mod.walk(lambda op: trace.append(op.get_name()) if op.get_name() in (*names, "llvm_xpu.mfence") else None)
    gm, load, store, back = names
    expected = [gm, gm, "llvm_xpu.mfence", load, load] if schedule else [gm, load, gm, load]
    assert trace == expected + [store, back]
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_tritonxpu_memory_inplace_pass(pm, buf, cores)
    pm.run(mod, "test-async-inputs")
    assert mod.verify()
    ops = _collect(mod, *names)
    inputs = {args[-1] for _, args in ops[gm]}
    assert len(inputs) == (2 if schedule else 1)
    assert {v for v, _ in ops[gm]} == {args[0] for _, args in ops[load]}
    [(_, write)] = ops[store]
    [(_, outgoing)] = ops[back]
    assert write[0] == outgoing[-1] and outgoing[-1] in inputs


def _snapshot(mod, tmp_path):
    path = tmp_path / "prefix.mlir"
    mod.create_location_snapshot(str(path))
    return path.read_text()


def _run_local_pass(text, tmp_path, buf, cores, *, alloca=False):
    # Vary only the transfer/lifetime in the captured backend IR.
    path = tmp_path / "case.mlir"
    path.write_text(text)
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    assert mod.verify()
    pm = ir.pass_manager(ctx)
    if alloca:
        xpu.passes.ttxpuir.add_tritonxpu_alloca_pass(pm, buf, cores)
    xpu.passes.ttxpuir.add_tritonxpu_memory_inplace_pass(pm, buf, cores)
    pm.run(mod, "test-local-lifetimes")
    assert mod.verify()
    mod.create_location_snapshot(str(tmp_path / "after.mlir"))
    return mod


def _replay(text, tmp_path, buf, cores, *, alloca=False):
    mod = _run_local_pass(text, tmp_path, buf, cores, alloca=alloca)
    return _collect(mod, "triton_xpu.gm2lm", "triton_xpu.lm2gm", "triton_xpu.gm2lm_mask", "triton_xpu.lm2gm_mask",
                    "triton_xpu.store", "triton_xpu.alloca", "triton_xpu.load", "triton_xpu.vvaddf")


def test_tiled_loop_carried_pointers(monkeypatch):
    # The original six-argument vecadd advances both input pointers in the
    # inner loop. The second tile must not start at the first tile's address.
    path = _SOFTMAX.parents[5] / "test/Triton/vecadd.mlir"
    mod, buf, _ = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass")
    ops = _collect(mod, "triton_xpu.make_range", "arith.addi", "tt.addptr", "triton_xpu.gm2lm", "scf.for", "scf.yield",
                   "triton_xpu.store")
    [(tile, (_, index))] = [(res, args) for res, args in ops["triton_xpu.make_range"] if len(args) == 2]
    [offset] = [res for res, args in ops["arith.addi"] if tile in args]
    initial = [res for res, (_, off) in ops["tt.addptr"] if off == offset]
    assert len(initial) == 2
    [(acc, args)] = [(res, args) for res, args in ops["scf.for"] if len(args) == 6]
    assert list(args[-2:]) == initial
    assert any(values[1] == acc and values[-1] == index for _, values in ops["triton_xpu.store"])
    streams = [args[0] for _, args in ops["triton_xpu.gm2lm"]]
    advances = [(res, step) for res, (ptr, step) in ops["tt.addptr"] if ptr in streams]
    assert len(advances) == 2 and advances[0][1] == advances[1][1]
    assert any(args[1:] == tuple(res for res, _ in advances) for _, args in ops["scf.yield"])
    _lower_local(mod, buf)
    dma = _collect(mod, "llvm_xpu.gm2lm_v3", "llvm_xpu.lm2gm_v3")
    assert len(dma["llvm_xpu.gm2lm_v3"]) == 2
    assert len(dma["llvm_xpu.lm2gm_v3"]) == 1


@pytest.mark.parametrize("width", [1, 2])
def test_tiled_gm2lm_length(tmp_path, monkeypatch, width):
    # For n=253, core 63 starts at 252. Later tiles are still executed
    # but their remaining length is nonpositive. Check both input DMAs.
    path = _SOFTMAX.parents[5] / "test/Triton/vecadd.mlir"
    mod, buf, _ = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass", unroll_num=width,
                               budget_tiling=False, is_use_mask_zero=False)
    _lower_local(mod, buf)
    text = _snapshot(mod, tmp_path)
    constants = dict(re.findall(r"(%\w+) = llvm\.mlir\.constant\((-?\d+) : i32\)", text))
    clamps = dict(re.findall(r"(%\w+) = llvm\.intr\.smax\(%\w+, (%\w+)\)", text))
    limits = {v: (a, b) for v, a, b in re.findall(r"(%\w+) = llvm\.intr\.smin\((%\w+), (%\w+)\)", text)}
    sizes = {v: (a, b) for v, a, b in re.findall(r"(%\w+) = llvm\.mul (%\w+), (%\w+)", text)}
    reads = re.findall(r'"llvm_xpu.gm2lm_v3"\([^)]+, (%\w+)\)', text)
    assert len(reads) == 2
    checks = {v: (a, b) for v, a, b in re.findall(r'(%\w+) = llvm\.icmp "sgt" (%\w+), (%\w+)', text)}
    branches = re.findall(r"llvm\.cond_br (%\w+), (\^bb\d+), (\^bb\d+)", text)
    guarded = [(cond, yes, no) for cond, yes, no in branches if cond in checks]
    assert len(guarded) == 2
    for size, (cond, yes, no) in zip(reads, guarded):
        length, scale = sizes[size]
        assert constants[scale] == "4" and length in limits
        clamped, maximum = limits[length]
        assert constants[clamps[clamped]] == "0" and int(constants[maximum]) == width
        count, zero = checks[cond]
        assert count == size and constants[zero] == "0"
        block = text.split(yes + ":", 1)[1].split(no + ":", 1)[0]
        assert block.count('"llvm_xpu.gm2lm_v3"') == 1 and "llvm.br " + no in block


def test_local_reuse_is_function_scoped(tmp_path, monkeypatch):
    # The same three buffers can collapse to one per function, never to
    # a single SSA definition shared by two isolated tt.func bodies.
    path = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass")
    text = _snapshot(mod, tmp_path)
    end = text.rindex("\n}") + 1
    other = text[text.index("  tt.func public @add_kernel"):end].replace("@add_kernel", "@other")
    ops = _replay(text[:end] + other + text[end:], tmp_path, buf, cores)
    blocks = {v for v, _ in ops["triton_xpu.alloca"]}
    assert len(blocks) == 2
    assert {args[-1] for _, args in ops["triton_xpu.lm2gm"]} == blocks


def _async_add(tmp_path, monkeypatch, *, masked=False):
    path = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass", isCloseMemoryAsync=False,
                                   is_use_mask_zero=masked)
    return _snapshot(mod, tmp_path), buf, cores


@pytest.mark.parametrize("alias", ["direct", "roundtrip", "before", "two-readers", "escape"])
def test_local_address_roundtrip(tmp_path, monkeypatch, alias):
    # Read X, refill Y, then read X again. Only the early read can release X.
    text, buf, cores = _async_add(tmp_path, monkeypatch)
    lines = text.splitlines()
    fill, refill = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    read, other = [s for s in lines if '"triton_xpu.load"' in s]
    [fence] = [s for s in lines if "llvm_xpu.mfence" in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    p, x, y, out = [s.split("=")[0].strip() for s in (fill, read, other, add)]
    ptr_ty = fill.split(" -> ")[-1].split(" loc(")[0].strip()
    int_ty = ptr_ty.replace("!tt.ptr<f32, 0>", "i64")
    casts = [f"%bits = tt.ptr_to_int {p} : {ptr_ty} -> {int_ty}", f"%back = tt.int_to_ptr %bits : {int_ty} -> {ptr_ty}"]
    again = read.replace(f"{x} =", "%again =")
    if alias != "direct":
        again = again.replace(f"({p},", "(%back,")
    early = []
    if alias == "two-readers":
        casts.append(f"%front = tt.int_to_ptr %bits : {int_ty} -> {ptr_ty}")
        early = [
            read.replace(f"{x} =", "%first =").replace(f"({p},", "(%front,"),
            add.replace(f"{out} =", "%both =").replace(f", {y} :", ", %first :")
        ]
    if alias == "escape":
        # One known early reader is insufficient if the bits are also used
        # by an operation outside the supported cast pair.
        casts.append(f"%changed = arith.addi %bits, %bits : {int_ty}")
    middle = [refill, fence]
    middle.insert(0 if alias in ("before", "escape") else 2, again)
    partial = add.replace(f"{out} =", "%partial =").replace(f", {y} :", ", %again :")
    if early:
        partial = partial.replace(f" {x},", " %both,")
    total = add.replace(f" {x},", " %partial,")
    lines.remove(refill)
    lines[lines.index(read):lines.index(add) + 1] = [*casts, read, *early, *middle, other, partial, total]
    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    a, b = [args[-1] for _, args in ops["triton_xpu.gm2lm"]]
    assert (a == b) == (alias == "before")
    assert len(ops["triton_xpu.load"]) == (4 if early else 3)
    assert len(ops["triton_xpu.alloca"]) == (1 if alias == "before" else 2)


def _two_async_inputs(tmp_path, monkeypatch, late=False):
    # Repeat the two asynchronous inputs. Only move the first pair's
    # second read across the next pair's transfers and LM fence.
    text, buf, cores = _async_add(tmp_path, monkeypatch)
    lines = text.splitlines()
    fills = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    loads = [s for s in lines if '"triton_xpu.load"' in s]
    [fence] = [s for s in lines if "llvm_xpu.mfence" in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]

    def result(line):
        return line.split("=")[0].strip()

    allocas = {result(s): s for s in lines if '"triton_xpu.alloca"' in s}
    inputs = [allocas[s.split(")", 1)[0].split(", ")[-1]] for s in fills]
    names = {result(s): f"%second{i}" for i, s in enumerate([*inputs, *fills, *loads, add])}

    def clone(line):
        return re.sub(r"%\w+", lambda m: names.get(m[0], m[0]), line)

    text = text.replace(inputs[0], "\n".join([*map(clone, inputs), inputs[0]]))
    middle = [*map(clone, fills), fence]
    middle.insert(len(middle) if late else 0, loads[1])
    first = add.replace(result(add) + " =", "%first =")
    total = add.replace(f"{result(loads[0])}, {result(loads[1])}", f"%first, {names[result(add)]}")
    body = [*middle, *map(clone, loads), first, clone(add), total]
    return text.replace(loads[1] + "\n" + add, "\n".join(body)), buf, cores


@pytest.mark.parametrize("late", [False, True], ids=["both-free", "one-live"])
def test_reuse_two_async_inputs(tmp_path, monkeypatch, late):
    text, buf, cores = _two_async_inputs(tmp_path, monkeypatch, late)
    ops = _replay(text, tmp_path, buf, cores)
    fills, loads = ops["triton_xpu.gm2lm"], ops["triton_xpu.load"]
    a, b, c, d = [args[-1] for _, args in fills]
    assert a != b and c != d and (b not in (c, d)) == late
    assert len(ops["triton_xpu.alloca"]) == len({a, b, c, d}) == (3 if late else 2)
    assert [v for v, _ in fills] == [args[0] for _, args in loads]
    (x, left), (y, right), (out, pair) = ops["triton_xpu.vvaddf"]
    assert left + right == tuple(v for v, _ in loads) and pair == (x, y)
    [(_, store)] = ops["triton_xpu.store"]
    [(_, copy)] = ops["triton_xpu.lm2gm"]
    assert store[:2] == (copy[-1], out)


@pytest.mark.parametrize("inner", [False, True], ids=["entry", "branch"])
def test_local_root_visibility(tmp_path, monkeypatch, inner):
    # Both A and B die before the second pair. Move just A's definition
    # across the branch boundary, leaving all transfers and reads unchanged.
    text, buf, cores = _two_async_inputs(tmp_path, monkeypatch)
    lines = text.splitlines()
    fill = next(s for s in lines if '"triton_xpu.gm2lm"' in s)
    a = fill.split(")", 1)[0].split(", ")[-1]
    [alloc] = [s for s in lines if s.strip().startswith(a + " =")]
    read, other = [s for s in lines if '"triton_xpu.load"' in s][:2]
    fence = next(s for s in lines if "llvm_xpu.mfence" in s)
    x, y = [s.split("=")[0].strip() for s in (read, other)]
    ty = read.split(" -> ")[-1].split(" loc(")[0].strip()
    lines.remove(fill)
    if inner:
        lines.remove(alloc)
    lines[lines.index(read)] = f"""%choose = arith.cmpi sgt, %n_elements, %c1024_i32 : i32
        {x} = scf.if %choose -> ({ty}) {{
          {alloc if inner else ""}
          {fill}
          {fence}
          {read.replace(x + " =", "%left =")}
          scf.yield %left : {ty}
        }} else {{
          {other.replace(y + " =", "%right =")}
          scf.yield %right : {ty}
        }}"""
    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    b, a, c, d = [args[-1] for _, args in ops["triton_xpu.gm2lm"]]
    assert a != b and c == b and d != c
    assert (d == a) == (not inner)
    assert len(ops["triton_xpu.alloca"]) == (3 if inner else 2)


def _local_store_loop(tmp_path, monkeypatch, when):
    # Refill A from an SSA seed, then write C = A + A. Reusing A for C
    # without a fresh store would change the second result from 2X to 4X.
    text, buf, cores = _async_add(tmp_path, monkeypatch)
    lines = text.splitlines()
    _, fill_y = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    x, y = [s for s in lines if '"triton_xpu.load"' in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    [store] = [s for s in lines if '"triton_xpu.store"' in s]
    [copy] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
    seed, value, src = [s.split("=")[0].strip() for s in (x, y, fill_y)]
    local = fill_y.split(") <{")[0].rsplit(", ", 1)[1]
    read = y.replace(f"({src},", f"({local},")
    init = re.sub(r"\(%[\w.]+, %[\w.]+,", f"({local}, {seed},", store, count=1)
    double = add.replace(f"{seed}, {value}", f"{value}, {value}")
    assert read != y and init != store and double != add
    for op in (fill_y, y, add, store):
        lines.remove(op)
    loop = ["%lo = arith.constant 0 : index", "%hi = arith.constant 2 : index", "%step = arith.constant 1 : index"]
    if when == "outside":
        loop.append(init)
    loop.append("scf.for %i = %lo to %hi step %step {")
    if when == "head":
        loop += [store.replace(add.split("=")[0].strip() + ",", seed + ","), copy]
    if when.startswith("part-"):
        # Only lane zero is refreshed on each trip. The other 15 values
        # remain live whether this store precedes or follows the first fill.
        tile = x.split(" -> ")[1].split(" loc(")[0].strip()
        assert "vector<16xf32>" in tile
        single = tile.replace("vector<16xf32>", "f32")
        part = init.replace(f", {seed},", ", %part,").replace(tile, single)
        part = part.replace(") <{", ", %index) <{").replace("1, 1, 1, 0>", "1, 1, 1, 1>")
        part = part.replace(") -> ()", ", i32) -> ()")
        loop += ["%index = arith.constant 0 : i32", f"%part = arith.constant dense<3.0> : {single}"]
        if when == "part-first":
            loop.append(part)
    if when in ("first", "refresh", "head", "after", "part-first", "part-last"):
        loop += ["%first = arith.cmpi eq, %i, %lo : index", "scf.if %first {", init, "}"]
    if when == "part-last":
        loop.append(part)
    if when in ("each", "refresh"):
        loop.append(init)
    if when == "after":
        loop += [read, "}", store.replace(add.split("=")[0].strip() + ",", seed + ","), copy]
    elif when == "head":
        loop += [read, double, "}"]
    else:
        loop += [read, double, store, copy, "}"]
    lines[lines.index(copy)] = "\n".join(loop)
    return "\n".join(lines) + "\n", buf, cores


@pytest.mark.parametrize("when", ["each", "first", "outside", "refresh", "head", "after", "part-first", "part-last"])
def test_local_store_across_backedge(tmp_path, monkeypatch, when):
    text, buf, cores = _local_store_loop(tmp_path, monkeypatch, when)
    ops = _replay(text, tmp_path, buf, cores)
    stores = ops["triton_xpu.store"]
    initial, output = (stores[-1][1], stores[0][1]) if when == "head" else (stores[0][1], stores[-1][1])
    assert initial[0] == ops["triton_xpu.load"][-1][1][0]
    assert (initial[0] == output[0]) == (when in ("each", "refresh", "after"))


def _local_tail_write(tmp_path, monkeypatch, when):
    # Both arms write S. Z is read before S, then written once more around
    # C = Z + S. A live write to Z must not overwrite C before its copy.
    text, buf, cores = _local_store_loop(tmp_path, monkeypatch, "first")
    lines = text.splitlines()
    init, out = [s for s in lines if '"triton_xpu.store"' in s]
    seed, read = [s for s in lines if '"triton_xpu.load"' in s]
    [double] = [s for s in lines if "triton_xpu.vvaddf" in s]
    [copy] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
    s, x = init.split("(", 1)[1].split(", ")[:2]
    y = read.split("=")[0].strip()
    [alloc] = [line for line in lines if line.strip().startswith(f'{s} = "triton_xpu.alloca"')]
    lines.insert(lines.index(alloc), alloc.replace(f"{s} =", "%z ="))
    write = init.replace(f"({s},", "(%z,")
    zread = read.replace(f"{y} =", "%rz =").replace(f"({s},", "(%z,")
    twice = double.replace(double.split("=")[0].strip() + " =", "%twice =").replace(f"{y}, {y}", f"{x}, {x}")
    lines.insert(lines.index(seed) + 1, twice)
    lines.insert(lines.index(init) - 1, write)
    lines[lines.index(init) + 1:lines.index(read)] = ["} else {", init.replace(f", {x},", ", %twice,"), "}", zread]
    lines[lines.index(double)] = double.replace(f"{y}, {y}", f"%rz, {y}")
    if when.startswith("dma"):
        [fill] = [line for line in lines if '"triton_xpu.gm2lm"' in line]
        [wait] = [line for line in lines if 'llvm_xpu.mfence' in line]
        refill = re.sub(r"^\s*%\w+ =", "%again =", fill).replace(fill.split(") <{")[0].rsplit(", ", 1)[1] + ")", "%z)")
        lines.insert(lines.index(out), refill)
        if when != "dma-no-wait":
            lines.insert(lines.index(out if when == "dma-wait" else copy), wait)
    else:
        lines.insert(lines.index(out if when == "early" else copy), write)
    return "\n".join(lines) + "\n", buf, cores


@pytest.mark.parametrize("when", ["early", "late", "dma-wait", "dma-pending", "dma-no-wait"])
def test_local_write_after_last_read(tmp_path, monkeypatch, when):
    text, buf, cores = _local_tail_write(tmp_path, monkeypatch, when)
    ops = _replay(text, tmp_path, buf, cores)
    (_, (z, *_)), (_, (other, *_)) = ops["triton_xpu.load"][-2:]
    [(_, outbound)] = ops["triton_xpu.lm2gm"]
    assert z != other and other != outbound[-1]
    assert (z == outbound[-1]) == (when in ("early", "dma-wait"))


@pytest.mark.parametrize("when", ["early", "late"])
def test_local_vector_store_selection(tmp_path, monkeypatch, when):
    # O3 merges the two writes to S into a scalar choice of two FP32
    # vectors. Both schedules must reach object emission without extra waits.
    text, buf, cores = _local_tail_write(tmp_path, monkeypatch, when)
    mod = _run_local_pass(text, tmp_path, buf, cores)
    backend = make_backend(GPUTarget("xpu", 3, 1))
    monkeypatch.setattr(type(backend), "buffer_len", buf, raising=False)
    monkeypatch.setattr(triton.knobs.cache, "dir", str(tmp_path))
    opts = backend.parse_options({"isCloseMemoryAsync": False, "enable_lm_reuse": True})
    metadata = dict(vars(opts), tensor_args=[], is_tle=False, hash=opts.hash())
    counts = []
    legalize = xpu.llvm.legalize_vector_select

    def record(module):
        counts.append(legalize(module))

    monkeypatch.setattr(xpu.llvm, "legalize_vector_select", record)
    llir = backend.make_llir(mod, metadata, opts)
    assert counts == [1]
    assert backend.make_elf(llir, metadata, opts).startswith(b"\x7fELF")


@pytest.mark.parametrize("length,mask,lane,via_result,reuse", [
    (16, None, None, False, True),
    (1, None, None, False, False),
    (0, None, None, False, False),
    (-1, None, None, False, False),
    (32, None, None, False, True),
    (None, None, None, False, False),
    (16, False, None, False, False),
    (16, "dynamic", None, False, False),
    (16, True, None, False, True),
    (1, True, None, False, False),
    (1, None, 0, False, True),
    (1, None, 1, False, False),
    (1, None, None, True, False),
    (16, None, None, True, True),
])
def test_local_refill_coverage(tmp_path, monkeypatch, length, mask, lane, via_result, reuse):
    # S is initialized on the first trip. Later DMA to the same storage can
    # replace the initialization only for bytes actually read on each trip.
    text, buf, cores = _local_store_loop(tmp_path, monkeypatch, "first")
    lines = text.splitlines()
    [fill] = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    _, read = [s for s in lines if '"triton_xpu.load"' in s]
    init, out = [s for s in lines if '"triton_xpu.store"' in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    local = init.split("(", 1)[1].split(",")[0]
    src, remaining, _ = fill.split("(", 1)[1].split(")")[0].split(", ")
    lens = "tensor<1024xi32, #cluster>"
    predicates = "tensor<1024xi1, #cluster>"
    args = [src, remaining if length is None else "%len", local]
    ops = [] if length is None else [f"%len = arith.constant dense<{length}> : {lens}"]
    refill = fill[fill.index('"triton_xpu.gm2lm"'):].replace("syncMode = 2", "syncMode = 1")
    if mask is not None:
        if mask == "dynamic":
            args.insert(1, read.split("(", 1)[1].split(")")[0].split(", ")[1])
        else:
            ops.append(f"%enabled = arith.constant dense<{str(mask).lower()}> : {predicates}")
            args.insert(1, "%enabled")
        refill = refill.replace('"triton_xpu.gm2lm"', '"triton_xpu.gm2lm_mask"')
        refill = refill.replace("1, 1, 0, 1>", "1, 1, 0, 1, 1>").replace(lens, f"{predicates}, {lens}")
    ops.append("%refill = " + re.sub(r"\([^)]+\)", "(" + ", ".join(args) + ")", refill, count=1))
    lines[lines.index(read):lines.index(read)] = ops
    if via_result:
        lines[lines.index(read)] = read.replace(f"({local},", "(%refill,")
    if lane is not None:
        # A single-element transfer covers a read of lane 0, but not lane 1.
        lines.insert(lines.index(read), f"%lane = arith.constant {lane} : i32")
        narrow = re.sub(r", %\w+\) <\{", ", %lane) <{", read)
        narrow = narrow.replace("1, 1, 0, 0>", "1, 0, 0, 1>").replace(predicates, "i32")
        lines[lines.index(read)] = narrow.replace("vector<16xf32>", "f32")
        lines.remove(add)
        value = read.split("=")[0].strip()
        scalar = re.sub(r", %\w+, %\w+\) <\{", f", {value}, %c0_i32) <{{", out)
        scalar = scalar.replace("1, 1, 1, 0>", "1, 1, 0, 1>").replace(predicates, "i32")
        # C must still have a complete definition for its own full LM2GM.
        dst = out.split("(", 1)[1].split(",")[0]
        pos = lines.index(out)
        lines[pos:pos + 1] = [init.replace(f"({local},", f"({dst},"), scalar.replace("vector<16xf32>", "f32")]
    result = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    (_, source), (_, target), *rest = result["triton_xpu.store"]
    assert all(args[0] == target[0] for _, args in rest)
    assert (source[0] == target[0]) == reuse


@pytest.mark.parametrize(
    "mode", ["full", "shrinking", "strided", "wait-before", "wait-after", "nested-full", "nested-shrinking"])
def test_repeated_dma_result(tmp_path, monkeypatch, mode):
    # The DMA itself is the only writer. A full first trip can still leave
    # live lanes for a second trip whose DMA refreshes only the first lane.
    text, buf, cores = _local_store_loop(tmp_path, monkeypatch, "first")
    lines = text.splitlines()
    [fill] = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    [wait] = [s for s in lines if "llvm_xpu.mfence" in s]
    _, read = [s for s in lines if '"triton_xpu.load"' in s]
    init, _ = [s for s in lines if '"triton_xpu.store"' in s]
    local = init.split("(", 1)[1].split(",")[0]
    src, _, _ = fill.split("(", 1)[1].split(")")[0].split(", ")
    copy = fill[fill.index('"triton_xpu.gm2lm"'):]
    lens = "tensor<1024xi32, #cluster>"
    ops = []
    if mode.endswith("shrinking"):
        ops = [
            f"%full = arith.constant dense<16> : {lens}", f"%one = arith.constant dense<1> : {lens}",
            f"%length = arith.select %first, %full, %one : {lens}"
        ]
        args = f"{src}, %length, {local}"
    else:
        args = f"{src}, {local}"
        copy = copy.replace("1, 1, 0, 1>", "1, 0, 0, 1>").replace(lens + ", ", "")
    if not mode.startswith("wait-"):
        copy = copy.replace("syncMode = 2", "syncMode = 1")
    if mode == "strided":
        copy = copy.replace("fixedStride = 1", "fixedStride = 2")
    if mode.startswith("nested-"):
        # The prefix is invariant for the inner loop only. An outer trip
        # can still depend on the previous trip's untouched suffix.
        ops.append("scf.for %inner = %lo to %hi step %step {")
        [drain] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
        lines.insert(lines.index(drain) + 1, "}")
    ops.append("%again = " + re.sub(r"\([^)]+\)", f"({args})", copy, count=1))
    if mode == "wait-before":
        ops.append(wait)
    ops.append(read.replace(f"({local},", "(%again,"))
    if mode == "wait-after":
        ops.append(wait)
    lines[lines.index(init) - 1:lines.index(read) + 1] = ops
    result = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    _, (_, src) = result["triton_xpu.gm2lm"]
    [(_, dst)] = result["triton_xpu.lm2gm"]
    assert (src[-1] == dst[-1]) == (mode in ("full", "wait-before", "nested-full"))


@pytest.mark.parametrize("swap", [False, True])
def test_rotating_local_inputs(tmp_path, monkeypatch, swap):
    # Each trip reads p. B stays live only if the backedge swaps p and q.
    text, buf, cores = _async_add(tmp_path, monkeypatch)
    lines = text.splitlines()
    fills = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    a, b = [s.split("=")[0].strip() for s in fills]
    ty = fills[0].split(" -> ")[-1].split(" loc(")[0].strip()
    read, _ = [s for s in lines if '"triton_xpu.load"' in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    [store] = [s for s in lines if '"triton_xpu.store"' in s]
    [copy] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
    for op in (read, add, store):
        lines.remove(op)
    edge = "%q, %p" if swap else "%p, %q"
    lines[lines.index(copy)] = f"""%lo = arith.constant 0 : index
        %hi = arith.constant 2 : index
        %step = arith.constant 1 : index
        %u, %v = scf.for %i = %lo to %hi step %step iter_args(%p = {a}, %q = {b}) -> ({ty}, {ty}) {{
          {read.replace(f"({a},", "(%p,")}
          {add}
          {store}
          {copy}
          scf.yield {edge} : {ty}, {ty}
        }}"""
    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    x, y = [args[-1] for _, args in ops["triton_xpu.gm2lm"]]
    [(_, out)] = ops["triton_xpu.lm2gm"]
    assert x != y and x != out[-1]
    assert (y != out[-1]) == swap


@pytest.mark.parametrize("tiles", [7, 8])
def test_tiled_fill_before_dynamic_refill(tmp_path, monkeypatch, tiles):
    # Two f32 per core per tile. Only all eight stores cover the full load
    # independently of the dynamic GM2LM length.
    mod, buf, cores = _before_pass(_SOFTMAX, monkeypatch, "add_tritonxpu_memory_inplace_pass")
    text = _snapshot(mod, tmp_path)
    [fill] = re.findall(r"^\s*%\w+ = arith.constant 8 : index.*$", text, re.M)
    text = text.replace(fill, fill.replace("constant 8", f"constant {tiles}"))
    ops = _replay(text, tmp_path, buf, cores)
    [(_, src)] = ops["triton_xpu.gm2lm"]
    [(_, dst)] = ops["triton_xpu.lm2gm"]
    assert (src[-1] == dst[-1]) == (tiles == 8)


@pytest.mark.parametrize("placement", ["refill", "carried", "conditional", "after"])
def test_input_used_across_loop_iterations(tmp_path, monkeypatch, placement):
    # The second read supplies vvsubf. A write in the loop can clobber the
    # next iteration's source even when it follows the last textual read.
    mod, buf, cores = _before_pass(_SOFTMAX, monkeypatch, "add_tritonxpu_memory_inplace_pass")
    lines = _snapshot(mod, tmp_path).splitlines()

    def find(needle):
        [index] = [i for i, line in enumerate(lines) if needle in line]
        return index

    load = lines[find('"triton_xpu.load"')]
    value = load.split("=")[0].strip()
    reread = load.replace(value + " =", "%reread =")
    use = find("triton_xpu.vvsubf")
    assert value + "," in lines[use]
    step = ["%lo = arith.constant 0 : index", "%hi = arith.constant 3 : index", "%step = arith.constant 1 : index"]
    loop = "scf.for %it = %lo to %hi step %step"
    if placement == "after":
        # The loop's result is now an SSA value. Its LM can be reused after exit.
        ty = load.split(" -> ")[-1].split(" loc(")[0].strip()
        lines[use] = lines[use].replace(value + ",", "%saved,")
        lines[use:use] = step + [
            f"%saved = {loop} iter_args(%prev = {value}) -> ({ty}) {{", reread, f"scf.yield %reread : {ty}", "}"
        ]
    else:
        start = find('"triton_xpu.extract_slice"') if placement == "refill" else use
        end = find('"triton_xpu.lm2gm"') + 1
        lines.insert(end, "}")
        lines[use] = lines[use].replace(value + ",", "%reread,")
        lines.insert(use, reread)
        header = step + [loop + " {"]
        if placement == "conditional":
            lines.insert(end + 1, "}")
            header += ["%active = arith.cmpi ne, %it, %step : index", "scf.if %active {"]
        lines[start:start] = header

    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    [(_, src)] = ops["triton_xpu.gm2lm"]
    [(_, dst)] = ops["triton_xpu.lm2gm"]
    assert (src[-1] == dst[-1]) == (placement in ("refill", "after"))


@pytest.mark.parametrize("dtype", ["f32", "f16"])
@pytest.mark.parametrize("indexing", ["linear", "repeat", "overwrite-next", "vector", "no-layout", "moving-base"])
def test_indexed_local_reuse(tmp_path, monkeypatch, indexing, dtype):
    # Use the scalar tiling path to obtain two indexed reads and one store.
    source = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    path = tmp_path / "indexed.ttir"
    path.write_text(source.read_text().replace("f32", dtype))
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass", isCloseVectorization=True)
    text = _snapshot(mod, tmp_path)
    [store] = [s for s in text.splitlines() if '"triton_xpu.store"' in s]
    index = store.split(")", 1)[0].split(", ")[-1]
    [cast] = [s for s in text.splitlines() if index + " = arith.index_cast " in s]
    loads = [s for s in text.splitlines() if '"triton_xpu.load"' in s]
    assert len(loads) == 2 and all(", " + index + ")" in s for s in loads)
    if indexing == "repeat":
        # Same index on all operations is insufficient if it never advances.
        text = text.replace(cast, f"{index} = arith.constant 0 : i32")
    elif indexing == "overwrite-next":
        new_store = store.replace(", " + index + ")", ", %other_tile)")
        assert new_store != store
        text = text.replace(store, "%other_tile = arith.constant 1 : i32\n" + new_store)
    elif indexing in ("vector", "no-layout"):
        # Both verify as load results but neither has an XPU per-core layout.
        tile = loads[0].split(" -> ", 1)[1].split(" loc(", 1)[0].strip()
        assert tile.startswith(f"tensor<128x{dtype}, #") and tile in store
        text = text.replace(tile, f"vector<2x{dtype}>" if indexing == "vector" else f"tensor<128x{dtype}>")
    elif indexing == "moving-base":
        # Each tile contains two values per core. A base offset of -2*i
        # cancels the load index: both sources still need tile 0 on trip 1.
        offsets = "tensor<1024xi32, #cluster>"
        ptrs = f"tensor<1024x!tt.ptr<{dtype}, 0>, #cluster>"
        text = text.replace(
            cast, f"""{cast}
          %scale = arith.constant -2 : i32
          %delta = arith.muli {index}, %scale : i32
          %offsets = tt.splat %delta : i32 -> {offsets}""")
        for i, load in enumerate(loads):
            base = load.split("(", 1)[1].split(",", 1)[0]
            shift = f"%base{i} = tt.addptr {base}, %offsets : {ptrs}, {offsets}"
            text = text.replace(load, shift + "\n" + load.replace(f"({base},", f"(%base{i},"))

    mod = _run_local_pass(text, tmp_path, buf, cores)
    ops = _collect(mod, "triton_xpu.gm2lm", "triton_xpu.lm2gm", "triton_xpu.alloca")
    inputs = {a[-1] for _, a in ops["triton_xpu.gm2lm"]}
    assert len(inputs) == 2
    [(_, dst)] = ops["triton_xpu.lm2gm"]
    assert (dst[-1] in inputs) == (indexing == "linear")
    assert len(ops["triton_xpu.alloca"]) == (2 if indexing == "linear" else 3)
    if indexing == "linear":
        _lower_local(mod, buf)
        assert len(_collect(mod, "llvm.alloca")["llvm.alloca"]) == 2


def _indexed_vector_ir(case):
    # Q/K's final loop reads 32 f16 lanes per core on each of two trips.
    # The cached scalar tile and the f32 vectors have their own local bases.
    copy = """SVOpt = false, atomicSim = false, fixedStride = 1 : si32, handwrittenOffsetState = false,
              lrie = -1 : si32, offsetState = 1 : si32, operandSegmentSizes = array<i32: 1, 0, 0, 1>,
              rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 1 : i32, tensorColSize = -1 : si32"""
    load = """SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false,
              operandSegmentSizes = array<i32: 1, 1, 0, 1>, stride = 1 : si32,
              syncMode = 1 : i32, tensorColSize = -1 : si32"""
    extra = third = ""
    if case in ("reread", "repeat-first", "narrow", "scalar", "late", "after-loop"):
        # A second read of tile zero or of lanes 16..31 on trip one still
        # needs data that the first store would have destroyed.
        index = "%zero" if case in ("repeat-first", "after-loop") else "%i"
        data = {"narrow": "tensor<32x2xvector<16xf16>, #one>", "scalar": "!scalar"}.get(case, "!tile")
        extra = f'%again = "triton_xpu.load"(%p, %mask, {index}) <{{{load}}}> : (!lm, !mask, i32) -> {data}'
    elif case == "intervening":
        # A full copy after %v would overwrite the next input tile if C
        # shared A, or the previous output tile if C shared D.
        third = '%c = "triton_xpu.alloca"() <{size = 4096 : si64}> : () -> !lm'
        extra = f"""%s = "triton_xpu.gm2lm"(%y, %c) <{{cache = false, {copy}}}> : (!gm, !lm) -> !lm
      %mid = "triton_xpu.load"(%s, %mask, %i) <{{{load}}}> : (!lm, !mask, i32) -> !tile
      %midf = "triton_xpu.vextf"(%mid) : (!tile) -> !wide
      %added = triton_xpu.vvaddf %midf, %w : !wide"""
    read_mask = "%other" if case == "mask" else "%mask"
    read = load.replace("stride = 1", "stride = 0") if case == "broadcast" else load
    dst = "%reverse" if case == "overwrite-next" else "%i"
    return f"""
#full = #triton_xpu.cluster<{{sizePerCore = [1, 64], coresPerGroup = [1, 2], groupsPerCluster = [32, 1], order = [0, 1]}}>
#one = #triton_xpu.cluster<{{sizePerCore = [1, 1], coresPerGroup = [1, 2], groupsPerCluster = [32, 1], order = [0, 1]}}>
#two = #triton_xpu.cluster<{{sizePerCore = [1, 2], coresPerGroup = [1, 2], groupsPerCluster = [32, 1], order = [0, 1]}}>
#half = #triton_xpu.cluster<{{sizePerCore = [1, 32], coresPerGroup = [1, 2], groupsPerCluster = [32, 1], order = [0, 1]}}>
!gm = tensor<32x128x!tt.ptr<f16>, #full>
!lm = tensor<32x128x!tt.ptr<f16, 0>, #full>
!gm32 = tensor<32x128x!tt.ptr<f32>, #full>
!lm32 = tensor<32x128x!tt.ptr<f32, 0>, #full>
!mask = tensor<32x128xi1, #full>
!tile = tensor<32x2xvector<32xf16>, #one>
!scalar = tensor<32x64xf16, #half>
!wide = tensor<32x4xvector<16xf32>, #two>
module attributes {{triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 32 : i32, "ttg.threads-per-warp" = 2 : i32}} {{
  tt.func public @vector_tiles(%x: !gm, %y: !gm, %z: !gm32, %out: !gm, %mask: !mask, %other: !mask) {{
    %a = "triton_xpu.alloca"() <{{size = 4096 : si64}}> : () -> !lm
    %b = "triton_xpu.alloca"() <{{size = 4096 : si64}}> : () -> !lm
    %zlm = "triton_xpu.alloca"() <{{size = 4096 : si64}}> : () -> !lm32
    {third}
    %d = "triton_xpu.alloca"() <{{size = 4096 : si64}}> : () -> !lm
    %p = "triton_xpu.gm2lm"(%x, %a) <{{cache = false, {copy}}}> : (!gm, !lm) -> !lm
    %q = "triton_xpu.gm2lm"(%y, %b) <{{cache = true, {copy}}}> : (!gm, !lm) -> !lm
    %r = "triton_xpu.gm2lm"(%z, %zlm) <{{cache = false, {copy}}}> : (!gm32, !lm32) -> !lm32
    %lo = arith.constant 0 : index
    %hi = arith.constant 2 : index
    %step = arith.constant 1 : index
    %zero = arith.constant 0 : i32
    %one = arith.constant 1 : i32
    scf.for %iv = %lo to %hi step %step {{
      %i = arith.index_cast %iv : index to i32
      %reverse = arith.subi %one, %i : i32
      %v = "triton_xpu.load"(%p, {read_mask}, %i) <{{{read}}}> : (!lm, !mask, i32) -> !tile
      %cached = "triton_xpu.load"(%q, %mask, %i) <{{{load}}}> : (!lm, !mask, i32) -> !scalar
      %w = "triton_xpu.load"(%r, %mask, %i) <{{{load}}}> : (!lm32, !mask, i32) -> !wide
      {extra if case not in ("late", "after-loop") else ""}
      %f = "triton_xpu.vextf"(%v) : (!tile) -> !wide
      %sum = triton_xpu.vvaddf %f, {"%added" if third else "%w"} : !wide
      %result = "triton_xpu.vtruncf"({"%w" if case == "unrelated" else "%sum"}) : (!wide) -> !tile
      "triton_xpu.store"(%d, %result, %mask, {dst}) <{{bf16Tofp32Unordered = false, dtype = 0 : i32,
        operandSegmentSizes = array<i32: 1, 1, 1, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}}>
        : (!lm, !tile, !mask, i32) -> ()
      {extra if case == "late" else ""}
    }}
    {extra if case == "after-loop" else ""}
    "triton_xpu.lm2gm"(%out, %mask, %d) <{{atomicSim = false, handwrittenOffsetState = false,
      offsetState = -1 : si32, operandSegmentSizes = array<i32: 1, 0, 1, 1>, rowLen = -1 : si64,
      rowStride = -1 : si64, syncMode = 1 : i32, tensorColSize = -1 : si32}}> : (!gm, !mask, !lm) -> ()
    tt.return
  }}
}}
"""


@pytest.mark.parametrize("case", [
    "linear", "reread", "repeat-first", "overwrite-next", "narrow", "scalar", "late", "after-loop", "intervening",
    "mask", "broadcast", "unrelated"
])
def test_indexed_vector_f16_local_reuse(tmp_path, case):
    ops = _replay(_indexed_vector_ir(case), tmp_path, 128, 64)
    src, cached, wide, *third = [args[-1] for _, args in ops["triton_xpu.gm2lm"]]
    [(_, (dst, _, mask, index))] = ops["triton_xpu.store"]
    [(_, (_, out_mask, output))] = ops["triton_xpu.lm2gm"]
    assert (dst, mask) == (output, out_mask)
    assert len(third) == int(case == "intervening")
    assert len({src, cached, wide, *third}) == 3 + len(third) and dst not in (cached, wide, *third)
    assert (src == dst) == (case in ("linear", "reread"))
    assert {p for p, _ in ops["triton_xpu.alloca"]} == {src, cached, wide, *third, dst}
    _, read_mask, read_index = ops["triton_xpu.load"][0][1]
    assert (read_mask == mask) == (case != "mask")
    assert (read_index == index) == (case != "overwrite-next")


@pytest.mark.parametrize("data", ["f32", "bf16"])
def test_indexed_local_conversion(tmp_path, monkeypatch, data):
    # The implicit f16 -> f32 load converts the whole local buffer. Its
    # addressing is not the per-tile f16 data path. BF16 is a distinct layout.
    path = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass", isCloseVectorization=True)
    text = _snapshot(mod, tmp_path)
    assert "tensor<128xf32, #" in text
    if data == "f32":
        text = text.replace("!tt.ptr<f32", "!tt.ptr<f16")
    else:
        text = text.replace("f32", "bf16")
    ops = _replay(text, tmp_path, buf, cores)
    inputs = {args[-1] for _, args in ops["triton_xpu.gm2lm"]}
    [(_, dst)] = ops["triton_xpu.lm2gm"]
    assert len(inputs) == 2 and dst[-1] not in inputs
    assert len(ops["triton_xpu.alloca"]) == 3


@pytest.mark.parametrize("placement", ["early", "late", "loop", "after"])
def test_joined_local_read(tmp_path, monkeypatch, placement):
    # Both inputs are live when the async transfers finish. A branch chooses
    # which input to read again. Only the order of that read and store changes.
    path = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass", isCloseMemoryAsync=False)
    text = _snapshot(mod, tmp_path)
    lines = text.splitlines()
    a, b = [s.split("=")[0].strip() for s in lines if '"triton_xpu.gm2lm"' in s]
    load, _ = [s for s in lines if '"triton_xpu.load"' in s]
    [store] = [s for s in lines if '"triton_xpu.store"' in s]
    ty = "tensor<1024x!tt.ptr<f32, 0>, #cluster>"
    join = f"""%choose = arith.cmpi sgt, %n_elements, %c1024_i32 : i32
        %joined = scf.if %choose -> ({ty}) {{
          scf.yield {a} : {ty}
        }} else {{
          scf.yield {b} : {ty}
        }}"""
    read = "%again =" + load.split("=", 1)[1].replace(f"({a},", "(%joined,")
    value = store.split("(", 1)[1].split(", ")[1]
    if placement in ("early", "late"):
        final = store.replace(f", {value},", ", %again,")
        pair = [store, read] if placement == "late" else [read, store]
        body = [*pair, final]
    else:
        # Trip 0 reads A, then the next trip reads the selected A or B.
        # A store inside the loop must preserve both possible inputs.
        data_ty = load.split(" -> ", 1)[1].split(" loc(", 1)[0].strip()
        read = read.replace("%joined", "%p")
        loop = f"""%lo = arith.constant 0 : index
          %hi = arith.constant 2 : index
          %step = arith.constant 1 : index
          %ptr, %last = scf.for %i = %lo to %hi step %step
              iter_args(%p = {a}, %prev = {value}) -> ({ty}, {data_ty}) {{
            {read}
            {store if placement == "loop" else ""}
            scf.yield %joined, %again : {ty}, {data_ty}
          }}"""
        body = [loop, store.replace(f", {value},", ", %last,")]
    text = text.replace(store, "\n".join([join, *body]))
    ops = _replay(text, tmp_path, buf, cores)
    inputs = {args[-1] for _, args in ops["triton_xpu.gm2lm"]}
    [(_, dst)] = ops["triton_xpu.lm2gm"]
    assert len(inputs) == 2
    assert (dst[-1] in inputs) == (placement in ("early", "after"))


@pytest.mark.parametrize("use", ["arg", "capture", "before", "result"])
def test_while_local_input(tmp_path, monkeypatch, use):
    # A false first condition still executes the before region. The loop
    # can return either data or a pointer forwarded by scf.condition.
    text, buf, cores = _async_add(tmp_path, monkeypatch)
    lines = text.splitlines()
    fill, refill = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    read, other = [s for s in lines if '"triton_xpu.load"' in s]
    [fence] = [s for s in lines if "llvm_xpu.mfence" in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    p, x, y, out = [s.split("=")[0].strip() for s in (fill, read, other, add)]
    ptr_ty, data_ty = [s.split(" -> ")[-1].split(" loc(")[0].strip() for s in (fill, read)]
    forward = use == "result"
    ty = ptr_ty if forward else data_ty
    elem = read.replace(f"{x} =", "%elem =")
    if use != "capture":
        elem = elem.replace(f"({p},", "(%argp,")
    loop = f"""%stop = arith.constant false
        %res = scf.while (%argp = {p}) : ({ptr_ty}) -> ({ty}) {{
          {"" if forward else elem}
          scf.condition(%stop) {"%argp" if forward else "%elem"} : {ty}
        }} do {{
        ^bb0(%unused: {ty}):
          scf.yield {p} : {ptr_ty}
        }}"""
    body = [refill, fence]
    body.insert(0 if use == "before" else 2, loop)
    if forward:
        body.append(elem.replace("(%argp,", "(%res,"))
    partial = add.replace(f"{out} =", "%partial =").replace(f", {y} :", f", {'%elem' if forward else '%res'} :")
    lines.remove(refill)
    lines[lines.index(other)] = "\n".join([*body, other, partial])
    lines[lines.index(add)] = add.replace(f" {x},", " %partial,")
    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    a, b = [args[-1] for _, args in ops["triton_xpu.gm2lm"]]
    assert (a == b) == (use == "before")
    assert len(ops["triton_xpu.load"]) == 3


@pytest.mark.parametrize("loop", ["for", "while"])
@pytest.mark.parametrize("write_first", [False, True], ids=["tail", "head"])
@pytest.mark.parametrize("carry_b", [False, True], ids=["yield-a", "yield-b"])
def test_refill_across_backedge(tmp_path, monkeypatch, write_first, carry_b, loop):
    # Each trip reads the previous pointer before refilling B. Yielding B
    # keeps it live across both the tail and the head of the loop.
    text, buf, cores = _async_add(tmp_path, monkeypatch)
    lines = text.splitlines()
    fill_a, fill_b = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    load_a, load_b = [s for s in lines if '"triton_xpu.load"' in s]
    [fence] = [s for s in lines if "llvm_xpu.mfence" in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    [store] = [s for s in lines if '"triton_xpu.store"' in s]
    [copy] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
    a, b, total = [s.split("=")[0].strip() for s in (fill_a, fill_b, add)]
    ptr_ty, data_ty = [s.split(" -> ")[-1].split(" loc(")[0].strip() for s in (fill_b, load_a)]

    # Keep the first fence and a seed load outside. The moved fill has
    # its own fence before the current trip's direct read.
    lines[lines.index(load_a)] = "%seed =" + load_a.split("=", 1)[1]
    for moved in (fill_b, load_b, add, store):
        lines.remove(moved)
    body = [load_a.replace(f"({a},", "(%p,"), fill_b, fence, load_b, add]
    if write_first:
        body[:0] = [store.replace(f", {total},", ", %prev,"), copy]
    else:
        body.extend([store, copy])
    bounds = f"""%lo = arith.constant 0 : index
        %hi = arith.constant {3 if write_first else 2} : index
        %step = arith.constant 1 : index"""
    if loop == "for":
        header = f"""%ptr, %last = scf.for %i = %lo to %hi step %step
            iter_args(%p = {a}, %prev = %seed) -> ({ptr_ty}, {data_ty}) {{"""
        tail = f"scf.yield {b if carry_b else a}, {total} : {ptr_ty}, {data_ty}"
    else:
        types = f"{ptr_ty}, {data_ty}, index"
        header = f"""%ptr, %last, %end = scf.while (%q = {a}, %acc = %seed, %it = %lo) : ({types}) -> ({types}) {{
            %more = arith.cmpi slt, %it, %hi : index
            scf.condition(%more) %q, %acc, %it : {types}
          }} do {{
          ^bb0(%p: {ptr_ty}, %prev: {data_ty}, %i: index):"""
        body.append("%next = arith.addi %i, %step : index")
        tail = f"scf.yield {b if carry_b else a}, {total}, %next : {types}"
    lines[lines.index(copy)] = "\n".join([bounds, header, *body, tail, "}"])
    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    src_a, src_b = [args[-1] for _, args in ops["triton_xpu.gm2lm"]]
    [dst] = [args[-1] for _, args in ops["triton_xpu.lm2gm"]]
    assert src_a != src_b and dst != src_a
    assert (dst != src_b) == carry_b


@pytest.mark.parametrize("masked", [False, True], ids=["regular", "masked"])
@pytest.mark.parametrize("forward", [False, True], ids=["direct", "forwarded"])
@pytest.mark.parametrize("wait", ["sync", "none", "early", "late", "joint", "gm"])
def test_consecutive_outputs(tmp_path, monkeypatch, forward, wait, masked):
    mod, buf, cores = _before_pass(_SOFTMAX, monkeypatch, "add_tritonxpu_alloca_pass", is_use_mask_zero=masked)
    text = _snapshot(mod, tmp_path)
    fill, copy = ("gm2lm_mask", "lm2gm_mask") if masked else ("gm2lm", "lm2gm")

    def line(op):
        [match] = [s for s in text.splitlines() if f'"triton_xpu.{op}"' in s]
        return match

    load = line("load")
    value = load.split("=")[0].strip()
    dst, data = line("store").split("(", 1)[1].split(")", 1)[0].split(", ")[:2]
    src = line(fill).split("(", 1)[1].split(",", 1)[0]
    pair = line("store") + "\n" + line(copy)
    assert pair in text and "syncMode = 1" in pair
    # Alloca folds a single-use load/store pair to GM2LM -> LM2GM.
    extra = pair.replace(f"({dst}, {data}", f"({src}, {'%forward' if forward else value}")
    assert extra != pair
    if wait != "sync":
        extra = extra.replace("syncMode = 1", "syncMode = 2")
    if forward:
        extra = load.replace(value + " =", "%forward =") + "\n" + extra
    final = pair.replace("syncMode = 1", "syncMode = 2") if wait == "joint" else pair
    seq = [extra, final]
    if wait in ("early", "late", "joint", "gm"):
        mask = 4 if wait == "gm" else 1
        seq.insert(1 if wait in ("early", "gm") else 2, f"%wait = arith.constant {mask} : i32\nllvm_xpu.mfence %wait")
    ops = _replay(text.replace(pair, "\n".join(seq)), tmp_path, buf, cores, alloca=True)
    [(transfer, src_args)] = ops["triton_xpu." + fill]
    copies = ops["triton_xpu." + copy]
    [first, second] = [args[-1] for _, args in copies]
    if masked:
        assert not ops["triton_xpu.gm2lm"] and not ops["triton_xpu.lm2gm"]
        assert all(args[1] == src_args[1] for _, args in copies)
    assert (first == transfer) == forward
    if forward:
        first = src_args[-1]
    assert {first, second} <= {v for v, _ in ops["triton_xpu.alloca"]}
    assert ops["triton_xpu.store"][-1][1][0] == second
    assert (first == second) == (wait in ("sync", "early"))


@pytest.mark.parametrize("policy", ["regular", "cache", "discrete", "discrete-same"])
def test_async_output_does_not_change_input_eligibility(tmp_path, monkeypatch, policy):
    path = _SOFTMAX.parents[2] / "01/base/add_kernel.ttir"
    mod, buf, cores = _before_pass(path, monkeypatch, "add_tritonxpu_memory_inplace_pass")
    text = _snapshot(mod, tmp_path)
    # Alloca emits the output before the two inputs. Removing the pending
    # output from the candidates must not make the next buffer reusable.
    lines = text.splitlines()
    [_, other] = [i for i, s in enumerate(lines) if '"triton_xpu.gm2lm"' in s]
    if policy == "cache":
        lines[other] = lines[other].replace("cache = false", "cache = true")
    elif policy != "regular":
        state = 0 if policy == "discrete-same" else 2
        lines[other] = lines[other].replace("offsetState = 1", f"offsetState = {state}")
    for i, s in enumerate(lines):
        if '"triton_xpu.store"' in s or '"triton_xpu.lm2gm"' in s:
            lines[i] = s.replace("syncMode = 1", "syncMode = 2")
    ops = _replay("\n".join(lines), tmp_path, buf, cores)
    inputs = {args[-1] for _, args in ops["triton_xpu.gm2lm"]}
    [(_, output)] = ops["triton_xpu.lm2gm"]
    assert output[-1] not in inputs
    assert len(inputs) == (1 if policy == "regular" else 2)


def _lower_local(mod, buffer_len, *, masked=False):
    pm = ir.pass_manager(mod.context)
    passes.convert.add_scf_to_cf(pm)
    xpu.passes.ttxpuir.add_allocate_xpu_shared_memory(pm)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, buffer_len, masked)
    passes.common.add_cse(pm)
    pm.run(mod, "test-alloca-lowering")
    assert mod.verify()


@pytest.mark.parametrize("masked", [False, True], ids=["regular", "masked"])
@pytest.mark.parametrize("strides", [(1, 1), (2, 8), (8, 2), (8, ) * 10], ids=["unit", "wider", "narrower", "repeat"])
def test_reused_local_capacity(tmp_path, monkeypatch, masked, strides):
    # Vary the fixed-stride attributes of disjoint fills in an actual prefix.
    # Each core reads 16 f32 elements. A stride of 8 needs 128 slots even
    # when ten fills reuse the same base (16 * 8**10 used to wrap to zero).
    text, buf, cores = _async_add(tmp_path, monkeypatch, masked=masked)
    name = "triton_xpu.gm2lm_mask" if masked else "triton_xpu.gm2lm"
    lines = text.splitlines()
    first, second = [s for s in lines if f'"{name}"' in s]
    read, other = [s for s in lines if '"triton_xpu.load"' in s]
    [fence] = [s for s in lines if "llvm_xpu.mfence" in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    p, x, y, total = [s.split("=")[0].strip() for s in (first, read, other, add)]

    def strided(fill, n):
        return (fill.replace("offsetState = 1", "offsetState = -1").replace("handwrittenOffsetState = true",
                                                                            "handwrittenOffsetState = false").replace(
                                                                                "fixedStride = 1",
                                                                                f"fixedStride = {n}"))

    # Preserve every load in the sum, and wait before each load.
    lines.remove(first)
    lines.remove(second)
    body = []
    prev = None
    for i, n in enumerate(strides[:-1]):
        body.append(strided(first, n).replace(f"{p} =", f"%p{i} ="))
        body.append(fence)
        body.append(
            read.replace(f"{x} =", f"%x{i} =").replace(f"({p}", f"(%p{i}").replace("stride = 1", f"stride = {n}"))
        if i:
            body.append(add.replace(f"{total} =", f"%sum{i} =").replace(f"{x}, {y}", f"{prev}, %x{i}"))
        prev = f"%sum{i}" if i else f"%x{i}"
    body.extend([
        strided(second, strides[-1]), fence,
        other.replace("stride = 1", f"stride = {strides[-1]}"),
        add.replace(f" {x},", f" {prev},")
    ])
    lines[lines.index(fence):lines.index(add) + 1] = body
    mod = _run_local_pass("\n".join(lines) + "\n", tmp_path, buf, cores)
    ops = _collect(mod, name, "triton_xpu.alloca")
    [(root, _)] = ops["triton_xpu.alloca"]
    assert [args[-1] for _, args in ops[name]] == [root] * len(strides)
    _lower_local(mod, buf, masked=masked)
    llvm = tmp_path / "llvm.mlir"
    mod.create_location_snapshot(str(llvm))
    text = llvm.read_text()
    constants = dict(re.findall(r"(%\w+) = llvm\.mlir\.constant\((-?\d+) : i32\)", text))
    [count] = re.findall(r"llvm\.alloca (%\w+) x f32", text)
    assert int(constants[count]) == 16 * max(strides)
    assert len(_collect(mod, "llvm_xpu.gm2lm_v3")["llvm_xpu.gm2lm_v3"]) == len(strides)


def _check_lowering(mod, buffer_len, masked_output):
    _lower_local(mod, buffer_len)
    ops = _collect(mod, "llvm.alloca", "llvm.getelementptr", "llvm.intr.smax", "llvm.intr.smin", "llvm.mul",
                   "llvm_xpu.gm2lm_v3", "llvm_xpu.lm2gm_v3")
    # CSE gives equal integer constants a common SSA value. The same upper
    # bound must govern both local capacities and the length clamp.
    [(lo, (_, zero))] = ops["llvm.intr.smax"]
    [(clamped, (lower, capacity))] = ops["llvm.intr.smin"]
    assert lower == lo and len(ops["llvm.alloca"]) == 2
    for buf, size in ops["llvm.alloca"]:
        assert size == (capacity, )
        indices = {args[1] for _, args in ops["llvm.getelementptr"] if args[0] == buf}
        assert len(indices) == 16 and zero in indices and capacity not in indices
    [(_, (_, _, read_offset, read_bytes))] = ops["llvm_xpu.gm2lm_v3"]
    [(_, (_, _, write_offset, write_bytes))] = ops["llvm_xpu.lm2gm_v3"]
    assert read_offset == write_offset == zero
    products = dict(ops["llvm.mul"])
    read_count, element_bytes = products[read_bytes]
    assert read_count == clamped
    assert products[write_bytes] == (clamped if masked_output else capacity, element_bytes)


@pytest.mark.parametrize("mode", ["single", "before", "after", "once", "refresh", "nested", "async", "result"])
def test_local_output_after_loop(tmp_path, monkeypatch, mode):
    # A receives X on every trip. C receives 2X on the first trip and is
    # consumed only after exit. A later store to A must not turn 2X into X.
    text, buf, cores = _local_store_loop(tmp_path, monkeypatch, "each")
    lines = text.splitlines()
    init, store = [s for s in lines if '"triton_xpu.store"' in s]
    _, read = [s for s in lines if '"triton_xpu.load"' in s]
    [add] = [s for s in lines if "triton_xpu.vvaddf" in s]
    [copy] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
    [wait] = [s for s in lines if "llvm_xpu.mfence" in s]
    a, c = [s.split("(", 1)[1].split(",")[0] for s in (init, store)]
    first = ["%first = arith.cmpi eq, %i, %lo : index", "scf.if %first {"]
    body = [init, read, add]
    if mode in ("before", "after"):
        # B only exists as a value on trip zero. Moving A's last store
        # across the read of B changes the order of available roots.
        alloc = [s for s in lines if '"triton_xpu.alloca"' in s][-1]
        lines.insert(lines.index(alloc) + 1, "%b =" + alloc.split("=", 1)[1])
        x = read.split("=")[0].strip()
        read_b = read.replace(f"{x} =", "%other =").replace(f"({a},", "(%b,")
        pair = [init, read_b] if mode == "before" else [read_b, init]
        body = [init, *first, init.replace(f"({a},", "(%b,"), read, *pair, add.replace(f"{x},", "%other,"), store, "}"]
    elif mode == "refresh":
        body.append(store)
    else:
        if mode == "once":
            lines[lines.index("%hi = arith.constant 2 : index")] = "%hi = arith.constant 1 : index"
        # Every inner trip writes C, but the outer backedge still matters.
        write = ["scf.for %j = %lo to %hi step %step {", store, "}"] if mode == "nested" else [store]
        body += [*first, *write, "}"]

    drain = [copy]
    if mode == "async":
        assert "syncMode = 1" in copy
        drain = [copy.replace("syncMode = 1", "syncMode = 2"), wait]
    elif mode == "result":
        # A one-lane DMA after exit forwards C's address. The remaining
        # lanes must still hold the first trip's values through this alias.
        [fill] = [s for s in lines if '"triton_xpu.gm2lm"' in s]
        src = fill.split("(", 1)[1].split(",")[0]
        refill = re.sub(r"\([^)]+\)", f"({src}, %one, {c})", fill.split("=", 1)[1], count=1)
        load = read.split("=", 1)[1].replace(f"({a},", "(%alias,")
        drain = [
            "%one = arith.constant dense<1> : tensor<1024xi32, #cluster>", "%alias =" + refill, wait, "%saved =" + load,
            copy.replace(f", {c})", ", %alias)")
        ]
    lines[lines.index(init):lines.index(copy) + 2] = [*body, "}", *drain]
    ops = _replay("\n".join(lines) + "\n", tmp_path, buf, cores)
    stores = [args[0] for _, args in ops["triton_xpu.store"]]
    [(_, outbound)] = ops["triton_xpu.lm2gm"]
    if mode in ("before", "after"):
        assert stores[0] == stores[2] and stores[0] != stores[1]
    if mode == "result":
        alias, args = ops["triton_xpu.gm2lm"][-1]
        assert args[-1] == stores[-1] and ops["triton_xpu.load"][-1][1][0] == outbound[-1] == alias
    else:
        assert outbound[-1] == stores[-1]
    assert (stores[0] == stores[-1]) == (mode in ("once", "refresh"))


def _wide_local_output(tmp_path, monkeypatch, stride):
    # A and C have 32 slots per core. Each trip overwrites C[0:16], but
    # C[16:32] still comes from the first trip. Only a contiguous read is safe
    # if A's next wide fill reuses C. Keep the two DMA sources distinct.
    text, buf, cores = _local_store_loop(tmp_path, monkeypatch, "each")
    lines = text.splitlines()
    init, store = [s for s in lines if '"triton_xpu.store"' in s]
    a, c = [s.split("(", 1)[1].split(",")[0] for s in (init, store)]
    x, y, _ = [s.split("=")[0].strip() for s in lines if "tt.addptr " in s]
    [fill] = [s for s in lines if '"triton_xpu.gm2lm"' in s]
    _, read = [s for s in lines if '"triton_xpu.load"' in s]
    [copy] = [s for s in lines if '"triton_xpu.lm2gm"' in s]
    alloc = next(s for s in lines if '"triton_xpu.alloca"' in s)
    lines.insert(lines.index(alloc), "%dst =" + alloc.split("=", 1)[1])
    wide = fill.split("=", 1)[1].replace("fixedStride = 1", "fixedStride = 2").replace("syncMode = 2", "syncMode = 1")
    wide = wide.replace("handwrittenOffsetState = true",
                        "handwrittenOffsetState = false").replace("offsetState = 1", "offsetState = -1")
    fill_a = re.sub(r", %\w+\) <\{", f", {a}) <{{", wide.replace(f"({x},", f"({y},"))
    fill_c = re.sub(r", %\w+\) <\{", f", {c}) <{{", wide)
    load = read.split("=", 1)[1].replace(f"({a},", f"({c},").replace("stride = 1", f"stride = {stride}")
    save = re.sub(r"\(%\w+, %\w+,", "(%dst, %out,", store, count=1)
    lines[lines.index(store):lines.index(copy) + 2] = [
        "%wide_a =" + fill_a, "%first = arith.cmpi eq, %i, %lo : index", "scf.if %first {", "%wide_c =" + fill_c, "}",
        store, "}", "%out =" + load, save,
        copy.replace(f", {c})", ", %dst)")
    ]
    return lines, buf, cores


@pytest.mark.parametrize("stride", [1, 2])
def test_local_output_after_loop_stride(tmp_path, monkeypatch, stride):
    lines, buf, cores = _wide_local_output(tmp_path, monkeypatch, stride)
    mod = _run_local_pass("\n".join(lines) + "\n", tmp_path, buf, cores)
    first, second, _ = [args[0] for _, args in _collect(mod, "triton_xpu.store")["triton_xpu.store"]]
    assert (first == second) == (stride == 1)
    _lower_local(mod, buf)
    ops = _collect(mod, "llvm.alloca", "llvm_xpu.vgather_mask16_mr1")
    assert len(ops["llvm.alloca"]) == stride
    assert bool(ops["llvm_xpu.vgather_mask16_mr1"]) == (stride == 2)


@pytest.mark.parametrize("masked", [False, True], ids=["regular", "masked"])
def test_dma_no_destination(tmp_path, monkeypatch, masked):
    # Before allocation a dead read has no explicit destination to update.
    mod, _, _ = _before_pass(_SOFTMAX, monkeypatch, "add_tritonxpu_alloca_pass", is_use_mask_zero=masked)
    name = "triton_xpu.gm2lm_mask" if masked else "triton_xpu.gm2lm"
    text = _snapshot(mod, tmp_path)
    [fill] = [line for line in text.splitlines() if f'"{name}"' in line]
    unused = "%unused =" + fill.split("=", 1)[1].replace("fixedStride = 1", "fixedStride = 2")
    assert "fixedStride = 2" in unused
    path = tmp_path / "unused.mlir"
    path.write_text(text.replace(fill, fill + "\n" + unused))
    ctx = mod.context
    mod = ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    assert mod.verify() and len(_collect(mod, name)[name]) == 2
    pm = ir.pass_manager(ctx)
    passes.common.add_cse(pm)
    pm.run(mod, "test-dma-no-destination")
    assert mod.verify() and len(_collect(mod, name)[name]) == 1


@pytest.mark.parametrize("masked", [False, True], ids=["regular", "masked"])
def test_gm2lm_destination_effect(tmp_path, monkeypatch, masked):
    # The load uses the supplied destination directly. CSE must preserve the
    # transfer even though the pointer returned by the transfer has no users.
    text, buf, cores = _async_add(tmp_path, monkeypatch, masked=masked)
    name = "triton_xpu.gm2lm_mask" if masked else "triton_xpu.gm2lm"
    first, _ = [s for s in text.splitlines() if f'"{name}"' in s]
    ptr = first.split("=")[0].strip()
    dest = first.split("(", 1)[1].split(")", 1)[0].split(", ")[-1]
    direct, changes = re.subn(r'"triton_xpu.load"\(' + re.escape(ptr) + r'(?=[,)])', f'"triton_xpu.load"({dest}', text)
    assert changes == 1
    mod = _run_local_pass(direct, tmp_path, buf, cores)
    pm = ir.pass_manager(mod.context)
    passes.common.add_cse(pm)
    pm.run(mod, "test-dma-destination")
    assert mod.verify()
    ops = _collect(mod, name, "triton_xpu.load")
    assert len(ops[name]) == 2
    result, args = ops[name][0]
    (_, load), _ = ops["triton_xpu.load"]
    assert load[0] == args[-1] and load[0] != result


@pytest.mark.parametrize("suffix", [False, True], ids=["direct", "pipeline"])
@pytest.mark.parametrize("tiles", [7, 8])
@pytest.mark.parametrize("index", [0, 1])
def test_tiled_output_after_loop(tmp_path, monkeypatch, tiles, index, suffix):
    # Eight pairs refresh the first vector only. The second vector comes
    # from the wide DMA on trip zero, even though the logical tile is full.
    lines, buf, cores = _wide_local_output(tmp_path, monkeypatch, 1)
    _, store, _ = [s for s in lines if '"triton_xpu.store"' in s]
    [read] = [s for s in lines if '%out =' in s]
    base = store.split("(", 1)[1].split(",")[0]
    lines.insert(
        0, "#pairs = #triton_xpu.cluster<{sizePerCore = [2], coresPerGroup = [64], "
        "groupsPerCluster = [1], order = [0]}>")
    lines[lines.index(store)] = f"""%stop = arith.constant {tiles} : index
        %twos = arith.constant dense<2.0> : tensor<128xf32, #pairs>
        scf.for %j = %lo to %stop step %step {{
          %j32 = arith.index_cast %j : index to i32
          "triton_xpu.store"({base}, %twos, %j32) <{{bf16Tofp32Unordered = false, dtype = 0 : i32,
            operandSegmentSizes = array<i32: 1, 1, 0, 1>, syncMode = 1 : i32, tensorColSize = -1 : si32}}>
            : (tensor<1024x!tt.ptr<f32, 0>, #cluster>, tensor<128xf32, #pairs>, i32) -> ()
        }}"""
    indexed = re.sub(r', %\w+\) <\{', ', %which) <{', read)
    indexed = indexed.replace("1, 1, 0, 0>", "1, 0, 0, 1>").replace("tensor<1024xi1, #cluster>", "i32")
    lines[lines.index(read)] = f"%which = arith.constant {index} : i32\n" + indexed
    mod = _run_local_pass("\n".join(lines) + "\n", tmp_path, buf, cores)
    reuse = tiles == 8 and index == 0
    _, a, c = [args[-1] for _, args in _collect(mod, "triton_xpu.gm2lm")["triton_xpu.gm2lm"]]
    assert (a == c) == reuse
    if suffix:
        pm = ir.pass_manager(mod.context)
        xpu.passes.ttxpuir.add_tritonxpu_cf_to_scf_pass(pm)
        xpu.passes.ttxpuir.add_tritonxpu_loop_grid_pass(pm)
        passes.common.add_cse(pm)
        passes.common.add_licm(pm)
        passes.common.add_symbol_dce(pm)
        pm.run(mod, "test-local-dma-suffix")
        assert mod.verify()
        assert len(_collect(mod, "triton_xpu.gm2lm")["triton_xpu.gm2lm"]) == 3
    _lower_local(mod, buf)
    assert len(_collect(mod, "llvm.alloca")["llvm.alloca"]) == (1 if reuse else 2)
    assert len(_collect(mod, "llvm_xpu.gm2lm_v3")["llvm_xpu.gm2lm_v3"]) == 3
