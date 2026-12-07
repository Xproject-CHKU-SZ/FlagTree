"""Specialize a KL3 row loader from a checked scalar SSA expression."""
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import struct

BINARY = {'add': '+', 'sub': '-', 'mul': '*'}
UNARY = {'neg', 'abs'}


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
    if (not shape or len(shape) > len(output) or aligned[-1] != output[-1]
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
    padded = (n+15)//16*16
    if (rows*n > 2**31-1 or padded*len(shapes)*4 > 6144 or not math.isfinite(eps)
            or (kind == 'softmax' and not 2 <= n <= 256)
            or (kind == 'layernorm' and (n%64 or n > 768))):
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
    for i in range(len(shapes)):
        source.append(f'    __simd__ float t{i}[{padded}];')
    if kind == 'layernorm':
        source.append(f'    __shared__ __simd__ float w[{n}], s[{n}];')
        if affine in (1,2): source.append(f'    promote_vector(W, w, {n});')
        if affine in (1,3): source.append(f'    promote_vector(S, s, {n});')
        if affine:
            source.extend(('    mfence();','    sync_cluster();'))
    programs = min(12, rows) if kind == 'softmax' else (rows+63)//64
    if kind == 'softmax':
        loop = f'int row=pid*core_num()+core_id(); row<{rows}; row+={programs}*core_num()'
    else:
        loop = f'int row=pid*64+core_id(); row<{rows} && row<(pid+1)*64; row+=core_num()'
    source.append(f'    for ({loop}) {{')
    for i, index in enumerate(maps):
        if n != padded:
            source.append(f'        vstore_lm_float32x16(t{i}+{padded-16}, (float32x16_t)0.f);')
    if n != padded:
        source.append('        mfence_lm();')
    for i, index in enumerate(maps):
        source.append(f'        GM2LM(X{i}+({index})*{n}, t{i}, {n}*sizeof(float));')
    source.extend(('        mfence_lm();',f'        for (int k=0; k<{n}; k+=16) {{'))
    for i,(op,*a) in enumerate(steps):
        if op == 'input': expr=f'vload_lm_float32x16(t{a[0]}+k)'
        elif op == 'constant': expr=f'(float32x16_t){float(a[0]).hex()}f'
        elif op in BINARY: expr=f'v{a[0]} {BINARY[op]} v{a[1]}'
        elif op == 'neg': expr=f'-v{a[0]}'
        else: expr=f'vabs_float32x16(v{a[0]})'
        source.append(f'            float32x16_t v{i} = {expr};')
    source.append(f'            vstore_lm_float32x16(t0+k, v{len(steps)-1});')
    source.extend(('        }','        mfence_lm();'))
    if dual: source.append(f'        LM2GM(t0, R+row*{n}, {n}*sizeof(float));\n        mfence();')
    if kind == 'softmax':
        if n != padded:
            # Apply the neutral element after all prologue arithmetic, including negative scales.
            source.append(f'        for (int k={n}; k<{padded}; ++k) t0[k]=-__builtin_inff();\n        mfence_lm();')
        source.extend(('        F peak=(F)-__builtin_inff();',f'        for (int k=0;k<{n};k+=16) peak=vvmax_float32x16(peak,vload_lm_float32x16(t0+k));',
                       f'        F sums=row_exps(t0,{n},vrmax_float32x16(peak));','        mfence_lm();',
                       f'        store_probs(t0,Y+row*{n},{n},row_inverse(sums));'))
    else:
        source.append(f'        finish_model_row<float,{affine}>(t0,Y+row*{n},w,s,{n},{float(eps).hex()}f);')
    source.extend(('    }','}'))
    base = '_p800_vector_rows.xpu' if kind == 'softmax' else '_p800_layernorm.xpu'
    return Path(__file__).with_name(base).read_text()+'\n'+'\n'.join(source)+'\n'


@lru_cache(None)
def raw_handle(spec):
    import triton.experimental.tle as tle
    def entry(*args):
        pass
    entry.__name__ = symbol(spec)
    return tle.raw.dialect('xpu3', source=native_source(spec))(entry)
