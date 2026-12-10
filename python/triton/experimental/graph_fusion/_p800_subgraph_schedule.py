"""Build alternatives for one guarded inference graph without changing process policy."""
from contextlib import contextmanager
from contextvars import ContextVar


_schedule = ContextVar('f06_subgraph_schedule', default=None)


def active_schedule():
    return _schedule.get()


@contextmanager
def schedule_scope(schedule):
    """Keep the pre-AOT decisions local to this candidate's compilation."""
    if schedule not in (None, 'auto', 'global'):
        raise ValueError(f'Unknown subgraph schedule {schedule!r}')
    token = _schedule.set(schedule)
    try:
        yield
    finally:
        _schedule.reset(token)


def has_schedule_opportunity(gm):
    """Look for a static FP32 device value feeding a schedulable region."""
    import torch

    anchors = {'linear', 'mm', 'matmul', 'bmm', 'addmm', 'layer_norm', 'native_layer_norm',
               'softmax', '_softmax', 'amax', 'max', 'sum', 'mean', 'scaled_dot_product_attention'}
    for node in gm.graph.nodes:
        if node.op not in ('call_function', 'call_method'):
            continue
        schema = getattr(node.target, '_schema', None)
        if schema is not None:
            name = schema.name.rsplit('::', 1)[-1]
        else:
            name = getattr(node.target, '__name__', node.target)
        if name not in anchors:
            continue
        for arg in node.all_input_nodes:
            value = arg.meta.get('example_value', arg.meta.get('val'))
            if (isinstance(value, torch.Tensor) and value.device.type == 'cuda'
                    and value.dtype == torch.float32 and value.layout == torch.strided
                    and value.ndim >= 1 and all(type(n) is int and n > 0 for n in value.shape)):
                return True
    return False


def scheduled_inner(inner_compile, schedule, record):
    """Run the same FP32 projection and table passes on either side of the comparison."""
    from ._p800_broadcast_trig import with_broadcast_trig
    from ._p800_graph_fusion import with_graph_fusion
    from ._p800_projection_residual import with_projection_residual
    from ._p800_strided_max import with_strided_maxima

    if schedule not in ('auto', 'global'):
        raise ValueError(f'Unknown subgraph schedule {schedule!r}')
    if schedule == 'global':
        from ._indexed_contraction import register_projection
        from ._operator_precision import _linear
        register_projection(_linear._opoverload)
    record['subgraph_schedule'] = schedule
    regional = with_graph_fusion(inner_compile, record, schedule=schedule)
    return with_projection_residual(with_broadcast_trig(with_strided_maxima(regional)))
