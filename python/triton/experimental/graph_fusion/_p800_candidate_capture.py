"""Reuse a static Dynamo capture across the lowering alternatives of one inference search."""
from contextlib import contextmanager
from contextvars import ContextVar
import copy
from weakref import WeakKeyDictionary

import torch


_current = ContextVar("f06_candidate_capture", default=None)


@contextmanager
def shared_candidate_capture():
    search = _Capture()
    token = _current.set(search)
    try:
        yield search
    finally:
        _current.reset(token)


def compile_forward(fn, *, backend, dynamic=False, fullgraph=False):
    search = _current.get()
    if search is None or dynamic:
        return torch.compile(fn, backend=backend, fullgraph=fullgraph, dynamic=dynamic)
    # All entries of this static search use the same Dynamo backend identity.
    # Dynamo still guards model state, tensor layouts and individual shapes.
    compiled = torch.compile(fn, backend=search, fullgraph=fullgraph, dynamic=False)
    route = _Route(backend)

    def run(*args, **kwargs):
        token = search.active.set(route)
        try:
            return compiled(*args, **kwargs)
        finally:
            search.active.reset(token)
    return run


class _Route:
    def __init__(self, lower):
        self.lower = lower
        # The public callable owns this route's code. Other live alternatives
        # sharing a Dynamo frame must not keep an unselected route alive.
        self.compiled = WeakKeyDictionary()


def deferred_compiler(example_inputs):
    """Restore captured operand contracts when compiling against a later real call."""
    from torch._guards import TracingContext, tracing
    from torch._dynamo.convert_frame import compile_lock, preserve_global_state

    capture = TracingContext.try_get()
    fake_mode = capture.fake_mode if capture is not None else None
    symbolic = tuple(x if isinstance(x, torch.SymInt) else None for x in example_inputs)
    input_contexts = tuple(capture.tensor_to_context.get(x) if capture is not None
                           and isinstance(x, torch.Tensor) else None for x in example_inputs)

    @preserve_global_state
    def lower_with_contract(lower, actual):
        inputs = [sample if sample is not None else value
                  for sample, value in zip(symbolic, actual, strict=True)]
        context = TracingContext(fake_mode) if fake_mode is not None else None
        if context is not None:
            for value, constraints in zip(inputs, input_contexts, strict=True):
                if constraints is not None:
                    context.tensor_to_context[value] = constraints
        with tracing(context):
            return lower(inputs)

    def compile_later(lower, actual):
        with compile_lock:
            return lower_with_contract(lower, actual)
    return compile_later


class _Capture:
    def __init__(self):
        self.active = ContextVar("f06_candidate_lowering")

    def __call__(self, gm, example_inputs):
        from torch._dynamo.convert_frame import compile_lock
        # Keep the captured graph pristine while preserving live module state.
        shared = {id(x): x for x in (*gm.parameters(), *gm.buffers())}
        compile_later = deferred_compiler(example_inputs)
        first = self.active.get()
        first.compiled[gm] = first.lower(copy.deepcopy(gm, dict(shared)), example_inputs)

        def execute(*actual):
            route = self.active.get()
            body = route.compiled.get(gm)
            if body is None:
                with compile_lock:
                    body = route.compiled.get(gm)
                    if body is None:
                        def lower(inputs):
                            return route.lower(copy.deepcopy(gm, dict(shared)), inputs)
                        body = compile_later(lower, actual)
                        route.compiled[gm] = body
            return body(*actual)
        return execute
