"""Select stock Inductor candidates during one P800 compilation."""
from contextlib import contextmanager
from contextvars import ContextVar


_active = ContextVar('f06_native_inductor_candidates', default=False)
native_candidates_active = _active.get


@contextmanager
def native_candidate_scope(captured, *, checked_embedding=False):
    if checked_embedding:
        # AOT reconstructs the GraphModule and normalizes placeholder names
        # before hashing. A local name on an existing computation survives.
        # This separates M04's checked inner compiler from an old cached
        # wrapper without changing any operation, input binding or global tag.
        node = next((n for n in captured.graph.nodes if n.op in ('call_function', 'call_module', 'call_method')), None)
        if node is not None:
            node._rename('f06_checked_embedding_v1_' + node.name)
            captured.recompile()
    token = _active.set(True)
    try:
        yield
    finally:
        _active.reset(token)
