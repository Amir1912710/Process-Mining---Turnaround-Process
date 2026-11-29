from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition


class Catering:
    def __init__(self, master_cpn: CPN, p_start_cat: Place, p_cat_done: Place,
                 p_cabin_key: Place, p_catering_trucks: Place):
        self.cpn = master_cpn

        # --- EXTERNAL PORTS
        self.p_in = p_start_cat
        self.p_out = p_cat_done
        self.p_cabin_key = p_cabin_key
        self.p_catering_trucks = p_catering_trucks

        # --- INTERNAL PLACES  ---
        self.p_job_active = Place("catering active", self.p_in.colorset)
        self.p_key_in_use = Place("cabin key in use", self.p_cabin_key.colorset)
        self.p_truck_in_use = Place("catering truck in use", self.p_catering_trucks.colorset)

        for p in [self.p_job_active, self.p_key_in_use, self.p_truck_in_use]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # 1. START CATERING
        # ==========================================
        t_start = Transition(
            "Catering Start",
            variables=["job", "key", "res"],
            guard=lambda b: (
                # Partial Binding abfangen
                    'job' not in b or 'key' not in b or 'res' not in b or (

                # Statische Typ- und Status-Prüfungen
                    b['res'].get('RES_TYPE') == 'CATERING_TRUCK' and
                    b['res'].get('TA_ID') is None and
                    b['key'].get('RES_TYPE') == 'CABIN_KEY' and

                    # ID-Abgleich der Token
                    b['key'].get('TA_ID') == b['job'].get('TA_ID')
            )
            )
        )
        self.cpn.add_transition(t_start)

        # Arcs: Start
        self.cpn.add_arc(Arc(self.p_in, t_start, "job"))
        self.cpn.add_arc(Arc(self.p_cabin_key, t_start, "key"))
        self.cpn.add_arc(Arc(self.p_catering_trucks, t_start, "res"))

        self.cpn.add_arc(Arc(t_start, self.p_job_active, "job @+ get_catering_duration(job)"))
        self.cpn.add_arc(Arc(t_start, self.p_key_in_use, "key"))
        self.cpn.add_arc(Arc(t_start, self.p_truck_in_use, "{**res, 'TA_ID': job.get('TA_ID', 'UNKNOWN')}")) # Truck bekommt Stempel
        # ==========================================
        # 2. END CATERING
        # ==========================================
        t_end = Transition(
            "Catering End",
            variables=["job", "key", "res"],
            guard=lambda b: (
                #  Partial Binding abfangen
                    'job' not in b or 'key' not in b or 'res' not in b or (

                #  Chained Comparison für alle drei IDs
                    b['job'].get('TA_ID') == b['key'].get('TA_ID') == b['res'].get('TA_ID')
            )
            )
        )
        self.cpn.add_transition(t_end)

        self.cpn.add_arc(Arc(self.p_job_active, t_end, "job"))
        self.cpn.add_arc(Arc(self.p_key_in_use, t_end, "key"))
        self.cpn.add_arc(Arc(self.p_truck_in_use, t_end, "res"))

        self.cpn.add_arc(Arc(t_end, self.p_out, "job"))
        self.cpn.add_arc(Arc(t_end, self.p_cabin_key, "key"))
        self.cpn.add_arc(Arc(t_end, self.p_catering_trucks, "{**res, 'TA_ID': None}")) # Stempel löschen