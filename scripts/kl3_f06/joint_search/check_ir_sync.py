"""Offline regression of the opt-in U19 timing overlay."""
from pathlib import Path
import math
from types import SimpleNamespace
from unittest.mock import Mock, patch
import f06_ir_sync as timer

benchmarker = Mock()
benchmarker.benchmark_gpu.return_value = 42


class Source:
    def __init__(self):
        self.sync = Mock()
        self.cloned = 0

    def get_device_interface(self):
        return SimpleNamespace(synchronize=self.sync)

    def bench(self, call, value, *, stream=7):
        if call is None:
            return math.inf

        def invoke():
            self.cloned += 1
            return call(list(value), stream=stream)

        return benchmarker.benchmark_gpu(invoke, rep=40)


def check():
    root = Path(__file__).resolve().parent
    src = {'ft_generated.py': (root.parent / 'delegated_tuning' / 'ft_generated.py').read_text(),
           'f06_ir_route.py': (root / 'f06_ir_route.py').read_text()}
    out = timer.overlay(src)
    assert 'f06_ir_sync.py' not in src and 'sync_timer=' in out['f06_ir_route.py']
    for name, code in out.items():
        compile(code, name, 'exec')
    for files in (out, dict(src, **{'ft_generated.py': 'changed'})):
        try:
            timer.overlay(files)
        except ValueError:
            continue
        raise AssertionError('Invalid source was accepted')
    target = Source()
    data = [2]
    samples = []

    def run(value, stream):
        assert stream == 7 and value == [2]
        value.pop()

    ticks = [v for i in (7, 6, 1, 2, 3, 4, 5) for v in (100, 100 + i * 1000000)]
    with patch.object(timer.time, 'perf_counter_ns', side_effect=ticks):
        assert timer._measure_kl3(target, run, (data,), {}, samples) == 4
    assert data == [2] and samples == [[7, 6, 1, 2, 3, 4, 5]]
    assert target.sync.call_count == 8 and target.cloned == 10
    assert timer._measure_kl3(target, None, (data,), {}, samples) == math.inf
    assert len(samples) == 1 and target.sync.call_count == 8
    with patch.object(timer.time, 'perf_counter_ns', return_value=0):
        try:
            timer._measure_kl3(target, run, (data,), {}, samples)
        except RuntimeError as e:
            assert 'Invalid synchronized' in str(e)
        else:
            raise AssertionError('A zero sample was accepted')
    assert len(samples) == 1 and not benchmarker.benchmark_gpu.called
    failure = RuntimeError('device lost')
    try:
        timer._measure_kl3(target, Mock(side_effect=failure), (data,), {}, samples)
    except RuntimeError as exc:
        assert exc is failure
    else:
        raise AssertionError('Swallowed device failure')
    with patch.dict(timer.os.environ, F06_INDUCTOR_IR='0'):
        assert timer.measure(target, run, (data,), {}, samples) == 42
    assert benchmarker.benchmark_gpu.call_count == 1
    print('IR timer overlay, spill guard, mutation, median, bad clocks, device errors and isolation passed')


if __name__ == '__main__':
    check()
