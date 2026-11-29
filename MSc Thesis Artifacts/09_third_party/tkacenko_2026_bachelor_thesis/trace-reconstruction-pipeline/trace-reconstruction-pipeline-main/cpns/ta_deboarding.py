from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition
from cpns.colorsets import colorsets


class Deboarding:
    def __init__(self, master_cpn: CPN,
                 p_cabin_start: Place, p_cabin_empty: Place,
                 p_pbe_avail: Place, p_pbe_attached: Place):
        self.cpn = master_cpn

        # --- EXTERNAL PORTS ---
        self.p_in = p_cabin_start
        self.p_out = p_cabin_empty
        self.p_pbe_avail = p_pbe_avail
        self.p_pbe_attached = p_pbe_attached

        # --- INTERNAL PLACES  ---
        self.p_deboarding_active = Place("deboarding active", colorsets["JOB"])

        for p in [self.p_deboarding_active]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # 1. START DEBOARDING
        # ==========================================
        t_start_deboarding = Transition(
            "Deboarding Start",
            variables=["job", "res_pbe"],
            guard=("('job' not in locals() or 'res_pbe' not in locals()) or "
                   "locals()['job'].get('GATE_ID') == locals()['res_pbe'].get('GATE_ID')")
        )

        self.cpn.add_transition(t_start_deboarding)

        self.cpn.add_arc(Arc(self.p_in, t_start_deboarding, "job"))
        self.cpn.add_arc(Arc(self.p_pbe_avail, t_start_deboarding, "res_pbe"))

        self.cpn.add_arc(Arc(t_start_deboarding, self.p_deboarding_active, "job @+ get_deboarding_duration(job)"))
        self.cpn.add_arc(Arc(t_start_deboarding, self.p_pbe_attached, "res_pbe"))  # PBB wird attached

        # ==========================================
        # 2. END DEBOARDING
        # ==========================================

        t_end_deboarding = Transition("Deboarding End", variables=["job"])

        self.cpn.add_transition(t_end_deboarding)

        # Arcs für normales Ende
        self.cpn.add_arc(Arc(self.p_deboarding_active, t_end_deboarding, "job"))
        self.cpn.add_arc(Arc(t_end_deboarding, self.p_out, "job"))
