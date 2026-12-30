# Reproduction and review guide

## What the repository contains

Source code, synthetic example images, measured JSON/CSV/Markdown reports and recorded tests. It intentionally does not contain trained joblib model files or production data. The previous test log is evidence of a recorded run, not a promise about a new environment.

## Clean local run

Use a new checkout or a separate working directory to preserve the published reference results. The training stages intentionally generate local artifacts and reports, and may overwrite their corresponding generated outputs. Do not run them on a folder containing irreplaceable reports.

```bash
git clone https://github.com/chxcksum16/Factory-Vision-Lab.git
cd Factory-Vision-Lab
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m factoryvision.train
python -m factoryvision.improve
python -m factoryvision.review
python -m factoryvision.selective
python -m factoryvision.audit
python -m factoryvision.capacity
python -m factoryvision.report
python -m unittest discover -s tests -v
```

The CPU-only training and large evaluation stages can take several minutes. Package installation needs network access; the synthetic generators do not need external datasets.

The run generates a local model and a policy with the exact model fingerprint. Do not copy the old published policy over a newly generated one. The audit can resume from its local checkpoint only when the recorded model, policy and configuration match. For a fresh experiment with changed model configuration, use a fresh working copy; do not blindly remove a checkpoint that belongs to another experiment.

## Inference and batch reporting

```bash
python -m factoryvision.predict examples/ok_1.png --model results/review_model.joblib --policy results/selective_policy.json
python -m factoryvision.batch examples --output results/my_first_inspection.csv
```

Use a unique CSV output filename; existing reports are protected. A batch run returning exit code 3 means the report was created and some rows need human follow-up. Exit code 2 means an argument/configuration problem. The experimental capacity policy is not the default; it missed the held-out review cap.

## Reviewer checklist

- [ ] Check whether the generated model and policy fingerprints match.
- [ ] Check that automated tests were actually executed and whether anything was skipped.
- [ ] Compare confusion matrices, selective coverage, escapes, false rejects and review workload together.
- [ ] Check that candidate selection used only validation sets; never tune repeatedly on already reported test seeds.
- [ ] Treat confidence intervals and prevalence scenarios as synthetic-domain analysis only.
- [ ] Do not publish production photos, serial numbers or confidential reports.
- [ ] Require a representative independently labeled camera dataset before any real deployment.

See [the published-artifact integrity audit](results/INTEGRITY.md) for a separate numerical consistency check. It is not a model retraining result.
