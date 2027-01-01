import copy
from decimal import Decimal
import json
from pathlib import Path
import tempfile
import unittest
from build import load, compare, render, brief, ROOT

class AcousticTest(unittest.TestCase):
    def setUp(self):
        self.data=load()
    def changed(self, edit):
        raw = json.loads((ROOT / "data.json").read_text())
        edit(raw)
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"bad.json"
            path.write_text(json.dumps(raw))
            with self.assertRaises(ValueError):
                load(path)
    def test_count(self):
        self.assertEqual(len(self.data["index"]),24)
        self.assertEqual(sum(len(compare(self.data,b["id"],q)) for b in self.data["bands"] for q in self.data["percentiles"]),108)
    def test_may(self):
        for band, a,b,d in [("broadband","114.6","109.6","-5.0"),("echolocation","85.2","87.74","2.54"),("communication","97.74","100.74","3.00")]:
            self.assertEqual(compare(self.data,band,"Q50")[4],(5,Decimal(a),Decimal(b),Decimal(d)))
    def test_other_percentiles(self):
        self.assertEqual(compare(self.data,"echolocation","Q95")[11],(12,Decimal("98.15"),Decimal("100.1"),Decimal("1.95")))
        self.assertEqual(compare(self.data,"communication","Q5")[0],(1,Decimal("93.97"),Decimal("98.35"),Decimal("4.38")))
    def test_unknown(self):
        for band,q in [("vessel","Q50"),("communication","Q100")]:
            with self.assertRaises(ValueError): compare(self.data,band,q)
    def test_missing(self):
        self.changed(lambda d:d["rows"].pop())
    def test_duplicate(self):
        self.changed(lambda d:d["rows"].append(d["rows"][0]))
    def test_bad_band_order(self):
        self.changed(lambda d:d["bands"].reverse())
    def test_wrong_station(self):
        self.changed(lambda d:d.update(station="Another station"))
    def test_wrong_unit(self):
        self.changed(lambda d:d.update(unit="dB(A)"))
    def test_wrong_frequency_band(self):
        self.changed(lambda d:d["bands"][1].update(hz="500–15,000 Hz"))
    def test_misleading_band_label(self):
        self.changed(lambda d:d["bands"][2].update(label="Confirmed whale calls"))
    def test_wrong_source_link(self):
        self.changed(lambda d:d.update(url="https://example.org/other"))
    def test_missing_rights(self):
        self.changed(lambda d:d.update(license="Unknown"))
    def test_bad_number(self):
        self.changed(lambda d:d["rows"][0]["values"].__setitem__(0,"NaN"))
    def test_percentile_order(self):
        self.changed(lambda d:d["rows"][0]["values"].__setitem__(0,"999"))
    def test_output(self):
        html=render(self.data)
        self.assertEqual(html.count("<details"),9)
        self.assertEqual(html.count('<th scope="row">'),108)
        for term in ["Observed vs calculated", "not a biologically determined safety threshold",self.data["url"],"Open Government Licence","-5.00","+2.54","+3.00"]:
            self.assertIn(term,html)
        self.assertIn("not agreed",brief(self.data))
    def test_reproducible(self):
        self.assertEqual(render(self.data),(ROOT/"preview.html").read_text())
        self.assertEqual(brief(self.data),(ROOT/"evidence-brief.md").read_text())

if __name__=="__main__":
    unittest.main()
