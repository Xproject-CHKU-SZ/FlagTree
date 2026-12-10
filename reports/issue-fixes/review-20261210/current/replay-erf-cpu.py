"""Replay both scalar source functions on CPU against C99 FP64 erf."""
import ctypes as ct
import json
import math
import re
import struct
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
out = {}
def as_f32(x):
    return ct.c_float(x).value

def source_function(text):
    match = re.search(r'^__device__ inline float erf\(float x\) \{.*?^\}', text, re.S | re.M)
    assert match is not None
    return (match.group().replace('__device__ inline float erf(', 'extern "C" float check_erf(')
            .replace('fabs(', '::fabsf(').replace('exp(', '::expf('))

def compare(inputs, name, functions):
    count = 0
    changed = 0
    outside = {key: 0 for key in functions}
    max_err = {key: 0 for key in functions}
    special = {key: {'nan_mismatch':0, 'infinity_mismatch':0, 'signed_zero_mismatch':0} for key in functions}
    for x in inputs:
        count += 1
        ref = math.erf(x)
        ys = []
        for key, f in functions.items():
            y = f(x)
            ys.append(y)
            if math.isnan(x):
                special[key]['nan_mismatch'] += not math.isnan(y)
            elif math.isinf(x):
                special[key]['infinity_mismatch'] += (y != ref)
            else:
                assert math.isfinite(y)
                error = abs(y - ref)
                outside[key] += error > 6e-7
                max_err[key] = max(max_err[key], error)
                if x == 0.:
                    special[key]['signed_zero_mismatch'] += struct.pack('f', y) != struct.pack('f', x)
        changed += not (math.isnan(ys[0]) and math.isnan(ys[1])) and struct.pack('f',ys[0]) != struct.pack('f',ys[1])
    out[name] = dict(total=count, changed=changed, outside_abs_6e_7=outside,
                     max_abs_vs_cpu_fp64=max_err, special=special)
    assert outside['after'] == 0 and not any(special['after'].values())

with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    functions = {}
    import sys
    srcs = {'before':Path(sys.argv[1]), 'after':Path(sys.argv[2])}
    for key, path in srcs.items():
        src = tmp / (key+'.cc')
        so = tmp / (key+'.so')
        src.write_text('#include <cmath>\n'+source_function(path.read_text()))
        subprocess.run(['g++','-fPIC','-shared','-O3','-march=native','-ffp-contract=fast',src,'-o',so],check=True)
        f = ct.CDLL(str(so)).check_erf
        f.argtypes, f.restype = [ct.c_float], ct.c_float
        functions[key] = f
    compare((struct.unpack('e',struct.pack('H',i))[0] for i in range(65536)),'all_fp16_bit_patterns',functions)
    compare((struct.unpack('f',struct.pack('I',i<<16))[0] for i in range(65536)),'all_bf16_bit_patterns',functions)
    compare((as_f32(i/50000.) for i in range(-500000,500001)),'fp32_dense_minus10_to10',functions)
    # Two neighbours either side of each signed binary exponent transition.
    points = {sign | (exp << 23) | mant for sign in (0,1<<31) for exp in range(256)
              for mant in (0,1,2,(1<<23)-2,(1<<23)-1)}
    compare((struct.unpack('f',struct.pack('I',i))[0] for i in sorted(points)), 'fp32_exponent_boundaries', functions)
out['scope'] = 'CPU build of extracted original XPU scalar body using host expf and fabsf, no tolerance on specials. Device math is checked separately.'
(here/'cpu-source-results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:{'n':v['total'],'after_abs':v['max_abs_vs_cpu_fp64']['after'],
                     'before_abs':v['max_abs_vs_cpu_fp64']['before']} for k,v in out.items() if isinstance(v,dict)}))
