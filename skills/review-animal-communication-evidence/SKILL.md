---
name: review-animal-communication-evidence
description: Review animal vocalization or bioacoustic AI claims, assess evidence and decide when a model should abstain. Use for research summaries, annotation or classification plans, and communication or welfare interpretation.
---

# Review animal communication evidence

Separate the recorded signal, measured features, inferred context, and claims about subjective experience. Never equate classification with translation or a direct measurement of an animal's feelings.

1. Define the species, question, observable outcome, decision owner and intended use. Ask for missing recording provenance and context rather than estimating it.
2. Verify primary sources, methods, dataset rights, species, recording context, and manipulated versus original recordings. Link citations; distinguish unavailable sources from negative evidence.
3. Record the ground-truth label construction and uncertainty. Inspect sampling, class balance, overlap, recording-device artifacts, individual and site leakage, and the training/test split. Where relevant, separate individuals, sites and sessions between training and evaluation.
4. Require an appropriate baseline, held-out evaluation, per-class error, uncertainty calibration and an abstention policy justified by the application. Do not state confidence percentages without a calibrated model. A low distance is not automatically a probability.
5. Compare alternative interpretations and non-acoustic evidence; identify what observation, control or independent expert review would discriminate between them. Do not recommend playing calls near wildlife or field interventions merely to test an idea.
6. Deliver an evidence table with claim, direct observation, source, limitations, and confidence stated qualitatively unless measured. End with **supported / uncertain / abstain**, the rationale, and the safest next evidence-gathering step.

Example: if a nearest-neighbor model confuses two reference recordings in one selected teaching case, label it as an illustration of forced-choice error, not an accuracy benchmark or evidence of the animal's emotional state.

Source context: [King et al. (2010), PLOS ONE](https://doi.org/10.1371/journal.pone.0010346); [Knowing When to Stop](../../projects/knowing-when-to-stop/README.md). This workflow is exploratory, not validated clinical, veterinary, or field guidance.
