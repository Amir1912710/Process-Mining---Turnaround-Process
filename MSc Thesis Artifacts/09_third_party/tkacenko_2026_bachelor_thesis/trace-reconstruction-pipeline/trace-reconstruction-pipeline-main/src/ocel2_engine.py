import inspect
import random
import pandas as pd
import pm4py

from src.my_cpn_imp import EvaluationContext

from cpns import durations
from pm4py.objects.ocel.obj import OCEL
from cpns.mapping import OCEL_MAPPING
from cpns.ta_main import build_net
from src.init_marking import get_initial_marking


def simulate_cpn_to_ocel2(cpn, initial_marking, context, run_id, global_start):
    """
    Simulates a Colored Petri Net and generates the five base DataFrames
    (Events, Objects, E2O, O2O, Object Changes) for later OCEL 2.0 export using pm4py
    """
    # ==========================================
    # 1. INITIALIZATION OF DATA COLLECTORS
    # ==========================================
    events_data = []  # List: Each event happens exactly once
    objects_data = {}  # Dictionary (oid -> type): Automatically prevents duplicates since each object must be in the DB only once
    e2o_set = set()  # List: An object can have different roles in many events
    o2o_set = set()  # Set: Prevents the same hierarchy (e.g. Job belongs to AC) from being saved repeatedly for each event

    # Data collectors and memory for Object Changes
    object_changes_data = []
    object_state_tracker = {}  # Remembers the last known state {oid: {attr1: val1, ...}}

    # caches for mapping
    CACHE_PK = {}
    CACHE_O2O = {}
    CACHE_EVENT_INPUTS = {}
    CACHE_EVENT_OUTPUTS = {}
    CACHE_ATTRS = {}

    event_counter = 1
    marking = initial_marking

    # ==========================================
    # PRE-COMPUTING: OCEL Mapping Caches
    # ==========================================
    # 1. Flatten object mappings
    for otype, config in OCEL_MAPPING.get("objects", {}).items():
        CACHE_PK[otype] = config.get("primary_key")
        CACHE_O2O[otype] = config.get("o2o_links", {})
        CACHE_ATTRS[otype] = config.get("attributes", [])

    # 2. Flatten event mappings
    for event_name, config in OCEL_MAPPING.get("events", {}).items():
        CACHE_EVENT_INPUTS[event_name] = config.get("inputs", {})
        CACHE_EVENT_OUTPUTS[event_name] = config.get("outputs", {})

    # ==========================================
    # HELPER FUNCTION: OBJECT ID EXTRACTION
    # ==========================================
    def extract_object_id(token_value, colorset_name):
        pk_field = CACHE_PK.get(colorset_name)

        if isinstance(token_value, dict):
            # Token has a clear primary key
            if pk_field and pk_field in token_value:
                base_id = str(token_value[pk_field])
            # Dict, but no ID -> Hash
            else:
                try:
                    val_hash = abs(hash(frozenset(token_value.items())))
                    base_id = f"{colorset_name}_{str(val_hash)[:8]}"
                except TypeError:
                    base_id = f"{colorset_name}_{id(token_value)}"
        else:
            # Primitive type
            base_id = f"{colorset_name}_{token_value}"

        return f"run_{run_id}_{base_id}"

    # --- Delta tracker for attributes ---
    def track_attribute_changes(oid, otype, token_dict, time_m, offset_ms):
        # Only dictionaries can have named attributes
        if not isinstance(token_dict, dict): return

        tracked_attrs = CACHE_ATTRS.get(otype, [])
        if not tracked_attrs: return

        # 1. Fall: Das Objekt ist komplett neu -> Initiale Werte setzen
        if oid not in object_state_tracker:
            object_state_tracker[oid] = {}
            # Stelle sicher, dass das Objekt in objects_data ein Dict ist
            if oid not in objects_data:
                objects_data[oid] = {"ocel:type": otype}

            for attr in tracked_attrs:
                # get() liefert None, falls das Attribut im Token noch nicht existiert (Pitfall C)
                # Wir verzichten auf str() um Datentypen wie int/float zu erhalten (Pitfall B)
                val = token_dict.get(attr, None)
                object_state_tracker[oid][attr] = val
                objects_data[oid][attr] = val
            return  # Initiale Werte sind gesetzt, wir brauchen keinen Delta-Eintrag

        # 2. Fall: Objekt ist bekannt -> Auf Änderungen prüfen
        for attr in tracked_attrs:
            if attr in token_dict:
                new_val = token_dict[attr]
                old_val = object_state_tracker[oid].get(attr)

                # Is the value new or has it changed? -> Delta im Breitformat
                if old_val != new_val:
                    change_record = {
                        "ocel:oid": oid,
                        "ocel:type": otype,
                        "time_m": time_m,
                        "offset_ms": offset_ms,
                        "ocel:changed_field": attr,  # Sagt, was sich geändert hat
                        attr: new_val  # Echte Spalte für den Wert
                    }
                    object_changes_data.append(change_record)
                    # Update memory
                    object_state_tracker[oid][attr] = new_val

    # ==========================================
    # 2. MAIN LOOP OF THE SIMULATION
    # ==========================================
    while True:
        enabled_transitions = []
        transitions = list(cpn.transitions)

        # Find all transitions that can currently fire (that have enough input tokens)
        for t in transitions:
            if cpn.is_enabled(t, marking, context):
                enabled_transitions.append(t)
        # If no transition can fire...
        if not enabled_transitions:
            old_clock = marking.global_clock
            cpn.advance_global_clock(marking)  # ...advance the global clock
            if marking.global_clock == old_clock:
                break  # If advancing time doesn't help either, we are in an end state.
            else:
                continue  # Time has passed, check again for enabled transitions

        t = random.choice(enabled_transitions) # otherwise deterministic lexicographic execution (Cabin before Cargo etc.)
        # Get the binding that will be consumed for this firing
        binding = cpn._find_binding(t, marking, context)

        if binding is None:
            break

        # ==========================================
        # STEP 1: CREATE EVENT
        # ==========================================
        # If it is a routing transition (Silent/Tau), only move the tokens, but do not log anything
        if t.name.startswith("tau_"):
            cpn.fire_transition(t, marking, context, binding)
            continue

        eid = f"run_{run_id}_e_{event_counter}"
        activity_name = t.name

        events_data.append({
            "ocel:eid": eid,
            "ocel:activity": activity_name,
            "time_m": marking.global_clock,
            "offset_ms": event_counter
        })

        # Get the qualifiers (roles) for this transition from the mapping
        #event_map = OCEL_MAPPING.get("events", {}).get(t.name, {}) # still without cache usage

        # ==========================================
        # STEPS 2, 3 & 4: INCOMING ARCS (INPUTS)
        # ==========================================
        for arc in cpn.get_input_arcs(t):
            # Read the tokens flowing over this arc
            values, _ = context.evaluate_arc(arc.expression, binding)
            otype = arc.source.colorset.name

            # If not defined, use a fallback (e.g., "from_AC_in-block").
            #qualifier = event_map.get("inputs", {}).get(arc.source.name, f"from_{arc.source.name}")
            qualifier = CACHE_EVENT_INPUTS.get(t.name, {}).get(arc.source.name, "involved")

            for v in values:
                # 2. Objects DataFrame: Extract object and add it to the inventory
                oid = extract_object_id(v, otype)
                if oid not in objects_data:
                    objects_data[oid] = {"ocel:type": otype}

                # 3. E2O DataFrame: Link the event (eid) to the object (oid) and its role
                e2o_set.add((eid, oid, qualifier))
                # 4. O2O DataFrame
                if isinstance(v, dict):
                    o2o_links = CACHE_O2O.get(otype, {})
                    for fk_field, (target_type, target_qualifier) in o2o_links.items():
                        if fk_field in v and v[fk_field] is not None:
                            target_id = f"run_{run_id}_{str(v[fk_field])}"
                            # Beziehung eintragen
                            o2o_set.add((oid, target_id, target_qualifier))

                            # NEU: Zwingend sicherstellen, dass das Ziel-Objekt (z.B. Gate)
                            # auch in unserer Objekt-Tabelle existiert!
                            if target_id not in objects_data:
                                objects_data[target_id] = {"ocel:type": target_type}

                # ---> STEP 5 (Call Delta tracker) <---
                track_attribute_changes(oid, otype, v, marking.global_clock, event_counter)

        # ==========================================
        # FIRE TRANSITION
        # ==========================================
        # Save current state of the output places
        snapshot_before = {}
        for arc in cpn.get_output_arcs(t):
            ms = marking.get_multiset(arc.target.name)
            # Saves a shallow copy of the dictionary {token: count}.
            # Fallback if it is not a Dict: We pretend every token is present exactly once.
            snapshot_before[arc.target.name] = ms.tokens.copy() if isinstance(ms.tokens, dict) else {k: 1 for k in ms.tokens}

        # The tokens are removed from the input places and newly generated on the output places.
        # Here, the stochastic functions in the arc expressions trigger only once.
        cpn.fire_transition(t, marking, context, binding)

        # ==========================================
        # STEPS 2, 3 & 4: OUTGOING ARCS (OUTPUTS)
        # ==========================================
        for arc in cpn.get_output_arcs(t):
            ms = marking.get_multiset(arc.target.name)
            tokens_after = ms.tokens if isinstance(ms.tokens, dict) else {k: 1 for k in ms.tokens}
            tokens_before_dict = snapshot_before[arc.target.name]

            new_tokens = []
            # Calculate difference, count_after - count_before
            for tok, count_after in tokens_after.items():
                count_before = tokens_before_dict.get(tok, 0)
                diff = count_after - count_before
                if diff > 0:
                    # Token was newly generated 'diff' times
                    new_tokens.extend([tok] * diff)

            values = [tok.value if hasattr(tok, 'value') else tok for tok in new_tokens]
            otype = arc.target.colorset.name
            qualifier = CACHE_EVENT_OUTPUTS.get(t.name, {}).get(arc.target.name, "involved")

            for v in values:
                # 2. Objects DataFrame
                oid = extract_object_id(v, otype)
                if oid not in objects_data:
                    objects_data[oid] = {"ocel:type": otype}

                # 3. E2O DataFrame
                e2o_set.add((eid, oid, qualifier))

                # 4. O2O DataFrame
                if isinstance(v, dict):
                    o2o_links = CACHE_O2O.get(otype, {})
                    for fk_field, (target_type, target_qualifier) in o2o_links.items():
                        if fk_field in v and v[fk_field] is not None:
                            target_id = f"run_{run_id}_{str(v[fk_field])}"
                            # Beziehung eintragen
                            o2o_set.add((oid, target_id, target_qualifier))

                            # NEU: Zwingend sicherstellen, dass das Ziel-Objekt (z.B. Gate)
                            # auch in unserer Objekt-Tabelle existiert!
                            if target_id not in objects_data:
                                objects_data[target_id] = {"ocel:type": target_type}
                track_attribute_changes(oid, otype, v, marking.global_clock, event_counter)

        event_counter += 1
        #print(f"Event #{event_counter} fired: {t.name}")

    # ==========================================
    # BUILD AND FORMAT DATAFRAMES
    # ==========================================
    base_date = global_start

    # 1. Events
    events_df = pd.DataFrame(events_data)
    if not events_df.empty:
        events_df["ocel:timestamp"] = base_date + pd.to_timedelta(events_df["time_m"], unit='m') + pd.to_timedelta(events_df["offset_ms"], unit='ms')
        events_df.drop(columns=["time_m", "offset_ms"], inplace=True) # drop auxiliary columns
    else:
        events_df = pd.DataFrame(columns=["ocel:eid", "ocel:activity", "ocel:timestamp"])

    # 2. Objects
    objects_list = []
    for oid, attrs in objects_data.items():
        row = {"ocel:oid": oid}
        row.update(attrs)
        objects_list.append(row)

    objects_df = pd.DataFrame(objects_list) if objects_list else pd.DataFrame(columns=["ocel:oid", "ocel:type"])


    # 3. Event-to-Object (E2O)
    e2o_list = [{"ocel:eid": e, "ocel:oid": o, "ocel:qualifier": q} for e, o, q in e2o_set]
    e2o_df = pd.DataFrame(e2o_list) if e2o_list else pd.DataFrame(
        columns=["ocel:eid", "ocel:oid", "ocel:qualifier"])

    # 4. Object-to-Object (O2O)
    o2o_list = [{"ocel:oid": s, "ocel:oid_2": t, "ocel:qualifier": q} for s, t, q in o2o_set]
    o2o_df = pd.DataFrame(o2o_list) if o2o_list else pd.DataFrame(
        columns=["ocel:oid", "ocel:oid_2", "ocel:qualifier"])

    # 5. Object Changes
    obj_changes_df = pd.DataFrame(object_changes_data)
    if not obj_changes_df.empty:
        obj_changes_df["ocel:timestamp"] = base_date + pd.to_timedelta(obj_changes_df["time_m"],
                                                                       unit='m') + pd.to_timedelta(
            obj_changes_df["offset_ms"], unit='ms')
        obj_changes_df.drop(columns=["time_m", "offset_ms"], inplace=True)
    else:
        # Hier "ocel:field" und "ocel:value" durch "ocel:changed_field" ersetzen!
        obj_changes_df = pd.DataFrame(
            columns=["ocel:oid", "ocel:type", "ocel:timestamp", "ocel:changed_field"])

    return events_df, objects_df, e2o_df, o2o_df, obj_changes_df


def export_to_ocel2_sqlite(df_events, df_objects, df_e2o, df_o2o, df_obj_changes, filename="turnaround_log.sqlite"):
    """
    Takes the 5 OCEL base DataFrames and converts them via pm4py
    into a standard-compliant OCEL 2.0 SQLite database.
    """
    print(f"\n" + "-" * 50)
    print(f"Starting pm4py Export: {filename}")
    print("-" * 50)

    # to avoid overwriting the original data
    ev_copy = df_events.copy()
    obj_copy = df_objects.copy()
    e2o_copy = df_e2o.copy()
    o2o_copy = df_o2o.copy()
    chg_copy = df_obj_changes.copy()

    if not ev_copy.empty and 'ocel:timestamp' in ev_copy.columns:
        ev_copy['ocel:timestamp'] = pd.to_datetime(ev_copy['ocel:timestamp'], utc=True)
    if not chg_copy.empty and 'ocel:timestamp' in chg_copy.columns:
        chg_copy['ocel:timestamp'] = pd.to_datetime(chg_copy['ocel:timestamp'], utc=True)

    string_cols = ["ocel:eid", "ocel:oid", "ocel:oid_2", "ocel:activity", "ocel:type", "ocel:qualifier",
                   "ocel:changed_field"]

    for df in [ev_copy, obj_copy, e2o_copy, o2o_copy, chg_copy]:
        for col in string_cols:
            if col in df.columns:
                df[col] = df[col].astype(str)

        # Wandelt Pandas NaN in echtes Python None um.
        # pm4py und SQLite machen daraus dann korrekterweise echte NULL-Werte in der Datenbank!
        df.where(pd.notnull(df), None, inplace=True)

    # Instantiate pm4py OCEL object in memory...
    print("Creating pm4py OCEL object in memory...")
    ocel_obj = OCEL(
        events=ev_copy,
        objects=obj_copy,
        relations=e2o_copy,
        o2o=o2o_copy,
        object_changes=chg_copy
    )

    print("Writing relational tables...")
    pm4py.write_ocel2_sqlite(ocel_obj, filename)

    print(f"Export successfully.  The file '{filename}' is now located in the project folder.")

# ==========================================
# EXECUTION / TEST
# ==========================================
if __name__ == "__main__":
    file_path = "seer-turnaround-events-2026-02-22.xlsx"
    from preprocessing import precompute_excel_data

    # Precomputing
    df_init, gt_dict, global_start = precompute_excel_data(file_path, test_limit=3)

    m = get_initial_marking(df_init)

    net = build_net()
    ctx = EvaluationContext()
    for name, func in inspect.getmembers(durations, inspect.isfunction):
        ctx.env[name] = func
    ctx.env['random'] = random
    random.seed(43)

    df_ev, df_obj, df_e2o, df_o2o, df_changes = simulate_cpn_to_ocel2(
        cpn=net,
        initial_marking=m,
        context=ctx,
        run_id=1,
        global_start=global_start
    )

    export_to_ocel2_sqlite(
        df_ev, df_obj, df_e2o, df_o2o, df_changes, filename="baseline_test.sqlite"
    )