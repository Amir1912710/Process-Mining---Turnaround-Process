import sys
import argparse
from src.mc import run_monte_carlo
from src.cpn_verification import run_verification
from src.visualization import run_visualization
from src.evaluation import evaluate_runs, calculate_statistics

def print_pipeline_success():
    """Prints a clear, concluding summary after the entire mc pipeline finishes."""
    print("-"*40)
    print("Monte Carlo Pipeline successfully finished!")
    print()
    print("Generated Artifacts:")
    print("  OCEL 2.0             :  data/mc_ocel.sqlite")
    print("  MC Statistics (Excel):  data/Turnaround_Evaluation_Results.xlsx")
    print("-"*40 + "\n")


def interactive_menu():
    """Starts the interactive menu for convenient manual use."""
    excel_file = "data/seer_clean_new.xlsx"

    while True:
        print("\n" + "=" * 40)
        print("== AIRCRAFT TURNAROUND COMMAND CENTER ==")
        print("=" * 40)
        print("[1] Formal Verification")
        print("[2] Monte Carlo Simulation & Evaluation")
        print("[3] Visualize CPN")
        print("[q] Quit program")
        print("=" * 40)

        choice = input("Please select an option (1-3 or q): ").strip().lower()

        if choice == '1':
            run_verification(excel_file, max_acs=1)

        elif choice == '2':
            runs_input = input("How many runs should be simulated? (Default: 10): ")
            runs = int(runs_input) if runs_input.isdigit() else 10
            data_input = input("What file contains the aircrafts? (Default: data/seer_clean_new.xlsx): ")
            data_file = data_input.strip() or "data/seer_clean_new.xlsx"

            ev, obj, e2o, o2o, changes, gt_profile = run_monte_carlo(data_file, num_runs=runs, test_limit=None)

            if not ev.empty:
                print(f"\n" + "-" * 50)
                print("Starting Evaluation Pipeline")
                print("-" * 50)
                eval_results = evaluate_runs(ev, e2o, obj)
                calculate_statistics(eval_results, ev, e2o, gt_profile)

                print_pipeline_success()
            else:
                print("\nError: No events generated. Skipping evaluation.")

        elif choice == '3':
            run_visualization(excel_file, max_acs=1)

        elif choice == 'q':
            print("Exiting program. Goodbye!")
            break

        else:
            print("Invalid input, please try again.")


def cli_mode():
    """Starts the CLI mode for quick single-line commands and automation."""
    parser = argparse.ArgumentParser(description="Aircraft Turnaround CPN Tool")

    parser.add_argument("mode", choices=["verify", "sim", "viz"], help="Select the execution mode")
    parser.add_argument("--file", default="data/seer_clean_new.xlsx", help="Path to the input Excel file")
    parser.add_argument("--runs", type=int, default=10, help="Number of MC runs")
    parser.add_argument("--buffer-lower", type=float, default=5.0,
                        help="Lower validity buffer in minutes (default: 5.0, corresponds to -5.0)")
    parser.add_argument("--buffer-upper", type=float, default=10.0,
                        help="Upper validity buffer in minutes (default: 10.0, corresponds to +10.0)")

    args = parser.parse_args()

    print(f"=== Starting mode: {args.mode.upper()} ===")

    if args.mode == "verify":
        run_verification(args.file, max_acs=1)

    elif args.mode == "sim":
        ev, obj, e2o, o2o, changes, gt_profile = run_monte_carlo(args.file, num_runs=args.runs, test_limit=None)
        if not ev.empty:
            print("\n--- Starting Evaluation Pipeline ---")
            eval_results = evaluate_runs(ev, e2o, changes, lower_buffer=args.buffer_lower,
                                         upper_buffer=args.buffer_upper)
            calculate_statistics(eval_results, ev, e2o, gt_profile)
            print_pipeline_success()
        else:
            print("\nError: No events generated. Skipping evaluation.")

    elif args.mode == "viz":
        run_visualization(args.file, max_acs=2)


# ==========================================
# RUN
# ==========================================
if __name__ == "__main__":

    if len(sys.argv) > 1:
        cli_mode()
    else:
        interactive_menu()