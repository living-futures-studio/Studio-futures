"""Local, read-only name/row preflight for Wildbook CSV photo batches.

Not an importer or an approval decision. Never prints filenames or cell values.
"""
import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

ASSET = re.compile(r"Encounter\.mediaAsset(0|[1-9][0-9]*)\Z")
NAME = re.compile(r"[A-Za-z0-9. ]+\Z")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}  # limited prototype profile


def check(csv_text, filenames):
    issues = []
    count = 0

    def add(code, severity="BLOCK", row=None, column=None, item=None):
        issue = {"severity": severity, "code": code}
        for key, value in (("record", row), ("column", column), ("inventory_item", item)):
            if value is not None:
                issue[key] = value
        issues.append(issue)

    def finish():
        verdict = ("BLOCK" if any(i["severity"] == "BLOCK" for i in issues)
                   else "REVIEW" if issues else "NAME_CHECK_CLEAR")
        return {"scope": "flat CSV photo-batch name check only",
                "encounter_rows": count, "inventory_entries": len(filenames),
                "verdict": verdict, "issues": issues,
                "next": "Human metadata, rights, location sensitivity and native importer review required."}

    exact = Counter(filenames)
    folded = Counter(name.casefold() for name in filenames)
    for i, name in enumerate(filenames, 1):
        if not name or "/" in name or "\\" in name or name in {".", ".."}:
            add("NOT_FLAT_FILENAME", item=i)
        elif not NAME.fullmatch(name) or name != name.strip():
            add("FILENAME_POLICY_REVIEW", "REVIEW", item=i)
        if Path(name).suffix.lower() not in EXTENSIONS:
            add("OUTSIDE_PHOTO_EXTENSION_PROFILE", "REVIEW", item=i)
        if exact[name] > 1:
            add("DUPLICATE_INVENTORY_NAME", item=i)
        elif folded[name.casefold()] > 1:
            add("CASE_COLLISION_REVIEW", "REVIEW", item=i)

    try:
        rows = csv.reader(io.StringIO(csv_text.removeprefix("\ufeff"), newline=""), strict=True)
        header = next(rows, None)
        if not header:
            add("NO_HEADER")
            return finish()
        if len(set(header)) != len(header) or any(not h.strip() for h in header):
            add("DUPLICATE_OR_EMPTY_HEADER")
            return finish()
        assets = [(i, int(m.group(1))) for i, h in enumerate(header)
                  if (m := ASSET.fullmatch(h))]
        if any("encounter.mediaasset" in h.lower() and not ASSET.fullmatch(h) for h in header):
            add("NONCANONICAL_MEDIA_HEADER")
        if not any(n == 0 for _, n in assets):
            add("MISSING_MEDIA_ZERO_HEADER")
        indices = sorted(n for _, n in assets)
        if indices and any(n != i for i, n in enumerate(indices)):
            add("MEDIA_COLUMN_GAP", "REVIEW")
        used = set()
        for row in rows:
            if not row:  # physical blank lines are not encounters
                continue
            count += 1
            record = count  # record ordinal, not physical CSV line
            if len(row) != len(header):
                add("ROW_WIDTH_MISMATCH", row=record)
                continue
            zero = next((row[i] for i, n in assets if n == 0), "")
            if not zero.strip():
                add("PHOTO_ZERO_EMPTY", row=record, column="Encounter.mediaAsset0")
            for i, n in assets:
                value = row[i]
                if not value:
                    continue
                column = f"Encounter.mediaAsset{n}"
                if value != value.strip() or not NAME.fullmatch(value):
                    add("ASSET_NAME_POLICY_REVIEW", "REVIEW", row=record, column=column)
                if "/" in value or "\\" in value:
                    add("ASSET_PATH_OUTSIDE_FLAT_PROFILE", row=record, column=column)
                    continue
                if exact[value] != 1:
                    add("NO_UNIQUE_EXACT_MATCH", row=record, column=column)
                else:
                    used.add(value)
        if not count:
            add("NO_ENCOUNTER_ROWS")
        if count > 200:
            add("BATCH_OVER_200", "REVIEW")
        for i, name in enumerate(filenames, 1):
            if name not in used:
                add("UNREFERENCED_INVENTORY", "REVIEW", item=i)
    except (csv.Error, ValueError):
        add("CSV_PARSE_OR_HEADER_ERROR")
    return finish()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--manifest", type=Path, help="UTF-8 newline-separated filenames (not paths)")
    group.add_argument("--photos-dir", type=Path, help="Inspect directory entry names only; no traversal")
    args = parser.parse_args(argv)
    try:
        if args.manifest:
            names = args.manifest.read_text(encoding="utf-8-sig").splitlines()
        else:
            entries = sorted(args.photos_dir.iterdir(), key=lambda p: p.name)
            if any(p.is_symlink() or not p.is_file() for p in entries):
                raise ValueError("unsupported entry")
            names = [p.name for p in entries]
        result = check(args.csv_file.read_text(encoding="utf-8-sig"), names)
    except (OSError, UnicodeError, ValueError):
        result = {"scope": "flat CSV photo-batch name check only",
                  "verdict": "BLOCK", "issues": [{"severity": "BLOCK", "code": "INPUT_NOT_READABLE_OR_FLAT"}],
                  "next": "Check local file permissions, UTF-8 encoding and flat file-only directory."}
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return {"NAME_CHECK_CLEAR": 0, "REVIEW": 1, "BLOCK": 2}[result["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
