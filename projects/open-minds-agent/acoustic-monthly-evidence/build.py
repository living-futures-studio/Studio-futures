"""Build the offline, source-linked acoustic evidence module and brief."""
from calendar import month_abbr
from decimal import Decimal, InvalidOperation
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BENCHMARK = "https://www.pac.dfo-mpo.gc.ca/fm-gp/mammals-mammiferes/whales-baleines/srkw-interim-noise-bruit-temporaire-ers-eng.html"
COLLAB = "https://pmel.noaa.gov/acoustics/featured-publication/understanding-and-mitigating-human-made-noise-impacts-southern-resident-killer/"
CATALOG = "https://publications.gc.ca/site/eng/weeklyAcquisitionList/list/2026/26-16/20260413-20260417.html"
MONTHS = {f"{y}-{m:02d}" for y in (2023, 2024) for m in range(1, 13)}
DESCRIPTIONS = {"Q5": "quieter conditions (5th percentile)", "Q50": "typical conditions (median)", "Q95": "louder conditions (95th percentile)"}


# Fixed contract for this historical extract only; a different source or
# measurement definition requires a separately reviewed module. The DFO
# interim objective uses weekly statistics, not these monthly summaries.
EXPECTED_METADATA = {'source': 'Burnham, R., Vagle, S. (2026). Passive acoustic data to characterize and monitor the '
           'soundscape of the Salish Sea. Canadian Data Report of Fisheries and Aquatic Sciences '
           '1483, Appendix Table 1a.',
 'url': 'https://publications.gc.ca/collections/collection_2026/mpo-dfo/fs97-13/Fs97-13-1483-eng.pdf',
 'license': 'Open Government Licence; copyright His Majesty the King in Right of Canada, '
            'represented by the Minister of Fisheries and Oceans, 2026 (report p. ii). Adapted '
            'subset; not endorsed.',
 'station': 'Swiftsure Bank',
 'unit': 'dB (SPL, as reported in Table 1a)',
 'bands': [{'id': 'broadband', 'label': 'Broadband', 'hz': '10–100,000 Hz'},
           {'id': 'echolocation',
            'label': 'Echolocation frequency range',
            'hz': '15,000–100,000 Hz'},
           {'id': 'communication',
            'label': 'Communication frequency range',
            'hz': '500–15,000 Hz'}],
 'percentiles': ['Q5', 'Q50', 'Q95']}

def validate_metadata(data):
    for field, expected in EXPECTED_METADATA.items():
        if data.get(field) != expected:
            raise ValueError(f"Unreviewed source metadata: {field}")


def load(path=ROOT / "data.json"):
    data = json.loads(path.read_text())
    validate_metadata(data)
    data["index"] = {}
    for row in data["rows"]:
        month = row["month"]
        if month not in MONTHS or month in data["index"]:
            raise ValueError("Invalid or duplicate month")
        if len(row["values"]) != 9 or any(not isinstance(x, str) for x in row["values"]):
            raise ValueError("Expected nine reported decimal strings")
        try:
            values = [Decimal(x) for x in row["values"]]
        except InvalidOperation as exc:
            raise ValueError("Invalid number") from exc
        if any(not x.is_finite() for x in values):
            raise ValueError("Non-finite value")
        for i in range(0, 9, 3):
            if not values[i] <= values[i+1] <= values[i+2]:
                raise ValueError("Percentiles out of order")
        data["index"][month] = values
    if set(data["index"]) != MONTHS:
        raise ValueError("Missing month; no comparison generated")
    return data


def compare(data, band, percentile):
    if band not in [b["id"] for b in data["bands"]] or percentile not in data["percentiles"]:
        raise ValueError("Unknown band or percentile")
    index = 3 * [b["id"] for b in data["bands"]].index(band) + data["percentiles"].index(percentile)
    pairs = []
    for month in range(1, 13):
        a = data["index"][f"2023-{month:02d}"][index]
        b = data["index"][f"2024-{month:02d}"][index]
        pairs.append((month, a, b, b-a))
    return pairs


def signed(x):
    return f"{x:+.2f}" if x else "0.00"


def brief(data):
    lines = ["# Evidence brief: a mixed change in measured sound", "",
             "Historical Swiftsure Bank station, May 2023 versus May 2024 (monthly medians):", ""]
    for band in data["bands"]:
        _, a, b, delta = compare(data, band["id"], "Q50")[4]
        lines.append(f"- {band['label']} ({band['hz']}): {a} → {b} dB SPL; calculated difference {signed(delta)} dB.")
    lines += ["", "The three observations do not support a single conclusion about habitat quality. The direction of change depends on the frequency range. These are not measurements of whale presence, vocalizations, welfare, vessel contribution or mitigation effectiveness.", "",
              "Method: compare the same monitoring station, calendar month, frequency band and percentile. Source reports monthly summary statistics from passive hydrophones; this module does not inspect original recordings or completeness. Q5–Q95 describe the distribution, not uncertainty bounds. No modeled or simulated values.", "",
              f"Data: {data['source']} {data['url']}. {data['license']}", "",
              f"Policy context: DFO's interim objective uses weekly 2023 benchmarks rather than monthly statistics and is not a biological safety threshold. {BENCHMARK}", "",
              f"Documented collaboration: NOAA and Port of Seattle published a desktop study of monitoring coverage and gaps in June 2026. {COLLAB}", "",
              "Proposed, not agreed: ask acoustic scientists and monitoring-program staff to validate time windows, effort/coverage and comparability before linking periodic SPL summaries to vessel or environmental data. Test any AI extraction against manually adjudicated row, band, unit and date references; reject invented links or threshold claims. No contact or affiliation is implied.", ""]
    return "\n".join(lines)


def render(data):
    options = []
    all_pairs = [p for b in data["bands"] for q in data["percentiles"] for p in compare(data,b["id"],q)]
    scale = max(Decimal("1"), max(abs(p[3]) for p in all_pairs))
    for b in data["bands"]:
        for q in data["percentiles"]:
            rows = []
            for m, a, c, d in compare(data, b["id"], q):
                width = float(abs(d) / scale * Decimal(50))
                side = "left:50%" if d >= 0 else "right:50%"
                direction = "higher" if d > 0 else "lower" if d < 0 else "same"
                rows.append(f'<tr><th scope="row">{month_abbr[m]}</th><td>{a}</td><td>{c}</td><td><span class="track" aria-hidden="true"><span class="bar {direction}" style="{side};width:{width:.3f}%"></span></span><span class="number">{signed(d)} <span class="sr">{direction}</span></span></td></tr>')
            default = " open" if b["id"] == "communication" and q == "Q50" else ""
            heading = escape(f"{b['label']} · {q}")
            options.append(f'<details{default}><summary>{heading}</summary><p>{escape(b["hz"])} · {DESCRIPTIONS[q]}. Monthly reported SPL; difference = 2024 − 2023.</p><table><caption>{heading} (dB)</caption><thead><tr><th scope="col">Month</th><th scope="col">2023</th><th scope="col">2024</th><th scope="col">Δ dB</th></tr></thead><tbody>{"".join(rows)}</tbody></table></details>')
    example = "<p>May 2023 versus May 2024 · monthly medians</p><ul>" + "".join(f"<li>{escape(line[2:])}</li>" for line in brief(data).splitlines() if line.startswith("- ")) + "</ul>"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Compare underwater sound | Open Minds review module</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f6f4ed;color:#182e31;font:16px/1.55 system-ui,sans-serif}}main{{max-width:850px;margin:auto;padding:clamp(12px,4vw,40px)}}h1{{font:normal clamp(2rem,5vw,3.2rem)/1.1 Georgia,serif;margin:.4em 0}}h2{{font:normal 1.6rem/1.2 Georgia,serif}}p{{max-width:70ch}}a{{color:#085568;text-underline-offset:3px;overflow-wrap:anywhere}}a:focus-visible,summary:focus-visible{{outline:3px solid #aa551d;outline-offset:3px}}.note{{background:#e2ebe5;padding:14px 16px;border-left:4px solid #285e62;margin:20px 0}}details{{background:#fff;border:1px solid #b8c7c3;border-radius:7px;margin:10px 0;padding:0 10px 10px}}summary{{font-weight:650;cursor:pointer;padding:12px 3px;min-height:44px}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;table-layout:fixed}}caption{{text-align:left;font-weight:650;padding:8px 0}}th,td{{padding:7px 2px;border-bottom:1px solid #d8e1dd;text-align:right;overflow-wrap:anywhere}}th:first-child,td:first-child{{text-align:left;width:18%}}th:last-child,td:last-child{{width:34%}}.track{{display:block;position:relative;background:#edf0ed;height:12px;border-radius:3px;margin:2px 0}}.track:after{{content:"";position:absolute;left:50%;top:0;bottom:0;border-left:1px solid #182e31}}.bar{{position:absolute;height:100%;background:#285e62}}.bar.higher{{background:#995020}}.number{{white-space:nowrap}}.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}footer{{border-top:1px solid #b8c7c3;margin-top:32px;padding-top:12px}} @media(max-width:360px){{main{{padding:10px}}details{{padding:0 6px 8px}}th,td{{font-size:.86rem}}}}
</style></head>
<body><main><p>THE OCEAN WE CAN’T HEAR · Historical evidence module (review only)</p><h1>How did sound change from 2023 to 2024?</h1>
<p>Explore actual monthly sound-pressure summaries from one historical monitoring station, Swiftsure Bank. Choose a frequency range and percentile; compare the same month across the two years.</p>
<div class="note"><strong>Observed vs calculated.</strong> The year columns reproduce measured summary values from Appendix Table 1a. Δ is our arithmetic difference in dB, not a modeled prediction or percentage. No whale locations or individual animal measurements are shown.</div>
<h2>Compare the evidence</h2><p>Q5 = quieter conditions; Q50 = median; Q95 = louder conditions. All bars share a ±{scale:.2f} dB scale, centered at zero. Signed numbers show the direction even without color. Expand any of the nine views.</p>
{"".join(options)}
<h2>What the comparison can—and cannot—tell us</h2><div class="note">{example}</div>
<p>These differing directions are not evidence that a slowdown caused a change, that a threshold was met, or that whales experienced better conditions. Natural and human-made sound can both contribute. The percentiles describe measured distributions, not confidence intervals. Some recorder deployments have gaps; availability for individual months was not independently audited here.</p>
<p>DFO's <a href="{BENCHMARK}">interim underwater noise objective</a> uses weekly 2023 statistics and is not a biologically determined safety threshold. Do not treat these monthly differences as policy compliance or vessel-specific noise.</p>
<h2>Where the work connects</h2><p>Documented: <a href="{COLLAB}">NOAA and Port of Seattle's 2026 monitoring study</a> identifies coverage and functional gaps. Proposed next step: co-design a validation set with acoustic experts for comparing records with the same station, season, units and statistic. No partnership or endorsement is claimed.</p>
<footer><strong>Source and rights</strong><p><a href="{escape(data["url"])}">{escape(data["source"])}</a> (2023–2024 rows, 3 bands, 3 percentiles). {escape(data["license"])} <a href="{CATALOG}">Catalogued April 13–17, 2026</a>; source checked December 30, 2026. No live data, model outputs or imagery.</p></footer></main></body></html>'''


if __name__ == "__main__":
    data = load()
    (ROOT / "preview.html").write_text(render(data))
    (ROOT / "evidence-brief.md").write_text(brief(data))
    print(f"Generated {len(data['index'])} months, 9 comparisons × 12 matched months; {len(render(data).encode())} HTML bytes")
