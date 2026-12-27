# Before the conclusion — wolf evidence handoff

**Status:** standalone staged implementation, December 25, 2026. Not integrated with or deployed to Open Minds.

## Scope and hypothesis

Baseline: the owner-controlled public Open Minds site was inspected at version 39. Its [Sharing the range](https://open-minds-bird-lab-rs.strollingcrumb5.chatgpt.site/wolves/coexistence) story already uses Kit (rancher), Luis (wildlife biologist), Nora (conservation advocate), a missing calf, and a fictional valley. [Reading the same map](https://open-minds-bird-lab-rs.strollingcrumb5.chatgpt.site/wolves/perspectives) already teaches map interpretation. This increment does not replace either or repeat the synthetic GPS interpolation work in Between the Points.

Hypothesis (untested with people): a brief shared-evidence checkpoint at the missing-calf decision helps users distinguish a report, a modeled regional possibility, and an individual verified finding across different stakeholder perspectives. The two investigation stages are invented alternatives, not a reconstruction of an incident, not a real CPW assessment, and not advice about investigation procedures. The hypothetical confirmation case avoids teaching blanket skepticism: the appropriate conclusion changes when evidence changes, not when the person's perspective changes.

## Try it

Open `index.html` in a browser with `styles.css` and `handoff.js` beside it. No server, third-party requests, analytics, photos, model calls, credentials, or dependencies are needed for the interaction.

- Switch among three lenses; the underlying record and verdict remain unchanged.
- At "Report received", the strongest supported conclusion is that cause is unverified.
- At "Hypothetical finding", the fictional investigation documents involvement in the specific loss. It does not prove individual wolf identity, motive, current position, or general risk.
- Test the unsupported current-absence conclusion in either state.
- Labels and feedback use words, not just color. The source section distinguishes actual historical context from invented observations.

## Evidence and source-use record

Read and verified December 25, 2026. The original fact-level paraphrases below are not copied maps, datasets, tables, images, or long excerpts.

| Source | Supported use | Limit / rights |
| --- | --- | --- |
| [Colorado Parks and Wildlife: wolf sightings/activity maps](https://cpw.state.co.us/wolf-sightings) | A past collar position in a monthly reporting period may shade a watershed; not a current position or a complete observation of every wolf. | Not individual incident evidence. No real watershed, collar coordinate, or map reused. Public page; reuse license not confirmed; link and factual paraphrase only. |
| [Colorado Parks and Wildlife: wolf depredation](https://cpw.state.co.us/wolf-depredation) | Confirmed incident information is maintained separately and updated following verification. | The fictional finding is not an actual agency decision or a replication of its assessment procedure. Public page; reuse license not confirmed; link and paraphrase only. |
| Ditmer, M. A., Wittemyer, G., Zeller, K. A., Breck, S. W., Fletcher, R. J., & Crooks, K. R. (2023). *Predicting dispersal and conflict risk for wolf recolonization in Colorado*. Journal of Applied Ecology. [DOI](https://doi.org/10.1111/1365-2664.14504) · [US Forest Service full text](https://www.fs.usda.gov/rm/pubs_journals/2023/rmrs_2023_ditmer_m001.pdf) | Primary pre-reintroduction spatial modeling study compares modeled relative movement and conflict potential across 21 public-land units. It is not an incident investigation; model steps are not calibrated to actual movement time or distance. | CC BY-NC-ND notice; US government employee contributions public domain in USA. Link and independent factual description only; no adaptation of article, maps or model data. No sensitive location or named candidate unit reproduced. |
| [CPW annual report release, May 7, 2026](https://cpw.state.co.us/news/05072026/cpw-releases-gray-wolf-annual-report-biological-year-2025-2026) | 78 additional site assessments reported for the biological year 2025–2026 (April 1, 2025–March 31, 2026). | Historical statewide aggregate, not a confirmed loss count, current estimate, local occurrence, or evidence of efficacy. Public page; reuse license not confirmed. Link and factual paraphrase only. |

All scenario material and code here were AI-assisted and independently created for the prototype. No real observations, underlying GPS points, private data, or animal mental-state claims. No scientific validation or endorsement.

## Reproducible checks

Run from this directory:

```sh
node --check handoff.js
node test_logic.cjs
python test_static.py
# Browser acceptance suite (requires Playwright with Chromium installed)
python test_handoff.py
# Or set CHROMIUM_PATH to a working Chromium executable.
```

### Observed results (December 25, 2026)

- JavaScript syntax check passed.
- 66 Node assertions passed, including all 18 combinations of two stages × three perspectives × three answers against the actual JavaScript with a minimal DOM test double. No browser is used for this test.
- 32 static HTML/CSS assertions passed, including unique IDs, source/local links, headings, controls, live-status markup, and eight text/background contrast pairs (6.94:1–14.22:1). This checks markup and declared colors only.
- Browser suite attempted twice: system Chromium launcher was present but its actual executable was missing; Playwright's bundled Chromium executable was also absent. No rendered layout or keyboard-in-browser assertions ran; neither mobile nor desktop rendering is verified. No browser was downloaded or deployed.
- No live code or settings changed. No human comprehension test, accessibility technology test, efficacy study, or source-level compatibility check was performed.

### Acceptance gates before integrating

1. Browser suite must pass at widths 320, 390, and 1280 CSS px: content fits, controls are at least 44 CSS px tall, feedback and state transitions work, and perspective changes do not alter shared evidence.
2. Human keyboard and screen reader check: focus is visible, choices and pressed states announced, and result understandable without color. Also verify 200% zoom and mobile Safari.
3. With the actual current site source and owner approval, mount a compact checkpoint after the missing-calf report (before the final shared conversation). Test that existing story decisions, navigation, and responsive layout still work. The standalone CSS is intentionally not injected into the existing site; scope it to the component first.
4. Have a reviewer familiar with wildlife evidence assess the wording. With consent, test hypothetical transfer cases with a small set of readers; measure whether they can distinguish evidence from inference and explain a revised conclusion. No claim of improved understanding until measured.

**Next decision:** approve review/testing of a checkpoint in the existing shared story, or keep it as a separate lab exercise if testing reveals that it interrupts the narrative.
