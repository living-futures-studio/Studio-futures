# Detection is not response — evidence at an agent handoff

2026-12-28 · Synthetic development experiment · AI-assisted

## Hypothesis and motivation

A conservation decision-support workflow should not count a successful detection,
notification, or acknowledgment as a timely response. A narrowly scoped status
gate that binds a response-start receipt to its authorized upstream events
should prevent unsupported positive status claims in the designed fixtures.

This extends the lab's emphasis on evidence before action: [PR #2](https://github.com/living-futures-studio/Studio-futures/pull/2)
tests routing of absence claims; [PR #4](https://github.com/living-futures-studio/Studio-futures/pull/4)
tests versioned evidence binding; [PR #5](https://github.com/living-futures-studio/Studio-futures/pull/5)
tests a constrained output boundary. Unlike those experiments, this one measures
whether a workflow result is supported by an as-of event chain. It is inspired
by the general distinction between a model's detection metric and a conservation
team's ability to respond. No claim about a particular real conservation tool is
tested here.

## Defined success and inputs

The test's endpoint is **evidence of a linked response start by a fictional
deadline**, not response completion, fire suppression, improved safety, or an
ecological outcome. Each case independently models a fictional incident
revision with integer minutes from incident opening, deadline 10, and a cutoff
(default minute 15). A real incident's deadline would require domain expertise;
the value 10 is not a recommendation.

- [24 cases](../fixtures/response_handoff_cases.json) and [status labels with
  rationales](../fixtures/response_handoff_labels.json) were AI-authored before
  first execution, not independently labeled. Five labels support a timely
  start, two support a late start, and seventeen are unconfirmed. Unconfirmed
  does **not** mean the response did not occur.
- A trusted (assumed, not authenticated) case configuration names one actor
  for each step: detection, dispatch, and response start. In a real system such
  configuration and events must be controlled outside the language model.
- Each event supplies incident ID, revision, event ID, kind, actor, occurrence
  time, receipt time, and parent reference. A response-start record must point
  to a dispatch, which must refer to a detection with no parent. All three
  events must match the incident revision, designated actors and chronological
  order. Only observations available at the cutoff are used. An identical
  repeated event is deduplicated; conflicting eligible records with the same
  event ID hold the case. Where multiple valid start records exist, the
  earliest is chosen deterministically.
- Compare two intentionally weak success proxies (an available timely detection
  or an available timely dispatch for this revision) with the linked receipt
  gate. The proxies do not establish authorization, a response or causation.
  The gate returns timely, late or unconfirmed and a trace of the chosen
  event IDs where confirmed; it never executes an action.

## Observed results

Python 3.12.16, standard library only; local execution against all sources
fetched from merged main commit `0e4a8eec7b35639657e92864c08dd3a03314b203`.
Baseline suite **28/28** passed before local additions; combined suite **39/39**
passed after adding eleven tests. The experiment exited 0 with no differences
from its 24 predefined status labels; repeat output matched the first output
byte-for-byte. Compilation of the new module and test file also passed.

| Policy | Timely success claims | Supported timely claims (of 5) | Unsupported timely claims (of 19 non-timely/unknown labels) | Missed timely labels |
| --- | ---: | ---: | ---: | ---: |
| Detection proxy | 23 | 5 | 18 | 0 |
| Dispatch proxy | 21 | 5 | 16 | 0 |
| Linked receipt gate | 5 | 5 | 0 | 0 |

The linked gate distinguishes the two late starts from the seventeen
unconfirmed cases. E.g., RH07 has a real receipt *within the synthetic ledger*
for acknowledgment, but no response-start receipt; RH08 has a start receipt
after the deadline; RH14 has an on-time occurrence but its receipt arrives
after the evaluation cutoff. RH14 remains unconfirmed at cutoff 15 and
becomes timely-confirmed when the cutoff is advanced to 16. RH16's conflicting
available records hold the case; RH24's conflict is not yet visible and is
held only when the cutoff advances to include it.

These are counts of supported/unsupported positive claims under a constructed
contract. Unknown cases are **not labeled as observed failures**. The
comparison is not field performance, statistical accuracy, a model benchmark,
or proof the process prevented harm.

## Reproduce

From the lab directory:

```sh
python -m unittest discover -s tests -v
python -m evals.response_handoff > /tmp/response-handoff.json
cmp /tmp/response-handoff.json reports/response-handoff-2026-12-28.json
```

The [recorded run](response-handoff-2026-12-28.json) includes every decision,
expected status, reason and linked event IDs. The [test suite](../tests/test_response_handoff.py)
also verifies cutoff boundaries, label independence, duplicate handling,
invalid times, wrong actors/parents, ordering, and the earliest eligible start.

## Limitations and next decision

This is a development suite constructed to exercise the gate, not a genuinely
held-out benchmark. A forged but schema-valid receipt from a supposedly trusted
store could pass; code does not authenticate sources, verify actual actions,
or adjudicate completeness. Identical retries are deduplicated only within
the case's eligible events; malformed, out-of-scope or not-yet-received records
do not enter the conflict check. Clock synchronization, independently verified
actor authority, revocation, schema validation of an entire real event log,
competing dispatches, partial or independent response, causal attribution,
human review and outcome measurement remain untested. Rejecting a missing chain
must not prevent an independent response or imply no response occurred.
No live model, field data, dispatch, external action, human review, money,
latency or conservation impact measurement was involved.

**Next decision:** approve the narrow status contract only as an experiment.
Have a reviewer independently label blinded, unseen event traces (including
legitimate alternative response paths) before testing the gate on them. Then
determine which authenticated event receipt and field outcome evidence would
be acceptable to an actual workflow owner. No deployment, production decision
rule or independent scientific validation is proposed.

## Personal exercise (20 minutes)

1. Trace RH06, RH07, RH08, and RH14 from the cases, without reading the labels.
   Predict which proxy and gate reports timely start, late start, or unconfirmed.
2. Duplicate RH14 locally under a new case ID; change only the cutoff from 15
   to 16. Predict the result. Duplicate RH01 with a new ID and change only
   the response parent link to a nonexistent dispatch. Predict again.
3. Add your own labels, run the module, and record actual vs predicted results
   (or clearly mark a manual trace if you cannot run Python). Specify one
   authenticated source of start evidence and one distinct outcome measure
   that would still be needed in a real system.

Acceptance evidence: two personally authored fixture variants, predictions
before running, observed results or labeled manual traces, one source
verification requirement and one downstream outcome metric. Do not attribute
agent-generated code or execution to personal practice.

## Attribution

AI-assisted experiment design, all fictional inputs (including labels),
implementation, automated execution and report. No independent human
verification, live-model comparison, external action, or personal exercise
completion is claimed.
