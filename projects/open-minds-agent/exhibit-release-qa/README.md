# Exhibit release integrity check

When integrating a reviewed conservation exhibit into an existing site, copying an approved script or photo to a different path should not silently change its bytes. This small, dependency-free Python 3.10+ tool compares selected staged files to blobs at an **immutable approved Git commit**. It is a release guard, not a science validation, accessibility audit, proof of approval, or deployment tool.

Supply a local approved repository, exact commit SHA, staged site directory, and a JSON array of explicitly reviewed relative mappings. Example (synthetic paths):

```json
[
  {"approved":"dist/assets/exhibit.js","staged":"public/exhibits/exhibit.js"},
  {"approved":"dist/assets/photo.webp","staged":"public/exhibits/photo.webp"}
]
```

```sh
python -m unittest discover -s . -p 'test_*.py' -v
python check_assets.py /path/to/approved-repo FULL_COMMIT_SHA /path/to/staged-site mapping.json
```

Exit 0: every mapped byte sequence matches. Exit 1: changed or missing mapped assets. Exit 2: invalid inputs. No stage writes; no external calls. Keep site-specific mappings private when needed. An empty mapping is rejected, but omitted files are not detected: independently review the scoped release diff. Intentional content, routing or CSS changes require exact-revision review, regardless of the result.

## Observed run, 2026-12-28 (AI-assisted)

- Five synthetic-fixture unit tests passed: matching binary data, changed bytes, missing blobs/files, path and duplicate checks, symlink escape.
- Applied to a local salmon/bird exhibit integration: 6/6 selected approved scripts, styles, and photos were byte-identical. Their private sources/mappings are not stored here.
- Manual browser QA discovered a narrow-screen clipping issue that byte checks cannot detect. A scoped stylesheet was added; local browser CSS viewport checks at 320/390/1280 showed the two exhibits' tab rows and selected content fitting after the correction. Not a real-device or automated accessibility/production performance certification.
- The exact revised release remains staged pending human review. No release was authorized by this utility.

Acceptance: test suite passes, matching sample exits 0, changed/missing fixtures fail the comparison, noncanonical paths and out-of-root resolution are refused, review scope separately checked. Next: run an independent whole-page link and keyboard/assistive-technology audit on the exact approved release candidate before publication.
