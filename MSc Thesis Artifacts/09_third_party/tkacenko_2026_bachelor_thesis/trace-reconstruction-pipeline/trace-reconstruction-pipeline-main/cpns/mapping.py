from typing import Dict, Any

OCEL_MAPPING: Dict[str, Any] = {
    # ==========================================
    # 1. OBJECT MAPPING
    # ==========================================
    "objects": {
        "AC": {
            "primary_key": "TA_ID",
            "attributes": [
                "AC_TYPE", "POSITION", "LCC", "PRM", "CARGO_IN", "CARGO_OUT", "DUR"
            ],
            "o2o_links": {
                "GATE_ID": ("GATE", "parked_at")
            }
        },
        "GATE": {
            "primary_key": "GATE_ID",
            "attributes": [
                "POSITION"
            ],
            "o2o_links": {}
        },
        "JOB": {
            "primary_key": "JOB_ID",
            "attributes": [
                "jobtype", "AC_TYPE", "POSITION", "LCC", "CARGO_IN", "CARGO_OUT", "PRM"
            ],
            "o2o_links": {
                "TA_ID": ("AC", "belongs_to")
            }
        },
        "PLAN": {
            "primary_key": "PLAN_ID",
            "attributes": [
                "UC", "LC", "UB", "LB"
            ],
            "o2o_links": {
                "TA_ID": ("AC", "applies_to")
            }
        },
        "PBE": {
            "primary_key": "PBE_ID",
            "attributes": [
                "PBE_TYPE"
            ],
            "o2o_links": {
                "GATE_ID": ("GATE", "located_at")
            }
        },
        "RES": {
            "primary_key": "RES_ID",
            "attributes": [
                "RES_TYPE"
            ],
            "o2o_links": {
                "TA_ID": ("AC", "assigned_to")
            }
        }
    },

    # ==========================================
    # 2. EVENT MAPPING
    # ==========================================
    "events": {

        # --- MAIN MODUL ---
        "accept TA": {
            "inputs": {
                "AC in-block": "subject",
                "gate available": "location"
            },
            "outputs": {
                "AC accepted": "subject",
                "gate in use": "location"
            }
        },
        "start Finalization": {
            "inputs": {
                "AC parking": "subject",
                "cabin done": "process_context",
                "cabin key": "reference_document",  # Oder "equipment", je nachdem was der Key in deiner Logik ist
                "baggage done": "process_context",
                "cargo done": "process_context",
                "water done": "process_context",
                "ramp plans": "reference_document"
            },
            "outputs": {
                "ready for pushback": "subject"
            }
        },
        "off_block AC": {
            "inputs": {
                "ready for pushback": "subject",
                "gate in use": "location"
            },
            "outputs": {
                "AC departure": "subject",
                "gate available": "location"
            }
        },

        # --- CABIN MODUL ---
        "Deboarding Start": {
            "inputs": {"cabin start": "process_context"},
            "outputs": {"deboarding active": "process_context"}
        },
        "Deboarding End": {
            "inputs": {"deboarding active": "process_context"},
            "outputs": {"deboarding done": "process_context"}
        },
        "Boarding Start": {
            "inputs": {"boarding start": "process_context"},
            "outputs": {"boarding active": "process_context"}
        },
        "Boarding End": {
            "inputs": {"boarding active": "process_context"},
            "outputs": {"cabin done": "process_context"}
        },

        # --- CARGO MODUL ---
        "Unload Cargo Start": {
            "inputs": {
                "cargo start": "process_context",
                "lift loaders": "executing_resource",
                "ramp plans": "reference_document"
            },
            "outputs": {
                "cargo unloading": "process_context",
                "ramp plans": "reference_document"
            }
        },
        "Unload Cargo End": {
            "inputs": {"cargo unloading": "process_context"},
            "outputs": {"cargo load waiting": "process_context"}
        },
        "Load Cargo Start": {
            "inputs": {
                "cargo load waiting": "process_context",
                "ramp plans": "reference_document"
            },
            "outputs": {
                "cargo loading": "process_context",
                "ramp plans": "reference_document"
            }
        },
        "Load Cargo End": {
            "inputs": {"cargo loading": "process_context"},
            "outputs": {
                "cargo done": "process_context",
                "lift loaders": "executing_resource"
            }
        },

        # --- BAGGAGE MODUL ---
        "Unload Baggage Start": {
            "inputs": {
                "baggage start": "process_context",
                "baggage conveyors": "executing_resource",
                "ramp plans": "reference_document"
            },
            "outputs": {
                "unloading baggage": "process_context",
                "baggage conveyor in use": "executing_resource",
                "ramp plans": "reference_document"
            }
        },
        "Unload Baggage End": {
            "inputs": {"unloading baggage": "process_context"},
            "outputs": {"baggage empty": "process_context"}
        },
        "Load Baggage Start": {
            "inputs": {
                "baggage empty": "process_context",
                "ramp plans": "reference_document"
            },
            "outputs": {
                "loading baggage": "process_context",
                "ramp plans": "reference_document"
            }
        },
        "Load Baggage End": {
            "inputs": {
                "loading baggage": "process_context",
                "baggage conveyor in use": "executing_resource",
                "boarding signal": "trigger_signal"  # Ein schöner Sonderfall für Signale!
            },
            "outputs": {
                "baggage done": "process_context",
                "baggage conveyors": "executing_resource"
            }
        },

        # --- FUELING MODUL ---
        "Fueling Start": {
            "inputs": {
                "fueling start": "process_context",
                "fuel trucks": "executing_resource"
            },
            "outputs": {
                "fueling active": "process_context",
                "fuel truck in use": "executing_resource"
            }
        },
        "Fueling End": {
            "inputs": {
                "fueling active": "process_context",
                "fuel truck in use": "executing_resource"
            },
            "outputs": {
                "fuel done": "process_context",
                "fuel trucks": "executing_resource"
            }
        },

        # --- CLEANING MODUL ---
        "Cleaning Start": {
            "inputs": {
                "cleaning start": "process_context",
                "cleaning teams": "executing_resource"
            },
            "outputs": {
                "cleaning active": "process_context",
                "cleaning team in use": "executing_resource"
            }
        },
        "Cleaning End": {
            "inputs": {
                "cleaning active": "process_context",
                "cleaning team in use": "executing_resource"
            },
            "outputs": {
                "cleaning done": "process_context",
                "cleaning teams": "executing_resource"
            }
        },

        # --- CATERING MODUL ---
        "Catering Start": {
            "inputs": {
                "catering start": "process_context",
                "catering trucks": "executing_resource"
            },
            "outputs": {
                "catering active": "process_context",
                "catering truck in use": "executing_resource"
            }
        },
        "Catering End": {
            "inputs": {
                "catering active": "process_context",
                "catering truck in use": "executing_resource"
            },
            "outputs": {
                "catering done": "process_context",
                "catering trucks": "executing_resource"
            }
        },

        # --- WATER SERVICING MODUL ---
        "Water Servicing Start": {
            "inputs": {
                "water start": "process_context",
                "water trucks": "executing_resource"
            },
            "outputs": {
                "water servicing active": "process_context",
                "water truck in use": "executing_resource"
            }
        },
        "Water Servicing End": {
            "inputs": {
                "water servicing active": "process_context",
                "water truck in use": "executing_resource"
            },
            "outputs": {
                "water done": "process_context",
                "water trucks": "executing_resource"
            }
        }
    }
}