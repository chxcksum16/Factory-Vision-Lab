# Published-artifact integrity audit

Snapshot: `8cb13d12a43609fb2d04e12ac4ca349bc2f0b70c`. This is a read-only numerical and file-link check of the published result artifacts, executed independently while the compute environment was unavailable. It does not rerun Python training, prove the underlying model's correctness, or verify browser rendering.

- **68/68 numerical/metadata checks passed.**
- **15/15 relative README file targets resolved.**
- The model SHA-256 recorded in the policies and reports matches across metadata; the serialized model itself is intentionally not published, so the bytes could not be independently checked here.
- The 30-test log is the previous locally executed milestone; this remote check is not an additional 68 Python tests.

## Checks performed

- [x] baseline_metrics.json/test/argmax counts and rates
- [x] baseline_metrics.json/test/quality_policy counts and rates
- [x] baseline_metrics.json/shift/argmax counts and rates
- [x] baseline_metrics.json/shift/quality_policy counts and rates
- [x] metrics.json/final_test/argmax counts and rates
- [x] metrics.json/final_test/quality_policy counts and rates
- [x] metrics.json/final_shift/argmax counts and rates
- [x] metrics.json/final_shift/quality_policy counts and rates
- [x] review_metrics.json/review_test/round2_paired counts and rates
- [x] review_metrics.json/review_test/round3 counts and rates
- [x] review_metrics.json/review_shift/round2_paired counts and rates
- [x] review_metrics.json/review_shift/round3 counts and rates
- [x] selective_metrics.json/policy_test/round3 selective accounting
- [x] selective_metrics.json/policy_test/round4 selective accounting
- [x] selective_metrics.json/policy_shift/round3 selective accounting
- [x] selective_metrics.json/policy_shift/round4 selective accounting
- [x] capacity_metrics.json/capacity_test/prior selective accounting
- [x] capacity_metrics.json/capacity_test/capacity selective accounting
- [x] capacity_metrics.json/capacity_shift/prior selective accounting
- [x] capacity_metrics.json/capacity_shift/capacity selective accounting
- [x] audit_metrics.json/audit_nominal/binary selective accounting
- [x] audit_nominal/binary/ok outcome counts
- [x] audit_nominal/binary/missing_hole outcome counts
- [x] audit_nominal/binary/offset_hole outcome counts
- [x] audit_nominal/binary/scratch outcome counts
- [x] audit_nominal/binary/0.001 scenario totals
- [x] audit_nominal/binary/0.01 scenario totals
- [x] audit_nominal/binary/0.05 scenario totals
- [x] audit_nominal/binary/0.1 scenario totals
- [x] audit_nominal/binary/0.25 scenario totals
- [x] audit_nominal/binary/0.75 scenario totals
- [x] audit_metrics.json/audit_nominal/selective selective accounting
- [x] audit_nominal/selective/ok outcome counts
- [x] audit_nominal/selective/missing_hole outcome counts
- [x] audit_nominal/selective/offset_hole outcome counts
- [x] audit_nominal/selective/scratch outcome counts
- [x] audit_nominal/selective/0.001 scenario totals
- [x] audit_nominal/selective/0.01 scenario totals
- [x] audit_nominal/selective/0.05 scenario totals
- [x] audit_nominal/selective/0.1 scenario totals
- [x] audit_nominal/selective/0.25 scenario totals
- [x] audit_nominal/selective/0.75 scenario totals
- [x] audit_metrics.json/audit_shift/binary selective accounting
- [x] audit_shift/binary/ok outcome counts
- [x] audit_shift/binary/missing_hole outcome counts
- [x] audit_shift/binary/offset_hole outcome counts
- [x] audit_shift/binary/scratch outcome counts
- [x] audit_shift/binary/0.001 scenario totals
- [x] audit_shift/binary/0.01 scenario totals
- [x] audit_shift/binary/0.05 scenario totals
- [x] audit_shift/binary/0.1 scenario totals
- [x] audit_shift/binary/0.25 scenario totals
- [x] audit_shift/binary/0.75 scenario totals
- [x] audit_metrics.json/audit_shift/selective selective accounting
- [x] audit_shift/selective/ok outcome counts
- [x] audit_shift/selective/missing_hole outcome counts
- [x] audit_shift/selective/offset_hole outcome counts
- [x] audit_shift/selective/scratch outcome counts
- [x] audit_shift/selective/0.001 scenario totals
- [x] audit_shift/selective/0.01 scenario totals
- [x] audit_shift/selective/0.05 scenario totals
- [x] audit_shift/selective/0.1 scenario totals
- [x] audit_shift/selective/0.25 scenario totals
- [x] audit_shift/selective/0.75 scenario totals
- [x] batch CSV row totals and decision counts
- [x] frozen model SHA-256 identity across result metadata
- [x] experimental policy remains separate from default
- [x] all verified test log summary indications

## README file targets

- [x] `results/sample_grid.png`
- [x] `results/batch_example.csv`
- [x] `results/batch_summary.json`
- [x] `results/CAPACITY.md`
- [x] `results/capacity_metrics.json`
- [x] `results/AUDIT.md`
- [x] `results/audit_metrics.json`
- [x] `results/selective_metrics.json`
- [x] `results/PRELIMINARY_AUDIT.md`
- [x] `results/review_metrics.json`
- [x] `results/REPORT.md`
- [x] `results/baseline_metrics.json`
- [x] `results/metrics.json`
- [x] `PROGRESS.md`
- [x] `results/confusion_matrices.png`

## Snapshot file fingerprints

The following are GitHub content blob SHA identifiers (not file SHA-256 values), as returned by the repository API at the checked snapshot.

| File | Git blob SHA |
|---|---|
| `README.md` | `a59944df9c83c06e2a1766814cb1306a85776e45` |
| `PROGRESS.md` | `25be0cb1221ee3dbe222cf877494dccd6f5c9571` |
| `requirements.txt` | `6fc66563e260ab227d195e46baedcb5a7e62fddb` |
| `results/baseline_metrics.json` | `238bfe0f02ce8ba45bc98108ac70c60ce79ae50f` |
| `results/metrics.json` | `e2eac175149de4b19dd4c1ca0d9388a69b1529b8` |
| `results/review_metrics.json` | `c7c599d548c34ef99f11f281178d877dd2b20ad2` |
| `results/selective_metrics.json` | `6f17b0d7a237acea1c780e163c0a2c3a7350ded4` |
| `results/selective_policy.json` | `dbee433467a93120ed510f120c7608c4ab443e18` |
| `results/batch_example.csv` | `769d7cb06bdc983c443182bcc4d508410165c168` |
| `results/batch_summary.json` | `3bc38f8c1a7c3dcafc7e695387b3ba74d0a2534f` |
| `results/audit_metrics.json` | `8b29f7b99fef3fc42336d50344a7847c6d41aadb` |
| `results/capacity_metrics.json` | `cdbd6e2e4a76cdedc584afa1285feb8a4ec813bf` |
| `results/capacity_policy.json` | `f7abcb4cfb3af5e6dda158d2593a9c342b52c5ae` |
| `results/test_log.txt` | `bb92aa3faf823dc10d7b4546a663bc353fabefe3` |
