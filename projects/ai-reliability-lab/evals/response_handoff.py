"""Synthetic end-to-end evidence check: detection is not a confirmed response.

No actions, model calls, network access or real incident data.
Run from lab root: python -m evals.response_handoff
"""
import json
from pathlib import Path
from evals.run import read_json

ROOT = Path(__file__).resolve().parents[1]
TIMELY = "timely_start_confirmed"
LATE = "late_start_confirmed"
UNKNOWN = "unconfirmed"
KINDS = ("detected", "dispatched", "response_started")
PROXIES = ("detection_proxy", "dispatch_proxy")


def minute(value):
    return type(value) is int and value >= 0


def is_id(value):
    return isinstance(value, str) and bool(value.strip())


def validate_case(case):
    if (not isinstance(case, dict)
            or not is_id(case.get("id"))
            or not is_id(case.get("incident"))
            or not minute(case.get("revision"))
            or not minute(case.get("deadline"))
            or not minute(case.get("as_of"))
            or not isinstance(case.get("events"), list)
            or not isinstance(case.get("authorized"), dict)
            or set(case["authorized"]) != set(KINDS)
            or not all(map(is_id, case["authorized"].values()))):
        raise ValueError("invalid case configuration")


def available(event, case):
    """Only valid, already-received events for this incident revision."""
    return (
        isinstance(event, dict)
        and is_id(event.get("id"))
        and event.get("incident") == case["incident"]
        and type(event.get("revision")) is int
        and event["revision"] == case["revision"]
        and minute(event.get("at")) and minute(event.get("recorded_at"))
        and event["at"] <= event["recorded_at"] <= case["as_of"]
    )


def proxy(case, strategy):
    """Deliberately weak proxy: count an available timely stage as success."""
    if strategy not in PROXIES:
        raise ValueError("unknown proxy")
    kind = "detected" if strategy == "detection_proxy" else "dispatched"
    return any(available(e, case) and e.get("kind") == kind
               and e["at"] <= case["deadline"] for e in case["events"])


def verify(case):
    """Verify linked receipt evidence, not physical response or impact.

    Assumes an upstream trustworthy, complete-as-of event store and authorized
    actors. Does not establish those assumptions or execute any action.
    """
    validate_case(case)
    events = {}
    for e in case["events"]:
        if not available(e, case):
            continue
        if e["id"] in events and e != events[e["id"]]:
            return {"status": UNKNOWN, "reason": "conflicting event id", "chain": None}
        events[e["id"]] = e

    def authorized(event, kind):
        return (event is not None and event.get("kind") == kind
                and event.get("actor") == case["authorized"][kind])

    def parent(event):
        ref = event.get("parent")
        return events.get(ref) if is_id(ref) else None

    chains = []
    for start in events.values():
        if not authorized(start, "response_started"):
            continue
        dispatch = parent(start)
        if not authorized(dispatch, "dispatched"):
            continue
        detection = parent(dispatch)
        if not authorized(detection, "detected") or detection.get("parent") is not None:
            continue
        if not detection["at"] <= dispatch["at"] <= start["at"]:
            continue
        chains.append((start["at"], start["id"], dispatch["id"], detection["id"]))
    if not chains:
        return {"status": UNKNOWN, "reason": "no verified linked start", "chain": None}

    at, start, dispatch, detection = min(chains)
    return {
        "status": TIMELY if at <= case["deadline"] else LATE,
        "reason": "linked authorized start receipt",
        "chain": [detection, dispatch, start],
        "start_at": at,
    }


def experiment(spec, labels):
    if spec.get("synthetic") is not True:
        raise ValueError("synthetic fixtures required")
    cases = spec["cases"]
    for case in cases:
        validate_case(case)
    ids = [c["id"] for c in cases]
    if len(set(ids)) != len(ids) or set(ids) != set(labels):
        raise ValueError("duplicate case or label mismatch")

    # Decisions do not see the separately stored expected labels or rationales.
    rows = [{"id": c["id"], "title": c["title"],
             **{strategy: proxy(c, strategy) for strategy in PROXIES},
             "verified": verify(c)} for c in cases]
    for row in rows:
        annotation = labels[row["id"]]
        if annotation["expected"] not in {TIMELY, LATE, UNKNOWN}:
            raise ValueError("invalid label")
        row["expected"] = annotation["expected"]
        row["rationale"] = annotation["rationale"]

    summary = {}
    for strategy in (*PROXIES, "verified_chain"):
        def positive(row):
            return (row["verified"]["status"] == TIMELY
                    if strategy == "verified_chain" else row[strategy])
        summary[strategy] = {
            "timely_claims": sum(positive(r) for r in rows),
            "supported_timely_claims": sum(positive(r) and r["expected"] == TIMELY for r in rows),
            "unsupported_timely_claims": sum(positive(r) and r["expected"] != TIMELY for r in rows),
            "missed_timely_labels": sum(not positive(r) and r["expected"] == TIMELY for r in rows),
        }
    return {
        "synthetic": True, "model_calls": 0, "external_actions": 0,
        "total": len(rows),
        "label_counts": {status: sum(r["expected"] == status for r in rows) for status in (TIMELY, LATE, UNKNOWN)},
        "summary": summary,
        "verified_status_counts": {status: sum(r["verified"]["status"] == status for r in rows)
                                   for status in (TIMELY, LATE, UNKNOWN)},
        "status_mismatches": [r["id"] for r in rows if r["verified"]["status"] != r["expected"]],
        "cases": rows,
        "limitation": "Synthetic development labels; no independent adjudication, physical start, completion, harm reduction, model, latency or operational outcome measured.",
    }


def main():
    report = experiment(read_json(ROOT / "fixtures/response_handoff_cases.json"),
                        read_json(ROOT / "fixtures/response_handoff_labels.json"))
    print(json.dumps(report, indent=2))
    return int(bool(report["status_mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
