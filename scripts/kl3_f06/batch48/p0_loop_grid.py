"""Split the XPU LoopGrid specialization from the physical launch extent.

The audited backend takes gridX/Y/Z as runtime arguments. Its only shape-
specific code path uses the 12-cluster interleave layout. Leave that case,
unfamiliar runtimes and non-vector programs to the unmodified launch path.
"""
from functools import lru_cache
import hashlib
from pathlib import Path

ABI = {
    'runtime/jit.py': '7401c43ee53ae1d763d240662b37ab5732b1d68ba130d13f36ef93d9a7f7cd7e',
    'compiler/compiler.py': '546ea79edd9c96038d291c3f614d38de0b9a1cefb90420eaae0001731f3fb844',
    'backends/xpu/compiler.py': 'caf7351a926a2156fafff589c49efe488ad5b9139455e59821b0da7d1d595927',
    'backends/xpu/driver.py': 'c638150a2e23c0bf4240ef1cf1d59ee58ea715b899500f2037c2fe4cdccd1d8e',
}
COMPILE_GRID = (1, 1, 1)


@lru_cache(maxsize=2)
def supported(package_file):
    root = Path(package_file).resolve().parent
    try:
        return all(hashlib.sha256((root / name).read_bytes()).hexdigest() == sig
                   for name, sig in ABI.items())
    except OSError:
        return False


def ordinary_metadata(meta, groups):
    return (getattr(meta, 'arch', None) == 3
            and getattr(meta, 'isCloseClusterLoopGrid', None) is False
            and getattr(meta, 'isCloseCoreTiling', None) is False
            and getattr(meta, 'isClusterOneCoreActOnly', None) is False
            and getattr(meta, 'is_sdnn', None) is False and getattr(meta, 'is_tle', None) is False
            and getattr(meta, 'dense_block', None) == 0 and getattr(meta, 'groups_per_cluster', None) == groups
            and getattr(meta, 'core_num', None) == 64 and tuple(getattr(meta, 'grid', ())) == COMPILE_GRID)


def launch_vector(fn, programs, args, groups=1):
    if type(groups)!=int or groups not in (1,2,4,8):raise ValueError("Unsupported core grouping")
    extra={"groups_per_cluster":groups} if groups!=1 else {}
    import triton
    from triton.runtime import driver

    def ordinary():
        return fn[(programs,)](*args, num_warps=4, num_stages=1, **extra)

    if type(programs) is not int or programs <= 0:
        raise ValueError("Invalid vector extent")
    if programs == 12 or not supported(triton.__file__):
        return ordinary()
    knobs = getattr(triton, 'knobs', None)
    if (not knobs or knobs.runtime.disable_launch_fast_path or fn.pre_run_hooks
            or fn.used_global_vals or fn.debug or knobs.runtime.debug):
        return ordinary()
    target = driver.active.get_current_target()
    if (target.backend, target.arch, target.warp_size) != ('cuda', 3, 1):
        return ordinary()
    # Use JIT's original binder, specialization, device cache and compiler.
    # A warmup with the live arguments performs compilation only. No dummy
    # execution and no change to Triton's global hash or launch functions.
    image = fn.run(*args, grid=COMPILE_GRID, warmup=True, num_warps=4, num_stages=1, **extra)
    if hasattr(image, 'result'):
        image = image.result()
    if (image is None or fn.used_global_vals or fn.pre_run_hooks
            or not ordinary_metadata(image.metadata,groups)):
        return ordinary()
    device = driver.active.get_current_device()
    stream = driver.active.get_current_stream(device)
    # Same positional ABI as JITFunction.run. Dispatch exactly once. On error
    # propagate it to the existing guard – never retry an issued launch.
    enter = knobs.runtime.launch_enter_hook
    metadata = image.launch_metadata((programs,), stream, *args) if enter is not None else None
    image.run(programs, 1, 1, stream, image.function, image.packed_metadata,
              metadata, enter, knobs.runtime.launch_exit_hook, *args)
    return image
