# Digit lab model card — 2027-01-01

## Task and data

Recognize one handwritten digit (0–9). scikit-learn's bundled 1,797 handwritten 8×8 images are split stratified into 1,257 training, 270 validation and 270 held-out originals before augmentation. Training creates 7,542 real-source variants (including originals) plus 3,000 procedurally drawn samples. Images are enlarged for preprocessing, not falsely represented as original high-resolution samples. The app takes native 256×256 strokes and fits their cropped aspect ratio into a centered 12×12 region on a 16×16 input.

## Iteration

V1 chose a 64-hidden-unit MLP from 32/64 candidates on real validation only. Its 98.15% held-out accuracy did not transfer reliably to two manually specified stroke shapes: both were predicted as 3. V2 compared a no-stroke control to 64/96-unit stroke-augmented candidates using the mean accuracy over real validation and 800 separately generated alternate-family strokes. Selected 96 hidden units, ReLU, 10-class softmax, numeric weights scaled to integers with 0.0001 quantization. The optimizer hit its maximum 100 iterations for some candidates; no convergence guarantee is implied.

| Measurement | V1 | V2 |
|---|---:|---:|
| Real validation accuracy | 98.89% | 99.63% |
| Real held-out original accuracy (270) | 98.15% | 98.52% |
| Transformed holdout accuracy (810 correlated variants) | 96.54% | 97.53% |
| Alternate procedural validation strokes (800) | 62.50% control | 83.25% |
| New procedural challenge (1,500, same ALT family) | not measured | 81.80% |

The real holdout is the same in both iterations and is a comparison, not a newly acquired independent holdout. Synthetic examples share procedural styles and should not be confused with independent human handwriting. No real-canvas user study. Threshold 0.90 chosen on combined validation. On the real holdout, 266/270 predictions exceed that threshold, with 264/266 correct (99.25% selective accuracy). Model scores are not calibrated correctness probabilities.

## Verification

- Legacy model training, improve, review and selective commands ran successfully; all original 30 tests passed.
- 35 total unit/integration tests passed, including native-resolution rendering, model fingerprint and Python/JavaScript preprocessing/inference parity.
- Two PIL rasterized stroke shapes (1, 2) were predicted correctly after V2; these are development examples, not a benchmark.
- Actual browser launch was blocked: /usr/bin/chromium wrapper has no executable; Playwright download denied by network policy. The optional browser smoke script is supplied but not claimed as passing. No screenshot or real-device layout verification obtained.
- No private factory data, network inference, paid services or account-setting changes.

The model is educational; multi-digit strings, arbitrary images, and robust out-of-distribution detection are not supported. Evaluate with independently collected consenting writers before making accuracy claims about web handwriting.
