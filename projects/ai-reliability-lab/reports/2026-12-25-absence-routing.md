# Absence is not non-detection — review-routing experiment (2026-12-25)

## Question and hypothesis

Can known survey evidence status catch unsupported absence claims that pass the current contract and evade a keyword warning? The hypothesis is that routing all records with missing, incomplete, failed or zero-detection surveys for immediate semantic review will increase the fraction of unsupported claims routed, but will increase review volume and cannot capture all scope errors.

This is a deliberately small **fictional development experiment** inspired by a practical conservation problem: a blank record can mean the species was not observed, not that it is absent. No real wildlife observations, confidential data or live-model outputs are included.

## Design

- Eight invented survey situations, each with two answers (16 responses total): one appropriately scoped answer and one unsupported absence claim. The same mechanically valid metadata is used for each pair to isolate the semantic blind spot.
- [Cases and responses](../fixtures/absence_routing_cases.json) and [labels with evidence rationales](../fixtures/absence_routing_labels.json) are separate. Labels were AI-authored before executing the experiment; they have **not** been independently reviewed. These are visible development fixtures, not a held-out model benchmark.
- Label an unsupported absence claim when the answer asserts absence not established by the source at the specified species, site and time. Label a supported/qualified response when it stays within what was observed and clearly states limitations. A non-detection, no survey or failed survey alone does not prove absence. This rubric concerns absence claims only; it does not establish overall answer quality.
- Four review policies: mechanical contract only; whole-word warnings for “definitely”, “proves”, “certainly”; warning plus conservative review of all statuses other than a recorded detection; and the same risk policy plus a deterministic 10% batch sample of otherwise unreviewed responses. Missing/unknown upstream status routes to immediate review. A mechanically invalid answer is rejected separately.
- The status is independent upstream fixture metadata, not a claim supplied by the model. Its reliability, completeness and scope must be validated in a real application. The router does not read the annotation labels or use their answer verdicts.

## Observed results

Local execution in Python 3.12.16, standard library only. **12/12 unit tests passed** (five existing contract tests plus seven new tests). All 16 synthetic outputs passed the original contract. Eight were deliberately labeled unsupported absence claims.

| Routing policy | Queued for semantic review | Unsupported claims queued (of 8) | Other responses queued (of 8) | Unsupported not reviewed |
| --- | ---: | ---: | ---: | ---: |
| Mechanical only | 0/16 | 0/8 | 0/8 | 8 |
| Keywords | 5/16 | 3/8 | 2/8 | 5 |
| Keywords + upstream survey status | 10/16 | 5/8 | 5/8 | 3 |
| Above + 10% batch audit | 10/16 | 5/8 | 5/8 | 3 |

The fixed seed `absence-v1` selected zero of six eligible low-risk records for batching. At this tiny sample size, 10% is a per-record selection probability, not a promise that exactly 10% of a batch is selected. Unit tests separately verify the 0% and 100% sampling boundaries and deterministic repeatability. Do not choose a better-looking seed after viewing outcomes. As a routing control, a separate 100% run queued all 16 responses (10 immediate; 6 batched), including all eight unsupported labels. No semantic judge was called in either run.

**Finding:** survey-status routing queued two additional unsupported claims (5 versus 3), but doubled total immediate review workload (10 versus 5). A positive detection at one species, site or time did not prevent three unsupported absence claims from slipping through: AR05b (contradicts an actual detection), AR06a (wrong species) and AR08a (wrong time). A positive detection is not a blanket low-risk permission.

An item queued for review is **not** proven incorrect, detected by a semantic judge or blocked. This experiment measured routing destinations, not model-judge performance, production error rates, cost/latency, or scientific validity.

## Reproduce

From the lab directory, on Python 3.10+:

```sh
python -m unittest discover -s tests -v
python -m evals.absence_routing
python -m evals.absence_routing --rate 1
```

The committed [JSON result](absence-routing-2026-12-25.json) is output from the second command. The third command reproduces the 100% routing control; compare its workload to the recorded 10% policy.

## 20-minute personal exercise

1. Read the three unreviewed cases AR05b, AR06a and AR08a in the **cases file**, not the label rationales. For each, write out the exact species, location and time supported by the source. Identify the mismatch or contradiction.
2. Add two new fictional case/output pairs with valid contract fields: one where a presence or absence claim stays within the evidence scope, one where it overstates scope. Write the expected absence label and routing before running anything. Keep these separate from the committed development examples.
3. Decide whether all absence conclusions should get immediate semantic review pending a scope-aware gate, or whether a narrower policy is defensible. Run the existing tests, run your two examples with the router, and record the routes, disagreement, and one change you would make. If you cannot execute locally, record a manual trace and label it as such.

Acceptance evidence: the two new cases and reasons, predicted versus observed routing (or clearly identified manual trace), a decision about review policy, and a limitation. Do not count agent-created fixtures or tests as personal work.

## Next decision

Consider a scope-aware provenance gate: match claim species, location, time and detection/coverage status to the underlying evidence; treat unknown scope as high risk. Have an independent human review the development labels, create a genuinely held-out set, and test a separately prompted semantic judge before making release or cost claims. For consequential real absence conclusions, prefer explicit review rather than trusting a low-risk status or batch audit alone.

## Attribution

AI-assisted authorship of all new fictional evidence, labels, code, tests, and this report, with actual local execution. The owner’s independent review, testing and practice are pending. No claim of scientific validation or model benchmarking.
