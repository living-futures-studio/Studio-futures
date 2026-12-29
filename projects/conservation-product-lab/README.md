# Wildbook photo-batch preflight

**One bounded product experiment · 2026-12-29 · AI-assisted, independent prototype**

## Problem and evidence

A researcher preparing a bulk import must reconcile each spreadsheet media reference with the corresponding file. A mismatch discovered after beginning upload requires correction; Wildbook already provides native validation. The question is whether a deliberately narrow, offline preflight moves discovery earlier and reduces rework. **The requirement is observed; the frequency, cost and user value of late discoveries are hypotheses.**

Source check on 2026-12-29:

- [Official bulk import guide](https://wildbook.docs.wildme.org/data/bulk-import-beta.html): describes one photo folder, unique names, exact matches between filenames and cells, numbered media columns and a recommended batch size of at most 200 encounters. A row represents one encounter. It also describes default approved status and spreadsheet review.
- [Official FAQ](https://wildbook.docs.wildme.org/faq/bulk-import-faq.html): documents path-bearing references and larger supported batches, but advises smaller batches for responsiveness. Its examples vary in capitalization. This prototype is intentionally flat, not a generic importer or a statement that paths or other header variants are universally invalid.
- [Photography guide](https://wildbook.docs.wildme.org/data/photography-guidelines.html): lists JPG, JPEG, PNG and BMP among photo formats. The tool checks only these filename suffixes as a limited profile, never the image content.
- [Wildbook 11.0 release, Nov 4, 2026](https://github.com/WildMeOrg/Wildbook/releases/tag/11.0): GitHub latest non-prerelease returned 11.0 at check time. The release introduces an opt-in submissions API pilot. This prototype does not interact with that API.
- [11.0 spreadsheet source](https://github.com/WildMeOrg/Wildbook/blob/11.0/frontend/src/pages/BulkImport/BulkImportSpreadsheet.jsx#L79-L103) and [native validation source](https://github.com/WildMeOrg/Wildbook/blob/11.0/frontend/src/pages/BulkImport/BulkImportStore.js#L97-L120): the tagged UI groups lowercase-camelcase mediaAsset fields, and checks uploaded names. We use canonical lowercase-camelcase headers for the local profile and flag alternate spellings for review/correction rather than silently normalize. Native code also permits certain empty media values; requiring a first photo is our chosen photo-batch policy, not a universal importer rule.
- [Living World Lab public portfolio](https://living-world-lab-rs.strollingcrumb5.chatgpt.site/): inspected the live home in a desktop cloud browser. Its projects include WildStart volunteer fit, Shared Ground, Open Minds and Field Brief; this experiment is complementary to those and a single-encounter intake workflow. This branch does not alter any hosted site.

No upstream code, wildlife images, templates or data were copied. Source links are references; original code and fictional fixture data are subject to the portfolio's existing rights statement, not a new blanket license. No partnership or upstream contribution is claimed.

## Try it

Python 3.10+; standard library only. From this folder:

```sh
python -m unittest -v
python preflight.py fixtures/example.csv --manifest fixtures/example-manifest.txt
```

The example is intentionally defective and exits 2. For an authorized local batch, use either a UTF-8 text inventory (one filename per line) or a flat directory:

```sh
python preflight.py encounters.csv --photos-dir photos
```

Do not share real manifests or output publicly. The directory option inventories filenames only, rejects symlinks and non-file entries, and does not open, rename or upload image files. CSV and filenames are processed locally. Output refers to encounter record ordinal (excluding the header and physical empty lines), canonical column and inventory index (manifest order or sorted directory names); it omits filename and cell values. File extensions are not a proof of file format. No network activity or credentials.

| Exit | Verdict | Next step |
|---|---|---|
| 0 | NAME_CHECK_CLEAR | Scoped name check found no issues. Still review metadata, rights, privacy, native validation and upload authorization. |
| 1 | REVIEW | Inspect conservative policy warnings; e.g., batch >200, unused files, naming/format ambiguity. |
| 2 | BLOCK | Resolve exact match or structural failures in this profile before continuing. |

No implicit corrections or splitting. Case-insensitive names are not substituted; check associated evidence before renaming manually. An exact match cannot detect a wrong photo that happens to have the correct name. The documented 200-row recommendation is not a hard import limit.

## Observed results

Python 3.12.16, local CLI run; no actual Wildbook session, files or credentials.

- `python -m unittest -v`: 25/25 passing, including six separately stored synthetic challenge examples with six exact verdict and issue-code matches. All authored by the same AI assistant; not independently held out or human reviewed.
- `python -m py_compile preflight.py test_preflight.py`: passed.
- Example: 3 encounter rows, 4 inventory entries; blocked record 2's missing exact reference and flagged unused inventory entry 4. Expected exit 2; two executions produced byte-identical JSON (`cmp` exit 0). See [machine-readable output](fixtures/example-result.json).
- 200-row fixture cleared the name check; 201-row fixture produced a review warning, not a rejection. The directory test verified the synthetic placeholder file stayed unchanged and a nested directory was rejected. Placeholder content was intentionally not a photo; the checker does not inspect image bytes.
- The challenge with an invalid year intentionally clears the limited name check. This demonstrates why the verdict must never be labeled “upload ready.”

No real model inference, actual import, human trial, independent review or operational timing was performed. Cannot claim time savings, live compatibility, accuracy of metadata, quality of identification, or conservation benefit. The CLI is not a website; responsive, screen-reader and mobile/desktop browser checks are not applicable to this artifact and were not run. Terminal accessibility with assistive technology also remains untested. The scope excludes Excel, alternate delimiter formats, nested paths, actual photo quality and site-specific configurations.

## User testing script (proposed, not run)

Recruit three consenting staff who prepare batches, through Rachel only. Use **fictional data**, not screenshots or files from actual operations. Before testing, have a non-author create and lock two comparable 20-row CSV/manifest pairs (each with 5 deliberately seeded true missing or ambiguous references and 2 review-only warnings). Keep the defect key separate. Counterbalance which batch is manually checked first vs with the tool; use the current official checklist for manual checking. Give the same 5-minute cap per batch and no coaching beyond the instructions. Ask each participant to identify discrepancies, record row/column or inventory position, explain the disposition, and say what still needs native review. No upload.

Record anonymous participant number, order, elapsed seconds, planted defects detected, false alarms, unresolved errors, incorrect claims of full readiness, and confidence in interpretation. Review warnings separately. Decision target (not observed): across three participants, ≥90% true planted defects located with tool, no incorrect full-readiness claims, and median tool time at least 25% lower than manual review without more false positives. If not met, interview about the bottleneck, revise the output or stop. Sample too small for population inference; verify the actual staff pain before proposing integration.

## Rachel's personal 20-minute exercise

1. Read the official filename and batch guidance (4 minutes).
2. Inspect the example CSV and inventory manually without the saved JSON; list mismatches and uncertainty (5 minutes).
3. Run the checker, compare to your list, and create a new fictional case where the wrong image can still have the expected filename or an invalid metadata field (7 minutes).
4. Record the expected/actual verdict, your elapsed times and why a clear name match is not an approval. Write one additional check you would prioritize and the harm it addresses (4 minutes).

Evidence: a short independent worksheet showing manual findings, observed CLI output, one novel counterexample and a justified next check. Do not mark this complete from AI-run tests.

## Review gate

Review the exact draft revision, independently execute the commands and review source assumptions and the limitations. Decide whether to test with staff **before** considering a user-facing tool. No merge, site update, public deployment, external message or live integration is authorized here. Rollback is simply discarding the draft or local copy; there is no live state change. If later approved for a new staged UI, validate core use cases, accessibility, privacy, 320/390/1280px layouts and performance independently before requesting separate publication approval.

Attribution: AI assistant researched sources, authored implementation, fictional cases and test report, and ran the local checks. No personal work or practice completion attributed to Rachel.
