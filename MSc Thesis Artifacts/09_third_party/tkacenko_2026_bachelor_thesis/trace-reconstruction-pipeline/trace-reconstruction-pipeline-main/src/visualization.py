import copy
import random
import inspect
from cpns import durations
import time

from cpnpy.visualization.visualizer import CPNGraphViz
from src.my_cpn_imp import  EvaluationContext

from cpns.ta_main import build_net
from src.init_marking import get_initial_marking
from src.preprocessing import precompute_excel_data


def sanitize_for_visualization(original_net):
    """
    Creates a deepcopy of the net and converts function-based guards
    into strings so GraphViz doesn't crash when calculating text length.
    """
    net = copy.deepcopy(original_net)

    for t in net.transitions:
        # Check if the transition has a guard and if it is a Python function
        if hasattr(t, 'guard_expr') and callable(t.guard_expr):
            # Replace the function object with a readable string
            func_name = getattr(t.guard_expr, '__name__', 'Custom Lambda')
            t.guard_expr = f"[Guard: {func_name}]"

        # Optional: Also sanitize arc expressions just in case they are functions
        for arc in net.arcs:
            attr_name = 'expression' if hasattr(arc, 'expression') else 'inscription'
            current_expr = getattr(arc, attr_name, "")
            if callable(current_expr):
                func_name = getattr(current_expr, '__name__', 'Custom Lambda')
                setattr(arc, attr_name, f"[Arc Func: {func_name}]")

    return net


def run_visualization(excel_path: str, max_acs: int = 2):
    """
    Renders a static image of the CPN structure and its initial marking.
    Uses an untimed marking with limited aircrafts for a cleaner visual layout.
    """
    print(f"\n--- Starting CPN Visualization (Max ACs: {max_acs}) ---")

    df_init, _, _ = precompute_excel_data(excel_path, test_limit=max_acs)

    net = build_net()

    m_init = get_initial_marking(df_init)

    ctx = EvaluationContext()
    for name, func in inspect.getmembers(durations, inspect.isfunction):
        ctx.env[name] = func
    ctx.env['random'] = random

    # fixing the TypeError
    safe_net = sanitize_for_visualization(net)

    print("Generating GraphViz representation...")
    viz = CPNGraphViz()

    viz.apply(safe_net, m_init, format="png")

    try:
        viz.view()
        time.sleep(2) #otherwise the viz-function gets closed faster than the image is generated
        print("Image successfully generated and opened.")
    except Exception as e:
        print(f"Could not open the image automatically: {e}")
        print("Please check your project folder for the generated file (e.g., 'cpn.png').")


# ==========================================
# EXECUTION: VISUALIZATION
# ==========================================
if __name__ == "__main__":
    file_path = "data/seer_clean_new.xlsx"
    run_visualization(file_path, max_acs=3)