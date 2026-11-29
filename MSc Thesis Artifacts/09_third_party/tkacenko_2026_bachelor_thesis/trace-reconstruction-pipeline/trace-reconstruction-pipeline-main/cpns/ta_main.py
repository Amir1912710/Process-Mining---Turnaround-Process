from cpnpy.cpn.cpn_imp import Place, Arc

from src.my_cpn_imp import CPN, Transition

from cpns.colorsets import colorsets
from cpns.ta_fueling import Fueling
from cpns.ta_deboarding import Deboarding
from cpns.ta_boarding import Boarding
from cpns.ta_catering import Catering
from cpns.ta_cleaning import Cleaning
from cpns.ta_cargo import Cargo
from cpns.ta_baggage import Baggage
from cpns.ta_water import Water


def build_net() -> CPN:
    cpn = CPN()

    # ==========================================
    # 1. GLOBAL PLACES
    # ==========================================
    p_ac_accepted = Place("AC accepted", colorsets["AC"])
    p_ac_in = Place("AC in-block", colorsets["AC"])
    p_gate_avail = Place("gate available", colorsets["GATE"])
    p_gate_in_use = Place("gate in use", colorsets["GATE"])
    p_ac_parking = Place("AC parking", colorsets["AC"])
    p_ac_dep = Place("AC departure", colorsets["AC"])

    p_pbe_avail = Place("PBE available", colorsets["PBE"])
    p_pbe_attached = Place("PBE attached", colorsets["PBE"])

    p_ramp_plans = Place("ramp plans", colorsets["PLAN"])

    p_cargo_start = Place("cargo start", colorsets["JOB"])
    p_cargo_done = Place("cargo done", colorsets["JOB"])
    p_lift_loaders = Place("lift loaders", colorsets["RES"])

    p_baggage_start = Place("baggage start", colorsets["JOB"])
    p_baggage_done = Place("baggage done", colorsets["JOB"])
    p_baggage_conveyors = Place("baggage conveyors", colorsets["RES"])

    p_water_start = Place("water servicing start", colorsets["JOB"])
    p_water_done = Place("water servicing done", colorsets["JOB"])
    p_water_trucks = Place("water trucks", colorsets["RES"])

    p_cabin_start = Place("cabin start", colorsets["JOB"])
    p_boarding_signal = Place("boarding signal for baggage", colorsets["AC"])
    p_cabin_empty = Place("cabin empty", colorsets["JOB"])

    p_start_clean = Place("start cleaning", colorsets["JOB"])
    p_start_cat = Place("start catering", colorsets["JOB"])
    p_start_fuel = Place("start fueling", colorsets["JOB"])

    p_clean_done = Place("cleaning done", colorsets["JOB"])
    p_cat_done = Place("catering done", colorsets["JOB"])
    p_fuel_done = Place("fueling done", colorsets["JOB"])

    p_ready_for_boarding = Place("ready for boarding", colorsets["JOB"])
    p_cabin_done = Place("cabin done", colorsets["JOB"])

    p_cabin_key = Place("cabin key", colorsets["RES"])

    # The specific resource pools
    p_fuel_trucks = Place("fuel trucks", colorsets["RES"])
    p_catering_trucks = Place("catering trucks", colorsets["RES"])
    p_cleaning_teams = Place("cleaning teams", colorsets["RES"])

    p_ready_pushback = Place("AC ready for pushback", colorsets["AC"])

    global_places = [
        p_ac_in, p_gate_avail, p_ac_parking, p_ac_dep,
        p_pbe_avail, p_pbe_attached, p_cabin_start, p_cabin_empty,
        p_start_clean, p_cargo_start, p_start_cat, p_start_fuel, p_ac_accepted, p_ready_pushback,
        p_clean_done, p_cat_done, p_fuel_done, p_water_start, p_water_done, p_water_trucks,
        p_ready_for_boarding, p_cabin_done, p_cargo_done, p_cabin_key, p_lift_loaders, p_ramp_plans, p_gate_in_use,
        p_fuel_trucks, p_catering_trucks, p_cleaning_teams, p_baggage_start, p_baggage_done, p_baggage_conveyors, p_boarding_signal
    ]
    for p in global_places:
        cpn.add_place(p)

    # ==========================================
    # 2. TOP-LEVEL TRANSITIONs
    # ==========================================
    t_accept_ta = Transition(
        "accept AC",
        variables=["ac", "gate"],
        guard="('ac' not in locals() or 'gate' not in locals() or ac.get('POSITION') == gate.get('POSITION'))"
    )

    t_start_ta = Transition(
        "tau_start_TA",
        variables=["ac"],
        guard="('ac' not in locals()) or locals()['ac'].get('TA_ID') is not None"
        #guard=lambda b: 'ac' not in b or b['ac'].get('TA_ID') is not None
    )

    t_split_services = Transition("tau_split_services", variables=["job"])

    t_merge_services = Transition(
        "tau_merge_services",
        variables=["job_f", "job_cl", "job_cat", "ac_park"],

        guard=lambda b: (
                'job_f' not in b or
                all(
                    var not in b or b['job_f'].get('TA_ID') == b[var].get('TA_ID')
                    for var in ['job_cl', 'job_cat', 'ac_park']
                )
        )
    )

    t_start_finalization = Transition(
        "start Finalization",
        # Engpass zuerst
        variables=["job_baggage", "job_cabin", "job_cargo", "job_water", "key", "plan", "ac_park"],

        guard=lambda b: (
                'job_baggage' not in b or

                all(
                    var not in b or b['job_baggage'].get('TA_ID') == b[var].get('TA_ID')
                    for var in ['job_cabin', 'job_cargo', 'job_water', 'key', 'plan', 'ac_park']
                )
        )
    )

    t_off_block = Transition(
        "AC off-block",
        variables=["ac_park", "gate"],
        guard="('ac' not in locals()) or locals()['ac'].get('TA_ID') is not None and"
              "('gate' not in locals() or locals()['ac'].get('GATE_ID') == locals()['gate'].get('GATE_ID'))"
    )

    for t in [t_accept_ta, t_start_ta, t_split_services, t_merge_services, t_start_finalization, t_off_block]:
        cpn.add_transition(t)

    # ==========================================
    # 3. TOP-LEVEL ARCS
    # ==========================================
    cpn.add_arc(Arc(p_ac_in, t_accept_ta, "ac"))
    cpn.add_arc(Arc(p_gate_avail, t_accept_ta, "gate"))
    cpn.add_arc(Arc(t_accept_ta, p_ac_accepted, "{**ac, 'GATE_ID': gate.get('GATE_ID', 'UNKNOWN')} @+ get_acceptance_duration(ac)"))
    cpn.add_arc(Arc(t_accept_ta, p_gate_in_use, "gate"))

    cpn.add_arc(Arc(p_ac_accepted, t_start_ta, "ac"))
    cpn.add_arc(Arc(t_start_ta, p_ac_parking, "ac"))
    cpn.add_arc(Arc(t_start_ta, p_cargo_start, "{**ac, 'JOB_ID': ac['TA_ID'] + '_CARGO', 'jobtype': 'CARGO'}"))
    cpn.add_arc(Arc(t_start_ta, p_baggage_start, "{**ac, 'JOB_ID': ac['TA_ID'] + '_BAGGAGE', 'jobtype': 'BAGGAGE'}"))

    cpn.add_arc(Arc(t_start_ta, p_water_start,
                    "{**ac, 'JOB_ID': ac['TA_ID'] + '_WATER', 'jobtype': 'WATER'}"))

    #CABIN
    cpn.add_arc(Arc(t_start_ta, p_cabin_start,
                    "{**ac, 'JOB_ID': ac['TA_ID'] + '_DEBOARDING', 'jobtype': 'DEBOARDING'}"))

    cpn.add_arc(Arc(t_start_ta, p_cabin_key,
                    "{'TA_ID': ac.get('TA_ID', 'UNKNOWN'), 'RES_ID': ac.get('TA_ID', 'UNKNOWN') + '_CABIN_KEY', 'RES_TYPE': 'CABIN_KEY'}"))

    cpn.add_arc(Arc(p_cabin_empty, t_split_services, "job"))
    cpn.add_arc(Arc(t_split_services, p_start_clean, "{**job, 'JOB_ID': job['TA_ID'] + '_CLEAN', 'jobtype': 'CLEANING'}"))
    cpn.add_arc(Arc(t_split_services, p_start_cat,
                    "{**job, 'JOB_ID': job['TA_ID'] + '_CAT', 'jobtype': 'CATERING'}"))
    cpn.add_arc(Arc(t_split_services, p_start_fuel,
                    "{**job, 'JOB_ID': job['TA_ID'] + '_FUEL', 'jobtype': 'FUELING'}"))

    #MERGE
    cpn.add_arc(Arc(p_clean_done, t_merge_services, "job_cl"))
    cpn.add_arc(Arc(p_cat_done, t_merge_services, "job_cat"))
    cpn.add_arc(Arc(p_fuel_done, t_merge_services, "job_f"))
    cpn.add_arc(Arc(t_merge_services, p_ready_for_boarding, "{**job_cl, 'JOB_ID': job_cl['TA_ID'] + '_BOARDING', 'jobtype': 'BOARDING'}"))

    # updating PRM
    cpn.add_arc(Arc(p_ac_parking, t_merge_services, "ac_park"))
    cpn.add_arc(Arc(t_merge_services, p_ac_parking, "{**ac_park, 'PRM': random.random() < 0.85}"))

    cpn.add_arc(Arc(p_ac_parking, t_start_finalization, "ac_park"))
    cpn.add_arc(Arc(p_cabin_done, t_start_finalization, "job_cabin"))
    cpn.add_arc(Arc(p_cabin_key, t_start_finalization, "key"))
    cpn.add_arc(Arc(p_baggage_done, t_start_finalization, "job_baggage"))
    cpn.add_arc(Arc(p_cargo_done, t_start_finalization, "job_cargo"))
    cpn.add_arc(Arc(p_water_done, t_start_finalization, "job_water"))
    cpn.add_arc(Arc(p_ramp_plans, t_start_finalization, "plan"))

    cpn.add_arc(Arc(t_start_finalization, p_ready_pushback, "ac_park @+ get_finalization_duration(ac_park)"))

    cpn.add_arc(Arc(p_ready_pushback, t_off_block, "ac_park"))
    cpn.add_arc(Arc(p_gate_in_use, t_off_block, "gate"))

    cpn.add_arc(Arc(t_off_block, p_ac_dep, "ac_park"))
    cpn.add_arc(Arc(t_off_block, p_gate_avail,"gate"))

    # ==========================================
    # 4. MODULES
    # ==========================================
    Fueling(master_cpn=cpn, p_fuel_start=p_start_fuel, p_fuel_done=p_fuel_done,
            p_fuel_trucks=p_fuel_trucks).build()

    deboarding_net = Deboarding(master_cpn=cpn, p_cabin_start=p_cabin_start, p_cabin_empty=p_cabin_empty,
                                p_pbe_avail=p_pbe_avail, p_pbe_attached=p_pbe_attached)
    deboarding_net.build()

    boarding_net = Boarding(master_cpn=cpn, p_ready_for_boarding=p_ready_for_boarding, p_cabin_done=p_cabin_done,
                            p_pbe_attached=p_pbe_attached, p_pbe_avail=p_pbe_avail, p_ac_parking=p_ac_parking, p_boarding_signal=p_boarding_signal)
    boarding_net.build()

    Catering(master_cpn=cpn, p_start_cat=p_start_cat, p_cat_done=p_cat_done,
             p_cabin_key=p_cabin_key,
             p_catering_trucks=p_catering_trucks).build()

    Cleaning(master_cpn=cpn, p_start_clean=p_start_clean, p_clean_done=p_clean_done,
             p_cabin_key=p_cabin_key,
             p_cleaning_teams=p_cleaning_teams).build()

    Cargo(master_cpn=cpn,
          p_cargo_start=p_cargo_start,
          p_cargo_done=p_cargo_done,
          p_lift_loaders=p_lift_loaders,
          p_ramp_plans=p_ramp_plans).build()

    Baggage(master_cpn=cpn,
            p_baggage_start=p_baggage_start,
            p_baggage_done=p_baggage_done,
            p_baggage_conveyors=p_baggage_conveyors,
            p_boarding_signal=p_boarding_signal,
            p_ramp_plans=p_ramp_plans).build()

    Water(master_cpn=cpn,
          p_water_start=p_water_start,
          p_water_done=p_water_done,
          p_water_trucks=p_water_trucks).build()

    return cpn