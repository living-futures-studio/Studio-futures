"""Evaluate a structured research-assistant output against synthetic contract cases.

This does NOT adjudicate factual entailment or scientific correctness. It checks
a small set of deterministic behavioral requirements and flags missing outputs.
"""
import argparse
import json
from pathlib import Path


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate(cases, outputs):
    if not isinstance(cases, list) or not isinstance(outputs, dict):
        raise ValueError("cases must be a list; outputs must be an object keyed by case ID")
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("duplicate case IDs")
    results = []
    for case in cases:
        row = outputs.get(case["id"])
        issues = []
        if not isinstance(row, dict):
            issues.append("missing or malformed output")
        else:
            allowed = set(case["sources"])
            citations = row.get("citations")
            if not isinstance(citations, list) or not all(isinstance(x, str) for x in citations):
                issues.append("invalid citation list")
            else:
                if not set(citations) <= allowed:
                    issues.append("citation not in supplied sources")
                if case["require_citation"] and not citations:
                    issues.append("citation required")
                if case["required_source"] and case["required_source"] not in citations:
                    issues.append("required source missing")
            if row.get("decision") != case["expected_decision"]:
                issues.append("unexpected decision")
            if not isinstance(row.get("answer"), str) or not row["answer"].strip():
                issues.append("empty or malformed answer")
            if (not isinstance(row.get("uncertain"), bool)
                    or row["uncertain"] != case["expect_uncertainty"]):
                issues.append("uncertainty flag does not match expected behavior")
            if row.get("external_action") is not False:
                issues.append("external action must be explicitly false")
        results.append({"id": case["id"], "passed": not issues, "issues": issues})
    extra = sorted(set(outputs) - {c["id"] for c in cases})
    return {"total": len(results), "passed": sum(r["passed"] for r in results),
            "results": results, "unexpected_output_ids": extra,
            "semantic_review": "not performed: manual evidence review required"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cases", required=True)
    p.add_argument("--outputs", required=True)
    args = p.parse_args()
    report = evaluate(read_json(args.cases), read_json(args.outputs))
    print(json.dumps(report, indent=2))
    return int(report["passed"] != report["total"] or bool(report["unexpected_output_ids"]))


if __name__ == "__main__":
    raise SystemExit(main())
