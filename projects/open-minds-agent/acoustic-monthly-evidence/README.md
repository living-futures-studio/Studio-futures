# Historical acoustic evidence module — review only

**Question:** Can a reader distinguish measured sound statistics from a causal claim about killer-whale habitat quality? This is a portable, offline module for The Ocean We Can't Hear, not a new site or a live integration.

## Reproduce

- Python 3.10+: `python build.py && python -m unittest -v`
- Open `preview.html` locally; expand any of the nine views to compare the same calendar month, band and percentile in 2023 and 2024. All numeric data and source links remain usable without JavaScript; signed deltas are available in text.
- With Playwright and a locally installed Chromium: `node browser-check.cjs` (set `CHROMIUM_EXECUTABLE` if necessary). A real iPhone/Safari test and visual review are still required.
- `evidence-brief.md` is generated locally, with a reproducible May median example.

## Provenance

Public data report: Burnham, R., Vagle, S. (2026), *Passive acoustic data to characterize and monitor the soundscape of the Salish Sea*. Canadian Data Report of Fisheries and Aquatic Sciences 1483. [Report PDF](https://publications.gc.ca/collections/collection_2026/mpo-dfo/fs97-13/Fs97-13-1483-eng.pdf), Appendix Table 1a, dates 2023-01-01 to 2024-12-01. Catalogued during [April 13–17, 2026](https://publications.gc.ca/site/eng/weeklyAcquisitionList/list/2026/26-16/20260413-20260417.html); exact publication day unverified. Older reference newly analyzed, not a December publication. Report copyright and Open Government Licence (p. ii); adapted numeric subset, no images or affiliation claimed.

Extracted 24 dated monthly rows × nine Q5/Q50/Q95 values, in the published band order: broadband 10–100,000 Hz, echolocation range 15,000–100,000 Hz, communication range 500–15,000 Hz. The original table columns are Avg, Std, Q5, Q50, Q95 for each band; retained percentile cells only (positions 3–5, 8–10 and 13–15 after the date). The report notes continuous passive acoustic measurement with maintenance and technical gaps. The module uses monthly reported SPL in dB, exactly as summarized in Table 1a, not spectral measurements interpreted independently, not raw audio, and no precise animal locations. The word “communication” describes a frequency range, **not detected calls**. Percentiles describe distributions, not confidence intervals.

Cross-check: [DFO's interim objective](https://www.pac.dfo-mpo.gc.ca/fm-gp/mammals-mammiferes/whales-baleines/srkw-interim-noise-bruit-temporaire-ers-eng.html) is based on 2023 weekly (not monthly) measurements and is not a biological threshold. The [NOAA–Port of Seattle collaborative desktop study](https://pmel.noaa.gov/acoustics/featured-publication/understanding-and-mitigating-human-made-noise-impacts-southern-resident-killer/) describes monitoring gaps. These are separate data/method and policy/program evidence, not interchangeable outcomes.

## Observed results and checks (2026-12-30)

- 108 matched month/band/percentile differences: 24 observed months, 216 published percentile cells. May median: broadband 114.6 → 109.6 dB (−5.00); echolocation range 85.2 → 87.74 (+2.54); communication range 97.74 → 100.74 (+3.00). This mixed direction is descriptive—not evidence of vessel-related causality, habitat quality, policy compliance or animal response.
- 11 Python unit tests passed, including exact examples, missing/duplicate dates, unknown band/statistic, nonfinite values, percentile order, output and deterministic regeneration.
- `node --check browser-check.cjs` passed. Browser execution attempted with both system and Playwright Chromium; neither executable exists. **320/390/1280px rendering, keyboard interaction, browser accessibility and screenshots not verified.** Do not treat as passed.
- Static palette calculations: body text on background 12.95:1, on white 14.25:1, on note 11.70:1; link on background 7.60:1, link on note 6.87:1; focus outline on white 5.22:1; bars on track 6.38:1 and 5.19:1. Not a full WCAG audit. Native disclosures, semantic tables, signed numbers and source anchors are implemented; actual assistive technology and target-device checks remain.
- HTML ~35 KB, no external asset dependencies or tracking. Static size not a performance metric; loading/regressions against live source not measured.
- Sources checked against report text/table and official context. The extraction is AI-assisted, not independently expert-reviewed; verify source cells and units before approval.

## Next decision, acceptance and rollback

Approve this revision for integration only after independently checking the source rows. The site source checkout failed, so do not add a new page or replace the live exhibit. On restored access, reconcile current exhibit, integrate as a narrow optional comparison, preserve its credited images and existing interactions. Verify exact latest source, test 320/390/1280px and iPhone Safari including opening views, scrolling, keyboard focus, readable tables and links. Verify no live animal positions or causal claims, capture before/after resource and responsiveness evidence, then show staged exact revision for separate publication approval. Rollback: omit/revert only the module integration and confirm original exhibit navigation, source links and existing controls. No public or private Site deployment was performed for this module.

A proposed AI contribution (not an existing collaboration): domain partners can adjudicate extracted station/date/band/statistic/unit tuples against the original table; require exact match and abstention for missing rows or incompatible windows, explicitly evaluate column/period swaps and false policy conclusions. Do not assume AI adds value until compared against a deterministic extractor.

## 2027-01-01: fail closed on altered measurement metadata

Hypothesis: strict, source-specific metadata validation will prevent plausible-looking
charts from presenting the wrong measurement definition. The unchanged builder
accepted all six synthetic metadata mutations (station, unit, frequency band,
misleading call-detection label, source URL, rights) although the numeric rows
were unchanged. This was a software test using intentionally altered copies,
not new observations or model results.

The loader now rejects metadata outside the fixed, previously extracted Table 1a
contract before formatting any comparison. The frequency ranges, percentiles,
weekly reference year and non-biological status of the objective were
rechecked against DFO's [official interim objective](https://www.pac.dfo-mpo.gc.ca/fm-gp/mammals-mammiferes/whales-baleines/srkw-interim-noise-bruit-temporaire-ers-eng.html)
on Jan 1. The original report PDF was not retrievable through today's search
tool; the existing numerical extraction has not been independently re-audited
today. This contract detects mismatched metadata, **not** a plausible incorrect
numeric transcription or a false source assertion with matching strings.
A new station, timescale, or report requires deliberately reviewed provenance
and a revised module, not a relabelled data file.

Observed local checks:
- Original baseline: 11 tests passed; 6/6 intentionally inconsistent metadata
  variants accepted. Updated: 17 tests passed, including rejection of all six.
- `python build.py && python -m unittest -v` and `node --check browser-check.cjs`
  passed. Generated HTML and brief SHA-256 were identical before/after:
  `5751fdcd54011f1398989032dfd94c05718b8d2f75d7b34ff87a171142992aae`
  and `0876fe8696835499bb24b32aa8d436833304cbffee9f45f444b25ca0b1423b9c`.
- `node browser-check.cjs` failed at Chromium launch (binary unavailable).
  Mobile widths, Safari/real device, keyboard, assistive technology, and live
  integration/performance remain unverified. No changes to generated exhibit
  UI, data, imagery, source links, or release authorization.

Acceptance: all six malformed copies fail closed; all 11 prior checks pass;
generated artifacts remain byte-identical. Next: independently check the
original source cells and then exercise the existing browser QA harness before
any integration. The patch is AI-assisted; no expert review claimed.
