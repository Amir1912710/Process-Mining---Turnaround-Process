# Aircraft Turnaround: Process Mining and Object-Centric Simulation

Data Science projects by Amir Abdelsayed at Eötvös Loránd University (ELTE), Faculty of Informatics. Two DS Lab projects led to the MSc thesis.

## DS Lab 1: Mining the Turnaround Process from Open Flight Data

- **Question:** how much of the turnaround can be analyzed with public ADS-B data when no ground-handling events are available?
- **Data:** OpenSky Network arrivals and departures, plus the Kaggle 2015 US flight-delay dataset.
- **Event log:** high-level turnaround cases rebuilt from arrival and departure timestamps (CSV and XES).
- **Process mining:** inductive miner → sound Petri net, then conformance and performance analysis.
- **Prediction:** baseline classifier that flags longer-than-typical ground times; the results are illustrative only.
- **Outcome:** a reproducible pipeline from data to model, and the case for richer milestone data from airports.
- **Where:** [`DS Lab1/`](DS%20Lab1/): final report (PDF), notebooks in `Implementation/`, literature and BibTeX.

## DS Lab 2: Reconstructing and Simulating BER Turnarounds

- **Question:** how far can turnaround analysis go when A-CDM data are not available?
- **Data:** 2,070 turnarounds at Berlin Brandenburg Airport (BER), Feb–Apr 2026, rebuilt from public flight information.
- **Enrichment:** airline business model (low-cost or full-service), route category and gate area.
- **Analysis:** exploratory data analysis and a simplified event log with a few milestones.
- **Simulation:** OCPN Studio model in which aircraft share gates, runways, fuel trucks, cleaning crews and pushback.
- **Prediction:** proof-of-concept classifier for extended turnarounds.
- **Findings:** clear differences between low-cost and full-service turnarounds, and visible gate and route patterns.
- **Where:** [`DS Lab2/`](DS%20Lab2/): `src/` pipeline, `notebooks/` 01–04, `configs/`, `data/`, and `final/` with the report and `.ocpn` models.

## MSc Thesis: Data-Driven Object-Centric Simulation for Airport Turnaround Analysis and Resource Optimization

- **Supervisor:** István Koren. Final thesis submitted 27 Nov 2026 (85 pages).
- **Question:** are sparse public milestones (A-CDM and OpenSky) enough to calibrate an object-centric turnaround simulation, and what does it reveal?
- **Data:**
  - 1,322 BER A-CDM departure records linked to OpenSky observations of the same aircraft.
  - 10,212 enriched turnarounds over 41 days, with carrier class, aircraft type and observed weather (Open-Meteo).
- **Delay transfer:**
  - Inbound delay is passed on when the scheduled buffer falls below about 45 min.
  - Each inbound minute adds about 0.43 outbound minutes.
  - Departure banks increase runway waiting.
- **Early warning:** a classifier using only information available at landing flags late departures (AUC ≈ 0.8).
- **Model:** extended OCPN Studio's airport ground-handling Petri net with:
  - carrier-specific times for cleaning, catering, boarding, deboarding and fueling
  - observed weather, the BER night ban and schedule-bound departures
- **Calibration:** two parameters (1.3 and 1.1) cut the error on three held-out days by 36–72 %.
- **Insights:**
  - The cabin branch decides readiness for most turnarounds.
  - With the baseline baggage timing, the baggage hold becomes critical for low-cost turnarounds.
  - Remote stands add almost 20 min.
- **What-if scenarios:**
  - Faster boarding is the most effective lever.
  - Extra fuel capacity mainly removes the fuel queue.
  - Sending all low-cost flights to remote stands overloads the remote apron.
- **Process mining:** OCEL 2.0 logs, PM4Py discovery and conformance checking, and a Promenade analysis.
- **Where:** [`MSc Thesis Artifacts/`](MSc%20Thesis%20Artifacts/): thesis PDF and LaTeX, code, data, models, results, event logs and references. Its README covers how to reproduce the results.

## Tools

- Python (pandas, PM4Py, scikit-learn) and Jupyter
- OCPN Studio and CPNsim (Node.js)
- Promenade

## License

- MIT for the author's own code and documents (see [`LICENSE`](LICENSE)).
- Third-party works and data keep their own terms (see the License section of the [thesis README](MSc%20Thesis%20Artifacts/README.md#license)).
