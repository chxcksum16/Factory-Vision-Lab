# Vision Studio — portable release

Download [dist/vision_studio.html](dist/vision_studio.html) and open it directly in a desktop browser. The file includes the numeric MLP weights, measured model metrics, four 256×256 synthetic sample images, CSS and app JavaScript. No model service or Python required.

Rebuild: `python -m factoryvision.offline --output dist/vision_studio.html`

To evaluate optional feedback, open the feedback details, choose the correct drawn digit, record, and deliberately export JSON. No drawing is transmitted, and samples are kept in the tab's memory only. Up to 500 samples per tab. Discard any time.

```bash
python -m factoryvision.feedback digit-feedback.json
```

Evaluation recomputes scores from the current model, deduplicates pixel arrays, validates labels/pixels and reports per-digit and per-session metrics. Use independent consenting writers; these convenience-sampled sessions are not representative by default. No retraining is performed. Do not use the same samples for training and testing.

Verification: 38 Python tests, Python/JS numeric parity, online and offline Node DOM/canvas-double interaction tests and deterministic portable HTML rebuild passed. Actual real-browser launch was unavailable in the development environment. No user handwriting has been collected or evaluated. No claim of real-world production accuracy.
