import pandas as pd
import numpy as np
import os
from openpyxl.styles import Font, PatternFill, Alignment


def format_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Helper function: Replaces underscores in column names with spaces,
    capitalizes the first letter, and corrects specific abbreviations.
    Also rounds all numeric float columns to 2 decimal places.
    """
    df = df.copy()

    # Rename base activity
    if 'base_activity' in df.columns:
        df = df.rename(columns={'base_activity': 'Activity'})

    new_cols = []
    for col in df.columns:
        # Replace underscores and convert to Title Case
        new_name = str(col).replace('_', ' ').title()

        # Correct specific abbreviations and formatting
        new_name = new_name.replace('Pct', '(%)').replace('Ci ', 'CI ').replace(' Ci', ' CI').replace('Gt ',
                                                                                                      'GT ').replace(
            'Id', 'ID')
        new_cols.append(new_name)

    df.columns = new_cols

    # Identify all columns with float/decimal numbers and round them to 2 decimal places
    float_cols = df.select_dtypes(include=['float64', 'float32']).columns
    df[float_cols] = df[float_cols].round(2)

    return df


def export_to_excel(df_results: pd.DataFrame, flight_stats: pd.DataFrame,
                    health_stats: pd.DataFrame, gt_comp: pd.DataFrame = None,
                    filename: str = "data/Turnaround_Evaluation.xlsx"):
    """
    Takes the calculations from mc_eval.py and exports them formatted
    into a multi-sheet Excel document in English. Includes visual enhancements
    such as auto-adjusting column widths and styled headers.
    """
    print(f"\n--- Excel Export ---")
    print(f"Generating file: {filename}...")

    total_tas = len(df_results)
    valid_tas = df_results['is_valid'].sum()
    rejected_tas = total_tas - valid_tas

    df_valid = df_results[df_results['is_valid']]
    df_rejected = df_results[~df_results['is_valid']]

    # --- Prepare Summary Data ---
    summary_data = {
        "Metric": [
            "Total Simulated TAs",
            "Valid TAs",
            "Rejected TAs",
            "Acceptance Rate (%)",
            "Avg. Duration Total (Min)",
            "Avg. Duration Valid (Min)",
            "Avg. Duration Rejected (Min)",
            "Avg. Delta (Simulated - Real) (Min)"
        ],
        "Value": [
            total_tas,
            valid_tas,
            rejected_tas,
            round((valid_tas / total_tas * 100), 2) if total_tas > 0 else 0.00,
            round(df_results['sim_duration'].mean(), 2) if not df_results.empty else 0.00,
            round(df_valid['sim_duration'].mean(), 2) if not df_valid.empty else 0.00,
            round(df_rejected['sim_duration'].mean(), 2) if not df_rejected.empty else 0.00,
            round(df_results['delta'].mean(), 2) if not df_results.empty else 0.00
        ]
    }
    df_summary = pd.DataFrame(summary_data)

    # --- Prepare GT Comparison ---
    if gt_comp is not None and not gt_comp.empty:
        gt_comp_cleaned = gt_comp.drop(columns=['is_valid'], errors='ignore')
        desired_order = ['base_activity', 'mean', 'std', 'count', 'ci_lower_95', 'ci_upper_95', 'gt_mean', 'in_ci']
        ordered_cols = [c for c in desired_order if c in gt_comp_cleaned.columns]
        ordered_cols += [c for c in gt_comp_cleaned.columns if c not in ordered_cols]
        gt_comp_cleaned = gt_comp_cleaned[ordered_cols]
        df_gt_export = format_columns(gt_comp_cleaned)

    # --- Prepare Flight Specific Stats ---
    if 'is_valid' in flight_stats.columns:
        flight_stats_cleaned = flight_stats[flight_stats['is_valid'] == True].copy()
        flight_stats_cleaned = flight_stats_cleaned.drop(columns=['is_valid'], errors='ignore')
    else:
        flight_stats_cleaned = flight_stats.copy()

    # ONLY keep items that have a Ground Truth duration
    if 'gt_duration' in flight_stats_cleaned.columns:
        flight_stats_cleaned = flight_stats_cleaned.dropna(subset=['gt_duration']).copy()

    # Categorize Overestimation, Underestimation, and Match
    if all(col in flight_stats_cleaned.columns for col in ['gt_duration', 'ci_lower_95', 'ci_upper_95']):
        conditions = [
            (flight_stats_cleaned['gt_duration'] < flight_stats_cleaned['ci_lower_95']),
            (flight_stats_cleaned['gt_duration'] > flight_stats_cleaned['ci_upper_95'])
        ]
        choices = ['Overestimation', 'Underestimation']
        flight_stats_cleaned['evaluation_category'] = np.select(conditions, choices, default='Match')

    # Adjust column order for Flight Specific Stats
    desired_order_flight = [
        'flight_id', 'base_activity', 'gt_duration', 'mean', 'std',
        'count', 'ci_lower_95', 'ci_upper_95', 'gt_in_ci', 'evaluation_category'
    ]
    ordered_cols_flight = [c for c in desired_order_flight if c in flight_stats_cleaned.columns]
    ordered_cols_flight += [c for c in flight_stats_cleaned.columns if c not in ordered_cols_flight]
    flight_stats_cleaned = flight_stats_cleaned[ordered_cols_flight]

    df_flights_export = format_columns(flight_stats_cleaned)

    # --- Prepare Aggregated Summary ---
    df_agg_export = pd.DataFrame()
    if 'evaluation_category' in flight_stats_cleaned.columns and 'base_activity' in flight_stats_cleaned.columns:
        # Group and unstack the categories
        agg_df = flight_stats_cleaned.groupby('base_activity')['evaluation_category'].value_counts().unstack(
            fill_value=0)

        # Ensure all columns exist
        for col in ['Match', 'Overestimation', 'Underestimation']:
            if col not in agg_df.columns:
                agg_df[col] = 0

        # Reorder and calculate hit rate
        agg_df = agg_df[['Match', 'Overestimation', 'Underestimation']]
        agg_df['total_valid_observations'] = agg_df.sum(axis=1)
        agg_df['hit_rate_pct'] = (agg_df['Match'] / agg_df['total_valid_observations']) * 100

        agg_df = agg_df.reset_index()
        df_agg_export = format_columns(agg_df)

    # --- Prepare Health Stats ---
    df_health_export = format_columns(health_stats)

    # --- Excel Writer & Formatting ---
    try:
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name='Overall_Summary', index=False)

            if not df_agg_export.empty:
                df_agg_export.to_excel(writer, sheet_name='Aggregated_Summary', index=False)

            df_health_export.to_excel(writer, sheet_name='Simulation_Health', index=False)

            if gt_comp is not None and not gt_comp.empty:
                df_gt_export.to_excel(writer, sheet_name='GT_Comparison', index=False)

            df_flights_export.to_excel(writer, sheet_name='Flight_Specific_Stats', index=False)

            # --- Visual Enhancements ---
            header_font = Font(bold=True)
            header_fill = PatternFill(start_color="E0E0E0", end_color="E0E0E0", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")

            for sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]
                worksheet.freeze_panes = 'A2'

                for cell in worksheet[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = header_alignment

                for col in worksheet.columns:
                    max_length = 0
                    column_letter = col[0].column_letter

                    for cell in col:
                        try:
                            if cell.value is not None:
                                cell_length = len(str(cell.value))
                                if cell_length > max_length:
                                    max_length = cell_length
                        except Exception:
                            pass

                    worksheet.column_dimensions[column_letter].width = max_length + 2

        print("Export successfully completed!\n")
    except Exception as e:
        print(f"Error during Excel export: {e}\n")