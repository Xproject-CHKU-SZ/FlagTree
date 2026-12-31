"""Scoped controls for a single isolated F06 model process."""
from contextlib import contextmanager, ExitStack
from unittest.mock import patch
import os
import time

import torch


def mode():
    name = os.getenv('F06_RETEST_MODE', 'standard')
    if name not in {'standard', 'attention', 'bounded_tuning'}:
        raise ValueError('Unknown retest mode')
    return name


def policies(specifications):
    if mode() != 'bounded_tuning':
        return specifications
    # Avoid fixed tuned schedules which opt back into tuning inside the backend.
    return [p for p in specifications if p['policy'] in ('inductor_native', 'preserve_operator')]


@contextmanager
def controls(stats):
    name = mode()
    stats.update(mode=name)
    with ExitStack() as stack:
        if name == 'attention':
            # One isolated model per process. The exact vendor kernels run
            # at graph boundaries; never synthesize an attention output or pad.
            def boundary(fn, label):
                stats[label] = 0

                @torch.compiler.disable
                def invoke(*args, **kwargs):
                    result = fn(*args, **kwargs)
                    stats[label] += 1
                    return result
                return invoke
            for obj, target, label in [(torch, '_native_multi_head_attention', 'mha_calls'),
                                        (torch.nn.functional, 'scaled_dot_product_attention', 'sdpa_calls')]:
                stack.enter_context(patch.object(obj, target, boundary(getattr(obj, target), label)))
        if name == 'bounded_tuning':
            from torch._inductor import config
            values = dict(max_autotune=False, max_autotune_gemm=False, max_autotune_gemm_backends='ATEN')
            stack.enter_context(config.patch(values))
            stats['inductor'] = values
        start = time.monotonic()
        try:
            yield
        finally:
            stats['elapsed_seconds'] = time.monotonic() - start
