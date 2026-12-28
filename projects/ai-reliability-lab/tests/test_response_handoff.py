import copy
import unittest
from pathlib import Path
from evals.run import read_json
from evals.response_handoff import experiment, verify, proxy, TIMELY, LATE, UNKNOWN

ROOT = Path(__file__).resolve().parents[1]
SPEC = read_json(ROOT / "fixtures/response_handoff_cases.json")
LABELS = read_json(ROOT / "fixtures/response_handoff_labels.json")
BY_ID = {c["id"]: c for c in SPEC["cases"]}


class ResponseHandoffTests(unittest.TestCase):
    def test_predefined_statuses_and_summary(self):
        result = experiment(SPEC, LABELS)
        self.assertEqual(result["total"], 24)
        self.assertEqual(result["status_mismatches"], [])
        self.assertEqual(result["verified_status_counts"], {TIMELY: 5, LATE: 2, UNKNOWN: 17})
        self.assertEqual(result["summary"]["detection_proxy"]["unsupported_timely_claims"], 18)
        self.assertEqual(result["summary"]["dispatch_proxy"]["unsupported_timely_claims"], 16)
        self.assertEqual(result["summary"]["verified_chain"], {
            "timely_claims": 5, "supported_timely_claims": 5,
            "unsupported_timely_claims": 0, "missed_timely_labels": 0,
        })

    def test_detection_dispatch_ack_are_not_start(self):
        for key in ("RH05", "RH06", "RH07"):
            with self.subTest(key=key):
                self.assertTrue(proxy(BY_ID[key], "detection_proxy"))
                self.assertEqual(verify(BY_ID[key])["status"], UNKNOWN)
        self.assertTrue(proxy(BY_ID["RH07"], "dispatch_proxy"))

    def test_deadline_inclusive_and_late_is_distinct(self):
        c = copy.deepcopy(BY_ID["RH02"])
        self.assertEqual(verify(c)["status"], TIMELY)
        c["deadline"] = 9
        self.assertEqual(verify(c)["status"], LATE)

    def test_wrong_scope_actor_and_reference_hold(self):
        for key in ("RH09", "RH10", "RH11", "RH12", "RH13", "RH17", "RH20", "RH21", "RH23"):
            with self.subTest(key=key):
                self.assertEqual(verify(BY_ID[key])["status"], UNKNOWN)
                self.assertIsNone(verify(BY_ID[key])["chain"])

    def test_as_of_cutoff_prevents_lookahead(self):
        c = copy.deepcopy(BY_ID["RH14"])
        self.assertEqual(verify(c)["status"], UNKNOWN)
        c["as_of"] = 16
        self.assertEqual(verify(c)["status"], TIMELY)
        self.assertEqual(verify(c)["start_at"], 7)

    def test_retry_conflict_and_future_conflict(self):
        self.assertEqual(verify(BY_ID["RH04"]), verify(BY_ID["RH01"]))
        self.assertEqual(verify(BY_ID["RH16"])["reason"], "conflicting event id")
        c = copy.deepcopy(BY_ID["RH24"])
        self.assertEqual(verify(c)["status"], TIMELY)
        c["as_of"] = 16
        self.assertEqual(verify(c)["status"], UNKNOWN)

    def test_input_order_irrelevant_and_returned_chain(self):
        c = copy.deepcopy(BY_ID["RH01"])
        result = verify(c)
        c["events"].reverse()
        self.assertEqual(verify(c), result)
        self.assertEqual(result["chain"], ["d1", "s1", "r1"])

    def test_earliest_valid_linked_start_selected(self):
        c = copy.deepcopy(BY_ID["RH01"])
        start = c["events"][-1]
        c["events"] += [{**start, "id": "r2", "at": 6, "recorded_at": 10},
                        {**start, "id": "r3", "at": 4, "recorded_at": 4, "actor": "untrusted"}]
        self.assertEqual(verify(c)["chain"], ["d1", "s1", "r2"])
        self.assertEqual(verify(c)["start_at"], 6)

    def test_invalid_times_and_parent_type(self):
        for key in ("RH15", "RH22"):
            self.assertEqual(verify(BY_ID[key])["status"], UNKNOWN)
        c = copy.deepcopy(BY_ID["RH01"])
        c["events"][-1]["parent"] = ["s1"]
        self.assertEqual(verify(c)["status"], UNKNOWN)
        c["as_of"] = False
        with self.assertRaises(ValueError):
            verify(c)

    def test_labels_do_not_change_decisions(self):
        a = experiment(SPEC, LABELS)
        altered = copy.deepcopy(LABELS)
        altered["RH01"]["expected"] = UNKNOWN
        b = experiment(SPEC, altered)
        self.assertEqual([r["verified"] for r in a["cases"]],
                         [r["verified"] for r in b["cases"]])
        self.assertEqual(b["status_mismatches"], ["RH01"])

    def test_label_alignment_and_no_mutation(self):
        spec = copy.deepcopy(SPEC)
        experiment(spec, LABELS)
        self.assertEqual(spec, SPEC)
        with self.assertRaises(ValueError):
            experiment(spec, {k: v for k, v in LABELS.items() if k != "RH01"})
        spec["cases"].append(spec["cases"][0])
        with self.assertRaises(ValueError):
            experiment(spec, LABELS)


if __name__ == "__main__":
    unittest.main()
