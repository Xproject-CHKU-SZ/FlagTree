"""Programmable full-K matrix tile with an FX-derived consumer scalar program."""
from functools import lru_cache
import json
import math
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
import time

import torch
import triton
from torch._inductor.lowering import fallback_handler, register_lowering

from ._model_inductor import _value

_producers = set()


def register_projection(target):
    """Declare the input, transposed-weight and optional bias ABI of a linear contraction."""
    _producers.add(target)


def registered(source):
    return source.target in _producers


def descriptor(source, shape, access, leaves, steps):
    """Translate pullbacks to matrix lanes, preserving all outer coordinates."""
    if source.kwargs or len(source.args) not in (2, 3) or (len(source.args) == 3 and source.args[2] is not None):
        return None
    x, w = (_value(n) for n in source.args[:2])
    if not all(isinstance(v, torch.Tensor) and v.dtype == torch.float32 and v.layout == torch.strided
               and v.device.type == 'cuda' and v.is_contiguous() and not v.is_conj() and not v.is_neg()
               and all(type(n) is int and n > 0 for n in v.shape) for v in (x, w)):
        return None
    if (len(shape) < 2 or w.ndim != 2 or x.device != w.device or x.shape[:-1] != shape[:-1]
            or w.size(1) != x.size(-1) or x.numel() >= 2**31 or w.numel() >= 2**31
            or math.prod(shape[:-1])*w.size(0) >= 2**31 or not 16 <= x.size(-1) <= 1024):
        return None
    paths = dict(access)
    if set(paths) != set(leaves):
        return None
    maps = []
    for leaf in leaves:
        axes = paths[leaf].indices
        if (len(axes) != len(shape) or any(start != 0 or axis != i or
                (step != 1 and shape[i] != 1) for i,(start,axis,step) in enumerate(axes[:-1]))):
            return None
        start, axis, step = axes[-1]
        if axis != len(shape)-1 or start < 0 or step < 0 or start + (shape[-1]-1)*step >= w.size(0):
            return None
        maps.append((start, step))
    if len(set(maps)) > 4 or any(op not in _SCALAR and op not in ('input','constant') for op, *_ in steps):
        return None
    return json.dumps(dict(input=list(x.shape), n=w.size(0), width=shape[-1], maps=maps,
                           steps=steps), separators=(',', ':'))


_SCALAR = {
    'mul': '({0} * {1})', 'add': '({0} + {1})', 'sub': '({0} - {1})', 'neg': '(-{0})',
    'abs': 'tl.abs({0})', 'erf': 'libdevice.erf({0})', 'exp': 'tl.exp({0})',
    'log1p': 'libdevice.log1p({0})', 'tanh': 'libdevice.tanh({0})', 'sigmoid': 'tl.sigmoid({0})',
}


@lru_cache(maxsize=128)
def _validated(spec):
    s = json.loads(spec)
    if not isinstance(s, dict) or set(s) != {'input', 'n', 'width', 'maps', 'steps'}:
        raise ValueError('Invalid indexed contraction descriptor')
    shape, n, width = s['input'], s['n'], s['width']
    if (not isinstance(shape, list) or len(shape) < 2 or
            any(type(i) is not int or i <= 0 for i in (*shape, n, width)) or not 16 <= shape[-1] <= 1024
            or max(math.prod(shape), shape[-1]*n, math.prod(shape[:-1])*max(n,width)) >= 2**31):
        raise ValueError('Unsupported indexed contraction shape')
    maps = s['maps']
    if not isinstance(maps, list) or not 1 <= len(maps) <= 8:
        raise ValueError('Invalid consumer maps')
    for access in maps:
        if not isinstance(access, list) or len(access) != 2 or any(type(a) is not int or a < 0 for a in access):
            raise ValueError('Invalid affine column map')
        start, step = access
        if start + (width-1)*step >= n or step >= 2**31:
            raise ValueError('Consumer reads outside the projection')
    if not isinstance(s['steps'], list) or not 1 <= len(s['steps']) <= 72:
        raise ValueError('Invalid scalar program length')
    for i, (op, *args) in enumerate(s['steps']):
        if op == 'input':
            valid = len(args) == 1 and type(args[0]) is int and 0 <= args[0] < len(maps)
        elif op == 'constant':
            valid = len(args) == 1 and type(args[0]) in (int,float) and math.isfinite(args[0])
        else:
            valid = (op in _SCALAR and len(args) == (2 if op in ('mul','add','sub') else 1) and
                     all(type(j) is int and 0 <= j < i for j in args))
        if not valid:
            raise ValueError('Unsupported scalar instruction')
    if s['steps'][-1][0] in ('input','constant'):
        raise ValueError('Expected a scalar computation')
    return s


@lru_cache(maxsize=128)
def _kernel(spec, native_math):
    from torch._inductor.codecache import PyCodeCache
    s = _validated(spec)
    m, k = math.prod(s['input'][:-1]), s['input'][-1]
    width = s['width']
    # All index bounds and scalar opcodes originate in descriptor().
    # One full K contraction per distinct affine column map; no cross-K reassociation.
    expr = ['import triton', 'import triton.language as tl',
            'from torch._inductor.runtime.triton_helpers import libdevice', '@triton.jit',
            'def indexed(X, W, O, BM:tl.constexpr, BN:tl.constexpr):',
            '    row = tl.program_id(0)*BM + tl.arange(0,BM)',
            '    col = tl.program_id(1)*BN + tl.arange(0,BN)',
            f'    kk = tl.arange(0,{max(16,triton.next_power_of_2(k))})',
            f'    lhs = tl.load(X+row[:,None]*{k}+kk[None,:],(row[:,None]<{m}) & (kk[None,:]<{k}),other=0.)']
    values = []
    projected = {}
    for i,(op,*args) in enumerate(s['steps']):
        if op == 'input':
            start, step = s['maps'][args[0]]
            key = (start,step)
            if key not in projected:
                var = f'dot{i}'
                # Wider arithmetic only for a padded tile whose masked last lane overflows.
                padded_last = triton.cdiv(width, 64)*64 - 1
                col = 'col.to(tl.int64)' if (start+padded_last*step)*k+k >= 2**31 else 'col'
                expr.append(f'    rhs{i} = tl.load(W+({start}+{col}[None,:]*{step})*{k}+kk[:,None],'
                            f'(kk[:,None]<{k}) & (col[None,:]<{width}),other=0.)')
                expr.append(f'    {var} = tl.dot(lhs,rhs{i},input_precision="ieee")')
                projected[key] = var
            values.append(projected[key])
        elif op == 'constant':
            values.append(repr(float(args[0])))
        else:
            instruction = 'tl.erf({0})' if native_math and op == 'erf' else _SCALAR[op]
            rhs = instruction.format(*(values[j] for j in args))
            expr.append(f'    v{i} = {rhs}')
            values.append(f'v{i}')
    expr.append(f'    tl.store(O+row[:,None]*{width}+col[None,:],{values[-1]},'
                f'(row[:,None]<{m}) & (col[None,:]<{width}))')
    return PyCodeCache.load('\n'.join(expr)+'\n').indexed


def _output(x, w, spec, bm, bn, native_math=False):
    s = _validated(spec)
    if ((bm,bn) not in ((32,64),(64,64)) or x.dtype != torch.float32 or w.dtype != x.dtype
            or x.device != w.device or x.device.type != 'cuda' or not x.is_contiguous() or not w.is_contiguous()
            or tuple(x.shape) != tuple(s['input']) or tuple(w.shape) != (s['n'], x.shape[-1])
            or x.is_conj() or x.is_neg() or w.is_conj() or w.is_neg()):
        raise ValueError('Indexed contraction operand contract changed')
    return x.new_empty((*x.shape[:-1], s['width']))


@torch.library.custom_op('flagtree_p800::indexed_contraction', mutates_args=())
def _execute(x: torch.Tensor, w: torch.Tensor, spec: str, bm: int, bn: int, native_math: bool = False) -> torch.Tensor:
    out = _output(x, w, spec, bm, bn, native_math)
    m, width = math.prod(out.shape[:-1]), out.size(-1)
    _kernel(spec, native_math)[(triton.cdiv(m,bm), triton.cdiv(width,bn))](
        x,w,out,bm,bn,num_warps=4,num_stages=1,enable_fp_fusion=False)
    return out


_execute.register_fake(_output)
operation = _execute._opoverload
register_lowering(operation,type_promotion_kind=None)(fallback_handler(operation,add_to_fallback_set=False))


@lru_cache(maxsize=128)
def price(device, spec, tf32, precision):
    """Isolate compilation/autotuning from FakeTensor dispatch and the user's stream."""
    with tempfile.TemporaryDirectory(prefix='f06-tile-') as temp:
        result = Path(temp)/'result.json'
        script = ('import f06; f06.activate(); ' if Path(__file__).parent.parent.name == '_vendor' else '')
        script += ('from triton.experimental.graph_fusion._indexed_contraction import _calibrate; '
                   '_calibrate()')
        try:
            env=dict(os.environ, TORCHINDUCTOR_COMPILE_THREADS='1')
            run = subprocess.run([sys.executable,'-c',script,str(result)],input=json.dumps([device,spec,tf32,precision]),
                                 text=True, env=env, stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=100)
            if run.returncode or not result.is_file():
                return dict(reason='calibration_process_failed', detail=str(run.stderr)[-600:])
            return json.loads(result.read_text())
        except (OSError, subprocess.TimeoutExpired) as error:
            return dict(reason='calibration_unavailable', detail=str(error)[:400])


def _calibrate():
    from ._p800_graph_fusion import evaluate, _EAGER
    device, spec, tf32, precision = json.load(sys.stdin)
    s = json.loads(spec)
    torch.set_num_threads(1)
    torch.cuda.set_device(device)
    torch.set_float32_matmul_precision(precision)
    torch.backends.cuda.matmul.allow_tf32 = tf32
    def point(p):
        views = [p[...,o:o+st*s['width']:st] if st else p[...,o:o+1].expand(*p.shape[:-1],s['width'])
                 for o,st in s['maps']]
        return evaluate(s['steps'],views,_EAGER.__getitem__,float)
    def timed(fn):
        measurements = []
        for i in range(6):
            torch.cuda.synchronize()
            start = time.perf_counter_ns()
            fn()
            torch.cuda.synchronize()
            if i:
                measurements.append((time.perf_counter_ns()-start)/1.e6)
        return median(measurements)
    result = dict(reason='no_valid_emission', attempts=[])
    required = 4*(math.prod(s['input']) + s['input'][-1]*s['n'] +
                  math.prod(s['input'][:-1])*(s['n'] + 3*s['width']))
    try:
        if required > torch.cuda.mem_get_info()[0]//2:
            raise RuntimeError('insufficient scratch for whole-shape calibration')
        rng = torch.Generator().manual_seed(81237)
        with torch.inference_mode():
            x = torch.randn(s['input'],generator=rng).cuda()
            w = (torch.randn(s['n'],s['input'][-1],generator=rng)/math.sqrt(s['input'][-1])).cuda()
            scalar = torch.compile(point, backend='inductor', dynamic=False, fullgraph=True)
            def separate():
                return scalar(torch.nn.functional.linear(x,w))
            ref = separate()
            result['separate_ms'] = timed(separate)
            modes = (False,True) if any(op == 'erf' for op,*_ in s['steps']) else (False,)
            for bm,bn,native in ((bm,64,mode) for bm in (32,64) for mode in modes):
                rec = dict(tile=[bm,bn], math='intrinsic' if native else 'default')
                try:
                    def direct():
                        return _execute(x,w,spec,bm,bn,native)
                    got = direct()
                    torch.cuda.synchronize()
                    rec['fused_ms'] = timed(direct)
                    bits = (got.view(torch.int32) != ref.view(torch.int32)).sum().item()
                    rec.update(different_bits=bits,max_abs=(got-ref).abs().max().item())
                    if bits == 0:
                        # Exercise cancellation, exact zeros and a second distribution
                        # before a profitable result can replace a precision boundary.
                        challenge = x.neg().contiguous()
                        flat = challenge.view(-1, challenge.size(-1))
                        flat[::5] = 0.
                        flat[1::5,::2] = 1024.
                        flat[1::5,1::2] = -1024.
                        second = _execute(challenge,w,spec,bm,bn,native)
                        gold = scalar(torch.nn.functional.linear(challenge,w))
                        rec['challenge_different_bits'] = (second.view(torch.int32) != gold.view(torch.int32)).sum().item()
                        del challenge, flat, second, gold
                        if not rec['challenge_different_bits'] and ('fused_ms' not in result or rec['fused_ms'] < result['fused_ms']):
                            result.update(tile=[bm,bn], native_math=native, fused_ms=rec['fused_ms'], reason=None)
                except Exception as exc:
                    rec['error'] = str(exc)[-700:]
                result['attempts'].append(rec)
    except Exception as exc:
        result['detail'] = str(exc)[-700:]
    Path(sys.argv[1]).write_text(json.dumps(result))
