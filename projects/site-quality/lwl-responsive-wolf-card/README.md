# Living World Lab — responsive wolf card image candidate

AI-assisted independent QA, 2026-12-30. This is a bounded, reviewable **local integration candidate**, not a live fix or claim of user impact.

## Baseline and finding

- Site owner and public audience verified through Sites. Current **v25**, source commit `4e7a8d24161fd0c33f3d79400c26b7eb132fc33a`, deployment status succeeded. Audited [homepage](https://living-world-lab-rs.strollingcrumb5.chatgpt.site/).
- Desktop Chrome, 1363×936 CSS px, document scrollWidth 1348 px. The Shared Ground wolf card showed its image at **371.2×239.5 CSS px** but downloaded a 1440×962 JPEG, 232,313 bytes; no `srcset` or `sizes`. The image uses `object-fit: cover`, position 50% 44%. Width ratio 3.88:1 at the measured viewport; this is not a measurement of actual mobile DPR.
- One HTTP GET of the homepage returned 200, 23,382 bytes (5,460 ms wall time). The 18 unique directly declared resources (five images, six stylesheets, five scripts, two font preloads) all returned HTTP 200; 1,015,141 bytes including HTML, assuming every enumerated resource is fetched. 793,535 image bytes, 84,490 stylesheet bytes, 66,506 script bytes. These are **uncompressed response-body inventory totals**, not browser transfer, critical-path speed, Lighthouse, or field CWV; lazy images may not load at startup. No traffic or funnel data accessed.
- Browser spot checks passed: Open Minds project link rendered the expected case and focused its container; return to Selected projects focused section; discovery expanded/collapsed corresponding panels; Enter on Skip to example focused selected radio; Return on initial Skip to content moved focus to main, then Tab to first main link. No content form submitted. Script-routed fragments absent from static HTML are not necessarily broken. Two internal page links (`shared-ground.html`, `first-shift.html`) and three project share routes returned HTTP 200; this does not certify their full flows. Images visible on initial viewport loaded; elephant image deferred.
- The Measure homepage separately returned HTTP 200; no deeper QA claim. No distinct public Living Futures Studio Site was found in owned Sites listing; private studio/dashboard not treated as public.

## Hypothesis

Retain the existing image as full resolution fallback and supply smaller same-format JPEGs for lower pixel demand. Do not change crop, CSS, dimensions, alternative text, lazy loading, link or credit. Candidate sizes conservatively approximate the existing 1-column / 43% intermediate / 3-column CSS layout. Actual selection is a browser decision and must be measured on staging. We do not change responsive layout here.

## Reproduce locally

Python 3 and Pillow 13.0.0 used. Read the latest source checkout or public captured HTML and the corresponding asset. No network calls in the script. The supplied input is deliberately revision-bound (single exact tag and SHA-256 match). Stop on mismatch rather than overwriting a later revision. Do not upload the captured HTML or photos to the portfolio repository.

```sh
python -m unittest -v
python prepare.py --html /path/to/captured/index.html --photo /path/to/assets/wolf-snow.jpg --out candidate
python -m py_compile prepare.py test_prepare.py
```

The output is only a local changed HTML file, original fallback and 2 new assets, plus metrics. It is **not** a complete static website. The public photo's existing credit is Tracy Brooks / USFWS, public domain per the published caption and [source](https://commons.wikimedia.org/wiki/File:Canis_lupus_standing_in_snow.jpg); no third-party asset is included in this PR. Keep the caption intact.

## Observed local tests

Five unit tests passed, plus compile, exact one-tag diff, unchanged fallback hash and two real-photo generation checks with Pillow LANCZOS and quality 93 JPEG, no chroma subsampling. PSNR measures encoding difference from each resized reference; threshold 38 dB is a proposed guard, not scientific or human-perception validation.

| Candidate | Bytes | Reduction vs 232,313 | Encoding PSNR |
|---|---:|---:|---:|
| 480×321 | 71,696 | 69.1% | 40.57 dB |
| 768×513 | 152,425 | 34.4% | 42.15 dB |
| 1440×962 fallback (unchanged) | 232,313 | 0% | original |

Potential impact for a browser selecting 480px is 160,617 fewer image body bytes; 768px saves 79,888. High-DPR and fallback may still use original. The computed selection helper is an illustrative width-demand rule; it is not real browser selection.

## Release checklist — not yet passed

Supported Sites source checkout failed TLS certificate verification (self-signed certificate in chain). Did not disable verification, push any Site source, or publish. The candidate was tested from the public HTTP response and exact image bytes. Source integration and candidate browser testing **not run**. No mobile, iPhone Safari, contrast audit, LCP/INP/CLS, source-science review, browser transfer/latency comparison or field analytics claimed.

1. Compare with latest owned revision, never revert other changes; run exact diff and tests above. Keep source-only output separate from deployment.
2. At 320, 390 and 1280 px, plus device DPR 1/2/3 where available, compare browser currentSrc, rendered dimensions and network response bytes on identical conditions with cache disabled; keep original in srcset. Visual side-by-side crop and detail must remain acceptable; no horizontal overflow, no content jump, no accessible-name/keyboard or link regression. Include a real iPhone Safari check; use same page navigations and source/uncertainty text.
3. Capture before/after desktop and mobile evidence; note missing browser performance APIs. Recheck links, project nav, high-density original fallback and photo credit. No analytics/consent change. Keep QA visits separate from real traffic interpretation.
4. Rollback: revert the one img tag and remove only the two added variants, retaining original photo. Verify main and project navigation, image load/credit, and same live revision after any separately approved release.

Next decision: review the candidate, then authorize exact-revision source integration for staging when checkout is available. Neither this draft PR nor a merge is publication approval.
