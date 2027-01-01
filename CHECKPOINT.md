schema_version: 1
repository: chxcksum16/Factory-Vision-Lab
branch: loop/highres-digit-lab
base_head: 370eaa6f151178f46213aed6393f34638b4a3566
updated_at: 2027-01-01T16:41:00+07:00
deadline: 2027-01-01T20:00:00+07:00
status: ready
completed_stages: [legacy_regression, native_renderer, digit_v1, digit_v2, web_inference_numeric_parity]
reproduce_commands:
  - python -m factoryvision.highres
  - python -m factoryvision.digits
  - python -c "import shutil; shutil.copyfile('results/digits_metrics.json','web/metrics.json')"
  - python -m unittest discover -s tests -v
artifact_hashes:
  web/model.json: edfacb27a34e57244c59d3ff91e54396811dc69c7feca5220dc1cebfe14a0f1e
verified_tests: [legacy_30_pass, combined_35_pass, python_js_parity_pass]
blocker: local browser executable unavailable; download blocked
recovery_attempts: 2
next_action: verify remote branch head; run paired native-resolution inspection evaluation and Node interaction harness
