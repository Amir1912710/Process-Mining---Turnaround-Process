import pandas as pd
import random
from cpnpy.cpn.cpn_imp import Marking
from cpns.durations import get_ramp_plan

def get_initial_marking(df_filtered: pd.DataFrame, timed: bool = True) -> Marking:
    m = Marking()

    timestamp_list = df_filtered['arrival_minutes'].tolist()

    ac_raw_list = []

    for row in df_filtered.itertuples():
        raw_id = str(row.turnaround_id).replace("#", "").strip()
        ta_id = f"TA_{raw_id}"
        ac_type = str(row.aircraftType)
        pos_name = str(row.positionName).lower()
        position = "PIER" if "gebäude" in pos_name else "REMOTE"
        real_duration = round(float(row.real_duration), 2)

        # Stochastic is triggered at every call
        lcc = random.random() < 0.04 if position == "REMOTE" else False
        prm = random.random() < 0.85

        if lcc:
            cargo_in = cargo_out = False
        else:
            cargo_in = random.random() < 0.85
            cargo_out = random.random() < 0.85

        ac_raw_list.append({
            "TA_ID": ta_id,
            "AC_TYPE": ac_type,
            "POSITION": position,
            "GATE_ID": None,
            "LCC": lcc,
            "PRM": prm,
            "CARGO_IN": cargo_in,
            "CARGO_OUT": cargo_out,
            "DUR": real_duration
        })

    if timed:
        # Standard-Verhalten für Simulation: Mit Timestamps
        m.set_tokens("AC in-block", tokens=ac_raw_list, timestamps=timestamp_list)
    else:
        # Verifikations-Verhalten: Ohne Timestamps
        m.set_tokens("AC in-block", tokens=ac_raw_list)

    # ---------------------------------------------------------
    # Static Resources
    # ---------------------------------------------------------
    m.set_tokens("gate available", [
        {"GATE_ID": "G1", "POSITION": "PIER"},
        {"GATE_ID": "G2", "POSITION": "REMOTE"}
    ])

    m.set_tokens("PBE available", [
        {"PBE_ID": "PBE_G1", "GATE_ID": "G1", "PBE_TYPE": "PBB"},
        {"PBE_ID": "PBE_G2", "GATE_ID": "G2", "PBE_TYPE": "STAIRS"}
    ])
    
    m.set_tokens("fuel trucks", [{"RES_ID": "FUEL_TRUCK_1", "RES_TYPE": "FUEL_TRUCK", "TA_ID": None}])
    m.set_tokens("catering trucks", [{"RES_ID": "CATERING_TRUCK_1", "RES_TYPE": "CATERING_TRUCK", "TA_ID": None}])
    m.set_tokens("cleaning teams", [{"RES_ID": "CLEANING_TEAM_1", "RES_TYPE": "CLEANING_TEAM", "TA_ID": None}])
    m.set_tokens("lift loaders", [{"RES_ID": "CARGO_LIFT_LOADER_1", "RES_TYPE": "CARGO_LIFT_LOADER", "TA_ID": None}])
    m.set_tokens("baggage conveyors", [{"RES_ID": "BAGGAGE_CONVEYOR_1", "RES_TYPE": "BAGGAGE_CONVEYOR", "TA_ID": None}])
    m.set_tokens("water trucks", [{"RES_ID": "WATER_TRUCK_1", "RES_TYPE": "WATER_TRUCK", "TA_ID": None}])

    plans_raw = []
    for ac in ac_raw_list:
        plan = get_ramp_plan(ac)
        # Die ursprüngliche TA_ID (z.B. 'TA_8') bleibt im Dict als Foreign Key erhalten!
        # Wir geben dem Plan jetzt aber seine EIGENE globale ID:
        plan["PLAN_ID"] = f"{ac['TA_ID']}_PLAN"
        plans_raw.append(plan)

    m.set_tokens("ramp plans", plans_raw)

    return m