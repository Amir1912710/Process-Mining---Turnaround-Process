import pandas as pd
import random
import inspect

from cpns import durations
from src.init_marking import get_initial_marking
from cpns.ta_main import build_net
from src.ocel2_engine import export_to_ocel2_sqlite, simulate_cpn_to_ocel2
from src.my_cpn_imp import EvaluationContext
from src.preprocessing import precompute_excel_data


def run_monte_carlo(excel_path: str, num_runs: int = 1, test_limit: int = None):

    # --- 1. PREPROCESSING ---
    print("\nStarting Preprocessing...")

    df_init, global_start, gt_profile = precompute_excel_data(excel_path, test_limit=test_limit)

    all_events, all_objects, all_e2o, all_o2o, all_changes = [], [], [], [], []

    # NET & KONTEXT
    net = build_net()
    ctx = EvaluationContext()
    for name, func in inspect.getmembers(durations, inspect.isfunction):
        ctx.env[name] = func
    ctx.env['random'] = random

    # --- 2. ITERATIONEN ---
    for current_run_id in range(1, num_runs + 1):
        print(f"\n--- RUN {current_run_id}/{num_runs} ---")

        # Random Seed
        random.seed(42 + current_run_id)

        m = get_initial_marking(df_init)

        # START
        df_ev, df_obj, df_e2o, df_o2o, df_changes = simulate_cpn_to_ocel2(
            cpn=net,
            initial_marking=m,
            context=ctx,
            run_id=current_run_id,
            global_start=global_start
        )
        print(f"MC iteration finished with {len(df_ev)} df_ev entries.")

        # APPEND
        all_events.append(df_ev)
        all_objects.append(df_obj)
        all_e2o.append(df_e2o)
        all_o2o.append(df_o2o)
        all_changes.append(df_changes)


    # --- 3. EXPORT & BULK MERGE ---
    print("\nStarting Bulk Merge and Export...")

    final_ev = pd.concat(all_events, ignore_index=True)
    final_obj = pd.concat(all_objects, ignore_index=True)
    final_e2o = pd.concat(all_e2o, ignore_index=True)
    final_o2o = pd.concat(all_o2o, ignore_index=True)
    final_changes = pd.concat(all_changes, ignore_index=True)

    print(f"Merge successful! Final events: {len(final_ev)}")

    if final_ev.empty:
        print("ABORT: 0 events generated.")
        return final_ev, final_obj, final_e2o, final_o2o, final_changes, gt_profile

    export_filename = "data/mc_ocel.sqlite"
    export_to_ocel2_sqlite(
        final_ev, final_obj, final_e2o, final_o2o, final_changes,
        filename=export_filename
    )

    return final_ev, final_obj, final_e2o, final_o2o, final_changes, gt_profile