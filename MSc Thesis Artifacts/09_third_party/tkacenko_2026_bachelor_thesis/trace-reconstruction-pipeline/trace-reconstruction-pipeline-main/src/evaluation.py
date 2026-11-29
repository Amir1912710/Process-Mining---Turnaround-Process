import pandas as pd
import numpy as np
import scipy.stats as sta
from src.excel_export import export_to_excel


# ==========================================
# 0. EVALUATION OF RUNS
# ==========================================

def evaluate_runs(df_events: pd.DataFrame, df_e2o: pd.DataFrame, df_objects: pd.DataFrame, lower_buffer: float = 5.0, upper_buffer: float = 10.0) -> pd.DataFrame:
    """
    Couples the start/end events with the objects, calculates the simulated duration
    and compares it with the real_duration from the Object Changes.
    """

    start_events = df_events[df_events['ocel:activity'] == 'accept AC'].copy()
    end_events = df_events[df_events['ocel:activity'] == 'AC off-block'].copy()

    # Ignore qualifiers to prevent Cartesian product
    e2o_unique = df_e2o[['ocel:eid', 'ocel:oid']].drop_duplicates()

    start_merged = start_events.merge(e2o_unique, on='ocel:eid')
    end_merged = end_events.merge(e2o_unique, on='ocel:eid')

    start_merged = start_merged[['ocel:oid', 'ocel:timestamp']].rename(columns={'ocel:timestamp': 'time_start'})
    end_merged = end_merged[['ocel:oid', 'ocel:timestamp']].rename(columns={'ocel:timestamp': 'time_end'})

    # Merge start and end per object
    ta_times = start_merged.merge(end_merged, on='ocel:oid', how='inner')

    if 'DUR' not in df_objects.columns:
        raise ValueError("Column 'DUR' is missing entirely from df_objects!")

    dur_data = df_objects[['ocel:oid', 'DUR']].copy()
    dur_data = dur_data.dropna(subset=['DUR'])

    if dur_data.empty:
        raise ValueError("No entries for 'DUR' found in DataFrame df_objects!")

    dur_data['real_duration'] = dur_data['DUR'].astype(float)

    # Reduce to ID and duration
    ta_objects = dur_data[['ocel:oid', 'real_duration']].drop_duplicates(subset=['ocel:oid'], keep='last')

    ta_full = ta_times.merge(ta_objects, on='ocel:oid', how='inner')

    # Simulated duration
    ta_full['time_start'] = pd.to_datetime(ta_full['time_start'])
    ta_full['time_end'] = pd.to_datetime(ta_full['time_end'])

    # timedelta.dt.total_seconds() / 60 gives exact minutes (including decimals)
    ta_full['sim_duration'] = (ta_full['time_end'] - ta_full['time_start']).dt.total_seconds() / 60.0

    # Calculate delta and check validity based on separated lower and upper buffers
    ta_full['delta'] = ta_full['sim_duration'] - ta_full['real_duration']
    ta_full['is_valid'] = ta_full['delta'].between(-lower_buffer, upper_buffer)

    print(f"{len(ta_full)} complete aircraft turnarounds evaluated.")
    return ta_full


# ==========================================
# 1. HELPER & DATA PREPARATION
# ==========================================

def extract_event_pairs(df_events: pd.DataFrame, df_e2o: pd.DataFrame, df_results: pd.DataFrame) -> pd.DataFrame:
    """Extracts start and end events and calculates their duration."""
    time_col = 'ocel:timestamp' if 'ocel:timestamp' in df_events.columns else 'time_s'
    events_subset = df_events[['ocel:eid', 'ocel:activity', time_col]].copy()

    # Extract Base-TA-ID
    ta_e2o = df_e2o[df_e2o['ocel:oid'].str.contains('_TA_')].copy()
    ta_e2o['base_ta_id'] = ta_e2o['ocel:oid'].str.extract(r'(run_\d+_TA_\d+)')

    # Link events and merge is_valid status
    events_with_ta = events_subset.merge(ta_e2o[['ocel:eid', 'base_ta_id']].drop_duplicates(), on='ocel:eid',
                                         how='inner')
    events_merged = events_with_ta.merge(df_results[['ocel:oid', 'is_valid']], left_on='base_ta_id',
                                         right_on='ocel:oid', how='inner')

    # Separate start and end, and clean up
    starts = events_merged[events_merged['ocel:activity'].str.lower().str.contains('start')].copy()
    ends = events_merged[events_merged['ocel:activity'].str.lower().str.contains('end')].copy()

    starts['base_activity'] = starts['ocel:activity'].str.lower().str.replace(r'\bstart\b', '', regex=True).str.strip(
        ' _-')
    ends['base_activity'] = ends['ocel:activity'].str.lower().str.replace(r'\bend\b', '', regex=True).str.strip(' _-')

    # Form pairs and calculate duration
    event_pairs = starts.merge(ends, on=['base_ta_id', 'base_activity', 'is_valid'], suffixes=('_start', '_end'))

    if pd.api.types.is_datetime64_any_dtype(event_pairs[f'{time_col}_start']):
        event_pairs['duration'] = (event_pairs[f'{time_col}_end'] - event_pairs[
            f'{time_col}_start']).dt.total_seconds() / 60.0
    else:
        event_pairs['duration'] = event_pairs[f'{time_col}_end'] - event_pairs[f'{time_col}_start']

    return event_pairs


def extract_milestones(df_events: pd.DataFrame, df_e2o: pd.DataFrame, df_results: pd.DataFrame,
                       milestones: list) -> pd.DataFrame:
    """Calculates the time to the next event for defined milestones."""
    time_col = 'ocel:timestamp' if 'ocel:timestamp' in df_events.columns else 'time_s'
    events_subset = df_events[['ocel:eid', 'ocel:activity', time_col]].copy()

    ta_e2o = df_e2o[df_e2o['ocel:oid'].str.contains('_TA_')].copy()
    ta_e2o['base_ta_id'] = ta_e2o['ocel:oid'].str.extract(r'(run_\d+_TA_\d+)')

    events_merged = events_subset.merge(ta_e2o[['ocel:eid', 'base_ta_id']].drop_duplicates(), on='ocel:eid',
                                        how='inner')
    events_merged = events_merged.merge(df_results[['ocel:oid', 'is_valid']], left_on='base_ta_id', right_on='ocel:oid',
                                        how='inner')

    sort_cols = ['base_ta_id', time_col]
    if 'time_us' in df_events.columns:
        events_merged = events_merged.merge(df_events[['ocel:eid', 'time_us']], on='ocel:eid', how='left')
        sort_cols.append('time_us')

    events_sorted = events_merged.sort_values(by=sort_cols).copy()

    # Get next timestamp and calculate difference
    events_sorted['next_time'] = events_sorted.groupby('base_ta_id')[time_col].shift(-1)

    if pd.api.types.is_datetime64_any_dtype(events_sorted[time_col]):
        events_sorted['duration_to_next'] = (events_sorted['next_time'] - events_sorted[
            time_col]).dt.total_seconds() / 60.0
    else:
        events_sorted['duration_to_next'] = events_sorted['next_time'] - events_sorted[time_col]

    return events_sorted[events_sorted['ocel:activity'].isin(milestones)].copy()


# ==========================================
# 2. STATISTICAL CALCULATIONS
# ==========================================

# Helper for Equal-Tailed Credible Intervals (replaces the old t-distribution encapsulation)
def q025(x): return x.quantile(0.025)


def q975(x): return x.quantile(0.975)


def compute_event_statistics(event_pairs: pd.DataFrame) -> pd.DataFrame:
    """Aggregates event durations and calculates the 95% Credible Interval."""

    aggregations = {'duration': ['mean', 'count', 'std', q025, q975]}
    stats = event_pairs.groupby(['base_activity', 'is_valid']).agg(aggregations).reset_index()

    # Name columns directly for the CI
    stats.columns = ['base_activity', 'is_valid', 'mean', 'count', 'std', 'ci_lower_95', 'ci_upper_95']
    return stats


def compute_flight_statistics(event_pairs: pd.DataFrame) -> pd.DataFrame:
    """Calculates flight-specific statistics including the 95% CI."""

    # removing 'run_X_' prefix
    event_pairs['flight_id'] = event_pairs['base_ta_id'].str.extract(r'run_\d+_(.*)')

    # Apply quantiles directly in the aggregation
    flight_stats = event_pairs.groupby(['flight_id', 'base_activity', 'is_valid'])['duration'].agg(
        ['mean', 'count', 'std', q025, q975]
    ).reset_index()

    flight_stats.columns = ['flight_id', 'base_activity', 'is_valid', 'mean', 'count', 'std', 'ci_lower_95',
                            'ci_upper_95']
    return flight_stats


def compute_health_statistics(df_results: pd.DataFrame) -> pd.DataFrame:
    """Calculates the acceptance rate per simulated flight ID."""
    df = df_results.copy()

    # Extract the base flight ID (e.g., 'TA_10' from 'run_0_TA_10')
    df['flight_id'] = df['ocel:oid'].str.extract(r'run_\d+_(.*)')

    # Group and calculate
    health_stats = df.groupby('flight_id').agg(
        total_runs=('is_valid', 'count'),
        valid_runs=('is_valid', 'sum')
    ).reset_index()

    # Calculate percentage success rate -> NEW NAME: acceptance_rate_pct
    health_stats['acceptance_rate_pct'] = (health_stats['valid_runs'] / health_stats['total_runs']) * 100

    return health_stats


# ==========================================
# 3. REPORTING (CONSOLE OUTPUTS)
# ==========================================

def print_overall_summary(df_results: pd.DataFrame):
    print("\n--- Monte Carlo Statistics ---")
    total_tas = len(df_results)
    if total_tas == 0:
        print("No evaluable turnarounds found.")
        return False

    valid_tas = df_results['is_valid'].sum()
    rejected_tas = total_tas - valid_tas

    print(f"Total simulated TAs: {total_tas}")
    print(f"Valid:               {valid_tas}")
    print(f"Rejected:            {rejected_tas}")
    print(f"Rejection Rate:      {(rejected_tas / total_tas) * 100:.2f}%\n")

    df_valid = df_results[df_results['is_valid']]
    df_rejected = df_results[~df_results['is_valid']]

    print(f"Ø Duration Total:    {df_results['sim_duration'].mean():.2f} minutes")
    print(f"Ø Duration Valid:    {df_valid['sim_duration'].mean() if not df_valid.empty else 0.0:.2f} minutes")
    print(f"Ø Duration Rejected: {df_rejected['sim_duration'].mean() if not df_rejected.empty else 0.0:.2f} minutes\n")

    print(f"Ø Delta (Simulated - Real): {df_results['delta'].mean():.2f} minutes")
    return True


def print_detailed_event_stats(event_stats: pd.DataFrame):
    print("\n--- Average Event Durations & 95% Credible Interval ---")

    for activity in event_stats['base_activity'].unique():
        print(f"Event: {activity.upper()}")
        act_data = event_stats[event_stats['base_activity'] == activity]

        # Valid outputs
        valid_row = act_data[act_data['is_valid'] == True]
        if not valid_row.empty:
            v_mean, v_count = valid_row['mean'].values[0], int(valid_row['count'].values[0])

            # Confidence/Credible Interval String
            ci_low, ci_high = valid_row['ci_lower_95'].values[0], valid_row['ci_upper_95'].values[0]
            ci_str = f"| 95% CI: [{ci_low:.2f}, {ci_high:.2f}]" if pd.notna(ci_low) else "| 95% CI: [N/A]"
        else:
            v_mean, v_count, ci_str = 0.0, 0, ""

        # Rejected outputs
        rejected_row = act_data[act_data['is_valid'] == False]
        r_mean = rejected_row['mean'].values[0] if not rejected_row.empty else 0.0
        r_count = int(rejected_row['count'].values[0]) if not rejected_row.empty else 0

        print(f"  Valid:    {v_mean:.2f} Min (n={v_count}) {ci_str}")
        print(f"  Rejected: {r_mean:.2f} Min (n={r_count})")
        print()


def compare_gt_with_ci(event_stats: pd.DataFrame, gt_profile: pd.DataFrame):
    """
    Compares the Ground Truth mean with the 95% Credible Interval (CI)
    of the successfully simulated (valid) events.
    """
    print("\n--- Ground Truth vs. Simulation ---")

    if gt_profile is None or gt_profile.empty:
        print("No Ground Truth profile provided. Skipping check.")
        return

    valid_stats = event_stats[event_stats['is_valid'] == True].copy()
    comparison_df = valid_stats.merge(gt_profile, on='base_activity', how='inner')

    if comparison_df.empty:
        print("No matches found between simulated events and GT profile.")
        return

    # Check if the GT mean is within the CI
    comparison_df['in_ci'] = comparison_df.apply(
        lambda row: row['ci_lower_95'] <= row['gt_mean'] <= row['ci_upper_95']
        if pd.notna(row['ci_lower_95']) and pd.notna(row['ci_upper_95']) else False,
        axis=1
    )

    for index, row in comparison_df.iterrows():
        status = "[PASS]" if row['in_ci'] else "[FAIL]"
        print(f"{status} {row['base_activity'].upper()}:")
        print(f"    GT Mean: {row['gt_mean']:.2f} Min")
        print(f"    Sim CI:  [{row['ci_lower_95']:.2f}, {row['ci_upper_95']:.2f}]")

    total_checks = len(comparison_df)
    passed_checks = comparison_df['in_ci'].sum()
    failed_checks = total_checks - passed_checks
    ratio_percentage = (passed_checks / total_checks) * 100

    print()
    print(f"Successful (Pass):  {passed_checks}")
    print(f"Failed (Fail)    :  {failed_checks}")
    print(f"Pass/Fail Ratio  :  {passed_checks}/{total_checks} ({ratio_percentage:.1f}%)")

    return comparison_df


# ==========================================
# 4. MAIN FUNCTION (ORCHESTRATOR)
# ==========================================

def calculate_statistics(df_results: pd.DataFrame, df_events: pd.DataFrame, df_e2o: pd.DataFrame,
                         gt_profile: pd.DataFrame = None):
    """
    Calculates rejection rate, means, and confidence intervals based on the evaluation.
    Controls the evaluation of the turnarounds: preparation, calculation, and reporting.
    """
    if not print_overall_summary(df_results):
        return

    # Prepare data
    event_pairs = extract_event_pairs(df_events, df_e2o, df_results)

    # CALCULATION: MILESTONES (TIME TO NEXT EVENT)
    milestones = extract_milestones(df_events, df_e2o, df_results, ['accept TA', 'start Finalization'])

    # Calculate statistics
    event_stats = compute_event_statistics(event_pairs)
    flight_stats = compute_flight_statistics(event_pairs)

    health_stats = compute_health_statistics(df_results)

    # Aggregate milestones
    ms_stats = milestones.groupby(['ocel:activity', 'is_valid'])['duration_to_next'].agg(
        ['mean', 'count', 'std']).reset_index()

    print_detailed_event_stats(event_stats)

    gt_comp_df = None
    if gt_profile is not None:
        gt_comp_df = compare_gt_with_ci(event_stats, gt_profile)

        # --- NEU: Wir packen den blinden Passagier wieder aus ---
        if 'flight_data' in gt_profile.attrs:
            gt_flight_profile = gt_profile.attrs['flight_data']

            # Mergen und Pass/Fail (gt_in_ci) berechnen
            flight_stats = pd.merge(flight_stats, gt_flight_profile, on=['flight_id', 'base_activity'], how='left')

            if 'ci_lower_95' in flight_stats.columns and 'ci_upper_95' in flight_stats.columns:
                flight_stats['gt_in_ci'] = (flight_stats['gt_duration'] >= flight_stats['ci_lower_95']) & \
                                           (flight_stats['gt_duration'] <= flight_stats['ci_upper_95'])

    # FLIGHT-SPECIFIC CONFIDENCE INTERVALS
    print("\n--- Generating Flight Specific Statistics ---")

    print("(Preview)")
    preview_df = flight_stats[flight_stats['is_valid'] == True].head(4)
    print(preview_df[['flight_id', 'base_activity', 'mean', 'count', 'ci_lower_95', 'ci_upper_95']].to_string(
        index=False))

    # EXCEL EXPORT
    export_to_excel(df_results, flight_stats, health_stats, gt_comp_df,
                    filename="data/Turnaround_Evaluation_Results.xlsx")

    return event_stats, flight_stats, ms_stats