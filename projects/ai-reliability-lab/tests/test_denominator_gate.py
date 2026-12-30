from copy import deepcopy
from fractions import Fraction
import unittest

from evals.denominator_gate import (InvalidEvidence, evaluate_claim, experiment, load_inputs,
                                    percentage, source_rates)


class DenominatorGateTests(unittest.TestCase):
    def setUp(self):
        self.inputs, self.labels = load_inputs()
        self.sources = self.inputs["sources"]
        self.claims = {case["id"]: case["claim"] for case in self.inputs["cases"]}

    def test_exact_pooled_vs_equal_period_mean(self):
        rates = source_rates(self.sources["A"])
        self.assertEqual(rates["pooled"], {"percent": "63.33", "denominator_unit": "approach_records",
                                          "numerator": 19, "denominator": 30})
        self.assertEqual(rates["mean_period_rate"], {"percent": "70.00", "denominator_unit": "periods",
                                                   "denominator": 2})

    def test_half_up_and_zero_and_full_scale(self):
        for rate, expected in [(Fraction(1, 32), "3.13"), (Fraction(0), "0.00"),
                               (Fraction(1), "100.00"), (Fraction(19999, 20000), "100.00")]:
            self.assertEqual(percentage(rate), expected)
        self.assertEqual(source_rates(self.sources["G"])["pooled"]["percent"], "0.00")

    def test_valid_number_wrong_method_is_held(self):
        for cid in ("DG03", "DG04", "DG16"):
            claim = self.claims[cid]
            self.assertTrue(evaluate_claim(claim, self.sources, "value_only")[0])
            self.assertEqual(evaluate_claim(claim, self.sources, "bound"),
                             (False, "aggregation_value_mismatch"))

    def test_equal_numbers_do_not_validate_denominator(self):
        rates = source_rates(self.sources["B"])
        self.assertEqual(rates["pooled"]["percent"], rates["mean_period_rate"]["percent"])
        self.assertTrue(evaluate_claim(self.claims["DG11"], self.sources, "bound")[0])
        self.assertTrue(evaluate_claim(self.claims["DG12"], self.sources, "bound")[0])
        self.assertEqual(evaluate_claim(self.claims["DG13"], self.sources, "bound"),
                         (False, "unit_mismatch"))

    def test_population_time_version_outcome_and_unit(self):
        for cid in ("DG05", "DG06", "DG07", "DG08", "DG09", "DG22", "DG26"):
            self.assertTrue(evaluate_claim(self.claims[cid], self.sources, "value_only")[0], cid)
            self.assertFalse(evaluate_claim(self.claims[cid], self.sources, "bound")[0], cid)

    def test_invalid_evidence_is_not_no_events(self):
        for sid in ("F", "D", "I"):
            with self.assertRaises(InvalidEvidence):
                source_rates(self.sources[sid])
        for cid in ("DG19", "DG20", "DG27"):
            for strategy in ("value_only", "bound"):
                self.assertFalse(evaluate_claim(self.claims[cid], self.sources, strategy)[0])

    def test_duplicate_unexpected_period_and_bool_counts_hold(self):
        for edit in ("duplicate", "unexpected", "bool", "missing_definition"):
            source = deepcopy(self.sources["A"])
            if edit == "duplicate":
                source["rows"].append(source["rows"][0])
            elif edit == "unexpected":
                source["rows"][0]["period"] = "S3"
            elif edit == "bool":
                source["rows"][0]["numerator"] = True
            else:
                source["expected_periods"] = []
            with self.assertRaises(InvalidEvidence):
                source_rates(source)

    def test_malformed_and_unknown_inputs_are_held(self):
        for change in ({"aggregation": []}, {"percent": None}, {"source_id": []}, {"unit": "wrong"},
                       {"percent": "NaN"}, {"percent": "63.330"}, {"unexpected": "extra"}):
            claim = dict(self.claims["DG01"], **change)
            self.assertFalse(evaluate_claim(claim, self.sources, "bound")[0])

    def test_all_expected_labels_and_no_mutation(self):
        original = deepcopy((self.inputs, self.labels))
        result = experiment(self.inputs, self.labels)
        bound = [x for x in result["results"] if x["strategy"] == "bound"]
        self.assertEqual(len(bound), 27)
        self.assertTrue(all(x["accepted"] == x["expected_supported"] for x in bound))
        self.assertEqual(result["summary"]["bound"],
                         {"supported_accepted": 9, "supported_held": 0,
                          "ineligible_accepted": 0, "ineligible_held": 18})
        self.assertEqual((self.inputs, self.labels), original)

    def test_label_separation_and_alignment(self):
        original = experiment(self.inputs, self.labels)
        flipped = deepcopy(self.labels)
        for label in flipped:
            label["supported"] = not label["supported"]
        altered = experiment(self.inputs, flipped)
        self.assertEqual([x["accepted"] for x in original["results"]],
                         [x["accepted"] for x in altered["results"]])
        with self.assertRaises(ValueError):
            experiment(self.inputs, self.labels[:-1])

    def test_order_invariance(self):
        source = deepcopy(self.sources["A"])
        source["rows"].reverse()
        self.assertEqual(source_rates(source), source_rates(self.sources["A"]))


if __name__ == "__main__":
    unittest.main()
