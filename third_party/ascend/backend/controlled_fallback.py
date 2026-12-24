"""Explicit fallback for one synchronous, side-effect-free Ascend operator."""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
import subprocess
from threading import get_ident
from typing import Callable


@dataclass(frozen=True)
class CompileCase:
    """Select a JIT function by identity and a known backend failure by predicate."""

    kernel: object
    stage: str
    cause_type: type
    matches: Callable[[Exception], bool]

    def __post_init__(self):
        if self.kernel is None or self.stage not in ("ttadapter", "mlirbc", "bcmlir", "npubin"):
            raise ValueError("a target kernel and an Ascend lowering stage are required")
        if self.cause_type not in (RuntimeError, subprocess.CalledProcessError) or not callable(self.matches):
            raise ValueError("a specific compiler cause and diagnostic predicate are required")


class _Attempt:

    def __init__(self, case):
        self.case = case
        self.thread = get_ident()
        self.compilations = 0
        self.source = None
        self.failure = None
        self.cause = None


_active = ContextVar("ascend_operator_attempt", default=None)


def _begin_compile(src):
    attempt = _active.get()
    if attempt is not None:
        attempt.compilations += 1
        if getattr(src, "fn", None) is attempt.case.kernel:
            attempt.source = src


def _record_failure(src, stage, error, cause):
    # Only the compiler's lowering exception handler calls this hook. Keep
    # object identity across unwinding, never classify by exception text alone.
    attempt = _active.get()
    if (attempt is not None and attempt.thread == get_ident() and attempt.compilations == 1 and attempt.source is src
            and stage == attempt.case.stage and type(cause) is attempt.case.cause_type):
        attempt.failure = error
        attempt.cause = cause


def run_with_fallback(primary, *, case, eager=None, synchronize=None, observe=None):
    """Run one operator. Without an explicit native callback errors propagate.

    Callbacks take no arguments except observe(event). The caller supplies a
    single-kernel operation with no mutation, prior launch or autotuning, and
    an independent native implementation for the same validated inputs.
    """
    if not isinstance(case, CompileCase):
        raise TypeError("expected a CompileCase")
    if eager is not None and (not callable(eager) or not callable(synchronize)):
        raise TypeError("fallback requires native and synchronization callbacks")
    if _active.get() is not None:
        raise RuntimeError("nested Ascend fallback scopes are unsupported")

    attempt = _Attempt(case)
    token = _active.set(attempt)
    try:
        try:
            return primary()
        except Exception as error:
            if (attempt.failure is not error or attempt.cause is not error.__cause__ or attempt.compilations != 1
                    or case.matches(attempt.cause) is not True):
                raise
            if observe is not None:
                observe("recognized_compile_error")
            if eager is None:
                raise
    finally:
        _active.reset(token)

    # Keep all device, native and observer errors outside the compiler handler.
    synchronize()
    if observe is not None:
        observe("fallback_started")
    result = eager()
    synchronize()
    if observe is not None:
        observe("fallback_returned")
    return result


@contextmanager
def route_module(module, *, case, eager=None, synchronize=None, guard, observe=None):
    """Temporarily route one exclusively owned module instance in its calling thread.

    guard(module, *args, **kwargs) must validate the inference input and return
    True. eager(module, *args, **kwargs) must bypass the compiled dispatcher.
    """
    original = module.forward
    if "forward" in vars(module) or getattr(original, "__self__", None) is not module:
        raise RuntimeError("expected an unmodified bound forward method")
    if not callable(guard) or (eager is not None and not callable(eager)):
        raise TypeError("invalid guard or native callback")
    owner = get_ident()

    def forward(*args, **kwargs):
        if owner != get_ident() or vars(module).get("forward") is not forward:
            raise RuntimeError("module route is outside its owning scope")
        if guard(module, *args, **kwargs) is not True:
            raise ValueError("operator input or module not permitted")
        native = None if eager is None else lambda: eager(module, *args, **kwargs)
        return run_with_fallback(lambda: original(*args, **kwargs), case=case, eager=native, synchronize=synchronize,
                                 observe=observe)

    module.forward = forward
    try:
        yield module
    finally:
        if vars(module).get("forward") is not forward:
            raise RuntimeError("module binding changed during the route")
        del module.forward
