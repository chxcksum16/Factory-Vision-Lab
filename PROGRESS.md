# Autonomous development log

Deadline: 2026-12-31 06:00 Asia/Bangkok. No paid services, confidential data or modifications to existing private repositories. Work is AI-assisted and the user remains the reviewer.

## Round 0 — portfolio audit and scope (01:36–01:38 ICT)
- Existing Titanic and Image Classification repositories were private; left their visibility, files and history untouched.
- Created public profile README repository and a new original portfolio repository. Profile describes learning interests, not unverified work credentials.
- Chose engineering visual inspection of a fictional washer because it connects computer vision and manufacturing quality. Synthetic data only.

## Round 1 — baseline, model comparison and verification (01:39 ICT)
- Built independent deterministic splits (2,000 training; 720 validation; 720 nominal and 720 shifted test). Compared a raw-pixel logistic baseline, geometry random forest and extra trees.
- Selected geometry random forest from validation results; threshold 0.60 from illustrative 10:1 escape/reject penalty.
- Nominal: 99.86% accuracy, zero observed escapes; shifted: 87.50% accuracy, 2.59% escape, 17.78% false reject. The shifted result exposed robustness issues.
- Added tests for split disjointness, label balance, feature shape, decision policy and invalid input. Initial integration test was skipped while training was running; reran after artifact existed.

## Round 2 — robustness and re-evaluation (01:40–01:42 ICT)
- Added nuisance-augmented training and independent shifted validation. Compared random forest, extra trees and histogram gradient boosting, selecting on worst-domain validation macro F1, not final test.
- Selected augmented gradient boosting; OK threshold 0.975. Evaluated fresh independent seeds (1,000 nominal and 1,000 shifted).
- Nominal: 99.30% accuracy, 0/750 escapes, 5/250 false rejects.
- Shifted: 92.20% accuracy, 7/750 escapes, 53/250 false rejects. Better shifted accuracy/escape rate than baseline on a different split; false rejects worsened. Cross-round comparison is not paired and not proof of superiority in a real factory.
- Built inference CLI, example predictions, visual report and regression tests. Model scores are not calibrated. Blank inputs explicitly return REVIEW.
- Tested Python compilation, training, prediction, report generation and 10 unittest cases; see results/test_log.txt.

## Open issues / next iteration
- Improve geometric segmentation under low contrast, evaluate added features and threshold selection on separate validation.
- Quantify the cost/reject trade-off, uncertainty intervals and production prevalence sensitivity.
- Add an interactive or batch inference report after validating input handling.
- Do not tune to previously reported test sets; reserve new seed(s) for any final evaluation.
