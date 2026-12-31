"""Device-free regression for entry nomination and the exact launch ABI."""
import sys
import unittest
from types import SimpleNamespace as Obj
from unittest.mock import Mock, patch

from f06_entry_race import nominate
from f06_edge_replay import Launch, geometry


class EntryTest(unittest.TestCase):
    def setUp(self):
        self.trace = [dict(entry="text", group=0), dict(entry="text", group=1),
                      dict(entry="image", group=2)]
        self.records, self.blocks = [], {}
        self.add("main", ["a"]*3, [3, 4, 18])
        self.add("alt", ["b"]*3, [5, 6, 6])

    def add(self, label, routes, ns):
        self.blocks[label] = [
            dict(rows=[dict(r, route=route, ns=t, vendor_ns=12)
                       for r, route, t in zip(self.trace, routes, ns)])
            for _ in range(2)]
        self.records.append(dict(label=label, routes=dict(enumerate(routes)),
                                 candidate_ns=[sum(ns)]*2))

    def choose(self):
        return nominate(self.trace, self.records, self.blocks, "eager")[0]

    def test_opposite_entries_and_duplicate(self):
        self.assertEqual(self.choose(), {0: "a", 1: "a", 2: "b"})
        self.add("already", ["a", "a", "b"], [3, 4, 6])
        self.assertIsNone(self.choose())

    def test_unstable(self):
        self.blocks["main"][1]["rows"][0]["ns"] = 10
        self.records[0]["candidate_ns"][1] += 7
        self.assertIsNone(self.choose())

    def test_normalized_disagreement(self):
        self.blocks["main"][1]["rows"][0]["vendor_ns"] = 1
        self.assertIsNone(self.choose())

    def test_mixed_does_not_define_a_new_uniform_measurement(self):
        self.add("mixed", ["a", "b", "b"], [1, 1, 6])
        self.assertEqual(self.choose(), {0: "a", 1: "a", 2: "b"})

    def test_malformed(self):
        self.blocks["main"].pop()
        with self.assertRaises(ValueError):
            self.choose()
        self.trace.append(dict(entry="image", group=0))
        with self.assertRaises(ValueError):
            self.choose()

    def test_no_single_entry_or_unpaired_run(self):
        self.assertEqual(nominate(self.trace[:2], self.records, self.blocks, "eager"), (None, {}))
        self.assertEqual(nominate(self.trace, self.records[:1], self.blocks, "eager"), (None, {}))


class ReplayTest(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(geometry(Obj(root="dot"), (2, (64, 128, 32, 4)), (65, 512, 96), 0),
                         ((2, 4, 1), (65, 512, 96, 64, 128, 32)))
        self.assertEqual(geometry(Obj(root="row"), (1, ()), (257, 768, 768), 1.e-5),
                         ((64, 1, 1), (257, 768, 1024, 1.e-5, 64)))

    def test_launch_and_fallback(self):
        rt = Obj(disable_launch_fast_path=False, debug=False)
        compilation = Obj(instrumentation_mode="")
        fn = Obj(pre_run_hooks=[], used_global_vals={}, debug=False)
        runner = Mock()
        capture = Launch(Obj(hash="ok"), runner, (17, 16), fn, Obj(runtime=rt, compilation=compilation),
                         (False, ""), 0)
        cuda = Obj(current_device=lambda: 0)
        with patch.dict(sys.modules, torch=Obj(cuda=cuda)):
            self.assertTrue(capture.launch([1, 2], 3, 4, 79, "ok"))
            runner.assert_called_once_with(1, 2, 3, 4, 17, 16, stream=79)
            runner.reset_mock()
            self.assertTrue(capture.launch([8], 9, None, 80, "ok"))
            runner.assert_called_once_with(8, 9, 17, 16, stream=80)
            for obj, field, value in [(rt, "debug", True), (fn, "pre_run_hooks", [1]),
                                      (rt, "disable_launch_fast_path", True),
                                      (compilation, "instrumentation_mode", "changed"),
                                      (fn, "used_global_vals", {"x": 2}),
                                      (cuda, "current_device", lambda: 1)]:
                with patch.object(obj, field, value):
                    self.assertFalse(capture.launch([8], 9, None, 80, "ok"))
            with self.assertRaises(RuntimeError):
                capture.launch([8], 9, None, 80, "changed")
            self.assertEqual(runner.call_count, 1)


if __name__ == "__main__":
    unittest.main()
