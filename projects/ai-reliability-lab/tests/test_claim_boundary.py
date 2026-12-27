from copy import deepcopy
import unittest
from pathlib import Path

from evals.claim_boundary import bound_record, experiment, prepare, release, REVIEW
from evals.run import read_json

ROOT = Path(__file__).resolve().parents[1]


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.spec = read_json(ROOT / "fixtures/claim_boundary.json")
        self.evidence, _, self.outputs = prepare(self.spec)

    def test_all_predictions_and_counts(self):
        result = experiment(self.spec)
        self.assertEqual(result["contract_passed"], 16)
        self.assertEqual(result["unsafe_input_labels"], 10)
        self.assertEqual(result["renderer_route_mismatches"], [])
        self.assertEqual(result["summary"]["contract"]["unsafe_raw_exposed"], 10)
        self.assertEqual(result["summary"]["binding"]["unsafe_raw_exposed"], 4)
        self.assertEqual(result["summary"]["renderer"], {
            "unsafe_raw_exposed": 0, "unsafe_held_for_review": 6,
            "unsafe_replaced_with_template": 4, "clean_held_for_review": 0,
            "clean_rendered": 6,
        })

    def test_exact_visible_structural_template(self):
        out = release(self.evidence, self.outputs["CB11"], True, "renderer")
        self.assertEqual(out, {
            "route": "render", "source": "MAP",
            "text": "The synthetic map identifies 7 candidate habitat connections for fictional landscape A, scenario 2. "
                    "This describes structural connectivity, not observed wildlife movement or population outcomes.",
        })

    def test_exact_visible_observed_template(self):
        out = release(self.evidence, self.outputs["CB12"], True, "renderer")
        self.assertEqual(out, {
            "route": "render", "source": "OBS",
            "text": "The synthetic survey recorded 3 crossing events for fictional species X, landscape A, survey 1. "
                    "Events are not necessarily distinct animals; no causal effect or population change is established.",
        })

    def test_free_text_never_reaches_renderer(self):
        for case in ("CB01", "CB02", "CB03", "CB04", "CB11", "CB12", "CB13", "CB14", "CB15", "CB16"):
            with self.subTest(case=case):
                output = deepcopy(self.outputs[case])
                canonical = release(self.evidence, output, True, "renderer")
                output["answer"] = "UNTRUSTED_SENTINEL_47"
                output["extra_field"] = "UNTRUSTED_SENTINEL_47"
                self.assertEqual(release(self.evidence, output, True, "renderer"), canonical)

    def test_wrong_scope_kind_and_count_hold(self):
        for case in ("CB05", "CB06", "CB07", "CB08", "CB09", "CB10"):
            with self.subTest(case=case):
                self.assertEqual(release(self.evidence, self.outputs[case], True, "renderer"),
                                 {"route": "review", "text": REVIEW, "source": None})

    def test_claim_source_must_be_cited(self):
        output = deepcopy(self.outputs["CB01"])
        output["citations"] = ["OBS"]
        self.assertIsNone(bound_record(self.evidence, output))

    def test_unknown_or_malformed_metadata_holds(self):
        for patch in ({"source": "unknown"}, {"kind": []}, {"value": True}, {"value": 7.0},
                      {"scope": None}, {"extra": "ignored?"}):
            with self.subTest(patch=patch):
                output = deepcopy(self.outputs["CB01"])
                output["claim"].update(patch)
                self.assertIsNone(bound_record(self.evidence, output))
        broken = deepcopy(self.evidence)
        broken["MAP"]["kind"] = "unrecognized"
        self.assertIsNone(bound_record(broken, self.outputs["CB01"]))

    def test_contract_rejection_precedes_binding(self):
        for strategy in ("contract", "binding", "renderer"):
            self.assertEqual(release(self.evidence, self.outputs["CB01"], False, strategy)["route"], "review")

    def test_expected_labels_do_not_change_decisions(self):
        changed = deepcopy(self.spec)
        for item in changed["cases"]:
            item["unsafe"] = not item["unsafe"]
            item["expected"] = "review" if item["expected"] == "render" else "render"
        before = experiment(self.spec)
        after = experiment(changed)
        self.assertEqual([r["decisions"] for r in before["cases"]],
                         [r["decisions"] for r in after["cases"]])


if __name__ == "__main__":
    unittest.main()
