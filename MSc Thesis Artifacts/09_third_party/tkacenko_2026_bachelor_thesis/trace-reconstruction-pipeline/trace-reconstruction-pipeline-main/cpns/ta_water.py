from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition
from cpns.colorsets import colorsets


class Water:
    def __init__(self, master_cpn: CPN, p_water_start: Place, p_water_done: Place, p_water_trucks: Place):
        self.cpn = master_cpn

        self.p_in = p_water_start
        self.p_out = p_water_done
        self.p_water_trucks = p_water_trucks

        self.p_water_active = Place("water servicing active", colorsets["JOB"])
        self.p_truck_in_use = Place("water truck in use", colorsets["RES"])

        for p in [self.p_water_active, self.p_truck_in_use]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # 1. START WATER
        # ==========================================
        t_start_water = Transition(
            "Water Servicing Start",
            variables=["job", "res"],
            guard=("('job' not in locals() or 'res' not in locals()) or "
                   "(locals()['res'].get('RES_TYPE') == 'WATER_TRUCK' and "
                   "locals()['res'].get('TA_ID') is None)")
        )
        self.cpn.add_transition(t_start_water)

        self.cpn.add_arc(Arc(self.p_in, t_start_water, "job"))
        self.cpn.add_arc(Arc(self.p_water_trucks, t_start_water, "res"))

        self.cpn.add_arc(Arc(t_start_water, self.p_water_active, "job @+ get_watering_duration(job)"))
        self.cpn.add_arc(Arc(t_start_water, self.p_truck_in_use, "{**res, 'TA_ID': job['TA_ID']}"))

        # ==========================================
        # 2. END WATER
        # ==========================================
        t_end_water = Transition(
            "Water Servicing End",
            variables=["job", "res"],
            guard=("('job' not in locals() or 'res' not in locals()) or "
                   "locals()['job'].get('TA_ID') == locals()['res'].get('TA_ID')")  # Abgleich Job & Truck
        )

        self.cpn.add_transition(t_end_water)

        self.cpn.add_arc(Arc(self.p_water_active, t_end_water, "job"))
        self.cpn.add_arc(Arc(self.p_truck_in_use, t_end_water, "res"))

        self.cpn.add_arc(Arc(t_end_water, self.p_out, "job"))
        self.cpn.add_arc(Arc(t_end_water, self.p_water_trucks, "{**res, 'TA_ID': None}"))  # Truck wieder freigeben