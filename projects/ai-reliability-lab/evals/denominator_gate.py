"""Synthetic percentage-claim contract; no model inference or causal inference."""
from fractions import Fraction
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CONTEXT = ("revision", "population", "window", "outcome", "event_unit")
METRICS = ("pooled", "mean_period_rate")
CLAIM_FIELDS = frozenset((*CONTEXT, "source_id", "aggregation", "denominator_unit",
                          "unit", "percent"))


class InvalidEvidence(ValueError):
    pass


def percentage(rate):
    """Exact rational half-up rounding to two percentage decimal places."""
    scaled = rate * 10000
    q, remainder = divmod(scaled.numerator, scaled.denominator)
    q += 2 * remainder >= scaled.denominator
    return f"{q // 100}.{q % 100:02d}"


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def source_rates(source):
    """Full-window only. Do not exclude incomplete or invalid periods silently."""
    if not isinstance(source, dict) or any(not nonempty(source.get(k)) for k in CONTEXT):
        raise InvalidEvidence("missing_source_context")
    periods, rows = source.get("expected_periods"), source.get("rows")
    if (not isinstance(periods, list) or not periods or
            any(not nonempty(p) for p in periods) or len(periods) != len(set(periods)) or
            not isinstance(rows, list)):
        raise InvalidEvidence("invalid_period_definition")
    seen, counts = set(), []
    for row in rows:
        if not isinstance(row, dict) or not nonempty(row.get("period")):
            raise InvalidEvidence("invalid_row")
        p, n, d = row["period"], row.get("numerator"), row.get("denominator")
        if p not in periods or p in seen:
            raise InvalidEvidence("duplicate_or_unexpected_period")
        if type(n) is not int or type(d) is not int or d <= 0 or not 0 <= n <= d:
            raise InvalidEvidence("invalid_or_zero_denominator_count")
        seen.add(p)
        counts.append((n, d))
    if seen != set(periods):
        raise InvalidEvidence("missing_period")
    n_total, d_total = map(sum, zip(*counts))
    pooled = Fraction(n_total, d_total)
    macro = sum((Fraction(n, d) for n, d in counts), Fraction()) / len(counts)
    return {
        "pooled": {"percent": percentage(pooled), "denominator_unit": source["event_unit"],
                   "numerator": n_total, "denominator": d_total},
        "mean_period_rate": {"percent": percentage(macro), "denominator_unit": "periods",
                             "denominator": len(counts)},
    }


def evaluate_claim(claim, sources, strategy):
    """Return acceptance and a reason; labels are never passed in."""
    if strategy not in ("value_only", "bound"):
        raise ValueError("unknown strategy")
    if not isinstance(claim, dict):
        return False, "malformed_claim"
    sid, value = claim.get("source_id"), claim.get("percent")
    if not nonempty(sid) or sid not in sources:
        return False, "unknown_source"
    if not isinstance(value, str) or not re.fullmatch(r"(?:0|[1-9][0-9]{0,2})\.[0-9]{2}", value):
        return False, "noncanonical_percent"
    source = sources[sid]
    try:
        rates = source_rates(source)
    except InvalidEvidence as exc:
        return False, str(exc)
    if strategy == "value_only":
        # Intentionally weak comparator: a number exists in this cited record.
        # It ignores the requested aggregation, scope, revision and units.
        matched = any(value == entry["percent"] for entry in rates.values())
        return matched, "value_match" if matched else "no_value_match"

    if set(claim) != CLAIM_FIELDS:
        return False, "claim_fields"
    if any(claim[k] != source[k] for k in CONTEXT):
        return False, "context_mismatch"
    method = claim["aggregation"]
    if not isinstance(method, str) or method not in METRICS:
        return False, "unknown_aggregation"
    entry = rates[method]
    if claim["unit"] != "percent" or claim["denominator_unit"] != entry["denominator_unit"]:
        return False, "unit_mismatch"
    if value != entry["percent"]:
        return False, "aggregation_value_mismatch"
    return True, "bound_match"


def load_inputs():
    return tuple(json.loads((ROOT / "fixtures" / name).read_text())
                 for name in ("denominator_cases.json", "denominator_labels.json"))


def experiment(inputs, labels):
    cases, sources = inputs["cases"], inputs["sources"]
    ids = [c["id"] for c in cases]
    label_ids = [item["id"] for item in labels]
    if (not ids or len(ids) != len(set(ids)) or len(label_ids) != len(set(label_ids))
            or set(ids) != set(label_ids) or any(type(x["supported"]) is not bool for x in labels)):
        raise ValueError("case/label alignment")
    expected = {item["id"]: item["supported"] for item in labels}
    results, summary = [], {}
    for strategy in ("value_only", "bound"):
        summary[strategy] = {"supported_accepted": 0, "supported_held": 0,
                             "ineligible_accepted": 0, "ineligible_held": 0}
        for case in cases:
            accepted, reason = evaluate_claim(case["claim"], sources, strategy)
            eligible = expected[case["id"]]
            key = ("supported" if eligible else "ineligible") + ("_accepted" if accepted else "_held")
            summary[strategy][key] += 1
            results.append({"id": case["id"], "strategy": strategy,
                            "accepted": accepted, "reason": reason, "expected_supported": eligible})
    return {"status": "synthetic_development", "cases": len(cases),
            "source_rates": {sid: source_rates_or_error(source) for sid, source in sources.items()},
            "summary": summary, "results": results}


def source_rates_or_error(source):
    try:
        return source_rates(source)
    except InvalidEvidence as exc:
        return {"invalid": str(exc)}


def main():
    result = experiment(*load_inputs())
    print(json.dumps(result, indent=2, sort_keys=True))
    bound = result["summary"]["bound"]
    return int(bool(bound["ineligible_accepted"] or bound["supported_held"]))


if __name__ == "__main__":
    raise SystemExit(main())
