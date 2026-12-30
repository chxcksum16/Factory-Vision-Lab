# Frozen-policy audit

Fresh synthetic test seeds; no thresholds or model parameters were changed. The nominal 95% binomial intervals are per sample, not simultaneous confidence intervals or real-world guarantees. Pooled stratified results are descriptive approximations.

| Domain | Policy | Coverage | Selective accuracy | Defect escapes (95% CI) | False rejects (95% CI) |
|---|---|---:|---:|---:|---:|
| audit_nominal | binary | 100.00% | 99.78% | 1/3000 (0.033%; 0.001%–0.186%) | 2/1000 (0.200%; 0.024%–0.721%) |
| audit_nominal | selective | 99.70% | 99.87% | 0/3000 (0.000%; 0.000%–0.123%) | 1/1000 (0.100%; 0.003%–0.556%) |
| audit_shift | binary | 100.00% | 98.00% | 25/3000 (0.833%; 0.540%–1.228%) | 47/1000 (4.700%; 3.474%–6.201%) |
| audit_shift | selective | 96.47% | 98.94% | 12/3000 (0.400%; 0.207%–0.698%) | 21/1000 (2.100%; 1.305%–3.192%) |

## Hypothetical production prevalence — shifted audit, selective policy

Expected counts per 10,000 images, conditional rates and equal defect subtype mix held fixed. These are illustrative projections, not observed factory data.

| NG prevalence | Escaped defects | False rejects | Manual reviews | Fraction of accepted parts defective |
|---:|---:|---:|---:|---:|
| 0.1% | 0.04 | 209.79 | 1079.03 | 0.0005% |
| 1.0% | 0.40 | 207.90 | 1070.30 | 0.0046% |
| 5.0% | 2.00 | 199.50 | 1031.50 | 0.0242% |
| 10.0% | 4.00 | 189.00 | 983.00 | 0.0510% |
| 25.0% | 10.00 | 157.50 | 837.50 | 0.1528% |
| 75.0% | 30.00 | 52.50 | 352.50 | 1.3590% |

## Limitations

- Independent procedural seed splits; no new fitting or threshold selection.
- Two-sided Clopper-Pearson 95% intervals are exact under an identical independent binomial model. Per-class intervals use homogeneous synthetic labels; pooled stratified intervals are descriptive approximations, not exact coverage guarantees.
- Prevalence scenarios hold estimated class-conditional rates and equal defect subtype proportions fixed.
- Expected counts may be fractional and are not forecasts or guarantees. Synthetic-domain results only.
- Unknown real defect mixture, lighting and camera changes can invalidate the conditional-rate assumptions. REVIEW outcomes require people; their eventual decisions are not modeled.
- The 10:1:0.5 cost weights are illustrative only. No deployment or purchasing decision should be based on them.
