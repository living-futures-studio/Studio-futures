# Review Window — same-dimension illustration budget (2027-01-01)

## Scope and observed baseline

**Hypothesis:** retain the six editorial illustrations at their current 623 × 414 dimensions and CSS crops, but reduce each compressed body by at least 10%, while requiring at least 38 dB RGB PSNR relative to the current decoded WebP. These are engineering acceptance thresholds, not proof of subjective quality. This is an incremental image improvement, not a solution to the whole reported slow-loading experience.

The owned public [Review Window](https://reviewwindow.org/) was v66, saved source `c55b47a1831cfe84dd13c7f330a97d0763c17dad` at check time. The supported Sites source checkout failed TLS certificate verification; no certificate bypass, Site source edits, pushes, or deployments. The program only consumes the exact six publicly served images, not private Site source. The responsive CSS defines a 216px desktop maximum and different mobile aspect ratios and positions; all six art files are already WebP. Preserving dimensions avoids changing crop geometry and supports existing device-density behavior. The browser showed Jobs and AI Safety each using its corresponding CSS pseudo-element image at 216 × 143.531 CSS px in Chromium at 1348 × 936. Document scroll width matched the viewport on both; selecting AI Safety changed the URL to `/?topic=security` and heading; Tab moved focus to Human control with focus-visible true. No external actions, no form submissions, no analytics inspected (UI displayed usage counts off).

A separate ordinary HTTPS GET sample (Accept-Encoding: gzip, br, 2027-01-01) recorded the following response **body** sizes, not a browser waterfall. These eight publicly declared resources returned HTTP 200. Requests completed in roughly 2.8–3.3 seconds in this environment; concurrent request/connection overhead makes this unsuitable as a page-load benchmark.

| Resource | Encoded response body bytes |
|---|---:|
| / | 53,483 |
| /rw/index.js?v=b9a71004a4f16cbf | 149,165 |
| /rw/shared.js?v=6ba61b08daadd697 | 40,902 |
| /reach.js | 3,758 |
| /mark.svg | 211 |
| /fonts/Fraunces_400Regular.woff2 | 21,500 |
| /fonts/DMSans_400Regular.woff2 | 17,364 |
| /topic-art/work.webp | 77,958 |
| **Sample sum** | **364,341** |

The larger JS is already minified; modifying application logic without current source is not justified. First image alone is a substantial declared asset but the whole site needs an actual waterfall. All six source assets returned 200 (manifest records byte count and SHA-256). Separate public GETs of /oversight, /week, /research, /case-study and /review returned 200; this does not establish linked interaction functionality. No full external link audit.

## Actual candidate and tests

All six originals remained untouched. A local batch generator checks source-specific hashes and dimensions, rejects animation or color/profile/EXIF/XMP changes, and chooses the smallest candidate in qualities 80–84 passing both gates. The output folder must be new and separate. It retains width, height and RGB mode; no CSS/HTML, accessibility text, links, code, source claims, tracking or consent changes. The candidate image files and comparison sheet are not included in this repository; they derive from owner-controlled public assets and no third-party reuse permission is implied.

| Topic | Before B | Candidate B | Savings | PSNR dB |
|---|---:|---:|---:|---:|
| Jobs | 77,958 | 68,622 | 12.0% | 38.57 |
| Economy | 72,582 | 63,378 | 12.7% | 38.55 |
| Privacy | 59,230 | 49,936 | 15.7% | 38.50 |
| AI Safety | 66,534 | 58,166 | 12.6% | 38.60 |
| Human control | 66,300 | 54,870 | 17.2% | 38.19 |
| Kids & learning | 66,662 | 56,696 | 15.0% | 38.01 |
| **Six-file sum** | **409,266** | **351,668** | **14.1%** | — |

Six-file total savings 57,598 B if all are downloaded once, **not** the first page saving. Default Jobs alone saves 9,336 B (~2.56% of the eight-resource sampled sum if everything else stays equal). Candidates are slightly lossy; agent viewed a local side-by-side contact sheet at 410px image width and did not observe gross crop/composition differences, but not a user/BVI/accessibility or true-device visual validation. The fidelity threshold does not guarantee readability, and texture detail may change.

Python 3.12, Pillow 13.0.0/libwebp 1.6.0. The following commands reproduce the local candidate. HTTPS requests are read-only, limited to the approved public paths. No network dependencies for unit tests.

```sh
# Run from projects/site-quality/review-window-art-budget.
python -m unittest -v
python -m py_compile candidate.py test_candidate.py
# Use a new scratch folder; never the live site or source directory.
mkdir -p /tmp/rw-qa-input
python - <<'PY'
import urllib.request
from pathlib import Path
import json
manifest=json.loads(Path('manifest.json').read_text())
for name in sorted(manifest['assets']):
    with urllib.request.urlopen('https://reviewwindow.org/topic-art/'+name,timeout=25) as r:
        assert r.status==200
        Path('/tmp/rw-qa-input',name).write_bytes(r.read())
PY
python candidate.py /tmp/rw-qa-input /tmp/rw-qa-candidate > /tmp/rw-qa-result.json
python candidate.py /tmp/rw-qa-input /tmp/rw-qa-repeat > /tmp/rw-qa-repeat.json
cmp /tmp/rw-qa-result.json /tmp/rw-qa-repeat.json
```

Observed 7/7 tests pass (synthetic contract and batch fixtures), compilation pass, actual public assets 6/6 accepted, repeat report and six output files byte-for-byte identical; six original SHA-256 values unchanged. `results.json` records actual real-asset execution in the above environment. If live asset hashes change, generation intentionally fails; re-review the revision rather than updating hashes to force it.

## Review decision and release gates

Review this generator and the measured tradeoff, then reconcile v66 with the **latest** owned source and existing performance work. No Site integration is approved or performed here. Before replacing these six files in a local/private stage: compare all layouts at 320/390/1280 CSS px including iPhone Safari and high DPR; inspect grain, lines, focal point and image crop at corresponding display sizes; confirm active topic, keyboard focus, controls, navigation, source text and links unchanged. Run repeat cold/warm network tests under identical device/network conditions with actual resource selection, transfer, latency and LCP/other available lab vitals; field CWV and traffic remain unknown. Browser performance entry access was unavailable in desktop inspection and viewport resize was not available. Mobile/Safari, contrast, screen reader, full keyboard path, actual candidate staging, browser comparison, broader scientific/source accuracy and performance regression checks were **not run**. Separate exact-revision merge and publication approvals required; no deployment by this QA role.

Rollback: retain original six files by hash; omit candidate replacement or restore byte-identical originals, then smoke-test six topic selections and controls, visible artwork with crop unchanged, links, and resource HTTP responses. Do not publish if candidate appearance, accessibility, source or load behavior regresses.

AI-assisted QA work; no human proficiency or validation claimed.
