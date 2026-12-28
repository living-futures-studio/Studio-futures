# Public discovery readiness: repeatable HTTP and metadata audit

**Hypothesis:** public research pages should expose stable, descriptive, crawlable URLs before any distribution experiment. This audit distinguishes technical access from search indexing, AI citation, and actual audience outcomes.

## Reproduce

Python 3.10+; standard library only. From this directory:

    python -m unittest -v
    python audit.py --output baseline-next.json

Nine deterministic synthetic fixtures check raw HTML extraction, missing/denied pages, robots rules, and XML sitemap parsing. The live command makes unauthenticated GET requests to the four public portfolio sites only, with a truthful audit user-agent and same-host HTTPS redirects. It records metadata and sitemap URLs, not raw page content or personal information. It does not authenticate, post, change settings, submit sitemaps, or impersonate a search crawler. Each run is a new time-stamped observation, not an assertion of sustained availability.

## Observed baseline — 2026-12-28

See `baseline-2026-12-28.json` for actual URLs, timestamps, raw metadata, response codes, and parser results.

| Website | Sample pages HTTP 200 | Exact canonical and sitemap matches | Parsed robots / sitemap |
|---|---:|---:|---|
| Open Minds | 4/4 | 4/4 | 200 / 200, 27 URLs |
| Living World Lab | 1/1 | 1/1 | 200 / 200, 14 URLs |
| The Review Window | 3/3 | 3/3 | 200 / 200, 5 URLs |
| The Measure | 1/1 | 1/1 | 200 / 200, 4 URLs |

- All nine sampled pages contained nonempty titles and descriptions, matched their requested canonical URL and appeared in their site's sitemap. None contained an extracted robots meta directive or X-Robots-Tag. All four robots files were retrieved; the standard-library rules parser returned allowed for the sampled paths for OAI-SearchBot, Googlebot and GPTBot. No bot permission change was made.
- Eight of nine contained a raw HTML H1. The Review Window's /week had no parsed H1; it may be supplied by client-side rendering. Independent rendered-page inspection is needed before recommending any patch.
- Nine unit tests passed. A separate tagged Open Minds /space-between URL returned HTTP 200 with the same untagged canonical. That does not verify analytics capture.
- An external web search for the four hostnames with title queries returned no result in that sample. This is not a search-engine index inspection, not a ranking check, and does not prove non-indexing.
- The 50 sitemap URLs were counted, not exhaustively fetched. No search console, answer engine citation checks, visitors, click-through, conversions or referral metrics were available. Unknown, not zero.

## Limits and acceptance

The Python robots parser is a simple local interpretation, not an exact replica of provider-specific robots handling (especially wildcard or precedence edge cases); no real crawler identity, CDN/IP behavior, JavaScript rendering, search index, external citations or structured-data validation was tested. Missing/unavailable robots is unknown. A returned HTML 200 does not establish site usability. Verify real bot and index status with authorized owner webmaster tools; no scope expansion or tracking modifications.

Acceptance: nine tests pass; baseline captures actual HTTP status and metadata separately from crawl-rule inference; any inaccessible response retains its status instead of invented metadata. Regression target for the same sample: all nine continue to be 200 with intended nonempty description, self-canonical URL and in-sitemap route. Any content or robots change requires scoped review and explicit release approval. Recheck after publication, not by assuming draft changes are live.

Useful provider guidance:
- [OpenAI crawlers](https://developers.openai.com/api/docs/bots): distinct search and training controls; search access does not guarantee citations.
- [Google Search crawling and indexing FAQ](https://developers.google.com/search/help/crawling-index-faq): discovery and indexing are not guaranteed.
- [Google sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview): sitemap inclusion helps discovery, not guaranteed inclusion.

AI-assisted artifact and testing, with no claim of human review or actual traffic. No site deployment or public distribution performed.
