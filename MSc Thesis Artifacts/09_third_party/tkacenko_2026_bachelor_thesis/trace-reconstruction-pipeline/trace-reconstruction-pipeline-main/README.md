# CPN-TAP-MC: Aircraft Turnaround Monte Carlo Simulator and OCEL 2.0 Generator

A Python-based simulation pipeline that models aircraft turnaround processes using Coloured Petri Nets (CPN). It runs Monte Carlo simulations to generate valid Object-Centric Event Logs (OCEL 2.0) along with detailed statistical evaluations.

## Features

* **CPN Simulation Engine:** Extended and optimized Coloured Petri Net engine with Early Pruning and Arc-Caching for stochastic simulations.
* **Monte Carlo Orchestration:** Automated execution of numerous turnaround scenarios.
* **Formal Verification:** Built-in state space analysis to verify the underlying CPN model correctness, analyze transition boundaries and detect deadlocks.
* **CPN Visualization:** Automatic generation of a visual representation of the CPN using Graphviz.
* **Data Preprocessing:** Integrated tools to clean, format, and prepare raw turnaround data for simulation.
* **OCEL 2.0 Export:** Fully compliant export of simulation traces to SQLite databases (`mc_ocel.sqlite`).
* **Statistical Evaluation:** Comprehensive Excel reports including rejection ratio and credible intervals.
* **Dual Interface:** Control the entire pipeline via a guided interactive menu or directly through the Command-Line Interface (CLI).

## Project Structure

* `main.py` - The central entry point supporting both interactive and CLI execution.
* `src/` - Core pipeline logic (Monte Carlo orchestration, Evaluation, OCEL engine, Visualizer, and data preprocessing scripts like `preprocess_data.py`).
* `cpns/` - The CPN definition files (Boarding, Catering, Fueling, etc.) and the adapted CPN engine (`my_cpn_imp.py`).
* `data/` - Input configurations (e.g., `seer_clean_new.xlsx`) and generated output artifacts.

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/BytebLizz/cpn-tap-mc.git](https://github.com/BytebLizz/cpn-tap-mc.git)
   cd cpn-tap-mc
   
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install the dependencies:**
   Make sure you are in the virtual environment, then install the required packages. Graphviz must be installed on your system for network visualization to work.
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Ensure your virtual environment is active before running any commands. 

### 1. Data Preprocessing (Optional)
If you are starting with raw data, you first need to clean and standardize it. Place your raw file in the `data/` directory and run the preprocessing script (adjust the script name if necessary):
```bash
python src/preprocess_data.py
```
This will generate the required simulation input file (e.g., `seer_clean_new.xlsx`).

### 2. Running the Pipeline (Interactive Mode)
The easiest way to use the simulator is through the interactive menu. Simply execute the main script and follow the on-screen instructions to select specific sub-processes like the Monte Carlo simulation, Verification, or Visualization:
```bash
python main.py
```

### 3. Running the Pipeline (CLI Mode)
For automated workflows or faster execution, you can bypass the interactive menu and trigger specific functions directly via command-line arguments. 
*(Note: Use `python main.py --help` to see all available flags and arguments depending on your CLI implementation).*

```bash
# Example CLI execution for a 10-run Monte Carlo simulation
python main.py --run-mc 10 --input data/seer_clean_new.xlsx
```

### Generated Artifacts
After a successful Monte Carlo run, the pipeline generates the following files in the `data/` directory:
* `mc_ocel.sqlite`: The generated Object-Centric Event Log.
* `Turnaround_Evaluation_Results.xlsx`: Detailed statistics, milestone analysis, and credible intervals.
* Visualized CPN graphs (if the visualization module was triggered).