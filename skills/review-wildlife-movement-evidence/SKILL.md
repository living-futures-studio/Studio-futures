---
name: review-wildlife-movement-evidence
description: Evaluate wildlife movement inference from GPS telemetry, cameras or simulated paths. Use to review missing observations, interpolation, sensor fusion, uncertainty, or proposed tracking and conservation AI evaluations.
---

# Review wildlife movement evidence

Distinguish observed points from reconstructed paths and inferred behavior. Do not expose sensitive animal locations or infer individual paths without permission.

1. Establish species, study question, time interval, spatial and temporal precision, observation process, intended decision, and legal/data-owner access constraints.
2. Inventory sensor observations and missingness. Distinguish measured observations from simulated data; record error, bias, coverage and dependence between sensor sources. Never treat interpolation as a measured trail.
3. Compare a transparent baseline to more complex methods. Use comparable held-out observations or authorized independent ground truth. Exclude input observations from scoring; avoid individual, time or site leakage. Match test design to deployment conditions.
4. Report metrics with units and aggregation, uncertainty, sensitivity to missingness and measurement errors, and limitations. When evaluating sensor fusion, distinguish benefit from additional data from benefit from a different algorithm. Synthetic results cannot establish real-world field performance.
5. Review wildlife safety, geoprivacy, data rights, habitat and access biases. Avoid revealing coordinates, timestamps or inferred sites for sensitive animals; generalize outputs or abstain as appropriate.
6. Deliver a table of observed evidence, reconstruction assumptions, outcome and uncertainty. End with a bounded conclusion, a decision that cannot yet be supported, and an evaluation plan or independent specialist review.

Example: a synthetic GPS-only path versus a noisy simulated camera-fusion path can demonstrate how observation intervals affect reconstruction error. It cannot validate behavior identification, predict a wolf's actual journey, or prescribe intervention.

Source context: [Movement behavior methods](https://doi.org/10.1111/1365-2656.12379), [ctmm](https://cran.r-project.org/package=ctmm), [MoveApps](https://www.moveapps.org/), [Between the Points](../../projects/between-the-points/README.md).
