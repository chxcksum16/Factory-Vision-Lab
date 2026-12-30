# Evaluation report

Policy results on disjoint procedural splits. The second round uses new test seeds; comparisons are indicative, not paired.

| Model round | Split | N | Accuracy | Defect escape | False reject |
|---|---|---:|---:|---:|---:|
| Baseline | test | 720 | 99.86% | 0.00% | 0.56% |
| Baseline | shift | 720 | 87.50% | 2.59% | 17.78% |
| Augmented | final_test | 1000 | 99.30% | 0.00% | 2.00% |
| Augmented | final_shift | 1000 | 92.20% | 0.93% | 21.20% |

Selected model: `augmented_gradient_boosting`. OK threshold: 0.975.

![Confusion matrices](confusion_matrices.png)

All images are procedural; real photos, production rates and safety requirements have not been evaluated.
