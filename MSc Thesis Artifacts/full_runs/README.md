# Full simulation runs: supplement to the MSc thesis

*Data-Driven Object-Centric Simulation for Airport Turnaround Analysis and Resource Optimization*, Amir Abdelsayed, ELTE Faculty of Informatics, 2026.

This folder holds the intermediate files that the other folders leave out because of their size. The scripts in `../02_code/tools/` can regenerate all of them. For the ELTE library repository it is packaged as the separate archive `MSc_Thesis_Abdelsayed_2026_full_runs.zip`.

| Folder | Contents | Results in |
|---|---|---|
| `models/calibration_v3/`, `models/calibration_v4/` | Every `.ocpn` of the calibration grid (scale_low × scale_full per day) | `05_results/calibration_v3/`, `calibration_v4/` |
| `models/validation_nov15_16/`, `models/validation_nov15_16_v4/` | Models of the held-out validation days | `05_results/validation_nov15_16*/` |
| `models/study_v3/`, `models/study_v4/` | Models of the 41-day timing study (original, literature, carrier timing) | `05_results/study_v3/`, `study_v4/` |
| `models/whatif_v3/`, `models/whatif_v4/` | Models of the 246 what-if runs | `05_results/whatif_v3/`, `whatif_v4/` |
| `models/controlled_study_v21/`, `models/controlled_study_v22/` | Models of the controlled Monte Carlo replications | `05_results/controlled_study_v21/`, `v22/` |
| `models/acdm_primary_exploratory_pilot/` | Exploratory pilot models, relabelled in metadata | – |
| `smoke_tests/` | Smoke-test runs of the v3 and v4 study pipelines | – |
| `raw_cpnsim_traces/` | Raw firing traces (`*_run_events.json`) from which the OCEL logs in `06_event_logs/` were exported | `06_event_logs/` |

Every model opens in [OCPN Studio](https://elte-dsed.github.io/ocpn-studio/). `../MANIFEST.sha256` lists the checksum of every file.
