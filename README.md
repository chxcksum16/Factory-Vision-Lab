# Factory Vision Lab

**Engineering portfolio project · Applied machine learning · Visual quality inspection**

A reproducible CPU-only prototype that classifies synthetic grayscale images of a fictional washer component into four categories and converts model scores into an OK/NG quality decision or a human REVIEW request. It illustrates the workflow behind camera-based production inspection without using confidential factory images or data.

> Research and education only. This model is not qualified for real production, safety-critical inspection or automatic machine control.

## Inspection classes

![Procedural component samples](results/sample_grid.png)

- **OK** — centered hole, no scratch.
- **Missing hole** — no central opening.
- **Offset hole** — opening displaced from the center.
- **Scratch** — localized surface defect.

## Pipeline

```mermaid
flowchart LR
    A[Procedural grayscale images] --> B[Geometry and texture features]
    B --> C[Classifier]
    C --> D[Validation-selected OK threshold]
    D --> E[OK / NG / review]
    C --> F[Held-out evaluation]
```

## Reproduce locally

For a clean run, artifact provenance, and review checklist, see [REPRODUCE.md](REPRODUCE.md).

Python 3.11+ recommended; pinned package versions are listed in requirements.txt.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m factoryvision.train
python -m factoryvision.improve
python -m factoryvision.report
python -m factoryvision.review
python -m factoryvision.selective
python -m factoryvision.audit
python -m factoryvision.capacity
python -m unittest discover -s tests -v
python -m factoryvision.predict examples/scratch_1.png --model results/review_model.joblib --policy results/selective_policy.json
python -m factoryvision.batch examples --output results/inspection.csv
```

Train before predicting. Model artifacts are generated locally rather than downloading executable serialized models. The inference command accepts 64×64 inputs; arbitrary photos are intentionally out of scope. Load only trusted locally generated joblib files. The policy records a SHA-256 fingerprint of the exact local model; rerun `factoryvision.selective` after training a new model. A matching hash is not proof that a serialized model is safe.

## Batch inspection

```bash
python -m factoryvision.batch examples --output results/inspection.csv
python -m factoryvision.batch_demo --output results/mixed_demo.csv
```

Pass explicit image files and/or directories (non-recursive). The report includes each file, decision (OK, NG, REVIEW or ERROR), optional subtype, reason and class scores where available. The command prints a JSON count summary and returns code 3 if any row requires manual follow-up, code 0 for all automatic decisions, and code 2 for CLI/configuration errors. Choose a new filename for each run; existing reports are never overwritten. Report publication requires a filesystem supporting hard links.

[Example CSV](results/batch_example.csv) and [summary](results/batch_summary.json): 16 inputs, including 12 synthetic components, a blank image, wrong dimensions, an unreadable file and a missing file. This is a functional example, not a benchmark. Do not publish confidential production inputs or reports.

## Results

### Review-capacity experiment (Round 7)

A separate experimental threshold policy was selected on fresh validation images using an illustrative 1% defect prevalence and 5% projected review cap. On new shifted held-out images, projected review dropped from 13.88% to 5.17%, but conditional defect escape increased from 0.33% to 0.87%. The new policy **missed the 5% held-out review target** and is not the default.

[Capacity experiment report](results/CAPACITY.md) · [Selection and evaluation metrics](results/capacity_metrics.json)

### Larger frozen-policy audit (Round 6)

The frozen binary and selective policies were evaluated on 8,000 new synthetic images. In the shifted regime, selective inspection reduced escapes from 25 to 12 out of 3,000 defects, with 96.475% automatic coverage and 98.94% selective accuracy. At hypothetical 1% NG prevalence, the same conditional rates imply about 1,070 manual reviews per 10,000 parts; the simulation is not a factory forecast.

[Audit report](results/AUDIT.md) · [Machine-readable audit](results/audit_metrics.json)

### Selective inspection (Round 4)

A validation-selected policy can abstain on uncertain or off-fixture inputs rather than forcing a binary decision. On fresh paired synthetic holdouts:

| Domain | Automatic coverage | Accuracy among automatic decisions | Escapes (before → after) | False rejects (before → after) |
|---|---:|---:|---:|---:|
| Nominal | 99.50% | 99.90% | 1 → 0 | 2 → 1 |
| Shifted | 95.80% | 99.58% | 3 → 1 | 9 → 3 |

The remaining 5 nominal and 42 shifted images require human review; abstentions are not counted as correct. All 200 deliberately invalid synthetic examples in a five-category challenge were flagged for review. This does not establish reliable arbitrary-photo detection. See [selective metrics](results/selective_metrics.json) and the [preliminary statistical interpretation](results/PRELIMINARY_AUDIT.md), which explains confidence intervals and hypothetical review workload.

### Prior paired experiment

| Model | Nominal accuracy | Shifted accuracy | Shifted defect escape | Shifted false reject |
|---|---:|---:|---:|---:|
| Round 2 | 99.90% | 91.50% | 1.07% | 20.00% |
| Round 3 (illumination correction) | 99.90% | 98.20% | 1.33% | 2.40% |

Both models were evaluated on the same new synthetic holdouts (1,000 images per regime). The revised model trades a small increase in escapes for fewer false rejects. See [paired metrics](results/review_metrics.json); this is not a deployment recommendation.

See [the evaluation report](results/REPORT.md) for measured results, [original baseline](results/baseline_metrics.json), [final metrics](results/metrics.json) and [development log](PROGRESS.md).

Round 2 confusion matrices:

![Confusion matrices](results/confusion_matrices.png)

### Quality metrics

- **Accuracy**: correct four-class predictions / all images.
- **Defect escape**: actual NG parts incorrectly accepted / actual NG parts.
- **False reject**: actual OK parts incorrectly rejected / actual OK parts.

The illustrative policy assigns ten times the penalty to an escaped defect compared with a false reject, selecting its acceptance threshold on validation data only. It is not an actual production-cost or safety model.

## Repository layout

```
factoryvision/     data, features, training, inference and reports
tests/             automated unit and integration tests
examples/          generated sample components
results/           measured experiment metrics and figures
PROGRESS.md        iteration and review decisions
```

## Limitations

The renderer deliberately simplifies lighting, surface materials and defect types. The data are balanced, labels are known from generation, and shifted examples are still generated by the same procedural system. A real application requires a separate camera dataset, part-level splits, defect-severity definitions, calibration, production-prevalence assessment and human validation of false accepts/rejects. No claims about real industrial accuracy are made.

Development is AI-assisted and documented for human review.

## Vision Studio — high-resolution & handwritten digits

The original 64×64 OK/NG pipeline is unchanged. The new experimental studio adds:

- Native 256×256 grayscale component renders (16× the original pixel count), fine machining marks, rims, shadows and thin scratches; 128 and 512 sizes are also supported.
- A single-digit drawing surface for mouse, stylus and touch. A quantized, trained MLP runs in JavaScript without a server-side model, upload, account or paid API.
- 16×16 normalized input preview, all ten class scores, confidence-based review, undo, clear and adjustable pen width.

Run on a local computer from the repository root:

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory web
# Open http://127.0.0.1:8765
```

The checked-in JSON contains numeric weights only (no executable serialized model).
To reproduce the assets and retrain:

```bash
python -m factoryvision.highres
python -m factoryvision.digits
# Copy results/digits_metrics.json to web/metrics.json
python -c "import shutil; shutil.copyfile('results/digits_metrics.json','web/metrics.json')"
python -m unittest discover -s tests -v
```

See [Digit lab model card](results/DIGITS.md), [metrics](results/digits_metrics.json) and [progress](PROGRESS.md). The four high-resolution sample cards show known procedural labels, **not live inspection predictions**. Increasing rendered resolution does not by itself prove better defect detection. GitHub Pages is not enabled; the app is a local static web application on this branch.

### Native-resolution paired benchmark

On 480 fresh procedural holdout images, comparing retrained 64px and native 256px feature models for the same parts:

| Metric | 64px | Native 256px |
|---|---:|---:|
| Accuracy | 99.17% (476/480) | 99.58% (478/480) |
| Scratch recall | 97.50% (117/120) | 100% (120/120) |
| Defect escapes | 3/360 | 0/360 |
| False rejects | 1/120 | 2/120 |

This is not a comparison to the old historical model; both candidates were retrained on the new renderer. On the shifted subset, total accuracy tied and the native approach exchanged one fewer escape for one extra false reject. This limited synthetic experiment is not proof of production benefit. [Detailed results](results/highres_metrics.json).

```bash
python -m factoryvision.highres_eval
```

### Open without a server

```bash
python -m factoryvision.offline
```

Open the resulting `vision_studio.html` directly in a browser. It embeds the model and all four images, so no local HTTP server is needed. The file is generated locally. Optional browser check: serve the app as above, install Playwright in your local environment, and run `python tools/browser_smoke.py`. A Node DOM/canvas-double smoke test (`node tools/dom_smoke.cjs`) verifies interaction logic but does not verify actual browser rendering.
