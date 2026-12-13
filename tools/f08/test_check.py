"""Offline tests for the evidence collector. No actual compiler required."""
import json
from pathlib import Path
import tempfile
import unittest

import check


class EvidenceTests(unittest.TestCase):
    def test_disjoint(self):
        self.assertEqual(check.classify("disjoint", 512, [0, 0]), "pass")
        self.assertEqual(check.classify("disjoint", 1024, [0, 512]), "reuse_not_observed")

    def test_simultaneous(self):
        for name in ("overlap", "alias"):
            self.assertEqual(check.classify(name, 1536, [1024, 0]), "pass")
            self.assertEqual(check.classify(name, 1024, [0, 256]), "unsafe_overlap")
            self.assertEqual(check.classify(name, 512, [0, 0]), "unsafe_overlap")

    def test_invalid_footprint(self):
        for offsets in [[-1, 0], [0, 1]]:
            self.assertEqual(check.classify("overlap", 512, offsets), "out_of_bounds")

    def test_missing_evidence(self):
        self.assertEqual(check.classify("alias", None, [0, 0]), "unobserved")
        self.assertEqual(check.classify("alias", 1024, []), "unobserved")
        with self.assertRaises(ValueError):
            check.classify("typo", 1024, [0, 512])

    def test_offsets_only_on_alloc(self):
        text = """%1 = ttg.local_alloc {allocation.offset = 0 : i32} : ...
        %2 = ttg.convert_layout %0 {allocation.offset = 128 : i32} : ...
        %3 = ttg.local_alloc {allocation.offset = 1024 : i32} : ..."""
        self.assertEqual(check.read_offsets(text), [0, 1024])

    def test_pairs(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            rows = [dict(case=c, arm=a, status="pass", total=1024,
                         offsets=[0, 0] if c == "disjoint" else [0, 512],
                         input_sha256=c) for c in check.CASES for a in check.ARMS]
            self.assertEqual(check.summarize(path, rows, 0), 0)
            rows[-1]["input_sha256"] = "different"
            self.assertNotEqual(check.summarize(path, rows, 0), 0)
            self.assertEqual(json.loads((path / "groups.json").read_text())["unpaired"], ["alias"])
            rows[-1].update(input_sha256="alias", status="blocked")
            self.assertNotEqual(check.summarize(path, rows, 0), 0)
            self.assertEqual(json.loads((path / "pairs.json").read_text())["alias"], "not_validated")

    def test_fixtures(self):
        for case in check.CASES:
            text = (check.HERE / "cases" / (case + ".mlir")).read_text()
            self.assertEqual(text.count("ttg.local_alloc"), 2)
            self.assertNotIn("allocation.offset", text)
            self.assertNotIn("ttg.shared =", text)
            self.assertEqual("ttg.memdesc_index" in text, case == "alias")


if __name__ == "__main__":
    unittest.main()
