# Keep the original prediction: correction provenance and evaluation leakage

**2026-12-29 · AI-assisted synthetic development experiment.** No actual animal observations, model calls, human labels, external review or conservation outcome measurements.

## Question and hypothesis

A wildlife image review workflow may export the human-corrected class as if the model originally predicted it. Can that overwrite make an inaccurate model appear perfect? Hypothesis: an as-of, scope-bound prediction/review ledger preserves errors and excludes unsupported reviewed labels. This is distinct from evidence binding (PR #4), output boundaries (PR #5) and event-chain response status (PR #6).

## Inputs and evaluation

18 fictional binary-class records, each with an original prediction and zero or more synthetic review receipts. The expected eligible label and untouched prediction are specified in a separate labels file before execution. Eight records have eligible final reviews; ten are unconfirmed. Cases include correction, agreement, duplicate retry, legitimate supersession, late arrival, missing review, mismatched prediction or model version, unauthorized reviewer, conflict, withdrawal, missing revision, nonmonotonic order and unrelated receipt. These examples were authored with the code and are not an independent holdout.

- **Overwrite comparator:** deliberately weak last-received export writes the last receipt label to both original and reviewed fields; any receipt counts as review. This demonstrates an invalid metric, not a claim about real products.
- **Separate ledger:** assumes an authoritative original and designated reviewer; accepts in-scope receipts received by the cutoff, matching prediction ID/version, actor and chronological chain. Identical retries deduplicate; missing/conflicting eligible revisions or a final withdrawal leave review unconfirmed. Predictions never change. The labels file is used only for evaluation.
- Accuracy denominator is accepted rows only, and review coverage is separately reported. The ledger's 4 of 8 agreements describe these invented records; there is no measured model accuracy.

## Observed results

| Export policy | Accepted reviewed rows | Unsupported reviewed labels | Original prediction intact (of 18) | Apparent correct/accepted |
|---|---:|---:|---:|---:|
| Overwrite | 17 | 12 | 7 | 17/17 (100%, invalid) |
| Separate ledger | 8 | 0 | 18 | 4/8 (50% agreement, synthetic only) |

All eight eligible reviewed labels retained their original prediction with the ledger. Zero deviations from the predefined expected fields. The baseline's unsupported labels include mismatched or premature review and incorrect final label; it does not distinguish unknown from reviewed. Example CA01: the fictional prediction is class-a; the eligible review is class-b. The overwrite reports class-b as both prediction and review. A correct evaluation needs both records.

## Reproduce

From the lab root, Python 3.12.16 standard library:

```sh
python -m unittest discover -s tests -v
python -m evals.correction_audit > /tmp/correction-audit.json
cmp /tmp/correction-audit.json reports/correction-audit-2026-12-29.json
```

Observed 49/49 combined tests passed (39 existing plus 10 new; merged base b97d6f28f1ddf8b3f9fb858eea9965ea278d64f3). The new experiment exited zero, and repeat output matched byte-for-byte. See the machine-readable result, inputs, separate labels and tests in this branch.

## Limitations and decision

The receipt schema and authoritative IDs are assumed; the gate does not cryptographically authenticate the store, determine whether a reviewer was independent or correct, handle every malformed schema, or ensure append-only storage in production. Conflicting invalid/out-of-scope receipts are ignored; a genuine conflict outside the cutoff is not visible yet. Coverage and review agreement are not species prevalence or ecological outcomes. No production model, privacy, latency, cost or independent scientific validation measured. A human-reviewed label can still be wrong.

**Next decision:** review the immutable prediction and review-event contract; independently label a blinded new set before testing against a real export. Do not deploy the toy evaluator. Test inter-reviewer disagreement, revocation and authenticated storage next.

## Personal exercise (20 minutes)

Before executing, copy CA01 and create two new fictional cases: (1) valid correction changes class-a to class-b; (2) same correction received after cutoff. Predict eligibility, original, and reviewed fields for both policies, then run and record results. Specify which denominator is legitimate and why excluding an unreviewed observation is not proof of model correctness. Evidence: two personally produced cases, 12 predicted fields, actual output (or explicitly labeled manual trace), and a revised interpretation. Do not put private practice notes in GitHub.

**Attribution:** AI-assisted fixtures, expected labels, implementation, automated execution and report. No independent human review, model inference or exercise completion claimed.
