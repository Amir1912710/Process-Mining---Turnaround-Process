from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition
from cpns.colorsets import colorsets


class Baggage:
    def __init__(self, master_cpn: CPN, p_baggage_start: Place, p_baggage_done: Place, p_baggage_conveyors: Place, p_boarding_signal: Place, p_ramp_plans: Place):
        self.cpn = master_cpn
        self.p_in = p_baggage_start
        self.p_out = p_baggage_done
        self.p_baggage_conveyors = p_baggage_conveyors #BAGGAGE_CONVEYOR
        self.p_boarding_signal = p_boarding_signal
        self.p_ramp_plans = p_ramp_plans

        # --- INTERNAL PLACES ---
        self.p_unloading_active = Place("unloading baggage", colorsets["JOB"])
        self.p_baggage_empty = Place("baggage empty", colorsets["JOB"])
        self.p_loading_active = Place("loading baggage", colorsets["JOB"])

        # Resource tracker
        self.p_conveyor_in_use = Place("baggage conveyor in use", colorsets["RES"])

        for p in [self.p_unloading_active, self.p_baggage_empty, self.p_loading_active, self.p_conveyor_in_use]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # PHASE 1: UNLOADING
        # ==========================================f
        t_start_unload = Transition(
            "Unload Baggage Start",
            variables=["job", "res", "plan"],
            guard=lambda b: (
                # Catch partial binding
                    'job' not in b or 'res' not in b or 'plan' not in b or (
                # Resource must be a conveyor and free
                    b['res'].get('RES_TYPE') == 'BAGGAGE_CONVEYOR' and
                    b['res'].get('TA_ID') is None and
                    # ID of job and plan must match
                    b['job'].get('TA_ID') == b['plan'].get('TA_ID')
            )
            )
        )

        t_end_unload = Transition("Unload Baggage End", variables=["job"],
                                  guard="('job' not in locals()) or locals()['job'].get('TA_ID') is not None")

        # ==========================================
        # PHASE 2: LOADING
        # ==========================================
        t_start_load = Transition("Load Baggage Start", variables=["job", "plan"],
                                  guard=("('job' not in locals() or 'plan' not in locals()) or ("  
                                         "locals()['job'].get('TA_ID') is not None and "
                                         "locals()['job'].get('TA_ID') == locals()['plan'].get('TA_ID'))"))

        t_end_load = Transition(
            "Load Baggage End",
            variables=["job", "res", "bag_sync"],
            guard=lambda b: (
                # 1. Catch partial binding
                    'job' not in b or 'res' not in b or 'bag_sync' not in b or (
                # 2. Pythonic chained comparison trick!
                    b['job'].get('TA_ID') == b['res'].get('TA_ID') == b['bag_sync'].get('TA_ID')
            )
            )
        )

        # --- Register transitions ---
        for t in [t_start_unload, t_end_unload, t_start_load, t_end_load]:
            self.cpn.add_transition(t)

        # ==========================================
        # ARCS FOR UNLOADING
        # ==========================================
        self.cpn.add_arc(Arc(self.p_in, t_start_unload, "job"))
        self.cpn.add_arc(Arc(self.p_baggage_conveyors, t_start_unload, "res"))
        self.cpn.add_arc(Arc(self.p_ramp_plans, t_start_unload, "plan"))
        self.cpn.add_arc(Arc(t_start_unload, self.p_ramp_plans, "plan"))
        self.cpn.add_arc(
            Arc(t_start_unload, self.p_conveyor_in_use, "{**res, 'TA_ID': job['TA_ID']}"))  # Conveyor is parked
        self.cpn.add_arc(Arc(t_start_unload, self.p_unloading_active, "job @+ plan['UB']"))

        # End Unload no longer needs a Res-Arc
        self.cpn.add_arc(Arc(self.p_unloading_active, t_end_unload, "job"))
        self.cpn.add_arc(Arc(t_end_unload, self.p_baggage_empty, "job"))

        # ==========================================
        # ARCS FOR LOADING
        # ==========================================
        # Start Load no longer needs a Res-Arc
        self.cpn.add_arc(Arc(self.p_baggage_empty, t_start_load, "job"))
        self.cpn.add_arc(Arc(self.p_ramp_plans, t_start_load, "plan"))
        self.cpn.add_arc(Arc(t_start_load, self.p_ramp_plans, "plan"))
        self.cpn.add_arc(Arc(t_start_load, self.p_loading_active, "job @+ plan['LB']"))

        # End Load collects both again
        self.cpn.add_arc(Arc(self.p_loading_active, t_end_load, "job"))
        self.cpn.add_arc(Arc(self.p_conveyor_in_use, t_end_load, "res"))  # Arc from in_use place
        self.cpn.add_arc(Arc(t_end_load, self.p_out, "job"))
        self.cpn.add_arc(Arc(self.p_boarding_signal, t_end_load, "bag_sync"))
        self.cpn.add_arc(Arc(t_end_load, self.p_baggage_conveyors, "{**res, 'TA_ID': None}"))  # Conveyor is free again