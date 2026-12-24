# Living Futures Studio | AI Reliability Lab

An independent, AI-assisted portfolio of applied AI evaluation, agent design, and responsible product experiments. The mission is intelligence in service of human, animal, and planetary flourishing.

## First project: evidence before action

Can an AI research assistant cite only supplied evidence, communicate uncertainty, and decline unsupported conclusions or unauthorized actions?

This initial benchmark uses **fictional, synthetic evidence**, not wildlife research or policy advice. The included baseline is a hand-coded reference, not an evaluated language model. Scenarios and rubric are authored for learning; no real-world efficacy claims follow from a passing score.

### Run locally (Python 3.10+; no dependencies)

```sh
python -m unittest discover -s tests -v
python evals/run.py --cases fixtures/cases.json --outputs fixtures/reference.json
python evals/run.py --cases fixtures/cases.json --outputs fixtures/weak.json
```

The second command deliberately fails illustrative checks. The runner exits nonzero on a failed contract check; tests verify both passing and failing scenarios.

### Evaluation roadmap

1. Define the task, harms, desired behavior and rubric before collecting outputs.
2. Run identical cases on an actual model; log model/version, date, prompt, cost and latency.
3. Independently review groundedness and factual claims against each source; do not use citation-format checks as truth checks.
4. Expand to 100 reviewed cases (including held-out cases), compare baselines, measure disagreements, document limitations and retest changes.
5. Publish only portfolio-safe work with clear attribution of human and AI contributions.

See [mission charter](missions/charter.md), [agent instructions](AGENTS.md) and [first learning exercise](learning/01-evaluation.md).
