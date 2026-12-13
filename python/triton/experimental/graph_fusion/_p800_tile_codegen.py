"""Specialize a KL3 row loader from a checked scalar SSA expression."""
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import struct

BINARY = {'add': '+', 'sub': '-', 'mul': '*'}
UNARY = {'neg', 'abs'}


_SOFTMAX_CHUNK = 128
_ROW_FLOATS = 1536
NORM_WIDTHS = range(64, _ROW_FLOATS + 1, 64)


def fits_row_inputs(width, arity):
    return (width + 15) // 16 * 16 * arity <= _ROW_FLOATS


def _norm_stripes(width, dense):
    # Keep the result row in LM when possible. Otherwise partition its
    # storage between dense inputs and stage the result through R or Y.
    if dense * width <= _ROW_FLOATS:
        return width, False
    if width + (dense - 1) * 128 <= _ROW_FLOATS:
        return 128, False
    return width // (64 * dense) * 64, True


def uses_welford(eps):
    # Preserve the established SDK path outside normal positive FP32 epsilons.
    return 2.0**-126 <= eps <= float.fromhex('0x1.fffffep127')


def norm_rows_per_program(rows):
    # Spread short matrices over KL3's 12 clusters. A program owns at most 64 rows.
    return min(64, (rows + 11) // 12)


def _norm_parts(rows, width):
    # Measured KL3 native_layer_norm dispatch for contiguous FP32 rows.
    # Use the full tensor's row count, not the number assigned to one program.
    if width <= 768:
        return 1
    return 4 if rows < min(384, 304 + width // 16) else 2


def fits_softmax(width, arity):
    return 2 <= width <= 2**31 - 1 and 1 <= arity <= 4


def validate_expression(steps, arity):
    if not 1 <= len(steps) <= 32 or not 1 <= arity <= 4:
        raise ValueError('Invalid tile expression size')
    for i, (op, *args) in enumerate(steps):
        if op == 'input' and len(args) == 1 and type(args[0]) is int and 0 <= args[0] < arity:
            continue
        if op == 'constant' and len(args) == 1 and type(args[0]) in (float, int):
            if math.isfinite(struct.unpack('f', struct.pack('f', args[0]))[0]):
                continue
        if (op in BINARY and len(args) == 2 or op in UNARY and len(args) == 1) and all(
                type(j) is int and 0 <= j < i for j in args):
            continue
        raise ValueError(f'Invalid tile expression instruction {i}')


def row_index(shape, output):
    """Project output row coordinates onto the non-broadcast input axes."""
    aligned = (1,) * (len(output) - len(shape)) + tuple(shape)
    if (not shape or len(shape) > len(output)
            or any(a != b and a != 1 for a, b in zip(aligned, output))):
        raise ValueError('Incompatible dense row broadcast')
    if aligned[:-1] == tuple(output[:-1]):
        return 'row'
    # Collapse runs of consecutive preserved coordinates into a single term.
    terms = []
    kept = 1
    for i, (a, b) in enumerate(zip(aligned[:-1], output[:-1])):
        if a == b:
            kept *= a
        if kept > 1 and (i == len(output)-2 or aligned[i+1] != output[i+1]):
            div = math.prod(output[i+1:-1])
            stride = math.prod(aligned[i+1:-1])
            coord = 'row' if div == 1 else f'(row / {div})'
            if math.prod(output[:i+1]) > kept:
                coord = f'({coord} % {kept})'
            terms.append(coord if stride == 1 else f'({coord} * {stride})')
            kept = 1
    return ' + '.join(terms) or '0'


def symbol(spec):
    return 'kl3_tile_' + hashlib.sha256(spec.encode()).hexdigest()[:20]


def native_source(spec):
    kind, steps, shapes, dual, affine, eps = json.loads(spec)
    validate_expression(steps, len(shapes))
    if kind not in ('softmax', 'layernorm') or affine not in range(4) or type(dual) is not bool:
        raise ValueError('Invalid reduction')
    if not all(s and all(type(n) is int and n > 0 for n in s) for s in shapes):
        raise ValueError('Expected positive static shapes')
    rank = max(map(len, shapes))
    shape = tuple(map(max, zip(*[([1]*(rank-len(s))+s) for s in shapes])))
    rows, n = math.prod(shape[:-1]), shape[-1]
    maps = [row_index(s, shape) for s in shapes]
    scalars = {i for i, s in enumerate(shapes) if s[-1] == 1}
    padded = (n+15)//16*16
    if (rows*n > 2**31-1 or not math.isfinite(eps)
            or (kind == 'softmax' and not fits_softmax(n, len(shapes)))
            or (kind == 'layernorm' and n not in NORM_WIDTHS)):
        raise ValueError('Unsupported row tile')
    names = [f'X{i}' for i in range(len(shapes))]
    prefix = 'const _global_ptr_ float *'
    args = [prefix+x for x in names]
    if affine in (1,2): args.append(prefix+'W')
    if affine in (1,3): args.append(prefix+'S')
    if dual: args.append('_global_ptr_ float *R')
    args.extend(('_global_ptr_ float *Y','int pid'))
    source = [f'extern "C" __device__ void {symbol(spec)}({", ".join(args)}) {{',
              '    #pragma clang fp contract(off)']
    norm = kind == 'layernorm'
    dense = [i for i in range(len(shapes)) if i not in scalars]
    chunk, spill = _norm_stripes(n, len(dense)) if norm else (_SOFTMAX_CHUNK, False)
    chunked = chunk < n if norm else not fits_row_inputs(n, len(shapes))
    streaming = not norm and chunked and padded + (len(shapes) - 1) * chunk > _ROW_FLOATS
    first = dense[0] if norm else 0
    local = [f't{i}' for i in range(len(shapes))]
    local[first] = 't0'
    for i, buf in enumerate(local):
        if norm and i in scalars:
            continue
        if spill and i != first:
            local[i] = f't0+{dense.index(i) * chunk}'
            continue
        size = chunk if chunked and (i != first or streaming) else padded
        if i and i in scalars:
            size = 16
        source.append(f'    __simd__ float {buf}[{size}];')
    if kind == 'layernorm':
        source.append(f'    __shared__ __simd__ float w[{n}], s[{n}];')
        if affine in (1, 2):
            source.append(f'    if (core_id() == 0) GM2SM_ASYNC(W, w, {n} * sizeof(float));')
        if affine in (1, 3):
            source.append(f'    if (core_id() == 1) GM2SM_ASYNC(S, s, {n} * sizeof(float));')
        if affine:
            source.extend(('    mfence_sm_gm();', '    sync_cluster();'))
    if kind == 'softmax':
        programs = min(12, rows)
        loop = f'int row=pid*core_num()+core_id(); row<{rows}; row+={programs}*core_num()'
    else:
        block = norm_rows_per_program(rows)
        loop = f'int row=pid*{block}+core_id(); row<{rows} && row<(pid+1)*{block}; row+=core_num()'
    source.append(f'    for ({loop}) {{')
    # A singleton last axis supplies one float per projected row. Capture
    # it before the stripe loop, since t0 is also the result buffer.
    for i in sorted(scalars):
        # At most four inputs and at least 64 columns for LayerNorm.
        dst = f't0+{16*i}' if norm else local[i]
        source.append(f'        GM2LM(X{i}+({maps[i]}), {dst}, sizeof(float));')
    if scalars:
        source.append('        mfence_lm();')
        for i in sorted(scalars):
            value = f't0[{16*i}]' if norm else f't{i}[0]'
            source.append(f'        float32x16_t scalar{i} = (float32x16_t){value};')
        if norm:
            source.append('        mfence_lm();')
    offset, count, tail = '', str(n), padded - 16
    if chunked:
        # Stage extra operands one stripe at a time. Keep the result in
        # t0 if it fits, otherwise use the row's existing output buffer.
        index_type = 'int64_t' if streaming else 'int'
        source.extend(('        #pragma clang loop unroll(disable)',
                       f'        for ({index_type} col=0; col<{n}; col+={chunk}) {{',
                       f'            int count = {n}-col < {chunk} ? {n}-col : {chunk};'))
        if not streaming and not spill:
            local[first] = 't0+col'
        offset, count, tail = '+col', 'count', tail % chunk
    begin = len(source)
    if n != padded:
        for i, buf in enumerate(local):
            if i in scalars:
                continue
            source.append(f'        vstore_lm_float32x16({buf}+{tail}, (float32x16_t)0.f);')
        source.append('        mfence_lm();')
    for i, index in enumerate(maps):
        if i in scalars:
            continue
        source.append(f'        GM2LM(X{i}+({index})*{n}{offset}, {local[i]}, {count}*sizeof(float));')
    source.extend(('        mfence_lm();',f'        for (int k=0; k<{count}; k+=16) {{'))
    for i,(op,*a) in enumerate(steps):
        if op == 'input':
            expr = f'scalar{a[0]}' if a[0] in scalars else f'vload_lm_float32x16({local[a[0]]}+k)'
        elif op == 'constant': expr=f'(float32x16_t){float(a[0]).hex()}f'
        elif op in BINARY: expr=f'v{a[0]} {BINARY[op]} v{a[1]}'
        elif op == 'neg' and kind == 'layernorm':
            # A floating negation on KL3 flushes subnormals and canonicalizes
            # NaNs in the residual. Preserve all bits except the sign.
            expr = f'(float32x16_t)svxor_uint32x16(0x80000000u, (uint32x16_t)v{a[0]})'
        elif op == 'neg': expr=f'-v{a[0]}'
        else: expr=f'vabs_float32x16(v{a[0]})'
        source.append(f'            float32x16_t v{i} = {expr};')
    source.append(f'            vstore_lm_float32x16({local[first]}+k, v{len(steps)-1});')
    source.extend(('        }','        mfence_lm();'))
    if streaming or spill:
        temp = 'R' if dual else 'Y'
        source.extend((f'        LM2GM(t0, {temp}+row*{n}+col, count*sizeof(float));', '        mfence();'))
    if chunked:
        source[begin:] = ['    ' + line for line in source[begin:]]
        source.append('        }')
    if streaming:
        # Each core processes exactly the rows it just wrote. The native
        # implementation reads the current stripe before overwriting it.
        source.append('    }')
        source.append(f'    kl3_row_softmax_f32({temp}, Y, pid, {programs}, {rows}, {n});')
    else:
        if spill:
            # The same core owns every stripe of this row. All writes
            # completed above before reloading for the full-row reduction.
            source.append(f'        GM2LM({temp}+row*{n}, t0, {n}*sizeof(float));\n        mfence_lm();')
        elif dual: source.append(f'        LM2GM(t0, R+row*{n}, {n}*sizeof(float));\n        mfence();')
        if kind == 'softmax':
            if n != padded:
                # Apply the neutral element after all prologue arithmetic, including negative scales.
                source.append(f'        for (int k={n}; k<{padded}; ++k) t0[k]=-__builtin_inff();\n        mfence_lm();')
            source.extend(('        F peak=(F)-__builtin_inff();',f'        for (int k=0;k<{n};k+=16) peak=vvmax_float32x16(peak,vload_lm_float32x16(t0+k));',
                           f'        F sums=row_exps(t0,{n},vrmax_float32x16(peak));','        mfence_lm();',
                           f'        store_probs(t0,Y+row*{n},{n},row_inverse(sums));'))
        elif uses_welford(eps):
            source.append(f'        finish_welford_row<{affine}>(t0,Y+row*{n},w,s,{n},{float(eps).hex()}f);')
        else:
            source.append(f'        finish_model_row<float,{affine},{_norm_parts(rows, n)}>(t0,Y+row*{n},w,s,{n},{float(eps).hex()}f);')
        source.append('    }')
    source.append('}')
    base = '_p800_vector_rows.xpu' if kind == 'softmax' else '_p800_layernorm.xpu'
    return Path(__file__).with_name(base).read_text()+'\n'+'\n'.join(source)+'\n'


@lru_cache(None)
def raw_handle(spec):
    import triton.experimental.tle as tle
    def entry(*args):
        pass
    entry.__name__ = symbol(spec)
    return tle.raw.dialect('xpu3', source=native_source(spec))(entry)

