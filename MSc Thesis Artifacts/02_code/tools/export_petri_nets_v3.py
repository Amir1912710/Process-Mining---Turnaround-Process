"""Export the Petri nets of the final analysis (Sec. 6.5.4-6.5.5) in machine-readable form.

Rebuilds exactly the models of process_mining_v3.py (same flattening, same inductive
miner with noise_threshold=0.2) and writes them as PNML, plus the discovered
object-centric Petri net as JSON.

Usage: python export_petri_nets_v3.py <out_dir> <ocel.json> [<ocel.json> ...]
"""
import json, sys
from pathlib import Path
import pandas as pd
import pm4py
from process_mining_v3 import clean, carrier_of_turnarounds


def net_to_dict(net, im, fm):
    return dict(
        places=sorted(p.name for p in net.places),
        transitions=[dict(name=t.name, label=t.label) for t in net.transitions],
        arcs=[dict(source=getattr(a.source, 'name', str(a.source)), target=getattr(a.target, 'name', str(a.target))) for a in net.arcs],
        initial_marking={p.name: n for p, n in im.items()},
        final_marking={p.name: n for p, n in fm.items()})


def main(out, files):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    logs = []
    for f in files:
        ocel = pm4py.read_ocel2_json(f)
        ocel.events['ocel:activity'] = ocel.events['ocel:activity'].map(clean)
        ocel.relations['ocel:activity'] = ocel.relations['ocel:activity'].map(clean)
        day = Path(f).stem.split('_')[2]
        cmap = carrier_of_turnarounds(ocel)
        flat = pm4py.ocel_flattening(ocel, 'Turnaround')
        flat['carrier'] = flat['case:concept:name'].map(cmap).fillna('unknown')
        flat['case:concept:name'] = day + '_' + flat['case:concept:name']
        logs.append(flat)
        if f == files[0]:
            ocpn = pm4py.discover_oc_petri_net(pm4py.filter_ocel_object_types(ocel, ['Turnaround', 'Fueller', 'Bus', 'CleaningTeam']))
            d = {ot: net_to_dict(*ocpn['petri_nets'][ot]) for ot in ocpn['petri_nets']}
            (out / 'ocpn_turnaround_resources_discovered.json').write_text(json.dumps(
                dict(source=Path(f).name, object_types=sorted(d), nets=d,
                     double_arcs_on_activity={ot: {a: bool(v) for a, v in m.items()} for ot, m in ocpn.get('double_arcs_on_activity', {}).items()}),
                indent=1, default=str))
    L = pd.concat(logs, ignore_index=True).sort_values(['case:concept:name', 'time:timestamp'])
    for c, g in L.groupby('carrier'):
        if c not in ('low', 'full'):
            continue
        net, im, fm = pm4py.discover_petri_net_inductive(g, noise_threshold=0.2, activity_key='concept:name',
                                                         case_id_key='case:concept:name', timestamp_key='time:timestamp')
        pm4py.write_pnml(net, im, fm, str(out / f'petri_turnaround_{c}.pnml'))
        print(c, len(net.places), 'places', len(net.transitions), 'transitions')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
