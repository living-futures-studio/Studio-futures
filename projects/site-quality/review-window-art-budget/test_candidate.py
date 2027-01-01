import io
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import candidate


def image_bytes(size=(623,414), color=(60,80,100), fmt="WEBP"):
    image = Image.new("RGB", size, color)
    buffer = io.BytesIO()
    image.save(buffer, fmt, lossless=True)
    return buffer.getvalue()


class TestCandidates(unittest.TestCase):
    def test_digest(self):
        self.assertEqual(candidate.digest(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_format_and_dimensions(self):
        raw = image_bytes()
        self.assertEqual(candidate.decode(raw,[623,414]).size, (623,414))
        with self.assertRaises(ValueError):
            candidate.decode(raw,[624,414])
        with self.assertRaises(ValueError):
            candidate.decode(image_bytes(fmt="PNG"),[623,414])

    def test_psnr_identical_and_large_difference(self):
        a=Image.new("RGB",(3,3),(0,0,0))
        b=Image.new("RGB",(3,3),(255,255,255))
        self.assertTrue(math.isinf(candidate.psnr(a,a)))
        self.assertAlmostEqual(candidate.psnr(a,b), 0)
        with self.assertRaises(ValueError):
            candidate.psnr(a,Image.new("RGB",(4,4)))

    def test_psnr_and_byte_gates_fail_closed(self):
        with patch.object(candidate,"MIN_PSNR", 999), patch.object(candidate,"MIN_SAVING", 1.0):
            with self.assertRaisesRegex(ValueError,"No candidate"):
                candidate.choose(image_bytes(), [623,414])

    def test_scope_and_existing_output_rejected(self):
        manifest=json.loads(Path("manifest.json").read_text())
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"new directory"):
                candidate.generate(manifest,d,d)
            bad=dict(manifest,assets={"other.webp":{}})
            with self.assertRaisesRegex(ValueError,"scope"):
                candidate.generate(bad,d,Path(d)/"output")

    def test_changed_input_rejected_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/"src";source.mkdir()
            for name in candidate.NAMES:
                (source/name).write_bytes(image_bytes())
            target=root/"out"
            manifest=json.loads(Path("manifest.json").read_text())
            with self.assertRaisesRegex(ValueError,"Original changed"):
                candidate.generate(manifest,source,target)
            self.assertFalse(target.exists())

    def test_success_preserves_source_and_reports(self):
        # Synthetic files; mock selection to isolate batch commit/report logic,
        # actual encoder gates are validated separately on observed assets.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/"src";source.mkdir()
            raw=image_bytes()
            specs={}
            for name in candidate.NAMES:
                (source/name).write_bytes(raw)
                specs[name]={"bytes":len(raw),"sha256":candidate.digest(raw)}
            target=root/"out"
            with patch.object(candidate,"choose",return_value=(raw,80,math.inf)):
                result=candidate.generate({"assets":specs,"size":[623,414]},source,target)
            self.assertEqual(len(result["assets"]),6)
            self.assertEqual(result["savingBytes"],0)
            self.assertTrue(all((source/n).read_bytes()==raw for n in candidate.NAMES))
            self.assertTrue(all((target/n).read_bytes()==raw for n in candidate.NAMES))
            self.assertEqual(json.loads((target/"results.json").read_text()),result)


if __name__ == "__main__":
    unittest.main()
