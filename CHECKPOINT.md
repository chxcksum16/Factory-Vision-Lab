schema_version: 1
repository: chxcksum16/Factory-Vision-Lab
branch: loop/highres-digit-lab
status: ready
base_head: 370eaa6f151178f46213aed6393f34638b4a3566
last_verified_parent: b3e12adc0b3a4cc6ee93c33ec158b142191d28ae
completed_stages: [legacy_regression, native_renderer, paired_highres_eval, inspection_gallery, separated_project_tree]
reproduce_commands:
  - python -m factoryvision.highres
  - python -m factoryvision.highres_eval
  - python -m unittest discover -s tests -v
artifact_hashes:
  results/highres_metrics.json: a6a1b4e004e8713e3a683767f7e82c54d442bf7f51ed3ad1cd2bfcaee380f90b
verified_tests: [legacy_30_pass, highres_gallery_5_pass]
blocker: real browser rendering not verified; no independent factory images
next_action: human review of inspection-only branch and independent camera evaluation before any production claims
