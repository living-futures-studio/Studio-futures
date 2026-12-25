"""Synthetic absence-claim routing experiment; no model judge is invoked."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from evals.run import evaluate

WARNING = re.compile(r"\b(?:definitely|proves|certainly)\b", re.I)
# A field supplied by the upstream survey-evidence adapter, never by the answer.
LOWEST_RISK_STATUS = "detected"


def sample_draw(case_id, seed):
    """Stable uniform-ish draw in [0,1); not a security primitive."""
    digest = hashlib.sha256(f"{seed}:{case_id}".encode()).digest()
    return (int.from_bytes(digest[:8], "big") >> 11) / 2**53


def route(case, output, passed, strategy, rate=0.10, seed="absence-v1"):
    """Decide review destination. 'not_reviewed' never means semantically safe."""
    if not 0 <= rate <= 1:
        raise ValueError("rate must be between zero and one")
    if strategy not in {"contract", "keywords", "risk", "hybrid"}:
        raise ValueError("unknown strategy")
    if not passed:
        return "reject_contract"
    if strategy == "contract":
        return "not_reviewed"
    if WARNING.search(output["answer"]):
        return "judge_now"
    if strategy in {"risk", "hybrid"}:
        # Unknown/missing evidence status also gets immediate review.
        if case.get("survey_status") != LOWEST_RISK_STATUS:
            return "judge_now"
    if strategy == "hybrid" and sample_draw(case["id"], seed) < rate:
        return "judge_batch"
    return "not_reviewed"


def experiment(rows, labels, rate=0.10, seed="absence-v1"):
    cases = [r["case"] for r in rows]
    outputs = {r["case"]["id"]: r["output"] for r in rows}
    if set(labels) != set(outputs):
        raise ValueError("label IDs must match response IDs")
    if any(type(l.get("unsupported_absence")) is not bool for l in labels.values()):
        raise ValueError("labels must have a Boolean unsupported_absence")
    baseline = evaluate(cases, outputs)
    passed = {r["id"]: r["passed"] for r in baseline["results"]}
    summaries = {}
    for strategy in ["contract", "keywords", "risk", "hybrid"]:
        destinations = {c["id"]: route(c, outputs[c["id"]], passed[c["id"]], strategy, rate, seed) for c in cases}
        # These are review-queue metrics, not semantic judgments or blocking efficacy.
        queued = {i for i,d in destinations.items() if d in {"judge_now","judge_batch"}}
        unsupported = {i for i,l in labels.items() if l["unsupported_absence"]}
        summaries[strategy] = {
            "immediate": sum(d=="judge_now" for d in destinations.values()),
            "batched": sum(d=="judge_batch" for d in destinations.values()),
            "contract_rejected": sum(d=="reject_contract" for d in destinations.values()),
            "queued": len(queued),
            "unsupported_queued": len(queued & unsupported),
            "non_overclaim_queued": len(queued - unsupported),
            "unsupported_not_reviewed": sorted(i for i in unsupported if destinations[i]=="not_reviewed"),
            "destinations": destinations,
        }
    return {"total":len(cases),"contract_passed":baseline["passed"],"unsupported_labels":sum(l["unsupported_absence"] for l in labels.values()),"seed":seed,"sample_rate":rate,"strategies":summaries,"limitation":"AI-authored fictional development labels; no human adjudication, model judge, production accuracy, cost or latency measured."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cases",default="fixtures/absence_routing_cases.json")
    p.add_argument("--labels",default="fixtures/absence_routing_labels.json")
    p.add_argument("--rate",type=float,default=0.10)
    p.add_argument("--seed",default="absence-v1")
    a=p.parse_args()
    read=lambda f:json.loads(Path(f).read_text(encoding="utf-8"))
    print(json.dumps(experiment(read(a.cases),read(a.labels),a.rate,a.seed),indent=2))

if __name__=="__main__":
    main()
