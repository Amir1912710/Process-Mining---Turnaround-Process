from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition
from cpns.colorsets import colorsets


class Cargo:
    def __init__(self, master_cpn: CPN, p_cargo_start: Place, p_cargo_done: Place, p_lift_loaders: Place, p_ramp_plans: Place):
        self.cpn = master_cpn
        self.p_in = p_cargo_start
        self.p_out = p_cargo_done
        self.p_lift_loaders = p_lift_loaders
        self.p_ramp_plans = p_ramp_plans

        # --- INTERNAL PLACES ---
        self.p_unloading_active = Place("unloading cargo", colorsets["JOB"])
        self.p_cargo_empty = Place("cargo empty", colorsets["JOB"])
        self.p_loading_active = Place("loading cargo", colorsets["JOB"])
        self.p_loader_in_use = Place("lift loader in use", colorsets["RES"])

        for p in [self.p_unloading_active, self.p_cargo_empty, self.p_loading_active, self.p_loader_in_use]:
            self.cpn.add_place(p)

    def build(self):
        # --- PHASE 1: UNLOADING ---
        t_start_unload = Transition(
            "Unload Cargo Start",
            variables=["job", "res", "plan"],
            guard=lambda b: (
                # Catch partial binding (protects against crashes during search)
                    'job' not in b or 'res' not in b or 'plan' not in b or (
                    b['res'].get('RES_TYPE') == 'CARGO_LIFT_LOADER' and
                    b['res'].get('TA_ID') is None and
                    b['job'].get('CARGO_OUT') is True and
                    b['job'].get('TA_ID') == b['plan'].get('TA_ID')
            )
            )
        )

        t_tau_skip_unload = Transition("tau_skip_unload", variables=["job"],
                                       guard="('job' not in locals() or locals()['job'].get('CARGO_OUT') == False)")

        t_end_unload = Transition("Unload Cargo End", variables=["job", "res"],
                                  guard=("('job' not in locals() or 'res' not in locals()) or "
                                         "locals()['job'].get('TA_ID') == locals()['res'].get('TA_ID')"))

        t_start_load = Transition(
            "Load Cargo Start",
            variables=["job", "res", "plan"],
            guard=lambda b: (
                # Catch partial binding
                    'job' not in b or 'res' not in b or 'plan' not in b or (

                # Fast, static filters first (short-circuiting)
                    b['res'].get('RES_TYPE') == 'CARGO_LIFT_LOADER' and
                    b['job'].get('CARGO_IN') is True and
                    b['job'].get('TA_ID') == b['plan'].get('TA_ID') and

                    # Loader state logic
                    (
                            (b['job'].get('CARGO_OUT') is True and b['res'].get('TA_ID') == b['job'].get('TA_ID')) or
                            (b['job'].get('CARGO_OUT') is False and b['res'].get('TA_ID') is None)
                    )
            )
            )
        )

        t_tau_skip_load = Transition("tau_skip_load", variables=["job"],
                                     guard="('job' not in locals() or locals()['job'].get('CARGO_IN') == False)")

        t_end_load = Transition("Load Cargo End", variables=["job", "res"],
                                guard=("('job' not in locals() or 'res' not in locals()) or "
                                       "locals()['job'].get('TA_ID') == locals()['res'].get('TA_ID')"))

        # Arcs for unloading
        self.cpn.add_transition(t_start_unload)
        self.cpn.add_transition(t_tau_skip_unload)
        self.cpn.add_transition(t_end_unload)
        self.cpn.add_arc(Arc(self.p_in, t_start_unload, "job"))
        self.cpn.add_arc(Arc(self.p_lift_loaders, t_start_unload, "res"))
        self.cpn.add_arc(Arc(self.p_ramp_plans, t_start_unload, "plan"))
        self.cpn.add_arc(Arc(t_start_unload, self.p_ramp_plans, "plan"))
        self.cpn.add_arc(Arc(t_start_unload, self.p_loader_in_use, "{**res, 'TA_ID': job['TA_ID']}"))
        self.cpn.add_arc(Arc(t_start_unload, self.p_unloading_active, "job @+ plan['UC']"))

        self.cpn.add_arc(Arc(self.p_in, t_tau_skip_unload, "job"))
        self.cpn.add_arc(Arc(t_tau_skip_unload, self.p_cargo_empty, "job"))

        self.cpn.add_arc(Arc(self.p_unloading_active, t_end_unload, "job"))
        self.cpn.add_arc(Arc(self.p_loader_in_use, t_end_unload, "res"))
        self.cpn.add_arc(Arc(t_end_unload, self.p_cargo_empty, "job"))
        # If CARGO_OUT is True, the loader keeps the TA_ID. Otherwise, it becomes None.
        self.cpn.add_arc(Arc(t_end_unload, self.p_lift_loaders,
                             "{**res, 'TA_ID': job['TA_ID'] if job.get('CARGO_IN') else None}"))

        # Arcs for loading
        self.cpn.add_transition(t_start_load)
        self.cpn.add_transition(t_tau_skip_load)
        self.cpn.add_transition(t_end_load)

        self.cpn.add_arc(Arc(self.p_cargo_empty, t_start_load, "job"))
        self.cpn.add_arc(Arc(self.p_lift_loaders, t_start_load, "res"))
        self.cpn.add_arc(Arc(t_start_load, self.p_loader_in_use, "{**res, 'TA_ID': job['TA_ID']}"))
        self.cpn.add_arc(Arc(self.p_ramp_plans, t_start_load, "plan"))
        self.cpn.add_arc(Arc(t_start_load, self.p_ramp_plans, "plan"))
        self.cpn.add_arc(Arc(t_start_load, self.p_loading_active, "job @+ plan['LC']"))

        self.cpn.add_arc(Arc(self.p_cargo_empty, t_tau_skip_load, "job"))
        self.cpn.add_arc(Arc(t_tau_skip_load, self.p_out, "job"))

        self.cpn.add_arc(Arc(self.p_loading_active, t_end_load, "job"))
        self.cpn.add_arc(Arc(self.p_loader_in_use, t_end_load, "res"))
        self.cpn.add_arc(Arc(t_end_load, self.p_out, "job"))
        self.cpn.add_arc(Arc(t_end_load, self.p_lift_loaders, "{**res, 'TA_ID': None}"))