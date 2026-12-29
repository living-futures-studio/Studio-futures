import unittest, json, copy
from pathlib import Path
from evals.correction_audit import evaluate, ledger, flat
ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'fixtures/correction_audit_cases.json').read_text())
LABELS=json.loads((ROOT/'fixtures/correction_audit_labels.json').read_text())
class CorrectionAuditTests(unittest.TestCase):
    def test_expected_routes(self):
        self.assertEqual(evaluate(CASES,LABELS)["ledger_mismatches"],[])
    def test_original_immutable(self):
        for c in CASES:
            self.assertEqual(ledger(c)["original"],c["prediction"]["label"])
    def test_labels_not_routing_inputs(self):
        c=copy.deepcopy(LABELS);c['CA01']['reviewed']='class-a'
        self.assertEqual(evaluate(CASES,c)['rows'][0]['separate_ledger'],evaluate(CASES,LABELS)['rows'][0]['separate_ledger'])
    def test_cutoff(self):
        c=copy.deepcopy(CASES[5])
        self.assertEqual(ledger(c)['reviewed'],'class-b')
        c['cutoff']=12
        self.assertEqual(ledger(c)['reviewed'],'class-a')
    def test_conflicting_revision(self):
        self.assertFalse(ledger(CASES[12])['eligible'])
    def test_duplicate_retry(self):
        self.assertTrue(ledger(CASES[3])['eligible'])
    def test_withdrawal(self):
        self.assertFalse(ledger(CASES[13])['eligible'])
    def test_overwrite_inflates(self):
        self.assertEqual(flat(CASES[0])['original'],flat(CASES[0])['reviewed'])
        self.assertNotEqual(ledger(CASES[0])['original'],ledger(CASES[0])['reviewed'])
    def test_no_label_leakage(self):
        c=copy.deepcopy(CASES[0]);before=copy.deepcopy(c)
        ledger(c);self.assertEqual(c,before)
    def test_invalid_receipt_does_not_overwrite(self):
        self.assertEqual(ledger(CASES[15])['reviewed'],'class-b')
if __name__=="__main__": unittest.main()
