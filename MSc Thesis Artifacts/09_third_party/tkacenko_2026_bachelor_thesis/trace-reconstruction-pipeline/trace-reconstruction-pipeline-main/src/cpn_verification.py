from cpnpy.analysis.analyzer import StateSpaceAnalyzer
from src.my_cpn_imp import EvaluationContext

import copy
import re
import random
import inspect

from cpns import durations
from cpns.ta_main import build_net
from src.init_marking import get_initial_marking
from src.preprocessing import precompute_excel_data


def strip_time_for_analysis(original_net):
    """
    Removes all time aspects from the CPN for state space analysis.
    Uses a deepcopy to avoid modifying the original CPN in memory.
    """
    net = copy.deepcopy(original_net)

    for arc in net.arcs:
        attr_name = 'expression' if hasattr(arc, 'expression') else 'inscription'
        current_expr = getattr(arc, attr_name, "")

        if isinstance(current_expr, str) and '@+' in current_expr:
            clean_expr = re.sub(r'\s*@\+\s*.*$', '', current_expr)
            setattr(arc, attr_name, clean_expr)

    for t in net.transitions:
        if hasattr(t, 'transition_delay'):
            t.transition_delay = 0

    return net


def print_report_nicely(report):
    """Formats the StateSpaceAnalyzer output into a human-readable report."""
    print("\n" + "-" * 50)
    print("--- FORMAL VERIFICATION REPORT ---")
    print("-" * 50)

    # 1. Statistics
    print("\n[STATISTICS]")
    stats = report.get('statistics', {})
    print(f"  - Nodes (Reachability Graph): {stats.get('RG_nodes', 0)}")
    print(f"  - Arcs (Transitions):         {stats.get('RG_arcs', 0)}")
    if 'computation_time' in stats:
        print(f"  - Computation Time:           {stats['computation_time']:.4f} seconds")

    # 2. Place Bounds
    print("\n[PLACE BOUNDS]")
    bounds = report.get('place_bounds', {})
    for place, (min_t, max_t) in bounds.items():
        print(f"  - {place:<30} Min: {min_t} | Max: {max_t}")

    # 3. Transitions
    print("\n[DEAD TRANSITIONS]")
    dead_t = report.get('dead_transitions', [])
    print(f"  - Dead Transitions (never fired): {', '.join(dead_t) if dead_t else 'None'}")

    live_t = report.get('live_transitions', [])
    if live_t:
        print(f"  - Live Transitions: {', '.join(live_t)}")

    # 4. Dead Markings (End States)
    dead_m = report.get('dead_markings', [])
    print(f"\n[DEAD MARKINGS / END STATES ({len(dead_m)} found)]")

    for i, marking_tuple in enumerate(dead_m):
        node_id = marking_tuple[0]
        places_data = marking_tuple[1]

        print(f"\n  -> End State {i + 1} (Node ID: {node_id})")
        print("     Active Tokens:")

        for place_name, tokens in places_data:
            if tokens:
                print(f"       * {place_name}: {tokens}")

    print("\n")


def run_verification(excel_path: str, max_acs: int = 1):
    """
    Executes the formal state space analysis.
    Uses max_acs (test_limit) to prevent state space explosion.
    """
    print(f"\n--- Starting verification for ---")

    # 1. Load data
    df_init, _, _ = precompute_excel_data(excel_path, test_limit=max_acs)

    # 2. Build CPN and context
    net = build_net()
    ctx = EvaluationContext()
    for name, func in inspect.getmembers(durations, inspect.isfunction):
        ctx.env[name] = func
    ctx.env['random'] = random

    # 3. Create untimed initial marking (timed=False)
    m_init_untimed = get_initial_marking(df_init, timed=False)

    # 4. Remove time from the net
    untimed_net = strip_time_for_analysis(net)

    # 5. Start verification
    try:
        print("Computing Reachability Graph and SCC Graph...")
        analyzer = StateSpaceAnalyzer(untimed_net, m_init_untimed, ctx)

        if hasattr(analyzer, 'summarize'):
            report = analyzer.summarize()
            print_report_nicely(report)
        else:
            print("\nState space computed successfully!")
            print(f"Nodes: {len(analyzer.RG.nodes())} | Arcs: {len(analyzer.RG.edges())}")

    except Exception as e:
        print(f"\nError during state space computation: {e}")


# ==========================================
# EXECUTION: VERIFICATION
# ==========================================
if __name__ == "__main__":
    file_path = "data/seer_clean_new.xlsx"

    print(f"Starting formal verification with file: {file_path}")
    run_verification(file_path, max_acs=1)