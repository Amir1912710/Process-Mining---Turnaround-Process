from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition
from cpns.colorsets import colorsets


class Fueling:
    def __init__(self, master_cpn: CPN, p_fuel_start: Place, p_fuel_done: Place, p_fuel_trucks: Place):
        self.cpn = master_cpn

        self.p_in = p_fuel_start
        self.p_out = p_fuel_done
        self.p_fuel_trucks = p_fuel_trucks

        self.p_job_active = Place("fueling active", colorsets["JOB"])
        self.p_truck_in_use = Place("fuel truck in use", colorsets["RES"])

        for p in [self.p_job_active, self.p_truck_in_use]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # 1. START FUELING
        # ==========================================
        # Guard ensures that a free truck is taken
        t_start = Transition("Fueling Start", variables=["job", "res"],
                             guard=("('job' not in locals() or 'res' not in locals()) or "
                                    "(locals()['res'].get('RES_TYPE') == 'FUEL_TRUCK' and "
                                    "locals()['res'].get('TA_ID') is None)"))

        self.cpn.add_transition(t_start)

        self.cpn.add_arc(Arc(self.p_in, t_start, "job"))
        self.cpn.add_arc(Arc(self.p_fuel_trucks, t_start, "res"))

        self.cpn.add_arc(Arc(t_start, self.p_job_active, "job @+ get_fueling_duration(job)"))
        self.cpn.add_arc(Arc(t_start, self.p_truck_in_use, "{**res, 'TA_ID': job.get('TA_ID', 'UNKNOWN')}")) #stempel

        # ==========================================
        # 2. END FUELING
        # ==========================================
        t_end = Transition("Fueling End", variables=["job", "res"],
                           guard=("('job' not in locals() or 'res' not in locals()) or "
                                 "locals()['job'].get('TA_ID') == locals()['res'].get('TA_ID')"))

        self.cpn.add_transition(t_end)

        self.cpn.add_arc(Arc(self.p_job_active, t_end, "job"))
        self.cpn.add_arc(Arc(self.p_truck_in_use, t_end, "res"))

        self.cpn.add_arc(Arc(t_end, self.p_out, "job"))
        self.cpn.add_arc(Arc(t_end, self.p_fuel_trucks, "{**res, 'TA_ID': None}")) #release truck