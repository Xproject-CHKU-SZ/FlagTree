"""Let FlagTree select a launch among Inductor's already compiled variants."""
from contextlib import contextmanager
from unittest.mock import patch
import math
import time

from triton import Config
from triton.runtime.autotuner import Autotuner


class LaunchMenu:
    # Existing Inductor launchers have compiled constexprs and mutation
    # contracts. Keep their ABI and argument restoration with their owner.
    def __init__(self, launchers):
        self.launchers = launchers

    def run(self, *, variant, **unused):
        return self.launchers[variant]

    fn = staticmethod(run)


class GeneratedAutotuner(Autotuner):
    def __init__(self, source):
        self.source = source
        self.host_samples = []
        menu = LaunchMenu(tuple(source.launchers))
        configs = [Config(dict(variant=i)) for i in range(len(menu.launchers))]
        super().__init__(menu, [], configs, [], None, None)
        self.cache_results = False

    def _bench(self, *args, config, **options):
        launch = self.fn.launchers[config.kwargs['variant']]
        # Inductor handles cloning mutated arguments, streams and spill checks.
        # FlagTree owns the choice, Inductor retains its original cache key.
        from f06_ir_sync import measure
        ms = measure(self.source, launch, self.arguments, self.options, self.host_samples)
        if not math.isfinite(ms) or ms <= 0:
            return math.inf
        self.source.coordesc_tuner.cache_benchmark_result(launch.config, ms)
        return ms


def choose(source, args, kwargs, report):
    start = time.time_ns()
    tuner = GeneratedAutotuner(source)
    tuner.arguments, tuner.options = args, kwargs
    try:
        chosen = tuner.run()
    finally:
        source.reset_to_zero_args(*args, **kwargs)
    if not math.isfinite(tuner.configs_timings[tuner.best_config]):
        raise ValueError("No valid generated kernel measurement")
    latency = source.precompile_time_taken_ns + (time.time_ns()-start)
    source.autotune_time_taken_ns = latency
    source.launchers = [chosen]
    if source.save_cache_hook:
        source.save_cache_hook(chosen.config, latency, triton_cache_hash=chosen.cache_hash)
    report['generated'].append(dict(name=source.inductor_meta.get('kernel_name'),
        winner=str(chosen.config), sync_samples_ms=tuner.host_samples, binary=chosen.cache_hash, candidates=[
            dict(config=str(launcher.config), ms=ms if math.isfinite(ms) else None)
            for launcher, ms in zip(tuner.fn.launchers, tuner.configs_timings.values(), strict=True)]))


@contextmanager
def selection_scope():
    # Installed only in the isolated evaluation process and restored on error.
    from torch._inductor.runtime.triton_heuristics import CachingAutotuner
    from ft_runtime import _current
    from f06_ir_tiles import enabled, schedules, select_by_size
    original = CachingAutotuner.autotune_to_one_config

    def select(source, *args, **kwargs):
        session = _current.get()
        if session is None or len(source.launchers) < 2 or source.custom_kernel:
            return original(source, *args, **kwargs)
        with session.calibration():
            if enabled():
                return select_by_size(source, args, kwargs, session, choose)
            return choose(source, args, kwargs, session.report)

    with schedules(), patch.object(CachingAutotuner, 'autotune_to_one_config', select):
        yield
