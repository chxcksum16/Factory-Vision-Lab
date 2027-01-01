# High-resolution inspection extension

2027-01-01: separated the previously combined prototype into a dedicated industrial inspection extension. The original 64px OK/NG workflow, policy, model recipes, historical results and test files are preserved unchanged.

- Native 128/256/512px rendering, synthetic fine machining and scratch detail.
- Independent paired validation experiment, 800 training / 280 validation / 480 test samples; on test, 64px model 476/480 correct and 256px 478/480 correct. Scratches 117/120 vs 120/120; escapes 3 vs 0; false rejects 1 vs 2. No production qualification.
- Inspection-only gallery, four locally generated 256px assets and benchmark table. No live inference in gallery.
- The handwritten digit app, model, training/feedback, and its portable distribution have been removed from the current inspection branch tree. Existing history is retained.
- Regression: 30 original tests passed with previously regenerated local artifacts; five added high-resolution/gallery tests passed. Real browser rendering was not verified.
