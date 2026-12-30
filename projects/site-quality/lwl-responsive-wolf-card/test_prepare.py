import tempfile
import unittest
from pathlib import Path
from PIL import Image
from prepare import ORIGINAL, NEW, patch_html, candidate_width, generate, psnr

class TestResponsiveCandidate(unittest.TestCase):
    def test_patch_exact_single_tag(self):
        page = '<a href="/shared-ground.html">'+ORIGINAL+'</a><figcaption>credit</figcaption>'
        result = patch_html(page)
        self.assertEqual(result.replace(NEW,ORIGINAL),page)
        self.assertIn('srcset="assets/wolf-snow-w480.jpg 480w, assets/wolf-snow-w768.jpg 768w, assets/wolf-snow.jpg 1440w"',result)
        self.assertIn('alt="Gray wolf standing in snow" width="1440" height="962" loading="lazy"',result)
    def test_changed_markup_rejected(self):
        for page in ("",ORIGINAL+ORIGINAL,ORIGINAL.replace('1440','1600')):
            with self.subTest(page=page), self.assertRaises(ValueError):
                patch_html(page)
    def test_width_selection(self):
        for slot,dpr,expected in [(285,1,480),(347,1,480),(347,2,768),(347,3,1440),(430,1,480),(430,2,1440)]:
            with self.subTest(slot=slot,dpr=dpr):
                self.assertEqual(candidate_width(slot,dpr),expected)
    def test_reject_changed_photo_without_writes(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/'index.html').write_text(ORIGINAL)
            (p/'wrong.jpg').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                generate(p/'index.html',p/'wrong.jpg',p/'out')
            self.assertFalse((p/'out').exists())
    def test_quality_signal(self):
        ref=Image.new("RGB",(10,10),(50,100,150))
        self.assertEqual(psnr(ref,ref),100.0)
        self.assertLess(psnr(ref,Image.new("RGB",(10,10),(255,255,255))),38)
if __name__=='__main__':
    unittest.main()
