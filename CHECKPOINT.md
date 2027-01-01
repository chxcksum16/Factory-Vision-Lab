schema_version: 1
repository: chxcksum16/Factory-Vision-Lab
branch: loop/highres-digit-lab
last_verified_parent: f1dc6846b413c05193912b2578e025eb3b44ea72
updated_at: 2027-01-01T16:46:40+07:00
deadline: 2027-01-01T20:00:00+07:00
status: ready
completed_stages: [legacy_regression, native_renderer, digit_v1, digit_v2, web_inference_numeric_parity, paired_highres_eval, offline_bundle, dom_canvas_double]
reproduce_commands:
  - python -m factoryvision.highres
  - python -m factoryvision.digits
  - python -c "import shutil; shutil.copyfile('results/digits_metrics.json','web/metrics.json')"
  - python -m factoryvision.highres_eval
  - python -m factoryvision.offline
  - node tools/dom_smoke.cjs
  - python -m unittest discover -s tests -v
artifact_hashes:
  web/model.json: edfacb27a34e57244c59d3ff91e54396811dc69c7feca5220dc1cebfe14a0f1e
  results/highres_metrics.json: a6a1b4e004e8713e3a683767f7e82c54d442bf7f51ed3ad1cd2bfcaee380f90b
verified_tests: [legacy_30_pass, combined_37_pass, python_js_parity_pass, dom_canvas_double_pass, deterministic_offline_bundle_pass]
blocker: actual browser executable unavailable; download blocked
recovery_attempts: 2
next_action: review feature branch, test real browser/device and gather independent consenting handwriting samples for canvas evaluation; do not assert production accuracy.
