import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from preflight import check

H = "Encounter.mediaAsset0"
P = "Photo A.jpg"


class TestPreflight(unittest.TestCase):
    def assert_case(self, csv, names, verdict, required=()):
        result = check(csv, names)
        self.assertEqual(result["verdict"], verdict, result)
        self.assertTrue(set(required) <= {i["code"] for i in result["issues"]}, result)
        return result

    def test_clean(self):
        self.assert_case(f"{H}\n{P}\n", [P], "NAME_CHECK_CLEAR")

    def test_multiple_photos(self):
        self.assert_case(f"{H},Encounter.mediaAsset1\n{P},Photo B.png\n",
                         [P, "Photo B.png"], "NAME_CHECK_CLEAR")

    def test_no_match(self):
        r = self.assert_case(f"{H}\n{P}\nPhoto B.jpg\n", [P], "BLOCK",
                             ["NO_UNIQUE_EXACT_MATCH"])
        self.assertEqual(r["issues"][0]["record"], 2)

    def test_case_mismatch(self):
        self.assert_case(f"{H}\nphoto a.jpg\n", [P], "BLOCK", ["NO_UNIQUE_EXACT_MATCH"])

    def test_duplicate_inventory(self):
        self.assert_case(f"{H}\n{P}\n", [P, P], "BLOCK", ["DUPLICATE_INVENTORY_NAME"])

    def test_case_collision(self):
        self.assert_case(f"{H}\n{P}\nphoto a.jpg\n", [P, "photo a.jpg"], "REVIEW",
                         ["CASE_COLLISION_REVIEW"])

    def test_unsupported_name(self):
        self.assert_case(f"{H}\nPhoto_A.jpg\n", ["Photo_A.jpg"], "REVIEW",
                         ["FILENAME_POLICY_REVIEW", "ASSET_NAME_POLICY_REVIEW"])

    def test_path_is_outside_profile(self):
        self.assert_case(f"{H}\nfolder/{P}\n", [P], "BLOCK",
                         ["ASSET_PATH_OUTSIDE_FLAT_PROFILE"])

    def test_uppercase_header_ambiguity(self):
        self.assert_case(f"Encounter.MediaAsset0\n{P}\n", [P], "BLOCK",
                         ["NONCANONICAL_MEDIA_HEADER", "MISSING_MEDIA_ZERO_HEADER"])

    def test_noncanonical_extra_column(self):
        self.assert_case(f"{H},Encounter.mediaAsset01\n{P},Photo B.jpg\n",
                         [P], "BLOCK", ["NONCANONICAL_MEDIA_HEADER"])

    def test_duplicate_header(self):
        self.assert_case(f"{H},{H}\n{P},{P}\n", [P], "BLOCK", ["DUPLICATE_OR_EMPTY_HEADER"])

    def test_missing_photo_zero(self):
        self.assert_case(f"{H},Encounter.year\n,2026\n", [], "BLOCK", ["PHOTO_ZERO_EMPTY"])

    def test_optional_empty_column(self):
        self.assert_case(f"{H},Encounter.mediaAsset1\n{P},\n", [P], "NAME_CHECK_CLEAR")

    def test_gap(self):
        self.assert_case(f"{H},Encounter.mediaAsset2\n{P},Photo B.jpg\n",
                         [P, "Photo B.jpg"], "REVIEW", ["MEDIA_COLUMN_GAP"])

    def test_unused_inventory(self):
        self.assert_case(f"{H}\n{P}\n", [P, "Photo B.jpg"], "REVIEW",
                         ["UNREFERENCED_INVENTORY"])

    def test_outside_extension_profile(self):
        self.assert_case(f"{H}\nPhoto A.mp4\n", ["Photo A.mp4"], "REVIEW",
                         ["OUTSIDE_PHOTO_EXTENSION_PROFILE"])

    def test_row_width_mismatch(self):
        self.assert_case(f"{H},Encounter.year\n{P}\n", [P], "BLOCK", ["ROW_WIDTH_MISMATCH"])

    def test_malformed_csv(self):
        self.assert_case(f'{H}\n"unfinished', [], "BLOCK", ["CSV_PARSE_OR_HEADER_ERROR"])

    def test_empty_sheet(self):
        self.assert_case(f"{H}\n", [], "BLOCK", ["NO_ENCOUNTER_ROWS"])

    def test_no_header(self):
        self.assert_case("", [], "BLOCK", ["NO_HEADER"])

    def test_200_and_201(self):
        for n, expected in [(200, "NAME_CHECK_CLEAR"), (201, "REVIEW")]:
            names = [f"Photo {i}.jpg" for i in range(n)]
            result = self.assert_case(H + "\n" + "\n".join(names), names, expected)
            self.assertEqual(result["encounter_rows"], n)

    def test_bom_and_quoted_multiline_nonmedia(self):
        r = self.assert_case(f'\ufeff{H},note\n{P},"line 1\nline 2"\n', [P], "NAME_CHECK_CLEAR")
        self.assertEqual(r["encounter_rows"], 1)

    def test_separate_challenge_examples(self):
        root = Path(__file__).parent / "fixtures"
        cases = json.loads((root / "challenge-cases.json").read_text())
        expectations = {e["id"]: e for e in json.loads((root / "challenge-expectations.json").read_text())}
        self.assertEqual({c["id"] for c in cases}, set(expectations))
        for case in cases:
            with self.subTest(case=case["id"]):
                expected = expectations[case["id"]]
                result = check(case["csv"], case["inventory"])
                self.assertEqual(result["verdict"], expected["verdict"])
                self.assertEqual(sorted(i["code"] for i in result["issues"]), sorted(expected["codes"]))

    def test_cli_exit_and_no_filenames(self):
        root = Path(__file__).parent
        args = [sys.executable, str(root / "preflight.py"),
                str(root / "fixtures/example.csv"), "--manifest",
                str(root / "fixtures/example-manifest.txt")]
        p = subprocess.run(args, capture_output=True, text=True, check=False)
        self.assertEqual(p.returncode, 2)
        self.assertNotIn("Photo", p.stdout)
        self.assertEqual(json.loads(p.stdout)["verdict"], "BLOCK")
        self.assertEqual(p.stderr, "")

    def test_local_directory_not_modified(self):
        root = Path(__file__).parent
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            photo_dir = base / "photos"
            photo_dir.mkdir()
            photo = photo_dir / P
            photo.write_bytes(b"synthetic placeholder, not image")
            sheet = base / "sheet.csv"
            sheet.write_text(f"{H}\n{P}\n")
            command = [sys.executable, str(root / "preflight.py"), str(sheet), "--photos-dir", str(photo_dir)]
            p = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0)
            self.assertEqual(photo.read_bytes(), b"synthetic placeholder, not image")
            (photo_dir / "subfolder").mkdir()
            p = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stdout)["issues"][0]["code"], "INPUT_NOT_READABLE_OR_FLAT")


if __name__ == "__main__":
    unittest.main()
