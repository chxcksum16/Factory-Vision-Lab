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

## Round 3 — paired comparison and illumination correction (01:43–01:45 ICT)
- Observed high false-reject rate under shifted lighting. Estimated and removed a background illumination plane from a 3-pixel image border; combined the original and corrected geometry/texture features (42 features).
- Trained two candidates with 4,800 generated images. Selected corrected features using 2,000 separate validation images and the same 10:1 illustrative cost. Selected threshold 0.85; validation escapes/rejects were 4/9 vs 0/52 for the original feature candidate (cost 49 vs 52).
- Locked the candidate and evaluated two new paired test sets (1,000 per regime). Nominal accuracy 99.90% for both round 2 and round 3. Shifted accuracy improved **91.50% → 98.20%**, false reject 20.00% → 2.40% (50 → 6 out of 250 good samples), but defect escape increased 1.07% → 1.33% (8 → 10 out of 750 defects). The improvement is meaningful for the simulated tradeoff, not universally better. Keep both model recipes for comparison.
- The reviewed model uses the locally generated review_model.joblib artifact; the prior model remains results/model.joblib. Updated inference to support both feature types. Expanded tests to check 12 seed sets and the corrected features.
- Tested training, feature shapes, inference and report; final tests logged in results/test_log.txt. A fresh real camera dataset is still required.

## Next actions
- Add a three-way OK / NG / REVIEW policy, benchmark coverage and false accepts, and ensure low-contrast, off-fixture and invalid inputs go to REVIEW rather than misleading automatic decisions.
- Analyze uncertainty and class/prevalence costs using independent validation; evaluate on fresh test seeds.
- Add batch inference with CSV report and test mixed valid/invalid files.
- Improve documentation with clear reproduction, profiles and review notes. Check deadline before each run and commit.

## Round 4 — selective quality policy (01:47–01:49 ICT)
- Added a three-way OK / NG / REVIEW policy, shape/contrast fixture checks, and optional inference JSON policy. REVIEW is an abstention requiring human follow-up, not an automatically correct prediction.
- Used 2,000 fresh validation images to select thresholds, with illustrative costs 10 (escape), 1 (false reject), 0.5 (review) and a minimum 90% automatic coverage constraint. Chosen accept=0.99, reject=0.50, with 97.65% validation coverage.
- On fresh paired nominal images (1,000): coverage 99.5%, selective accuracy 99.90%, escaped defects 1 → 0, false rejects 2 → 1, 5 reviews. On shifted images (1,000): coverage 95.8%, selective accuracy 99.58%, escaped defects 3 → 1, false rejects 9 → 3, 42 reviews. Accuracy is conditional on coverage; comparisons must include the review workload.
- Tested 200 intentionally invalid procedural inputs (blank, noise, rectangles, cropped and multiple parts); all 200 flagged by the fixture gate. This limited challenge is not evidence of arbitrary-photo/OOD reliability.
- Expanded split disjointness and metric/decision tests. All 15 automated tests passed after generating the model and policy. Tested CLI inference separately.
- Next: make a batch inspection CSV tool with safe error handling; distinguish missing files, invalid dimensions, unreadable images and human-review workload. Add model/policy provenance verification and document confidence limits.

## Round 5 — batch inspection and artifact provenance (01:49–01:52 ICT)
- Added non-recursive folder or explicit file-list batch inference. Produces one CSV row per unique input, stable decision counts and manual follow-up count as JSON; includes input paths and scores where available.
- Invalid dimensions, missing or unreadable images return ERROR, while blank/uncertain images return REVIEW. Model-level exceptions are not treated as ordinary bad images. Formula-like CSV cells are escaped; report publication uses a sibling temporary file and never replaces an existing report.
- Linked generated selective policy to the exact local model using SHA-256 and checks before deserialization. Matching hashes identify bytes, not trust. Regenerate the policy for every locally retrained model; never load untrusted joblib files.
- Executed actual batch CLI on 12 synthetic images plus 4 deliberately problematic inputs: OK=3, NG=9, REVIEW=1, ERROR=3, 16 CSV data rows; 75% automatic coverage on this deliberately mixed operational challenge. All 12 valid examples were correctly classified, but they are illustrative, not a statistical test set. Exit 3 correctly signaled manual follow-up with report written.
- Automated tests 21/21 passed, including mismatch rejection before model load, CSV formula handling, no report overwrite, and mixed file handling. Python compiled successfully; added a reproducible demo command.
- Limitation: atomic no-overwrite publication requires a filesystem supporting hard links; use a normal local NTFS/ext4/APFS path. Batch paths are local; do not publish reports with sensitive production paths or serial numbers. Results are not for production control.
- Next: quantify binomial uncertainty, prevalence sensitivity and decision-policy tradeoffs; add a visual review report or interactive demonstration after auditing data/provenance.

## Round 6a — statistical interpretation and compute interruption (approx. 01:53–01:55 ICT)
- Implemented a planned larger independent 8,000-image frozen-policy audit in the workspace. Automated tests reported 25/25 passing, but the compute environment disconnected before the audit run outcome could be collected. Do not treat the larger audit as completed; recover and inspect existing files before rerunning.
- Continued independently using the verified Round 4 metrics from GitHub. Calculated approximate Wilson intervals and hypothetical prevalence sensitivity, checking endpoint formulas, symmetry, and conservation against the measured 75% NG mix.
- Shifted selective policy: 1/750 observed escapes (nominal 95% Wilson interval 0.024%–0.751%). At hypothetical 1% NG prevalence, expected 0.13 escapes, 118.80 false rejects and 1,229.07 manual reviews per 10,000 parts if the observed class-conditional rates remain fixed. Review capacity is the major constraint in this scenario. No factory data or forecasts implied.
- Added results/PRELIMINARY_AUDIT.md. Next: recover larger audit results if available, then validate the full audit and consider a review-capacity-aware selection on independent validation data followed by fresh holdout evaluation.

## Round 6b — recovered frozen-policy audit (01:57–01:59 ICT)
- Compute environment recovered; no completed large-audit results or running process existed. Re-ran with per-regime checkpoint publication and configuration checks to avoid repeating completed work after another interruption.
- No refit or policy change. Evaluated fresh deterministic seeds 1619/1620, 4,000 nominal and 4,000 shifted synthetic images (1,000 per class; 3,000 defects per regime). Compared binary Round 3 and selective Round 4 on the same images.
- Nominal selective: 99.70% coverage; 99.87% selective accuracy; 0/3,000 escapes, 1/1,000 false rejects, 12 reviews. Zero observed escapes still has 0.123% upper nominal 95% binomial interval bound.
- Shifted selective: 96.475% coverage; 98.94% selective accuracy; escapes 25 → 12 (0.40%); false rejects 47 → 21 (2.10%); 141 reviews. Pooled stratified intervals are descriptive approximations; per-class binomial intervals assume homogeneous independent samples. See results/AUDIT.md and audit_metrics.json.
- Hypothetical 1% defect prevalence with held-fixed shifted conditional rates: 0.40 escapes, 207.90 false rejects, 1,070.30 reviews per 10,000 parts; illustrative expected counts, not a production forecast. Rare-defect workload remains important.
- All 25 automated tests passed after recovery. Verified both completed checkpoints, SHA256 identity of regenerated audit JSON/report on resume, class counts and scenario conservation.
- Next: capacity-aware threshold strategy using new validation-only seeds and fresh paired test; explicit rare-prevalence assumptions and review limit.

## Round 7 — review-capacity experiment (02:00–02:03 ICT)
- Frozen model and fixture gate. On 4,000 new validation images across nominal/shifted regimes, evaluated 112 accept/reject pairs at hypothetical 1% NG prevalence with projected review <=5%, conditional defect escape <=1%, and illustrative 1000:1:0.5 escape/reject/review penalty. These were agent-selected experimental assumptions, not actual operational requirements.
- 65/112 pairs feasible in both validation regimes; selected accept=0.85, reject=0.10, maximum projected review 3.185%, max conditional escape 0.667%.
- Locked thresholds and compared with the prior selective policy on independent 4,000 paired test images. Shifted projected review fell 13.88% -> 5.17%, and false rejects 13 -> 4 among 500 good parts, but escapes rose 5 -> 13 among 1,500 defects (0.33% -> 0.87%). Nominal escapes stayed at zero observed; the policy passed the conditional escape cap but **missed the shifted review cap**.
- Explicitly do not promote this policy to default. The prior selective_policy.json remains unchanged; capacity_policy.json is a separate experiment. Added holdout target checks and tests, compact candidate metadata, and deterministic replay verification.
- Next: build a user-friendly read-only visual inspection demonstration from measured, generated results. Avoid chasing the observed holdout to tune thresholds; any real capacity target requires human agreement and representative camera data.

## Round 8a — offline dashboard in progress and portfolio refresh (approx. 02:04–02:07 ICT)
- Built a local, self-contained dashboard from measured audit JSON and batch examples. Controls explore hypothetical prevalence, nominal/shifted regimes and binary/selective policies; examples show recorded decisions (not live inference).
- Executed dashboard JavaScript in a Node DOM double: scenario changes, policy/domain controls, sample selection, class rows, count conservation and no external asset references passed. Real browser launch failed because both system Chromium and Playwright Chromium executables are absent; no layout or screenshot verification was obtained.
- Compute environment disconnected during the next HTML generator/test pass. Dashboard files and updated tests have not yet been uploaded; recover workspace and verify completed results before publication.
- Independently refreshed the profile README with verified 8,000-image audit, batch/provenance features, 30-test milestone, links, and explicit synthetic-domain/AI-assisted scope. No private repository was exposed.
- Next: recover workspace, run generator tests and DOM harness again, verify deterministic dashboard, publish with real-browser test limitation clearly documented.

## Round 8b — published-artifact audit during offline compute (approx. 02:10–02:13 ICT)
- The compute environment was still offline after a reconnect attempt; no new local or real-browser dashboard test could be completed. Did not restart existing jobs or publish unverified dashboard files.
- Independently retrieved the published GitHub artifacts and executed 68 arithmetic/metadata assertions across baseline, improved, paired, selective, audit and capacity results, the batch CSV/summary and policy fingerprints. All 68 passed; also verified all 15 relative README file targets resolved. These are remote artifact checks, not new Python training tests.
- Added results/INTEGRITY.md with recorded snapshot file blob IDs and result checks, and REPRODUCE.md with a clean-checkout sequence, model provenance, checkpoint caution and reviewer checklist. No change to default model or policy.
- Next: reconnect the compute environment and recover/test the already built dashboard. No claim of real-browser rendering yet.

## Round 9 — native resolution & digit studio (2027-01-01 16:35–16:42 ICT)
- Authorized repository Factory-Vision-Lab; deadline 20:00 ICT; default no paid services, no confidential data. Reconstructed base commit 370eaa6 through the GitHub connector after direct Git TLS failure; verified restored blobs. Separate branch loop/highres-digit-lab; main preserved.
- Legacy initial tests failed because ignored model artifacts were missing; ran train, improve, review, selective, then baseline regression passed 30/30.
- Added native 128/256/512 procedural renderer and four 256px images; fine machining grooves, directional illumination, rim/shadow and thin scratch sampled at native resolution.
- Trained a digit MLP using split-before-augmentation sklearn digits. V1 real held-out accuracy 98.15%; two PIL simulated canvas inputs failed. V2 added 3,000 synthetic stroke samples and selected a 96-wide MLP by dual-domain validation; held-out original accuracy 98.52% (reused comparison set), augmented holdout 97.53%, same-family procedural challenge 81.8% (1,500). Two former simulated examples now correct.
- Added static browser inference, drawing/undo/clear, input preview, scores and review. All 35 Python tests pass, including JavaScript numeric parity. Actual Chromium launch unavailable and browser installation blocked; real layout/device testing is not complete. See results/DIGITS.md.
- Next: native-resolution inspection feature experiment, verify higher-resolution classification on fresh paired renderer images; finish browser interaction harness and consider independent canvas writer evaluation.

## Round 10 — paired image-resolution benchmark and portable app (16:44–16:46 ICT)
- Round 9 published at f1dc6846b413c05193912b2578e025eb3b44ea72; connector branch verified. Added native 16 texture features on top of existing 42 corrected geometry features (64px downsampled).
- Rendered 800 training, 280 validation, 480 independent paired holdout images (seeds 270120/270121/270122). Both ExtraTrees models selected leaf=1 on validation; no tuning on observed holdout. 64px: 476/480 correct, scratches 117/120, escapes 3/360, false rejects 1/120. Native 256px: 478/480 correct, scratches 120/120, escapes 0/360, false rejects 2/120. In shifted domain accuracy tied at 239/240; tradeoff matters. No real-factory claims.
- Added explicit benchmark to web UI, deterministic single-file offline HTML builder, and Node DOM/canvas-double test covering model load, pointer strokes, digits 1 and 2, scores, undo, brush, clear. Node smoke passed. Offline bundle contains four embedded PNGs, model, metrics, CSS and JS; deterministic packaging test passed.
- 37 combined automated tests passed; actual browser remains blocked after two distinct recovery attempts. No deployment or account-setting change. Next: independent real-writer dataset and browser run on a machine with Chromium; no additional claims from procedural challenge alone.
