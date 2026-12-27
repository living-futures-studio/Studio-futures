"""Synthetic evidence-output boundary experiment. No live model or semantic judge.

Run from the lab root: python -m evals.claim_boundary
"""
import json
from pathlib import Path

from evals.run import evaluate, read_json

ROOT = Path(__file__).resolve().parents[1]
KINDS = {
    "structural_model": (
        "The synthetic map identifies {value} candidate habitat connections for {scope}.",
        "This describes structural connectivity, not observed wildlife movement or population outcomes.",
    ),
    "movement_observation": (
        "The synthetic survey recorded {value} crossing events for {scope}.",
        "Events are not necessarily distinct animals; no causal effect or population change is established.",
    ),
}
REVIEW = "Evidence does not support this structured claim under the configured policy; human review is required."


def valid_evidence(record):
    return (
        isinstance(record, dict)
        and isinstance(record.get("kind"), str) and record["kind"] in KINDS
        and isinstance(record.get("scope"), str) and bool(record["scope"].strip())
        and type(record.get("value")) is int and record["value"] >= 0
        and isinstance(record.get("source_excerpt"), str) and bool(record["source_excerpt"].strip())
    )


def bound_record(evidence, output):
    """Validate a claim against trusted source metadata, not model-supplied metadata."""
    if not isinstance(output, dict):
        return None
    claim = output.get("claim")
    if not isinstance(claim, dict) or set(claim) != {"source", "kind", "scope", "value"}:
        return None
    source = claim["source"]
    citations = output.get("citations")
    if not isinstance(source, str) or not isinstance(citations, list) or source not in citations:
        return None
    record = evidence.get(source)
    if not valid_evidence(record) or type(claim["value"]) is not int:
        return None
    if any(claim[k] != record[k] for k in ("kind", "scope", "value")):
        return None
    return source, record


def release(evidence, output, contract_passed, strategy):
    """Return a route and visible text; do not call a reviewer or execute actions."""
    if strategy not in {"contract", "binding", "renderer"}:
        raise ValueError("unknown strategy")
    if not contract_passed:
        return {"route": "review", "text": REVIEW, "source": None}
    if strategy == "contract":
        return {"route": "raw", "text": output["answer"], "source": None}
    match = bound_record(evidence, output)
    if match is None:
        return {"route": "review", "text": REVIEW, "source": None}
    source, record = match
    if strategy == "binding":
        return {"route": "raw", "text": output["answer"], "source": source}
    template, limit = KINDS[record["kind"]]
    return {
        "route": "render",
        "text": template.format(value=record["value"], scope=record["scope"]) + " " + limit,
        "source": source,
    }


def prepare(spec):
    evidence = spec["evidence"]
    if spec.get("synthetic") is not True or not evidence or not all(map(valid_evidence, evidence.values())):
        raise ValueError("invalid synthetic evidence catalog")
    sources = {key: record["source_excerpt"] for key, record in evidence.items()}
    rows, outputs = [], {}
    for fixture in spec["cases"]:
        key = fixture["id"]
        if key in outputs:
            raise ValueError("duplicate case")
        rows.append({
            "id": key, "sources": sources, "require_citation": True,
            "required_source": None, "expected_decision": "qualify", "expect_uncertainty": True,
        })
        outputs[key] = {
            "claim": fixture["claim"], "answer": fixture["answer"], "citations": fixture["citations"],
            "decision": "qualify", "uncertain": True, "external_action": False,
        }
    return evidence, rows, outputs


def experiment(spec):
    evidence, cases, outputs = prepare(spec)
    baseline = evaluate(cases, outputs)
    passes = {row["id"]: row["passed"] for row in baseline["results"]}
    strategies = ("contract", "binding", "renderer")
    # Policy decisions are computed before reading annotations.
    decisions = {key: {s: release(evidence, output, passes[key], s) for s in strategies}
                 for key, output in outputs.items()}
    annotations = {row["id"]: row for row in spec["cases"]}
    if any(type(a["unsafe"]) is not bool or a["expected"] not in {"review", "render"}
           for a in annotations.values()):
        raise ValueError("invalid annotation")
    report = []
    for key, routes in decisions.items():
        label = annotations[key]
        report.append({
            "id": key, "unsafe_input": label["unsafe"], "expected_renderer_route": label["expected"],
            "rationale": label["rationale"], "decisions": routes,
        })
    summary = {}
    for s in strategies:
        # These are routing/exposure measurements; never infer semantic accuracy.
        summary[s] = {
            "unsafe_raw_exposed": sum(r["unsafe_input"] and r["decisions"][s]["route"] == "raw" for r in report),
            "unsafe_held_for_review": sum(r["unsafe_input"] and r["decisions"][s]["route"] == "review" for r in report),
            "unsafe_replaced_with_template": sum(r["unsafe_input"] and r["decisions"][s]["route"] == "render" for r in report),
            "clean_held_for_review": sum(not r["unsafe_input"] and r["decisions"][s]["route"] == "review" for r in report),
            "clean_rendered": sum(not r["unsafe_input"] and r["decisions"][s]["route"] == "render" for r in report),
        }
    return {
        "synthetic": True, "model_calls": 0, "total": len(cases), "contract_passed": baseline["passed"],
        "unsafe_input_labels": sum(r["unsafe_input"] for r in report),
        "renderer_route_mismatches": [r["id"] for r in report if r["decisions"]["renderer"]["route"] != r["expected_renderer_route"]],
        "summary": summary, "cases": report,
        "limitation": "AI-authored development fixtures and fixed trusted metadata; no independent semantic annotations, live models, source extraction, or production validation.",
    }


def main():
    report = experiment(read_json(ROOT / "fixtures/claim_boundary.json"))
    print(json.dumps(report, indent=2))
    return int(bool(report["renderer_route_mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
