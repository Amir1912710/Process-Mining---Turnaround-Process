# Data-Driven Object-Centric Simulation for Airport Turnaround Analysis and Resource Optimization

MSc thesis, Data Science. Eötvös Loránd University (ELTE), Faculty of Informatics, 2026.
Author: Amir Abdelsayed. Supervisor: István Koren.

This folder is cited in Appendix B of the thesis. It holds the thesis and everything needed to inspect or reproduce its results: the Python and JavaScript code, the datasets, the colored Petri net simulation models (`.ocpn`) with a readable extract of all their functions, the simulated OCEL 2.0 event logs, the discovered Petri nets, all result tables and figures, and the references.

The folder `full_runs/` holds every intermediate per-run model (calibration grid, timing study, what-if and controlled replications) and the raw CPNsim traces. The scripts in `02_code/tools/` can regenerate all of them, and none of the other folders depend on it.

For the ELTE university library repository, the same content is packaged as two archives: `MSc_Thesis_Abdelsayed_2026.zip` (folders `01`–`09`) and `MSc_Thesis_Abdelsayed_2026_full_runs.zip` (`full_runs/`). The library copy leaves out the raw A-CDM responses in `03_data/acdm_raw/`.

## Contents

| Folder | Contents | Thesis |
|---|---|---|
| `01_thesis/` | Final thesis PDF (85 pages, 27 Nov 2026), LaTeX chapter sources, bibliography and figures, plus the proposal and meeting presentations | all |
| `02_code/tools/` | All collection, linkage, model-building, simulation, calibration, validation, what-if, OCEL-export and process-mining scripts (Python, Node.js) | Ch. 5, App. B |
| `02_code/analysis/` | Empirical analyses P1–P4 and the Feb–Apr delay-transfer model, with their console outputs | Sec. 6.2 |
| `03_data/` | Datasets used (see below) | Ch. 4 |
| `04_models/` | `.ocpn` models for OCPN Studio, plus `function_extracts/` | Sec. 4.3, 6.4–6.6 |
| `05_results/` | Results of every study: calibration, held-out validation, 41-day timing study, what-if study, controlled replications, early warning, baggage sensitivity (v4), run logs | Ch. 6, App. A |
| `06_event_logs/` | Simulated OCEL 2.0 logs (final v3, sensitivity v4, exploratory v2) with case tables and manifests, and the observed A-CDM departure OCEL | Sec. 6.1, 6.5 |
| `07_process_mining/` | PM4Py results (OC-DFGs, object-centric Petri net, inductive-miner Petri nets as PNG **and PNML**, conformance), and Promenade exports and screenshots | Sec. 6.5.4–6.5.6 |
| `08_references/` | `references.bib`, `REFERENCES.md` (all 56 references with DOI/URL and availability), and `open_access_pdfs/` (12 CC-licensed papers) | – |
| `09_third_party/` | Works by others that the thesis builds on (see below) | Ch. 3 |
| `full_runs/` | All intermediate per-run models, smoke tests and raw CPNsim traces (see its README) | App. A |
| `MANIFEST.sha256` | SHA-256 checksum of every file | – |

## Models (`04_models/`)

| Folder | Model |
|---|---|
| `00_baseline_koren/` | Unchanged *Airport Ground Handling (Extended)* model from OCPN Studio, by István Koren. This is the baseline the thesis extends. |
| `01_final_v3_calibrated/` | **Final models of the thesis.** BER demand of 1, 5 and 8 November 2026, calibrated carrier-specific timing (`scale_low = 1.3`, `scale_full = 1.1`), observed weather, BER local night ban. `BER_MSc_2026-11-08_original.ocpn` is the same day with the original service-time functions, used for comparison. |
| `02_sensitivity_v4_baggage/` | Baggage sensitivity run (Sec. 6.5.2): like v3, but narrow-body baggage uses the carrier-specific literature function `bag_sec` instead of `hold_sec`. |
| `03_exploratory_v2_pilot/` | Earlier exploratory models (13 Nov 2026), including the all-core model with 10,940 demand tokens. See the README there. |
| `function_extracts/` | Readable extract of each model above: `functions.rhai` (all 41–42 functions as executed by CPNsim), `model_reference.md` (colour sets, variables, every net with its places, transitions, guards, timings, code segments, arc inscriptions and delays, monitors), `declarations.json` (machine-readable). `FUNCTION_COMPARISON.md` shows which functions differ between the models. |

Open a model in [OCPN Studio](https://elte-dsed.github.io/ocpn-studio/) with **Open**, and reset before each run. The demand is embedded, so no CSV import is needed.

The function extracts were made with `02_code/tools/extract_ocpn_declarations.py`. The PNML Petri nets in `07_process_mining/pm4py_v3_final/petri_nets_pnml/` were made with `02_code/tools/export_petri_nets_v3.py`. That script uses the same discovery settings as `process_mining_v3.py` (flattened `Turnaround` log of the three calibrated days, inductive miner with noise threshold 0.2), so these are the nets shown as PNG in the thesis.

## Data (`03_data/`)

| Folder | Contents | Thesis |
|---|---|---|
| `acdm_raw/` | Raw BER A-CDM API responses per collection day (`raw/`), daily snapshots with manifests and SHA-256 hashes (`days/`), collection attempts, collector state and superseded first pass | Sec. 4.1.1 |
| `acdm_prepared/` | Prepared BER A-CDM departure tables (TOBT, TSAT, ATOT, quality flags, linkage audit) | Sec. 4.1.1 |
| `acdm_primary_study/` | 1,322 A-CDM departure records with OpenSky cross-check, daily summary, OCEL integrity check | Sec. 6.1 |
| `ber_history/` | OpenSky arrivals and departures of BER (30 Sep–9 Nov 2026), prepared and enriched turnaround tables, held-out validation days, access checks | Sec. 4.1.2–4.1.3 |
| `BER_Combined_Dataset/` | 10,940 candidate turnarounds (`BER_Combined_Turnaround_Pairs.csv`) and all 11,203 candidate pairs with review flags | Sec. 4.1.3 |
| `weather/` | Hourly Open-Meteo (ERA5) weather for BER | Sec. 4.1.4 |
| `febapr_manual_turnarounds/` | 2,070 turnarounds recorded manually, Feb–Apr 2026 | Sec. 4.1.5 |
| `early_exploration/` | First exploratory file with mixed real and synthetic rows. It has no row-level provenance and is **not** used for any result. | – |

The raw A-CDM data in `acdm_raw/` come from the BER A-CDM application (Flughafen Berlin Brandenburg GmbH) and are shared only for research reproducibility. Using them remains subject to the provider's terms. `acdm_raw/README.md` describes how they were collected. The collector (`02_code/tools/acdm_collect.py`) needs an API key, which is not included.

## Third-party material (`09_third_party/`)

| Folder | Work | Author |
|---|---|---|
| `koren_airport_extended/` | Original `airport-extended.ocpn` from the ELTE thesis folder (same as `04_models/00_baseline_koren/`) | István Koren |
| `tkacenko_2026_bachelor_thesis/` | *Bridging the Data Gap in Aviation by Reconstructing Turnaround Traces with Colored Petri Nets*, bachelor thesis, RWTH Aachen, 2026, with its presentation and the trace-reconstruction pipeline code | Elisabeth Tkacenko |
| `passenger_satisfaction_papers/` | Papers on waiting time and passenger satisfaction, used as motivation | see files |

These works belong to their authors and are included only for reference. They are not part of the thesis contribution.

## Reproducing the results

Requirements:

- Simulation: Node.js 24 and `@rwth-pads/cpnsim` 0.6.2 (`npm install @rwth-pads/cpnsim@0.6.2`)
- Analysis: Python 3.14 with the packages in `02_code/requirements.txt`

Order of the main steps (all scripts are in `02_code/tools/`; each has a usage line at the top):

1. Data: `acdm_collect.py` → `prepare_acdm.py`, `audit_acdm_primary.py`; `collect_ber_opensky.py` → `build_ber_history.py` → `prepare_turnaround_linkage.py`, `link_acdm_opensky.py` → `enrich_turnarounds.py`; `build_validation_days.py`.
2. Empirical analyses: `02_code/analysis/new_empirical_analyses.py`, `febapr_propagation.py`, `delay_drivers_early_warning.py`.
3. Models: `build_msc_ocpn.py` builds every `.ocpn` from the baseline model and the prepared data.
4. Simulation studies: `calibrate_v3.py`, `validate_new_days.py`, `validate_nov8_refs.py`, `run_v3_study.py` + `analyze_v3.py`, `run_whatif_v3.py` + `analyze_whatif_v3.py`, `run_controlled_study.py`, `run_v22_study.py` (these call `run_msc_ocpn.mjs` / `run_controlled_ocpn.mjs`).
5. Event logs and process mining: `export_msc_ocel.mjs`, `process_mining_v3.py`, `export_petri_nets_v3.py`.
6. Baggage sensitivity (v4): `run_all_v4.py` runs the whole v4 chain.

CPNsim does not expose seed control, so repeated simulation runs give new stochastic outcomes. The analysis scripts use fixed seeds. Sec. 6.3 of the thesis shows that the run-to-run variation is small (about ±0.5 min).

Some scripts use absolute paths from the author's machine. Adjust the root path at the top of a script before running it.

## Data sources and terms

- A-CDM data: BER A-CDM application, Flughafen Berlin Brandenburg GmbH.
- Flight observations: [The OpenSky Network](https://opensky-network.org/).
- Weather: [Open-Meteo](https://open-meteo.com/) historical archive (ERA5, Copernicus).

The data are shared for research reproducibility. Using the source data remains subject to the terms of each provider. No API credentials are included.
