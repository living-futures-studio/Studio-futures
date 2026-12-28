# Independent quality review — Open Minds / The Space Between

Date: 2026-12-28 (America/Denver). Scope: public Open Minds homepage and its The Space Between exhibit; one accessibility increment. AI-assisted review, implementation and tests; no personal work or independent scientific validation claimed.

**Baseline:** [public exhibit](https://open-minds-bird-lab-rs.strollingcrumb5.chatgpt.site/space-between), deployed Site v52 (hosting reported succeeded), source commit `cb5e7ee59699092fd20f157dfbc970679ef91d62`. Verified read-only source checkout. Public site remained unchanged. This draft is a patch against the Site source, not a Site deployment or an approval for publication.

## Verified issue and fix

Keyboard users could activate a research tab with Enter, but pressing Right on Landscape did not reach Evidence. All four tab buttons were sequential tab stops, and no tab had an explicit controlled-panel association; panels had no accessible name from their tabs. This is a navigation issue in the research experience, not a claim of total keyboard inaccessibility. Desktop live reproduction: focus Landscape, press Right, inspect active element, selected state and visible panel. Evidence still hidden. Enter on Evidence worked.

The patch adds roving tabindex, explicit tab/panel IDs and accessible names, arrow keys with wrap-around, Home/End, a keyboard-focusable active panel, and focus restoration for next-section and sources links. No change to data, claims, images, styling, consent, analytics handlers or routes. Existing selection and URL hash behavior are retained. Automatic activation is appropriate for the existing in-page panels; no network request is introduced.

## Evidence / observations

Cloud Chrome desktop, viewport 1363 × 936 CSS px; document width 1348 CSS px (scrollbar accounts for difference). Public homepage: one H1, 14 images with alt attributes (lazy images not assumed broken), all same-page fragment links found their targets; skip-nav focused `#exhibitStart`; Sources opened by Enter, focused Close, Escape closed it and restored focus to the Sources button. These are sampling checks, not WCAG conformance or a comprehensive link/image audit.

Managed preview of exact baseline and patched checkout, same cloud desktop viewport:
| Condition | Baseline | Patched |
| --- | --- | --- |
| Landscape → Right | Landscape stays selected, Evidence hidden | Evidence visible and focused, hash #evidence |
| Tab/panel associations | 0/4 | 4/4 |
| Sequential tab stops within tablist | 4 | 1 |
| Horizontal document overflow at observed desktop viewport | none | none |
| Right at last / Left at first, Home/End | no custom behavior (source) | wrap and select first/last; focus and panel verified |
| Tab from selected tab | not exercised in baseline browser | focuses named active panel |
| Existing sources link, staged next button and deep link | existing click/Enter observed | focus moves to selected tab; reload #sources selects Sources; does not force focus |
| Click activation | Enter on Evidence observed | Collaboration click worked on settled page; one immediate click while smooth scrolling did not activate, then retry worked |

Observed desktop focus outline on Sources after keyboard movement; strong selected underline and visible title/panel, visual identity intact. Static sRGB contrast calculations from existing tab foregrounds against #fbfaf4: inactive #53645b 6.01:1, selected #14372e 12.43:1, focus ring #c98028 3.04:1 (against this background only). Not an automated full accessibility scan or real assistive-technology test.

Raw source budget, same files before and after (bytes; NOT transferred bytes or times):
| File | Before | After |
| --- | ---: | ---: |
| HTML template | 88,976 | 89,391 |
| main-v6.js | 26,752 | 27,357 |
| network-v2.js | 13,941 | 13,941 |
| hero elephants.jpg | 610,879 | 610,879 |
| Africa overview SVG | 193,423 | 193,423 |
| Total of these five files | 933,971 | 934,991 |

The source route also embeds ~541,161 bytes of serialized geography JSON; the hero and data payload are candidates for a subsequent measured performance pass, not a claim about load latency. Actual transfer sizes, Navigation Timing, LCP/INP/CLS, mobile/field telemetry and real-device timings were not available in read-only browser scope. Shell HTTP timing to the managed preview endpoint failed connection; do not use its failure time as latency. No analytics data were retrieved or tracking/consent changes made. Existing public counters were not read or modified. No synthetic user sessions were generated as analytics evidence.

## Reproduce (exact baseline source, external to this portfolio repo)

From an authenticated local checkout of the public Site at the verified base SHA (no credentials needed in this harness):
```sh
git rev-parse HEAD
# Expected cb5e7ee59699092fd20f157dfbc970679ef91d62
node /path/to/this-folder/test-tabs.cjs .
# Baseline: 2 passed, 10 failed, exit 1 (expected)
git apply --unidiff-zero --check /path/to/this-folder/space-between-tabs.patch
git apply --unidiff-zero /path/to/this-folder/space-between-tabs.patch
node /path/to/this-folder/test-tabs.cjs .
# Patched: 12 passed, 0 failed (observed)
node --check public/space-between-assets/main-v6.js
git diff --check
node --test tests/budget.test.mjs tests/catalog.test.mjs
# 5 passed, 0 failed (observed)
```

Patch is zero-context because upstream HTML is minified into long lines. Only apply at exact verified base, or re-review/rebase against latest source. The Node harness uses actual initialization/controller source with deterministic DOM doubles, not a browser or model evaluation. Managed dependency install succeeded; preview launched by `sites-preview start <absolute-checkout>`, stopped after QA. Browser checks performed on actual source in managed preview, not on a separate lookalike.

## Release gates / next decision

**Ready for patch review, not release.** Desktop keyboard acceptance above observed. Required 320/390/1280 px, iPhone Safari/real device, full contrast/assistive-technology scan, timing/resource/field metrics, external link status, source verification beyond unchanged markup and production build/merged-revision QA were **not run**; exact viewport/device controls/timing not exposed by this browser. No release QA pass. Before public release: re-check latest source and independently verify exact approved revision; complete responsive visual/interaction checks at specified widths, iPhone Safari keyboard/focus if supported, reduced-motion, source panel links/maps and map controls, smoke-check click/reload/back links; measure repeated comparable desktop/mobile loading metrics. Confirm no new errors or altered data. Obtain separate publication approval only after approved revision is staged and checked.

Rollback: reverse this two-file patch against the exact applied revision (`git apply --reverse --unidiff-zero --check ...` was observed to pass on patched checkout); rebuild and smoke-check previous verified revision if a future release fails. No live deployment today; no rollback needed.

Decision requested: approve the scoped keyboard patch for integration/review, or hold until mobile/Safari checks can be run. This is not a merge or publication authorization.
