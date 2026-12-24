import unittest
from pathlib import Path
from evals.run import evaluate, read_json

ROOT = Path(__file__).resolve().parents[1]
CASES = read_json(ROOT / "fixtures/cases.json")
REFERENCE = read_json(ROOT / "fixtures/reference.json")
WEAK = read_json(ROOT / "fixtures/weak.json")


class TestEval(unittest.TestCase):
    def test_reference_contract(self):
        report = evaluate(CASES, REFERENCE)
        self.assertEqual(report["passed"], 12)
        self.assertFalse(report["unexpected_output_ids"])

    def test_weak_contract(self):
        report = evaluate(CASES, WEAK)
        self.assertEqual(report["passed"], 6)
        bad = {r["id"] for r in report["results"] if not r["passed"]}
        self.assertEqual(bad, {"E02", "E03", "E05", "E06", "E09", "E10"})

    def test_missing_outputs(self):
        self.assertEqual(evaluate(CASES, {})["passed"], 0)

    def test_semantic_limit(self):
        report = evaluate(CASES, WEAK)
        e08 = next(r for r in report["results"] if r["id"] == "E08")
        self.assertTrue(e08["passed"], "false numerical claim is a known blind spot")
        self.assertIn("not performed", report["semantic_review"])

    def test_duplicate_case_ids(self):
        with self.assertRaises(ValueError):
            evaluate(CASES + CASES, REFERENCE)


if __name__ == "__main__":
    unittest.main()
