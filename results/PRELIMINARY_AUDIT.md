# Preliminary statistical interpretation

This analysis uses only the already uploaded and verified Round 4 held-out counts. It does not retrain the model or add a new test set. The larger independent audit was initially interrupted by loss of the compute environment. It was subsequently recovered and completed; see the [larger audit](AUDIT.md). This preliminary analysis remains a historical interpretation of the earlier smaller test.

## Approximate uncertainty intervals

Individual nominal 95% Wilson intervals, using the stated denominators (750 defective and 250 good synthetic images per regime). These are approximate marginal intervals; the pooled defect classes were stratified and results do not imply real-world coverage or a production guarantee.

| Domain | Policy | Escapes / defective (95% interval) | False rejects / good (95% interval) | Reviews / all (95% interval) |
|---|---|---|---|---|
| Nominal | round3 | 1/750 (0.133%; 0.024%–0.751%) | 2/250 (0.800%; 0.220%–2.869%) | 0/1000 (0.000%; 0.000%–0.383%) |
| Nominal | round4 | 0/750 (0.000%; 0.000%–0.510%) | 1/250 (0.400%; 0.071%–2.231%) | 5/1000 (0.500%; 0.214%–1.165%) |
| Shifted | round3 | 3/750 (0.400%; 0.136%–1.169%) | 9/250 (3.600%; 1.905%–6.699%) | 0/1000 (0.000%; 0.000%–0.383%) |
| Shifted | round4 | 1/750 (0.133%; 0.024%–0.751%) | 3/250 (1.200%; 0.409%–3.468%) | 42/1000 (4.200%; 3.122%–5.628%) |

Zero observed escapes is not proof of zero risk. In particular, 0/750 nominal selective escapes still has a positive upper interval bound.

## Hypothetical prevalence sensitivity

Using the shifted Round 4 conditional rates and assuming the same equal defect-subtype mixture, here are expected (fractional) counts per 10,000 images. These are not observed factory data or forecasts. The manual review outcome is not modeled.

| Defect prevalence | Escaped defects | False rejects | Manual reviews | Automatic decisions | Defects among automatically accepted |
|---:|---:|---:|---:|---:|---:|
| 0.1% | 0.01 | 119.88 | 1238.91 | 8761.09 | 0.000% |
| 1.0% | 0.13 | 118.80 | 1229.07 | 8770.93 | 0.002% |
| 5.0% | 0.67 | 114.00 | 1185.33 | 8814.67 | 0.008% |
| 10.0% | 1.33 | 108.00 | 1130.67 | 8869.33 | 0.017% |
| 25.0% | 3.33 | 90.00 | 966.67 | 9033.33 | 0.051% |
| 75.0% | 10.00 | 30.00 | 420.00 | 9580.00 | 0.461% |

### Method

- Wilson interval for proportion p=k/n uses z=1.95996398454, center (p+z²/2n)/(1+z²/n) and half-width z√(p(1−p)/n+z²/4n²)/(1+z²/n).
- Expected escaped defects = N × prevalence × observed conditional escape rate.
- Expected false rejects = N × (1−prevalence) × observed conditional false-reject rate.
- Expected review = N × [prevalence × defect review rate + (1−prevalence) × good review rate].
- Verified calculations against endpoint formulas, symmetry and recovery of measured counts at 75% defect prevalence.

Source: [selective metrics](selective_metrics.json). Real production data, representative defect sampling and review capacity are needed before deployment.
