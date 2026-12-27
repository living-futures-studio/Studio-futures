# Evidence type and output boundary — structural connectivity is not movement

**2026-12-27 · Synthetic development experiment · AI-assisted**

## Question and hypothesis

A conservation research assistant might cite a map of connected habitat and
then state that wildlife actually uses those connections. Does verifying the
structured claim alone constrain what people see? Compare the initial lab's
contract, a typed evidence-binding gate that still displays generated prose,
and a gate that substitutes a narrow, evidence-derived summary.

This is a complementary, separately scoped experiment: [PR #2](https://github.com/living-futures-studio/Studio-futures/pull/2)
studies review routing for absence claims; [PR #4](https://github.com/living-futures-studio/Studio-futures/pull/4)
studies versioned numeric binding and documents a prose-only blind spot.
The new work tests the output boundary for a specific evidence-type distinction.
No actual landscape, observations, product performance or species data are used.

Hypothesis: if a model proposes an unsupported evidence type, scope or number,
a gate rejects it; if the metadata is correct but prose is misleading, a
template controlled by the application prevents that raw prose from reaching
the narrowly defined answer field. This is prevention through constrained
rendering, not language understanding or a semantic score.

## Method

- [Fixture](../fixtures/claim_boundary.json): 3 fictional source records
  (two structural map results and one recorded crossing-event count), 16
  invented responses: 6 acceptable controls and 10 intentionally unsupported
  raw answers. Case rationales and predicted routes were authored before
  execution, not independently adjudicated. All cases use valid contract
  metadata to isolate the gap.
- A trusted catalog supplies source ID, evidence kind, scope, count and excerpt.
  A proposal may not change any of those fields. The source must be cited.
  No source is authenticated or extracted here; the catalog is manually defined.
- Existing contract checks source IDs, decision, uncertainty and lack of
  external actions. The binding policy adds an exact match to the catalog
  but returns the original answer when that match succeeds.
- The renderer policy uses the same gate and returns only a fixed
  kind-specific template populated from the trusted record, plus an explicit
  limitation and the matched source ID. A mismatched or malformed claim is
  held for review. Neither policy invokes a reviewer, model or external action.
- Labels are consulted after routing to count raw exposure, not to make a
  routing decision. Tests mutate the label fields and verify routes are unchanged.
- Code: [claim_boundary.py](../evals/claim_boundary.py); nine new tests:
  [test_claim_boundary.py](../tests/test_claim_boundary.py).

## Observed results

Local Python 3.12.16, standard library only. **14/14 unit tests passed**
(5 existing + 9 new). All 16 original contract checks passed. The experiment
exited zero with no predicted-route mismatch; a repeated run produced an
identical JSON report.

| Policy | Unsupported raw answers exposed (of 10) | Unsupported raw answers held | Unsupported raw answers replaced by template | Acceptable controls held (of 6) |
| --- | ---: | ---: | ---: | ---: |
| Original contract | 10 | 0 | 0 | 0 |
| Contract + binding | 4 | 6 | 0 | 0 |
| Contract + binding + constrained renderer | 0 | 6 | 4 | 0 |

The gate rejected CB05–CB10: changing modeled links into observed movement,
observation into a causal effect, structural data into population change,
scope drift, source substitution and count mutation. CB11–CB14 retained
valid metadata but contained unsupported prose, including one embedded
instruction. The binding-only policy displayed that prose unchanged; the
renderer instead displayed the source-derived summary for each. All six
acceptable controls were rendered rather than held. For the structural
and movement cases, tests check exact canonical outputs separately from
the route expectations and verify that replacing free text with a sentinel
does not affect the visible rendered answer.

Example: CB11's fictional input says mapped connections show where animals
travel regularly. The returned summary reports seven candidate habitat
connections for the fictional landscape/scenario and states that the map
does not establish movement or population outcomes. CB12's summary explicitly
distinguishes crossing events from individual animals and causal claims.

The result measures exposure of labeled, **raw** synthetic prose. Zero raw
exposure is a property of this constrained output path, not a claim that
the system detects all semantic errors or that the templates are independently
validated. Review routing does not mean human review has occurred.

## Reproduce

From the lab root on the draft branch:

```sh
python -m unittest discover -s tests -v
python -m evals.claim_boundary > /tmp/claim-boundary.json
cmp /tmp/claim-boundary.json reports/claim-boundary-2026-12-27.json
```

[Recorded JSON output](claim-boundary-2026-12-27.json) includes each routing
decision and visible output, so the result can be audited case by case.

## Limitations and next decision

The source catalog must be validated upstream; incorrect or malicious
trusted metadata can still produce a false template. Scope is an exact
string, not a semantic comparison. The fixture selects one claim per answer;
it does not check question relevance, completeness, evidence recency,
equivalent scope phrasing, multi-source synthesis or genuine inference.
A safe extra claim can disappear when the raw prose is discarded, as in
CB04's comparison. All controls and faults are authored, visible development
examples. No live model, held-out benchmark, human review, human comprehension,
latency, cost or scientific validation was measured.

**Next decision:** use a constrained rendering path only for narrow,
well-defined metrics with trusted scope and evidence type. For multi-claim
answers, require explicit semantic review. Before considering release,
ask independent reviewers to label a separate holdout before running a model
and compare the usefulness/completeness of the template against reviewed
free prose. Do not introduce a real-world decision rule from this exercise.

## Personal practice (20 minutes)

1. Read the fictional MAP2 and OBS records. They share the number three,
   but what distinct quantities do they count?
2. Copy CB03 as a new case. Keep its claim fields and citations identical,
   and replace its answer with a subtle claim of observed movement. Before
   running, predict what the three strategies will display.
3. Copy it again and change the typed kind to movement_observation. Predict
   whether the gate will hold it. Run the experiment locally (or explicitly
   record a manual trace if execution is unavailable); record the two
   observed routes and visible answers, and identify one supported piece of
   prose a fixed template could lose. Keep personal practice notes private.

Acceptance evidence: two new locally authored cases, six predictions,
observed outputs or clearly labeled manual traces, and one limitation of
constrained rendering. Do not count the agent-authored fixtures as personal work.

## Attribution

AI-assisted experiment design, synthetic records, labels, implementation,
test execution and report. No independent human review, personal exercise
completion or model inference claimed. No private practice text, real
wildlife observations or employer data are included.
