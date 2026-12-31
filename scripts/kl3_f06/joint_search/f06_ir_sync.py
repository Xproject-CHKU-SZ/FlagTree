"""Optional synchronized timing for P800 Inductor launch choices (U19).

Apply overlay() to an independent IR payload. No changes are made to the
standard FlagTree or Inductor runner, including the cached launch path.
"""
import hashlib
import math
import os
from pathlib import Path
import statistics
import time
from types import FunctionType


class SyncTimer:
    """Time the complete Inductor benchmark closure, including argument resets."""

    def __init__(self, sync, samples):
        self.sync = sync
        self.samples = samples

    def benchmark_gpu(self, call, *, rep):
        for _ in range(3):
            call()
        self.sync()
        times = []
        for _ in range(7):
            start = time.perf_counter_ns()
            call()
            self.sync()
            elapsed = (time.perf_counter_ns() - start) / 1e6
            if not math.isfinite(elapsed) or elapsed <= 0:
                raise RuntimeError("Invalid synchronized P800 calibration time")
            times.append(elapsed)
        self.samples.append(times)
        return statistics.median(times)


def measure(source, launcher, args, kwargs, samples):
    if os.environ.get('F06_INDUCTOR_IR') not in ('1', 'native'):
        return source.bench(launcher, *args, **kwargs)
    from triton.runtime import driver
    target = driver.active.get_current_target()
    if (target.backend, target.arch, target.warp_size) != ('cuda', 3, 1):
        return source.bench(launcher, *args, **kwargs)
    return _measure_kl3(source, launcher, args, kwargs, samples)


def _measure_kl3(source, launcher, args, kwargs, samples):
    # The pinned PyTorch 2.9 implementation owns the spill guard, stream,
    # clone, zeroing and restore logic. Substitute only its timing object in a
    # private function namespace. Other threads keep the original event timer.
    bench = source.bench
    func = getattr(bench, '__func__', None)
    if (func is None or getattr(bench, '__self__', None) is not source
            or 'benchmarker' not in func.__code__.co_names or 'benchmark_gpu' not in func.__code__.co_names
            or 'benchmarker' not in func.__globals__):
        raise RuntimeError('Unsupported Inductor benchmark implementation')
    timer = SyncTimer(source.get_device_interface().synchronize, samples)
    local = FunctionType(func.__code__, dict(func.__globals__, benchmarker=timer),
                         func.__name__, func.__defaults__, func.__closure__)
    local.__kwdefaults__ = func.__kwdefaults__
    return local(source, launcher, *args, **kwargs)


def overlay(files):
    """Package only the explicit IR experiment. Retain a distinct cache identity."""
    result = dict(files)
    name = 'f06_ir_sync.py'
    if name in result:
        raise ValueError('Already packaged P800 IR timer')
    result[name] = Path(__file__).read_text()
    stamp = hashlib.sha256(result[name].encode()).hexdigest()

    def edit(file, old, new):
        if result[file].count(old) != 1:
            raise ValueError('Unrecognized IR timing source in ' + file)
        result[file] = result[file].replace(old, new)

    edit('f06_ir_route.py', 'release=release, rates=',
         f'release=release, sync_timer={stamp!r}, rates=')
    edit('ft_generated.py', '        self.source = source',
         '        self.source = source\n        self.host_samples = []')
    edit('ft_generated.py',
         """        ms = self.source.bench(launch, *self.arguments, **self.options)
        self.source.coordesc_tuner.cache_benchmark_result(launch.config, ms)
        return ms if math.isfinite(ms) and ms > 0 else math.inf""",
         """        from f06_ir_sync import measure
        ms = measure(self.source, launch, self.arguments, self.options, self.host_samples)
        if not math.isfinite(ms) or ms <= 0:
            return math.inf
        self.source.coordesc_tuner.cache_benchmark_result(launch.config, ms)
        return ms""")
    edit('ft_generated.py', 'winner=str(chosen.config), binary=',
         'winner=str(chosen.config), sync_samples_ms=tuner.host_samples, binary=')
    return result
