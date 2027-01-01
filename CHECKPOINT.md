schema_version: 1
repository: chxcksum16/Factory-Vision-Lab
branch: loop/highres-digit-lab
last_verified_parent: b78ab4be2bb3d748651c888453ea9a426c342141
updated_at: 2027-01-01T16:49:29+07:00
deadline: 2027-01-01T20:00:00+07:00
status: ready
completed_stages: [legacy_regression, native_renderer, digit_v1, digit_v2, paired_highres_eval, offline_bundle, online_offline_dom_double, voluntary_feedback, local_feedback_evaluator]
reproduce_commands:
  - python -m factoryvision.highres
  - python -m factoryvision.digits
  - python -c "import shutil; shutil.copyfile('results/digits_metrics.json','web/metrics.json')"
  - python -m factoryvision.highres_eval
  - python -m factoryvision.offline --output dist/vision_studio.html
  - node tools/dom_smoke.cjs
  - node tools/dom_smoke.cjs --offline
  - python -m unittest discover -s tests -v
artifact_hashes:
  web/model.json: edfacb27a34e57244c59d3ff91e54396811dc69c7feca5220dc1cebfe14a0f1e
  results/highres_metrics.json: a6a1b4e004e8713e3a683767f7e82c54d442bf7f51ed3ad1cd2bfcaee380f90b
  dist/vision_studio.html: 23d2b82713085bac3f4063a766386843fa64f8799b4febfe05935bb35d18f4c5
verified_tests: [legacy_30_pass, combined_38_pass, python_js_parity_pass, online_offline_dom_double_pass, deterministic_offline_bundle_pass, feedback_validation_pass]
blocker: actual browser executable unavailable; download blocked; no independent human handwriting samples
recovery_attempts: 2
next_action: read PROGRESS_2027-01-01.md; verify branch and open review PR; user runs portable demo on real device and optionally exports consenting independent writer samples; evaluate before further training.
