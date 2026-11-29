from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition
from cpns.colorsets import colorsets

"""
if I ever implement a boarding skip (e.g., for pure cargo ACs), there will probably be a deadlock at cargo 
because it waits for the boarding signal.
"""

class Boarding:
    def __init__(self, master_cpn: CPN,
                 p_ready_for_boarding: Place, p_cabin_done: Place,
                 p_pbe_attached: Place, p_pbe_avail: Place, p_ac_parking: Place, p_boarding_signal: Place) :
        """
        Controls the boarding and releases the PBB at the end.
        """
        self.cpn = master_cpn

        # --- EXTERNAL PORTS ---
        self.p_in = p_ready_for_boarding
        self.p_out = p_cabin_done
        self.p_pbe_attached = p_pbe_attached
        self.p_pbe_avail = p_pbe_avail
        self.p_ac_parking = p_ac_parking
        self.p_boarding_signal = p_boarding_signal

        # --- INTERNAL PLACES ---
        self.p_boarding_active = Place("boarding active", colorsets["JOB"])

        for p in [self.p_boarding_active]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # 1. START BOARDING
        # ==========================================
        t_start_boarding = Transition(
            "Boarding Start",
            variables=["job", "ac_park"],
            guard="job.get('TA_ID') == ac_park.get('TA_ID')"
        )

        self.cpn.add_transition(t_start_boarding)

        # Arcs für Start
        self.cpn.add_arc(Arc(self.p_in, t_start_boarding, "job"))
        self.cpn.add_arc(Arc(self.p_ac_parking, t_start_boarding, "ac_park"))
        self.cpn.add_arc(Arc(t_start_boarding, self.p_ac_parking, "ac_park")) #return ac_park
        self.cpn.add_arc(Arc(t_start_boarding, self.p_boarding_active, "job @+ get_boarding_duration(job, ac_park.get('PRM', False))"))

        # ==========================================
        # 2. END BOARDING (PBB gets removed)
        # ==========================================
        t_end_boarding = Transition(
            "Boarding End",
            variables=["job", "pbe"],
            guard=("('job' not in locals() or 'pbe' not in locals()) or "
                   "locals()['job'].get('GATE_ID') == locals()['pbe'].get('GATE_ID')")
        )

        self.cpn.add_transition(t_end_boarding)

        # Arcs for End
        self.cpn.add_arc(Arc(self.p_boarding_active, t_end_boarding, "job"))
        self.cpn.add_arc(Arc(self.p_pbe_attached, t_end_boarding, "pbe"))

        self.cpn.add_arc(Arc(t_end_boarding, self.p_out, "job"))
        self.cpn.add_arc(Arc(t_end_boarding, self.p_boarding_signal, "job")) #Baggage may only finalize once Boarding is completed
        self.cpn.add_arc(Arc(t_end_boarding, self.p_pbe_avail, "pbe"))