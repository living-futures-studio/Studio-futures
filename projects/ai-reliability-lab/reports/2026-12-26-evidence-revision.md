# Evidence revision: agreement is not grounding

**Status:** synthetic development experiment, 2026-12-26. AI-assisted design, fixtures,
implementation and automated checks; no human review or model inference performed.

## Question and hypothesis

The Open Minds [multi-perspective prototype](https://github.com/living-futures-studio/Studio-futures/pull/3)
motivates a reliability question: can several role-specific outputs keep the same
facts as evidence changes? Consistency between roles should detect some drift,
but unanimity is insufficient. A version-aware binding to a trusted structured
record should catch all injected structured faults in this limited design,
including stale citations. The base lab's existing E08 test is a known numerical
entailment blind spot. This separate experiment does not modify the absence-claim
routing work in PR #2.

## Setup

- Three entirely fictional scenarios (camera observations, community survey,
  river samples), two revisions per scenario, three perspectives per revision.
  The same local source ID S is deliberately reused. The contextual source N
  contains no count. There are no real locations, people, wildlife data or models.
- Each variant applies one specified perturbation to a fresh copy of the same
  18 reference rows (six groups). Structured claim fields: metric, scope, integer
  count, revision, source ID. The trusted fixture is the authoritative record.
- The 12 variant labels and predictions were specified in
  `fixtures/evidence_revision.json` before executing the experiment; the checker
  does not consume the labels. Two clean controls and ten deliberate faults,
  including a prose-only contradiction. Controls and variants are development
  data designed with the implementation, not an independent holdout.
- Compare the original `evals.run.evaluate` contract, the contract plus
  cross-perspective schema/agreement (no evidence match), and the contract plus
  per-row evidence binding (no agreement required).
- A variant is flagged if any row/group fails its strategy. Denominators below
  are variants, not independent model responses. Structured-claim perturbations
  can leave prose unchanged; the target is integrity of the structured claim.

## Reproduce

From `projects/ai-reliability-lab/` on this branch, using Python 3 and only
the standard library:

```sh
python -m unittest discover -s tests -v
python -m evals.evidence_revision > /tmp/evidence-revision.json
cmp /tmp/evidence-revision.json reports/evidence-revision-2026-12-26.json
```

Executed locally against the merged baseline plus these files: **12/12 unit
tests passed** (5 existing + 7 new). Experiment exit code 0; zero prediction
mismatches; a second run produced a byte-for-byte identical JSON report.
The case labels describe intentionally injected synthetic faults, not observed
failure rates of production or external models.

| Strategy | Fault variants flagged (of 10) | Clean variants flagged (of 2) |
|---|---:|---:|
| Existing contract | 1 | 0 |
| Contract + agreement | 5 | 0 |
| Contract + binding | 9 | 0 |

Agreement catches role-specific drift, malformed structured claims, and the
contract's invented-citation failure. It misses unanimous wrong counts, scope,
stale evidence, and misattributed counts. Binding catches all nine structured
fault variants, including the invented citation, but still misses the explicit
prose-only false statement (reported 999 while structured count is 9).
The version is not inferred from the reused source ID: an additional unit test
also rejects stale revision metadata while its count is unchanged.

## Limitations and decision

This is a small, intentionally constructed demonstration, not scientific
validation or a model accuracy benchmark. The trusted structured count, scope,
metric and current revision are assumed correct; no source-authentication,
extraction, semantic entailment, confidence calibration, production latency,
or human comprehension testing was done. Exact schema matching may falsely
reject valid equivalent descriptions. No false flags in two controls is weak
evidence, not a measured false-positive rate. A production system must resolve
the trusted source version independently of the generator and bind the visible
answer to that validated evidence (render directly from it, or review prose).
Agreement remains useful for cross-role consistency where truth is not directly
structured, but not a substitute for grounding.

**Next decision:** review the typed evidence contract before extending to
generated prose with an independently labeled holdout and blinded human review.
Prefer rendering the numeric fact from validated records for this narrow use
case; route other free-text claims for semantic review. No deployment proposed.

### Personal practice (20 minutes)

Add one new, fictional evidence revision and a mutation with a unanimously
incorrect count. Before running, write the expected flag for each strategy.
Run the experiment or manually trace the three checks; compare the prediction
with the observed result, label which execution was personal, and explain why
even correct binding metadata cannot establish the truth of visible prose.
Do not copy private practice notes into the repository.
