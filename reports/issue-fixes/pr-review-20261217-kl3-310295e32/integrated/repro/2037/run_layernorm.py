"""Reproduce the four KL3 tests with an already allocated P800 and a pinned XPyTorch bundle.

Does not install packages or change the caller's environment. The control run
intentionally leaves the vendor alignment switch unset. It should fail 4 cases.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

try:
    from scripts.log_archive import LogPath as Path
except ModuleNotFoundError:
    from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = 'XMLIR_LAYER_NORM_ALIGN_GPU'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(buf)
    return h.hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def inputs():
    spec = json.loads((HERE / 'profile.json').read_bytes())
    for name, sha in spec['fixture'].items():
        require(digest(HERE / name) == sha, 'Input changed: ' + name)
    return spec


def verify_files(sdk, package, spec):
    for name, sha in spec['libraries'].items():
        require(digest(sdk / name) == sha, 'SDK mismatch: ' + name)
    for name, sha in spec['compiler'].items():
        require(digest(package / name) == sha, 'FlagTree mismatch: ' + name)
    versions = (sdk / 'torch_xmlir/_versions.txt').read_text()
    require(spec['xmlir'] in versions and spec['xhpc'] in versions, 'Unsupported XPyTorch runtime')


def environment(parent, sdk, package, control, root):
    env = parent.copy()
    for key in ('PYTHONOPTIMIZE', 'TRITON_INTERPRET', 'ENABLE_USE_DOUBLE_DTYPE_BOOL', 'TRITON_LIB',
                'TRITON_LIBDEVICE_PATH', 'TRITON_LIBDEVICE_SDNN_PATH', 'TRITON_XPU_CLANG_PATH',
                'TRITON_OVERRIDE_DIR', 'TRITON_KERNEL_OVERRIDE', 'TRITON_ALWAYS_COMPILE', KEY):
        env.pop(key, None)
    if not control:
        env[KEY] = '1'
    env.update(FLAGTREE_BACKEND='xpu', TRITON_BACKENDS_IN_TREE='1', PYTHONDONTWRITEBYTECODE='1',
               PYTHONNOUSERSITE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', OMP_NUM_THREADS='1',
               OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    env['PYTHONPATH'] = os.pathsep.join((str(sdk), str(package), '/opt/hsp'))
    libs = [sdk / 'xcudart/lib', sdk / 'xpu/so', sdk / 'torch_xmlir', Path(sys.prefix) / 'lib',
            package / 'triton/backends/_xtdk_llvm19/lib']
    paths = [p for p in parent.get('LD_LIBRARY_PATH', '').split(os.pathsep)
             if p and 'xcudart' not in p and p != '/usr/local/xpu/so']
    env['LD_LIBRARY_PATH'] = os.pathsep.join(list(map(str, libs)) + paths)
    for k in ['TRITON_CACHE_DIR', 'TMPDIR', 'XDG_CACHE_HOME', 'FLAGTREE_DSA_CACHE', 'TRITON_DUMP_DIR']:
        (root / k).mkdir()
        env[k] = str(root / k)
    return env


def test_child(sdk, package, spec, control):
    require(os.environ.get(KEY) == (None if control else '1'), 'Wrong process profile')
    import torch
    import torch_xmlir
    import torch_plugin
    import xpytorch_import_hook
    import triton
    from triton._C import libtriton
    import pytest

    for mod in [torch_xmlir, torch_plugin, xpytorch_import_hook]:
        require(Path(mod.__file__).resolve().is_relative_to(sdk), 'SDK module mismatch')
    mapped = {Path(line.split()[-1]).resolve() for line in Path('/proc/self/maps').read_text().splitlines()
              if '/' in line and any(n in line for n in ('_XMLIRC.', 'libxdnn_pytorch', 'libxpucuda',
                                                          'libxpuapi.so', 'libXMLIRRuntime', 'libxpytorch.so',
                                                          'libcudart.so'))}
    require(all(p.is_relative_to(sdk) for p in mapped), 'Mixed runtime libraries')
    require((sdk / 'torch_xmlir/libxdnn_pytorch.so').resolve() in mapped, 'XDNN not loaded')
    require(any('_XMLIRC.' in p.name for p in mapped), 'XMLIR not loaded')
    require(Path(libtriton.__file__).samefile(package / 'triton/_C/libtriton.so'), 'Wrong compiler')
    require(torch.__version__ == spec['torch'] and torch.cuda.device_count() == 1, 'Check Torch/device')
    target = triton.runtime.driver.active.get_current_target()
    require(target.arch == 3 and target.warp_size == 1, 'Requires KL3')
    print('Runtime', spec['xmlir'], 'XHPC', spec['xhpc'], KEY, os.environ.get(KEY, 'unset'))
    torch.set_num_threads(1)
    torch.manual_seed(61)
    return pytest.main(['-q', '-p', 'no:cacheprovider', '--tb=short', str(HERE / 'test_tutorial_low.py')])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, help='Directory containing torch_xmlir, xcudart and xpu')
    parser.add_argument('--package', type=Path, help='Root containing triton from the integrated build')
    parser.add_argument('--control', action='store_true', help='Run the unaligned negative control')
    parser.add_argument('--check', action='store_true', help='Verify input hashes only, without using a device')
    parser.add_argument('--child', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    spec = inputs()
    if args.check:
        print('Verified fixture hashes for', spec['tree'])
        return 0
    if not args.package or not args.sdk:
        parser.error('Provide --package and --sdk for a device run')
    sdk, package = args.sdk.resolve(), args.package.resolve()
    require(sys.version_info[:2] == (3, 10) and __debug__, 'Run with Python 3.10 and assertions enabled')
    card = os.environ.get('XPU_VISIBLE_DEVICES', '')
    require(re.fullmatch('[0-7]', card) and card == os.environ.get('CUDA_VISIBLE_DEVICES'),
            'Select one already allocated device in both visibility variables')
    if args.child:
        verify_files(sdk, package, spec)
        return test_child(sdk, package, spec, args.control)
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, '-B', str(Path(__file__).resolve()), '--child', '--sdk', str(sdk),
               '--package', str(package)] + (['--control'] if args.control else [])
        env = environment(os.environ, sdk, package, args.control, Path(tmp))
        return subprocess.run(cmd, cwd=tmp, env=env, check=False).returncode


if __name__ == '__main__':
    sys.exit(main())
