import subprocess
import tempfile
from pathlib import Path
import unittest

from check_assets import compare


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.repo, self.stage = root / 'approved', root / 'stage'
        self.repo.mkdir(); self.stage.mkdir()
        def git(*args):
            return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.STDOUT)
        git('init', '-q')
        (self.repo / 'asset.bin').write_bytes(b'\x00\xffapproved')
        git('add', 'asset.bin')
        git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture')
        self.sha = git('rev-parse', 'HEAD').decode().strip()
        self.mapping = [{'approved': 'asset.bin', 'staged': 'new.bin'}]
        (self.stage / 'new.bin').write_bytes(b'\x00\xffapproved')

    def report(self, mapping=None):
        return compare(self.repo, self.sha, self.stage, self.mapping if mapping is None else mapping)

    def test_matching_bytes_at_new_path(self):
        self.assertEqual(self.report()['matched'], 1)

    def test_changed_bytes(self):
        (self.stage / 'new.bin').write_bytes(b'changed')
        self.assertEqual(self.report()['assets'][0]['status'], 'mismatch')

    def test_missing_stage_and_approved(self):
        (self.stage / 'new.bin').unlink()
        self.assertEqual(self.report()['assets'][0]['status'], 'missing-staged-file')
        self.assertEqual(self.report([{'approved': 'missing', 'staged': 'new.bin'}])['assets'][0]['status'], 'missing-approved-blob')

    def test_refuses_invalid_paths_and_duplicates(self):
        for path in ['../secret', '/absolute', 'a/../b', 'a\\b']:
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.report([{'approved': 'asset.bin', 'staged': path}])
        with self.assertRaises(ValueError):
            self.report(self.mapping * 2)
        with self.assertRaises(ValueError):
            self.report([])
        with self.assertRaises(ValueError):
            compare(self.repo, 'HEAD', self.stage, self.mapping)

    def test_refuses_stage_symlink_escape(self):
        (self.stage / 'new.bin').unlink()
        (self.stage / 'new.bin').symlink_to(self.repo / 'asset.bin')
        with self.assertRaises(ValueError):
            self.report()


if __name__ == '__main__':
    unittest.main()
