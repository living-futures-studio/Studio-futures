"""Synthetic prediction/correction audit; no model calls or observed wildlife."""
import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
VALID = {"class-a", "class-b"}
TRUSTED_REVIEWER = "reviewer-1"
def flat(case):
    """Deliberately weak export: final label overwrites prediction."""
    p = case["prediction"]
    records = case["reviews"]
    if not records:
        return {"eligible": False, "original": p["label"], "reviewed": None}
    r = max(enumerate(records), key=lambda t: (t[1]["received"],t[0]))[1]
    label = r.get("label", p["label"])
    return {"eligible": True, "original": label, "reviewed": label}

def ledger(case):
    """Validate receipt scope, authority, revision/order and as-of cutoff.
    Preserve original prediction even when eligibility fails. Trust in IDs is
    assumed; no authentication, semantics or human independence established.
    """
    p = case["prediction"]
    original = p["label"]
    result = {"eligible": False, "original": original, "reviewed": None}
    cutoff = case["cutoff"]
    candidates = defaultdict(list)
    for r in case["reviews"]:
        if not (r["received"] <= cutoff and r["case_id"] == case["id"]
                and r["prediction_id"] == p["id"] and r["model_version"] == p["model_version"]
                and r["reviewer"] == TRUSTED_REVIEWER
                and p["at"] <= r["at"] <= r["received"]
                and type(r["revision"]) is int and r["revision"] >= 1
                and r["status"] in {"confirmed", "withdrawn"}
                and (r["status"] == "withdrawn" or r.get("label") in VALID)):
            continue
        if r not in candidates[r["revision"]]:
            candidates[r["revision"]].append(r)
    if not candidates:
        return result | {"reason": "no eligible review"}
    rev = max(candidates)
    if set(candidates) != set(range(1,rev+1)) or any(len(v)!=1 for v in candidates.values()):
        return result | {"reason": "missing or conflicting revisions"}
    chain = [candidates[k][0] for k in range(1,rev+1)]
    if any(a["at"] > b["at"] or a["received"] > b["received"] for a,b in zip(chain,chain[1:])):
        return result | {"reason": "nonmonotonic revision chain"}
    r = chain[-1]
    if r["status"] == "withdrawn":
        return result | {"reason": "review withdrawn"}
    return {"eligible": True, "original": original, "reviewed": r["label"], "reason": "linked confirmed review"}

def evaluate(cases, labels):
    rows=[]
    strategies={"overwrite":flat,"separate_ledger":ledger}
    for c in cases:
        expected=labels[c["id"]]
        row={"id":c["id"],"expected":expected}
        for name,fn in strategies.items():
            row[name]=fn(c)
        rows.append(row)
    stats={}
    for name in strategies:
        accepted=[r for r in rows if r[name]["eligible"]]
        supported=[r for r in accepted if r["expected"]["eligible"] and r[name]["reviewed"]==r["expected"]["reviewed"]]
        supported_original=[r for r in supported if r[name]["original"]==r["expected"]["original"]]
        matches=sum(r[name]["original"]==r[name]["reviewed"] for r in accepted)
        stats[name]={"accepted":len(accepted),"supported_review_labels":len(supported),"unsupported_review_labels":len(accepted)-len(supported),"original_predictions_retained_all":sum(r[name]["original"]==r["expected"]["original"] for r in rows),"supported_rows_with_original":len(supported_original),"apparent_correct":matches,"apparent_accuracy":matches/len(accepted) if accepted else None}
    mismatches=[r["id"] for r in rows if {k:r["separate_ledger"][k] for k in ("eligible","original","reviewed")}!={k:r["expected"][k] for k in ("eligible","original","reviewed")}]
    return {"synthetic_cases":len(rows),"expected_supported_reviews":sum(r["expected"]["eligible"] for r in rows),"policies":stats,"ledger_mismatches":mismatches,"rows":rows}

if __name__=="__main__":
    c=json.loads((ROOT/"fixtures/correction_audit_cases.json").read_text())
    l=json.loads((ROOT/"fixtures/correction_audit_labels.json").read_text())
    r=evaluate(c,l)
    print(json.dumps(r,indent=2,sort_keys=True))
    raise SystemExit(bool(r["ledger_mismatches"]))
