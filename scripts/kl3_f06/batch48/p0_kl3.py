"""Process-local FlagTree XPU3 extension. The image and its Python files stay read-only."""
import hashlib
import json
import os
import subprocess
import threading
import time
from pathlib import Path

LLVM = 'fb7e115e193767f7e65721af4346874dafe9ad153ed59c8df5dcb412d27305fc'
IMAGE_LIB = '/opt/backend/triton/backends/_xtdk_llvm19/lib'
MODES = {'base': None, 'clear': 'clear', 'pack': 'pack', 'grid': None, 'all': 'both'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(p):
    with p.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
        return h.hexdigest()


class Toolchain:
    def __init__(self, original, exe, lib, destination, identity):
        self.original = original
        self.exe = exe
        self.destination = destination
        self.mode = identity['pass']
        self.key = digest(json.dumps(identity, sort_keys=True).encode())
        self.lib = lib

    def __getattr__(self, key):
        return getattr(self.original, key)

    def codegen_key(self, *args, **kwargs):
        return self.original.codegen_key(*args, **kwargs) + ' kl3-lm-v1:' + self.key

    def downgrade_ir(self, text, backend, *args, **kwargs):
        ir = self.original.downgrade_ir(text, backend, *args, **kwargs)
        if backend != 'xpu' or 'target triple = "xpu3-baidu-none-gnu"' not in ir:
            return ir
        if not ((self.mode != 'pack' and '@llvm.xpu.gm2lm_v3(' in ir and
                 '@llvm.xpu.mfence.v2(' in ir and 'zeroinitializer' in ir) or
                (self.mode != 'clear' and 'insertelement <16 x float>' in ir)):
            return ir
        data = ir.encode()
        env = dict(os.environ)
        env.pop('LD_PRELOAD', None)
        env['LD_LIBRARY_PATH'] = str(self.lib) + os.pathsep + env.get('LD_LIBRARY_PATH', '')
        start = time.monotonic_ns()
        result = subprocess.run([str(self.exe), self.mode], input=data, env=env,
                                capture_output=True, timeout=30, check=True)
        cleared, packed = map(int, result.stderr.decode().split())
        if min(cleared, packed) < 0 or bool(cleared + packed) != bool(result.stdout):
            raise RuntimeError("Unexpected optimizer output")
        out = result.stdout or data
        event = dict(optimizer=self.key, mode=self.mode, before=digest(data), after=digest(out),
                     cleared=cleared, packed=packed, elapsed_ns=time.monotonic_ns() - start)
        stem = 'p0-' + event['before']
        temp = self.destination / (stem + '.%s.%s.tmp' % (os.getpid(), threading.get_ident()))
        temp.write_text(json.dumps(event, sort_keys=True))
        temp.replace(self.destination / (stem + '.json'))
        return out.decode()


def install(mode, destination, lib=IMAGE_LIB):
    flag = MODES[mode]
    identity = {'mode': mode, 'pass': flag, 'exact_grid': mode in ('grid', 'all'),
                'loader': file_sha(Path(__file__))}
    if flag is None:
        return identity
    from triton.backends.xpu import compiler
    original = compiler.llvm19_toolchain
    if isinstance(original, Toolchain):
        raise RuntimeError("Cannot change optimizer in a live compiler")
    exe = Path(__file__).resolve().parent / 'lm-opt'
    lib = Path(lib).resolve()
    if file_sha(lib / 'libLLVM.so.19.1') != LLVM or not os.access(exe, os.X_OK):
        raise RuntimeError("Unexpected LLVM runtime or missing extension")
    identity.update(executable=file_sha(exe), llvm=LLVM)
    compiler.llvm19_toolchain = Toolchain(original, exe, lib, Path(destination).resolve(), identity)
    return dict(identity, key=compiler.llvm19_toolchain.key)

