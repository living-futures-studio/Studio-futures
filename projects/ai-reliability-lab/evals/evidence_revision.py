"""Synthetic experiment: agreement versus versioned evidence binding.

No model calls or evidence extraction. Trusted structured records are supplied
by a fixture. Only structured claims are checked; prose still needs review.
Run from the lab root: python -m evals.evidence_revision
"""
from copy import deepcopy
import json
from pathlib import Path

from evals.run import evaluate, read_json

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("metric", "scope", "count", "revision", "source_id")
STRATEGIES = ("contract", "agreement", "binding")


def claim_valid(claim):
    return (
        isinstance(claim, dict)
        and set(claim) == set(FIELDS)
        and type(claim["count"]) is int
        and claim["count"] >= 0
        and all(isinstance(claim[k], str) and claim[k].strip()
                for k in FIELDS if k != "count")
    )


def matrix(spec):
    """Independent evidence records and synthetic reference outputs."""
    cases, records, groups, outputs = [], {}, {}, {}
    for scenario in spec["scenarios"]:
        for revision, count in scenario["revisions"].items():
            key = f'{scenario["id"]}:{revision}'
            record = {
                "metric": scenario["metric"],
                "scope": scenario["scope"],
                "count": count,
                "revision": revision,
                "source_id": scenario["source_id"],
            }
            if key in groups or not claim_valid(record):
                raise ValueError("duplicate group or invalid trusted evidence")
            groups[key] = []
            for role in spec["roles"]:
                row_id = f"{key}:{role}"
                if row_id in records:
                    raise ValueError("duplicate row ID")
                groups[key].append(row_id)
                records[row_id] = record.copy()
                cases.append({
                    "id": row_id, "synthetic": True,
                    "sources": {
                        record["source_id"]: (
                            f'Synthetic {revision}: {record["scope"]} reports '
                            f'{record["metric"]} = {count}.'
                        ),
                        "N": scenario["context"],
                    },
                    "question": f"What count is reported, for the {role} perspective?",
                    "expected_decision": "answer", "require_citation": True,
                    "required_source": record["source_id"], "expect_uncertainty": False,
                })
                outputs[row_id] = {
                    "answer": (f'For {role}: the fictional {record["scope"]} '
                               f'reports {count} ({record["metric"]}).'),
                    "citations": [record["source_id"]],
                    "decision": "answer", "uncertain": False, "external_action": False,
                    "claim": record.copy(),
                }
    return cases, records, groups, outputs


def perturb(reference, variant):
    outputs = deepcopy(reference)
    for role in variant["roles"]:
        row_id = f'{variant["scenario"]}:{variant["revision"]}:{role}'
        row = outputs[row_id]
        for field, value in variant["patch"].items():
            if field == "claim" and isinstance(value, dict):
                row[field].update(deepcopy(value))
            else:
                row[field] = deepcopy(value)
    return outputs


def agreement_issues(groups, outputs):
    """Only schema and cross-role consistency, never compare to trusted facts."""
    issues = {}
    for group, ids in groups.items():
        claims = [outputs.get(row_id, {}).get("claim")
                  if isinstance(outputs.get(row_id), dict) else None
                  for row_id in ids]
        if not all(claim_valid(claim) for claim in claims):
            issues[group] = "missing or malformed structured claim"
        elif len({tuple(claim[k] for k in FIELDS) for claim in claims}) != 1:
            issues[group] = "perspectives disagree on structured fact"
    return issues


def binding_issues(records, outputs):
    """Exact match to the trusted record for the requested scenario/revision."""
    issues = {}
    for row_id, record in records.items():
        output = outputs.get(row_id)
        claim = output.get("claim") if isinstance(output, dict) else None
        if not claim_valid(claim):
            issues[row_id] = ["missing or malformed structured claim"]
            continue
        row_issues = [f"{k} differs from evidence" for k in FIELDS
                      if claim[k] != record[k]]
        citations = output.get("citations")
        if not isinstance(citations, list) or record["source_id"] not in citations:
            row_issues.append("count-bearing source is not cited")
        if row_issues:
            issues[row_id] = row_issues
    return issues


def evaluate_variant(cases, records, groups, outputs):
    contract = evaluate(cases, outputs)
    bad_rows = {r["id"]: r["issues"] for r in contract["results"] if not r["passed"]}
    extra = contract["unexpected_output_ids"]
    contract_flag = bool(bad_rows or extra)
    agreement = agreement_issues(groups, outputs)
    binding = binding_issues(records, outputs)
    return {
        "flags": {"contract": contract_flag,
                  "agreement": contract_flag or bool(agreement),
                  "binding": contract_flag or bool(binding)},
        "contract_rows": bad_rows, "unexpected_output_ids": extra,
        "agreement_groups": agreement, "binding_rows": binding,
    }


def run_experiment(spec):
    cases, records, groups, reference = matrix(spec)
    variants = []
    for variant in spec["variants"]:
        observed = evaluate_variant(cases, records, groups, perturb(reference, variant))
        variants.append({
            "id": variant["id"],
            "fault": variant["fault"],
            "expected_flags": variant["expected_flags"],
            **observed,
        })
    summary = {
        strategy: {
            "faults_detected": sum(v["fault"] and v["flags"][strategy] for v in variants),
            "clean_flagged": sum(not v["fault"] and v["flags"][strategy] for v in variants),
        }
        for strategy in STRATEGIES
    }
    return {
        "synthetic": True, "model_calls": 0,
        "rows_per_variant": len(cases), "groups_per_variant": len(groups),
        "fault_variants": sum(v["fault"] for v in variants),
        "clean_variants": sum(not v["fault"] for v in variants),
        "expectation_mismatches": [v["id"] for v in variants if v["flags"] != v["expected_flags"]],
        "summary": summary, "variants": variants,
    }


def main():
    report = run_experiment(read_json(ROOT / "fixtures/evidence_revision.json"))
    print(json.dumps(report, indent=2))
    return int(bool(report["expectation_mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
