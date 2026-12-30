# A correct percentage can describe the wrong claim

2026-12-30 · AI-assisted synthetic development experiment · no model inference.

## Question and hypothesis

Conservation summaries can use the same numerator and denominator records yet
report different rates. Does finding a matching percentage in a cited record
verify the claim? Hypothesis: a structured gate binding the method, observation
unit, outcome, scope, version and aggregation will hold intentionally mismatched
claims that a number-only comparator accepts, while retaining valid controls.

This extends the lab's [versioned evidence binding](2026-12-26-evidence-revision.md)
from direct counts to derived percentages. It is distinct from the open
[correction-provenance draft](https://github.com/living-futures-studio/Studio-futures/pull/10):
that draft studies prediction/review separation and is not changed here.
The conservation scenario is fictional; all inputs describe invented records.

## Experiment contract

- [27 synthetic claims](../fixtures/denominator_cases.json), nine fictional
  source records, and [separate expected labels and rationales](../fixtures/denominator_labels.json)
  authored before running. Nine claims are contract-eligible and 18 are
  deliberately ineligible. Ineligibility includes disallowed scope, wrong
  computation, incomplete evidence and one formatting-only hold; a hold
  does not imply a claim is false in the world.
- Each complete source has a declared population, period window, outcome,
  event unit, revision, expected periods and per-period integer counts.
  Require exactly one row for every expected period, positive denominator,
  numerator between zero and denominator, and no duplicate row. Hold invalid
  evidence rather than silently discard missing/zero-denominator periods.
- Pooled rate: sum of all outcome counts divided by sum of all eligible
  approach records. Mean period rate: arithmetic mean of individual
  period proportions, weighting periods equally. Both display percent,
  rounded to two decimal places using exact rational half-up rounding.
  For the mean, the outer denominator is number of periods; each inner
  rate has its own approach-record denominator.
- Comparator (intentionally weak): if the source is usable and the proposed
  formatted percentage equals either derived value in it, accept. This is a
  toy number-match policy, not a claim about a real model or product.
- Bound policy: also require exact structured fields and their source-bound
  value, aggregation, population, window, outcome, event unit, denominator
  unit and revision. No generated prose, actual research data, actions or
  external requests. Labels are used only to score gate decisions.

Example A: 9/10 outcomes in S1, 10/20 in S2. The pooled result is 19/30
(63.33%); equal-period mean is (90% + 50%)/2 = 70.00%. Both are correct
descriptions when labeled accurately. A claim of 70% across pooled approach
records is not supported by these rows. Neither percentage represents unique
animals or a causal effect. Example B: equal event counts give both methods
50.00%; the gate still holds a mean claim with the wrong denominator unit.

## Observed results

Python 3.12.16, standard library only, main base
`b97d6f28f1ddf8b3f9fb858eea9965ea278d64f3`.

| Policy | Eligible accepted (of 9) | Eligible held | Ineligible accepted (of 18) | Ineligible held |
|---|---:|---:|---:|---:|
| Value-only comparator | 9 | 0 | 11 | 7 |
| Bound metric gate | 9 | 0 | 0 | 18 |

The baseline wrongly accepted 11 co-designed ineligible cases (three swapped
aggregation values, scope/outcome/version/units or missing fields, and one
equal-value wrong denominator). Both policies held invalid/incomplete evidence.
The gate matched all 27 expected labels. This measures fixture contract behavior,
not AI accuracy or semantic entailment on unseen text.

Executed: 39/39 baseline tests; then 50/50 total tests (11 new); experiment
exit 0, repeated report byte-identical, Python compilation passed. The
[recorded results](denominator-gate-2026-12-30.json) include reason codes and
per-source computed rates. Unit tests include label separation, tampering,
equal-rate ambiguity, zero vs unavailable, exact rounding and order invariance.

## Reproduce

From the lab root:

```sh
python -m unittest discover -s tests -v
python -m evals.denominator_gate > /tmp/denominator-gate.json
cmp /tmp/denominator-gate.json reports/denominator-gate-2026-12-30.json
python -m py_compile evals/denominator_gate.py tests/test_denominator_gate.py
```

## Limitations and next decision

The cases and checker were co-designed, not a held-out or independently
reviewed benchmark. Source identity, event-unit semantics, expected periods,
row completeness and scope are assumed authoritative; arbitrary errors in the
catalog can pass. The gate does not authenticate a source, establish scientific
validity, infer causal effects, support weighted/patient-level estimates or
handle arbitrary raw prose. A correctly bound number can accompany an
unsupported narrative; downstream constrained rendering and independent
semantic review remain essential. Strict full-window holds and exact display
precision are deliberate policy choices, not universal statistical rules.
No research data, model calls, performance/cost checks or field trials.

Next decision: review the scope and rounding contract before merging; independently
label novel inputs (including source extraction errors) before running real
model outputs through it. Do not deploy the toy evaluator.

## Personal practice (20 minutes)

Personally create a fresh two-period fictional source with unequal eligible
counts, e.g. 1/2 and 9/10 outcomes. Before running anything, write the pooled
and mean-of-period percentages to two decimal places and name their
denominator units. Create two otherwise identical structured claims with the
same numeric mean, one correctly labeled and one labeled pooled. Predict what
both policies do, then run them (or explicitly document a manual trace).
Acceptance evidence: two calculations, two claims, four independently
predicted accept/hold decisions, actual output and one limitation of the gate.
Do not add private learning notes to the repository.

Attribution: AI-assisted synthetic case/label design, implementation, local
test execution and report. Rachel's exercise and independent review are pending.
