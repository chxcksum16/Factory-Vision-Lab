# Capacity-constrained policy experiment

The model and fixture gate were frozen. A separate two-regime validation set selected thresholds under an illustrative 1% defect prevalence, 5% projected manual-review cap and 1% conditional defect-escape cap in both regimes. Illustrative cost weights were 1000:1:0.5; the constraints are not factory acceptance criteria.

Selected accept=0.85, reject=0.1; 65/112 candidates feasible. New independent test images were evaluated after locking this choice.

| Domain | Policy | Coverage on balanced test | Conditional escape | Projected review at 1% NG | Expected escapes / 10k | Expected false rejects / 10k |
|---|---|---:|---:|---:|---:|---:|
| capacity_test | prior | 99.75% | 0.00% | 0.40% | 0.00 | 19.80 |
| capacity_test | capacity | 99.70% | 0.00% | 0.20% | 0.00 | 0.00 |
| capacity_shift | prior | 95.15% | 0.33% | 13.88% | 0.33 | 257.40 |
| capacity_shift | capacity | 97.00% | 0.87% | 5.17% | 0.87 | 79.20 |

**Holdout target not met:** capacity_shift. The experimental policy is not promoted to the default.

Validation constraints may fail on holdout data. Review outcomes are not modeled; lowering manual workload can increase automatic errors. Keep the prior policy available and require human approval and representative data for any real deployment.
