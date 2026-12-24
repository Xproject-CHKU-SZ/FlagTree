"""Controlled fallback has a positive compiler witness and fails closed."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from triton.backends.ascend import controlled_fallback as route


class CompileFailure(Exception):
    pass


class Layer:

    def __init__(self, operation):
        self.operation = operation

    def forward(self, value):
        return self.operation(value)


class FallbackTest(unittest.TestCase):

    def setUp(self):
        self.src = SimpleNamespace(fn=object())
        self.case = route.CompileCase(self.src.fn, "ttadapter", RuntimeError, lambda e: e.args == ("known", ))
        self.events = []
        self.eager = Mock(return_value="native")
        self.sync = Mock()
        self.error = CompileFailure("lowering")

    def fail(self, src=None, stage="ttadapter", cause=None):
        src = src or self.src
        route._begin_compile(src)
        cause = cause or RuntimeError("known")
        route._record_failure(src, stage, self.error, cause)
        raise self.error from cause

    def run_op(self, op):
        return route.run_with_fallback(op, case=self.case, eager=self.eager, synchronize=self.sync,
                                       observe=self.events.append)

    def test_strict_preserves_original_exception(self):
        with self.assertRaises(CompileFailure) as caught:
            route.run_with_fallback(self.fail, case=self.case, observe=self.events.append)
        self.assertIs(caught.exception, self.error)
        self.assertEqual(self.events, ["recognized_compile_error"])

    def test_only_one_native_call(self):
        self.assertEqual(self.run_op(self.fail), "native")
        self.assertEqual(self.events, ["recognized_compile_error", "fallback_started", "fallback_returned"])
        self.eager.assert_called_once_with()
        self.assertEqual(self.sync.call_count, 2)
        self.assertEqual(self.run_op(lambda: "compiled"), "compiled")
        self.eager.assert_called_once_with()

    def test_no_match_on_other_kernel_stage_cause_or_diagnostic(self):
        for options in (dict(src=SimpleNamespace(fn=object())), dict(stage="npubin"), dict(cause=OSError("known")),
                        dict(cause=RuntimeError("unknown"))):
            with self.subTest(options=options), self.assertRaises(CompileFailure):
                self.run_op(lambda: self.fail(**options))
        self.eager.assert_not_called()

    def test_unwitnessed_wrapped_and_multiple_compilations(self):

        def wrapped():
            try:
                self.fail()
            except CompileFailure as exc:
                raise CompileFailure("lowering") from exc

        def replay():
            raise self.error from RuntimeError("known")

        def multiple():
            route._begin_compile(self.src)
            self.fail()

        for op in (wrapped, replay, multiple):
            with self.assertRaises(CompileFailure):
                self.run_op(op)
        self.eager.assert_not_called()

    def test_runtime_and_numerical_errors_are_never_retried(self):
        with self.assertRaisesRegex(RuntimeError, "device"):
            self.run_op(Mock(side_effect=RuntimeError("device")))
        result = float("nan")
        self.assertIs(self.run_op(lambda: result), result)
        self.eager.assert_not_called()

    def test_sync_failure_aborts_before_native(self):
        self.sync.side_effect = RuntimeError("sync")
        with self.assertRaisesRegex(RuntimeError, "sync"):
            self.run_op(self.fail)
        self.eager.assert_not_called()

    def test_native_error_propagates(self):
        self.eager.side_effect = CompileFailure("native")
        with self.assertRaisesRegex(CompileFailure, "native"):
            self.run_op(self.fail)
        self.eager.assert_called_once_with()

    def test_single_instance_and_restoration(self):
        target = Layer(lambda _: self.fail())
        other = Layer(lambda x: x)
        with route.route_module(target, case=self.case, guard=lambda m, x: m is target and x == 1, eager=self.eager,
                                synchronize=self.sync):
            self.assertEqual(other.forward(1), 1)
            self.assertEqual(target.forward(1), "native")
            with self.assertRaises(ValueError):
                target.forward(0)
        self.eager.assert_called_once_with(target, 1)
        self.assertNotIn("forward", vars(target))
        with self.assertRaises(CompileFailure):
            target.forward(1)

    def test_guard_failure_restores_and_does_not_swallow(self):
        target = Layer(self.fail)
        with self.assertRaisesRegex(RuntimeError, "guard"):
            with route.route_module(target, case=self.case, guard=Mock(side_effect=RuntimeError("guard")),
                                    eager=self.eager, synchronize=self.sync):
                target.forward(1)
        self.assertNotIn("forward", vars(target))
        self.eager.assert_not_called()

    def test_invalid_policy_and_nested_route(self):
        with self.assertRaises(ValueError):
            route.CompileCase(self.src.fn, "ttadapter", Exception, lambda _: True)
        with self.assertRaises(TypeError):
            route.run_with_fallback(self.fail, case=self.case, eager=self.eager)
        with self.assertRaisesRegex(RuntimeError, "nested"):
            self.run_op(lambda: self.run_op(self.fail))
        self.eager.assert_not_called()
