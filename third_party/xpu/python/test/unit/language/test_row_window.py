"""Offline KL3 regression for a multi-row reduction with a sliced output."""
import re

import pytest
import triton
import triton.language as tl
from triton.backends import llvm19_toolchain
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource


@triton.jit
def _row_softmax(x, ROWS: tl.constexpr, WIDTH: tl.constexpr, BLOCK: tl.constexpr, COLS: tl.constexpr):
    row = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    col = tl.arange(0, COLS)[None, :]
    valid = (row < ROWS) & (col < WIDTH)
    offsets = row * WIDTH + col
    v = tl.load(x + offsets, valid, other=-float('inf')).to(tl.float32)
    peak = tl.max(v, 1)
    num = tl.exp(v - peak[:, None])
    den = tl.sum(tl.where(valid, num, 0.), 1)
    tl.store(x + offsets, num / den[:, None], valid)


def _compile(dtype, block=128, cols=16, width=12, scalar=True):
    src = ASTSource(_row_softmax, signature={'x': '*' + dtype},
                    constexprs=dict(ROWS=144, WIDTH=width, BLOCK=block, COLS=cols), attrs={(0, ):
                                                                                           [('tt.divisibility', 16)]})
    return triton.compile(
        src, target=GPUTarget('cuda', 3, 1), options=dict(is_sdnn=False, num_warps=8, num_stages=1,
                                                          buffer_size_limit=512, isCloseVectorization=scalar))


def _single_row_stores(asm, store, pattern, load_count):
    """Find stores on the path from the last input DMA to the output DMA."""
    # The scheduler can print the loop latch (output) before the loop body.
    # Resolve local control flow, treating a normal call as returning in place.
    code = []
    labels = {}
    spills = set()
    for line in asm.splitlines():
        text = line.partition('#')[0].strip()
        if text.startswith('.Lfunc_end'):
            break
        if text.endswith(':'):
            labels[text[:-1]] = len(code)
        elif text and not text.startswith('.'):
            # Folded stack spills use the same mnemonic as FP32 output stores.
            if re.search(r'#\s+\d+-byte (?:Folded )?Spill\b', line):
                spills.add(len(code))
            code.append(text)
    entry = labels['_row_softmax']
    successors = []
    for i, text in enumerate(code):
        op = text.split()[0]
        edges = [] if op in ('exit', 'j') else [i + 1]
        if op == 'j' or op.partition('.')[0] in ('beq', 'bneq', 'blt', 'ble', 'bgt', 'bge'):
            label = text.split()[-1]
            assert label in labels, text
            edges.append(labels[label])
        else:
            assert '.LBB' not in text and op not in ('br', 'jr', 'ret'), text
        assert all(dst < len(code) for dst in edges), text
        successors.append(edges)

    def reachable(start, *, skip=None, stop=None):
        seen = set()
        todo = [start]
        while todo:
            i = todo.pop()
            if i == skip or i in seen:
                continue
            seen.add(i)
            if i != stop:
                todo.extend(successors[i])
        return seen

    loads = {i for i, text in enumerate(code) if text.split()[0] == 'l_gm2lm'}
    output, = (i for i, text in enumerate(code) if text.split()[0] == 's_lm2gm')
    assert len(loads) == load_count and output in reachable(entry)
    # Each valid input must dominate the output, including masked column loads.
    for start in [entry, *successors[output]]:
        assert all(output not in reachable(start, skip=i) for i in loads)
    # Use the last load in execution order. Exclude padding stores and stop
    # before following the output's backedge into the next row.
    last, = (i for i in loads if reachable(i, stop=output) & loads == {i})
    stores = []
    for i in reachable(last, stop=output):
        if i in spills or code[i].split()[0] != store:
            continue
        match = re.fullmatch(pattern, code[i])
        assert match and output not in reachable(last, skip=i), code[i]
        stores.append(match.groups())
    return stores


def _check_row_stores(asm, store, size, cols, width):
    # Input padding also stores two lanes. Only inspect the computed values
    # between the final input DMA and the first output DMA.
    loads = list(re.finditer(r'^\s*l_gm2lm\b', asm, re.M))
    copies = list(re.finditer(r'^\s*s_lm2gm\b', asm, re.M))
    # Count rows independently of the scalar stores under test. With
    # per-element predicates, only valid columns generate DMAs in either
    # direction. A block copy instead transfers one row at a time.
    if len(copies) in (width, 2 * width):
        rows = len(copies) // width
        assert len(loads) == len(copies)
    else:
        rows = len(copies)
        assert rows in (1, 2)
        assert len(loads) == rows or (rows == 1 and len(loads) == width)
    pattern = r'^\s*' + re.escape(store) + r'\s+r\d+,\s*(-?\d+)\((r\d+)\)\s*$'
    if len(copies) == 1:
        stores = _single_row_stores(asm, store, pattern, len(loads))
    else:
        # Multiple output DMAs follow the contiguous region of scalar stores.
        assert loads[-1].end() < copies[0].start()
        stores = re.findall(pattern, asm[loads[-1].end():copies[0].start()], re.M)
    assert len(stores) == 2 * rows
    assert len({reg for _, reg in stores}) == 1
    expected = [(r * cols + c) * size for r in range(rows) for c in range(2)]
    assert sorted(int(delta) for delta, _ in stores) == expected


@pytest.mark.parametrize('cols,width', [(16, 12), (32, 28)])
@pytest.mark.parametrize('dtype,store,size', [('fp32', 'storeli.w', 4), ('fp16', 'store.h', 2), ('bf16', 'store.h', 2)])
def test_row_slice_store(dtype, store, size, cols, width, tmp_path, monkeypatch):
    # Inspect the kernel without launching an unsafe baseline image.
    assembly = []
    original = llvm19_toolchain.llir_to_asm

    def capture(*args, **kwargs):
        result = original(*args, **kwargs)
        assembly.append(result.decode() if isinstance(result, bytes) else result)
        return result

    monkeypatch.setattr(triton.knobs.cache, "dir", str(tmp_path))
    monkeypatch.setattr(llvm19_toolchain, "llir_to_asm", capture)
    _compile(dtype, 128, cols, width, True)
    assert len(assembly) == 1
    _check_row_stores(assembly[0], store, size, cols, width)
