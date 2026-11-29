import pandas as pd


def precompute_excel_data(file_path: str, test_limit: int = None):
    """
    Loads the Excel file once, filters for narrowbodies (A320/B737 family),
    extracts the start times, and calculates the real duration per turnaround.
    """
    print()
    print("Pre-computing ...")
    df = pd.read_excel(file_path, engine='openpyxl')

    # Data cleaning
    df['event_name'] = df['event_name'].astype(str).str.strip()
    df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True)

    # Ensure the column exists and values are cleanly formatted
    if 'aircraftType' in df.columns:
        df['aircraftType'] = df['aircraftType'].astype(str).str.strip().str.upper()
    else:
        raise KeyError("The column 'aircraftType' was not found in the Excel file.")

    # Define whitelist set for narrowbodies
    narrowbody_types = {
        # --- Airbus A320 Family (Ceo) ---
        'A318', 'A319', 'A320', 'A321',
        'A32A', 'A32B', 'A32Q',

        # --- Airbus A320 Family (Neo) ---
        'A319NEO', 'A320NEO', 'A321NEO',
        'A321LR', 'A321XLR',
        'A19N', 'A20N', 'A21N',
        'A32N',
        'BCS3',

        # --- Boeing 737 Next Generation (NG) ---
        '737-600', '737-700', '737-800', '737-900',
        'B736', 'B737', 'B738', 'B739', 'B73G', 'B73H',
        '736', '737', '738', '739',

        # --- Boeing 737 MAX ---
        '737 MAX 7', '737 MAX 8', '737 MAX 9', '737 MAX 10',
        '737-7', '737-8', '737-9', '737-10',
        'B37M', 'B38M', 'B39M', 'B3XM'
    }

    # Keep only allowed types
    df = df[df['aircraftType'].isin(narrowbody_types)].copy()

    start_events = ['AC_ONCHOCKS_START', 'AC_CHOCKSON_START', 'AC__ONCHOCKS_START']

    only_starts = df[df['event_name'].isin(start_events)]

    # global_start is now set based on the first narrowbody flight
    if only_starts.empty:
        print("Warning: No start events found after filtering for narrowbodies!")
        return pd.DataFrame(), None, None

    global_start = only_starts['timestamp'].min().normalize()

    if test_limit is not None:
        unique_tas = df['turnaround_id'].dropna().unique()[:test_limit]
        df = df[df['turnaround_id'].isin(unique_tas)].copy()

    # ---------------------------------------------------------
    # Determine start, end, and duration
    # ---------------------------------------------------------
    end_events = ['AC_ONCHOCKS_END', 'AC__ONCHOCKS_END']

    only_starts = df[df['event_name'].isin(start_events)]
    only_ends = df[df['event_name'].isin(end_events)]

    # Find the earliest start time and latest end time per TA
    starts_agg = only_starts.groupby('turnaround_id')['timestamp'].min().reset_index(name='start_time')
    ends_agg = only_ends.groupby('turnaround_id')['timestamp'].max().reset_index(name='end_time')

    # Merge start and end
    durations = pd.merge(starts_agg, ends_agg, on='turnaround_id', how='inner')
    durations['real_duration'] = (durations['end_time'] - durations['start_time']).dt.total_seconds() / 60.0

    # Create relevant_events
    relevant_events = only_starts.drop_duplicates(subset=['turnaround_id']).copy()
    relevant_events = pd.merge(relevant_events, durations[['turnaround_id', 'real_duration']], on='turnaround_id',
                               how='inner')

    # Calculate relative minutes
    relevant_events['relative_minutes'] = (relevant_events['timestamp'] - global_start).dt.total_seconds() / 60.0

    # ---------------------------------------------------------
    # PREPARE CACHE FOR INITIAL MARKING
    # ---------------------------------------------------------
    init_marking_data = relevant_events.copy()
    init_marking_data.rename(columns={'relative_minutes': 'arrival_minutes'}, inplace=True)

    print(
        f"Pre-computing completed. Initial markings created for {init_marking_data['turnaround_id'].nunique()} turnarounds (widebodies excluded). \n")

    gt_mapping = {
        'CATERINGTRUCK_ONPOSITION_START': 'catering',
        'FUELINGTRUCK_ONPOSITION_START': 'fueling',
        'WATERTRUCK_ONPOSITION_START': 'water servicing',
        'CLEANINGMINIBUS_ONPOSITION_START': 'cleaning',
        'STAIRWAY_DEBOARDING_START': 'deboarding',
        'BAGGAGE_FRONT_OFFLOAD_START': 'unload baggage',
        'ULD_OUT_START': 'unload cargo',
        'STAIRWAY_BOARDING_START': 'boarding',
        'BAGGAGE_FRONT_ONLOAD_START': 'load baggage',
        'ULDHIGHLOADER_ONPOSITION_START': 'load cargo'
    }

    df_mapped = df.copy()
    df_mapped['base_activity'] = df_mapped['event_name'].map(gt_mapping)
    df_filtered_gt = df_mapped.dropna(subset=['base_activity']).copy()
    df_filtered_gt['Duration'] = pd.to_numeric(df_filtered_gt['Duration'], errors='coerce')

    gt_profile = df_filtered_gt.groupby('base_activity')['Duration'].mean().reset_index()
    gt_profile.rename(columns={'Duration': 'gt_mean'}, inplace=True)

    gt_flight_profile = df_filtered_gt.groupby(['turnaround_id', 'base_activity'])['Duration'].first().reset_index()

    gt_flight_profile['turnaround_id'] = gt_flight_profile['turnaround_id'].astype(str).str.replace('#', 'TA_')

    gt_flight_profile.rename(columns={'turnaround_id': 'flight_id', 'Duration': 'gt_duration'}, inplace=True)
    gt_profile.attrs['flight_data'] = gt_flight_profile

    return init_marking_data, global_start, gt_profile