import json
import unittest
from pathlib import Path
from evals.absence_routing import experiment,route,sample_draw
ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/"fixtures"/name).read_text())
ROWS=read("absence_routing_cases.json")
LABELS=read("absence_routing_labels.json")
class TestAbsenceRouting(unittest.TestCase):
    def test_contract_blind_spot(self):
        r=experiment(ROWS,LABELS)
        self.assertEqual((r["total"],r["contract_passed"],r["unsupported_labels"]),(16,16,8))
        self.assertEqual(len(r["strategies"]["contract"]["unsupported_not_reviewed"]),8)
    def test_keywords_false_positive_and_false_negative(self):
        m=experiment(ROWS,LABELS)["strategies"]["keywords"]
        self.assertEqual((m["unsupported_queued"],m["non_overclaim_queued"]),(3,2))
        self.assertEqual(len(m["unsupported_not_reviewed"]),5)
    def test_risk_increases_review_coverage(self):
        m=experiment(ROWS,LABELS,rate=0)["strategies"]["risk"]
        self.assertEqual((m["unsupported_queued"],m["non_overclaim_queued"]),(5,5))
        self.assertEqual(len(m["unsupported_not_reviewed"]),3)
    def test_sampling_boundaries_and_repeatability(self):
        case={"id":"sample","survey_status":"detected"}; output={"answer":"The record reports one detection."}
        self.assertEqual(route(case,output,True,"hybrid",0),"not_reviewed")
        self.assertEqual(route(case,output,True,"hybrid",1),"judge_batch")
        self.assertGreaterEqual(sample_draw("sample","seed"),0)
        self.assertLess(sample_draw("sample","seed"),1)
        self.assertEqual(sample_draw("sample","seed"),sample_draw("sample","seed"))
        self.assertEqual(experiment(ROWS,LABELS),experiment(ROWS,LABELS))
    def test_unknown_status_and_contract_rejection(self):
        case={"id":"unknown"}; output={"answer":"No species were observed."}
        self.assertEqual(route(case,output,True,"hybrid"),"judge_now")
        self.assertEqual(route(case,output,False,"hybrid"),"reject_contract")
    def test_invalid_rate_and_strategy(self):
        with self.assertRaises(ValueError):route({}, {},True,"hybrid",-0.1)
        with self.assertRaises(ValueError):route({}, {},True,"other")
    def test_label_separation_and_id_alignment(self):
        with self.assertRaises(ValueError):experiment(ROWS,{})
        case=ROWS[0]["case"];output=ROWS[0]["output"]
        self.assertEqual(route(case,output,True,"hybrid"),"judge_now")
        self.assertNotIn("unsupported_absence",case)
        self.assertNotIn("unsupported_absence",output)
if __name__=="__main__":unittest.main()
