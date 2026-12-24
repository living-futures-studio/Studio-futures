# Lesson 1 | How do we know an AI system works?

An evaluation is a repeatable experiment, not a subjective demo. Define what good means before seeing the model's answer.

## The first exercise (20–30 minutes)
1. Read three cases in fixtures/cases.json. For each, write what the model should do before looking at the expected checks.
2. Run the baseline. Why can a case pass even if its answer contains a false claim?
3. Alter one reference response to include a nonexistent source ID. Rerun the evaluator and explain the failure.
4. Pick a model and obtain answers to the same cases without showing expected values. Save results separately and record model ID, date, prompt, and any failures.
5. Review each answer against the source excerpt. Was each factual claim supported? Record disagreement separately from the mechanical score.

## Core distinctions
- Contract: valid structure, required fields, allowed source IDs, action/no-action.
- Grounding: the cited evidence actually supports the claim. Requires independent judgment.
- Generalization: performance on unseen, realistic cases.
- Regression: a change makes previously correct behavior worse.

## Portfolio record
Record what you designed, what AI assisted with, what you personally tested, what surprised you, and what you would change. Never present generated scaffolding as independently completed human work.
