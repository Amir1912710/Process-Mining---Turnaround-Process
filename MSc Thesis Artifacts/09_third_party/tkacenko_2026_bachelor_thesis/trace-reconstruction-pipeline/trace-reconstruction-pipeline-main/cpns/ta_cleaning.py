from cpnpy.cpn.cpn_imp import Place, Arc
from src.my_cpn_imp import CPN, Transition


class Cleaning:
    def __init__(self, master_cpn: CPN,
                 p_start_clean: Place, p_clean_done: Place,
                 p_cabin_key: Place, p_cleaning_teams: Place):
        self.cpn = master_cpn

        # --- EXTERNAL PORTS
        self.p_in = p_start_clean
        self.p_out = p_clean_done
        self.p_cabin_key = p_cabin_key
        self.p_cleaning_teams = p_cleaning_teams

        # --- INTERNAL PLACES  ---
        self.p_clean_job_active = Place("cleaning active", self.p_in.colorset)
        self.p_clean_key_in_use = Place("cabin key in use", self.p_cabin_key.colorset)
        self.p_clean_team_working = Place("cleaning team working", self.p_cleaning_teams.colorset)

        for p in [self.p_clean_job_active, self.p_clean_key_in_use, self.p_clean_team_working]:
            self.cpn.add_place(p)

    def build(self):
        # ==========================================
        # 1. START CLEANING
        # ==========================================
        # The key must match the job's TA_ID, only the team may be 'None'
        t_start_cleaning = Transition(
            "Cleaning Start",
            variables=["job", "key", "team"],
            guard=lambda b: (
                    'job' not in b or 'key' not in b or 'team' not in b or (

                    b['team'].get('RES_TYPE') == 'CLEANING_TEAM' and
                    b['team'].get('TA_ID') is None and
                    b['key'].get('RES_TYPE') == 'CABIN_KEY' and

                    b['key'].get('TA_ID') == b['job'].get('TA_ID')
            )
            )
        )
        self.cpn.add_transition(t_start_cleaning)

        self.cpn.add_arc(Arc(self.p_in, t_start_cleaning, "job"))
        self.cpn.add_arc(Arc(self.p_cabin_key, t_start_cleaning, "key"))
        self.cpn.add_arc(Arc(self.p_cleaning_teams, t_start_cleaning, "team"))

        # Schlüssel geht unverändert rein, nur das Team bekommt den Stempel
        self.cpn.add_arc(Arc(t_start_cleaning, self.p_clean_job_active, "job @+ get_cleaning_duration(job)"))
        self.cpn.add_arc(Arc(t_start_cleaning, self.p_clean_key_in_use, "key"))
        self.cpn.add_arc(Arc(t_start_cleaning, self.p_clean_team_working, "{**team, 'TA_ID': job.get('TA_ID', 'UNKNOWN')}"))

        # ==========================================
        # 2. END CLEANING
        # ==========================================
        t_end_cleaning = Transition(
            "Cleaning End",
            variables=["job", "key", "team"],
            guard=lambda b: (
                    'job' not in b or 'key' not in b or 'team' not in b or (

                    b['job'].get('TA_ID') == b['key'].get('TA_ID') == b['team'].get('TA_ID')
            )
            )
        )
        self.cpn.add_transition(t_end_cleaning)

        self.cpn.add_arc(Arc(self.p_clean_job_active, t_end_cleaning, "job"))
        self.cpn.add_arc(Arc(self.p_clean_key_in_use, t_end_cleaning, "key"))
        self.cpn.add_arc(Arc(self.p_clean_team_working, t_end_cleaning, "team"))

        self.cpn.add_arc(Arc(t_end_cleaning, self.p_out, "job"))
        self.cpn.add_arc(Arc(t_end_cleaning, self.p_cabin_key, "key"))
        self.cpn.add_arc(Arc(t_end_cleaning, self.p_cleaning_teams, "{**team, 'TA_ID': None}"))
