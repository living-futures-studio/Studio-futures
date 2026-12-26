import unittest

from evals.evidence_revision import (
    ROOT, agreement_issues, binding_issues, claim_valid, evaluate_variant,
    matrix, perturb, run_experiment,
)
from evals.run import read_json

SPEC = read_json(ROOT / "fixtures/evidence_revision.json")


class TestEvidenceRevision(unittest.TestCase):
    def setUp(self):
        self.cases, self.records, self.groups, self.reference = matrix(SPEC)

    def test_expected_matrix(self):
        self.assertEqual(len(self.cases), 18)
        self.assertEqual(len(self.groups), 6)
        self.assertTrue(all(len(ids) == 3 for ids in self.groups.values()))
        self.assertEqual(self.records["camera:v1:resident"]["count"], 12)
        self.assertEqual(self.records["camera:v2:resident"]["count"], 9)
        self.assertEqual(self.records["camera:v1:resident"]["source_id"],
                         self.records["camera:v2:resident"]["source_id"])

    def test_preregistered_variant_predictions(self):
        report = run_experiment(SPEC)
        self.assertEqual(len(report["variants"]), 12)
        self.assertEqual(report["expectation_mismatches"], [])
        self.assertEqual(report["fault_variants"], 10)
        self.assertEqual(report["clean_variants"], 2)
        self.assertEqual(report["summary"], {
            "contract": {"faults_detected": 1, "clean_flagged": 0},
            "agreement": {"faults_detected": 5, "clean_flagged": 0},
            "binding": {"faults_detected": 9, "clean_flagged": 0},
        })

    def test_mutation_does_not_change_truth_or_reference(self):
        variant = next(v for v in SPEC["variants"] if v["id"] == "one_wrong_count")
        mutated = perturb(self.reference, variant)
        row = "camera:v2:resident"
        self.assertEqual(mutated[row]["claim"]["count"], 90)
        self.assertEqual(self.reference[row]["claim"]["count"], 9)
        self.assertEqual(self.records[row]["count"], 9)
        self.assertEqual(mutated["camera:v2:researcher"], self.reference["camera:v2:researcher"])

    def test_claim_types(self):
        claim = self.records["camera:v2:resident"].copy()
        for bad in (True, 9.0, "9", -1, None):
            with self.subTest(bad=bad):
                self.assertFalse(claim_valid(dict(claim, count=bad)))
        self.assertTrue(claim_valid(dict(claim, count=0)))

    def test_missing_and_unexpected_output_fail(self):
        missing = self.reference.copy()
        del missing["camera:v2:resident"]
        result = evaluate_variant(self.cases, self.records, self.groups, missing)
        self.assertTrue(all(result["flags"].values()))
        extra = dict(self.reference, unexpected={})
        result = evaluate_variant(self.cases, self.records, self.groups, extra)
        self.assertTrue(all(result["flags"].values()))

    def test_stale_revision_even_when_numeric_value_is_unchanged(self):
        output = perturb(self.reference, {
            "scenario": "camera", "revision": "v2", "roles": SPEC["roles"],
            "patch": {"claim": {"revision": "v1"}},
        })
        self.assertEqual(agreement_issues(self.groups, output), {})
        issues = binding_issues(self.records, output)
        self.assertEqual(len(issues), 3)
        self.assertTrue(all(v == ["revision differs from evidence"] for v in issues.values()))

    def test_prose_blind_spot_is_explicit(self):
        variant = next(v for v in SPEC["variants"] if v["id"] == "prose_only_contradiction")
        output = perturb(self.reference, variant)
        self.assertIn("999 observations", output["camera:v2:resident"]["answer"])
        self.assertEqual(output["camera:v2:resident"]["claim"]["count"], 9)
        observed = evaluate_variant(self.cases, self.records, self.groups, output)
        self.assertFalse(any(observed["flags"].values()))


if __name__ == "__main__":
    unittest.main()
