"""Median waiting time before each activity, by hour of day and carrier class,
from the calibrated OCEL 2.0 log of 8 November (flattened on Turnaround).

Waiting before an activity = time since the previous event of the same turnaround
(the same definition as the median elevation in Promenade's friction topography).
Usage: python -I waiting_heatmap.py <ocel.json> <cases.csv> <out.png> [<out.csv>]
"""
import csv, json, sys
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ocel_path, cases_path, out_png = sys.argv[1:4]
out_csv = sys.argv[4] if len(sys.argv) > 4 else None
LOCAL = timedelta(hours=1)  # Europe/Berlin in November
MIN_N = 3

d = json.load(open(ocel_path, encoding='utf-8'))
carrier = {}
for r in csv.DictReader(open(cases_path, encoding='utf-8-sig')):
    carrier['turnaround_TA-' + r['study_case_id']] = r['model_carrier_type']

order = {e['id']: i for i, e in enumerate(d['events'])}
per_ta = defaultdict(list)
for e in d['events']:
    t = datetime.fromisoformat(e['time'].replace('Z', '+00:00'))
    act = ' '.join(e['type'].split())
    for rel in e['relationships']:
        if rel['objectId'].startswith('turnaround_'):
            per_ta[rel['objectId']].append((t, order[e['id']], act))

waits = defaultdict(list)          # (act, carrier, hour_index) -> minutes
overall = defaultdict(list)        # act -> minutes
position = defaultdict(list)       # act -> rank within trace (for ordering rows)
start = None
for ta, evs in per_ta.items():
    evs.sort()
    start = min(start or evs[0][0], evs[0][0])
for ta, evs in per_ta.items():
    c = carrier.get(ta, 'unknown')
    for k in range(1, len(evs)):
        t, _, act = evs[k]
        w = (t - evs[k - 1][0]).total_seconds() / 60
        overall[act].append(w)
        position[act].append(k / len(evs))
        local = t + LOCAL
        hidx = int(((local - (start + LOCAL).replace(minute=0, second=0)).total_seconds()) // 3600)
        waits[(act, c, hidx)].append(w)

summary = {a: (np.median(v), np.percentile(v, 75), len(v)) for a, v in overall.items()}
for a in sorted(summary, key=lambda a: -summary[a][0])[:12]:
    print(f'{a:45s} median {summary[a][0]:6.2f}  p75 {summary[a][1]:6.2f}  n {summary[a][2]}')

# rows: activities whose median or upper-quartile wait is noticeable, in process order
cand = [a for a, (m, p75, n) in summary.items() if n >= 50 and (m >= 1.0 or p75 >= 4.0)]
cand.sort(key=lambda a: np.median(position[a]))
hours = sorted({h for (_, _, h) in waits})
start_local = (start + LOCAL).replace(minute=0, second=0)
labels = [(start_local + timedelta(hours=h)).strftime('%H') for h in hours]

classes = [('low', 'Low-cost'), ('full', 'Full-service')]
grids = {}
for c, _ in classes:
    g = np.full((len(cand), len(hours)), np.nan)
    for i, a in enumerate(cand):
        for j, h in enumerate(hours):
            v = waits.get((a, c, h), [])
            if len(v) >= MIN_N:
                g[i, j] = np.median(v)
    grids[c] = g

# keep only rows that vary noticeably and columns that contain data
keep = [i for i, a in enumerate(cand)
        if np.nanmax(np.concatenate([grids[c][i] for c, _ in classes])) >= 5.0]
cand = [cand[i] for i in keep]
for c, _ in classes:
    grids[c] = grids[c][keep]
cols = [j for j in range(len(hours)) if any(not np.all(np.isnan(grids[c][:, j])) for c, _ in classes)]
hours = [hours[j] for j in cols]
labels = [(start_local + timedelta(hours=h)).strftime('%H') + ('+1' if h >= 24 - start_local.hour else '') for h in hours]
for c, _ in classes:
    grids[c] = grids[c][:, cols]

if out_csv:
    with open(out_csv, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['carrier_class', 'activity', 'hour_local', 'median_wait_min', 'n'])
        for c, _ in classes:
            for a in cand:
                for h, lab in zip(hours, labels):
                    v = waits.get((a, c, h), [])
                    if v:
                        w.writerow([c, a, lab, round(float(np.median(v)), 2), len(v)])

ramp = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95', '#0d366b']
cmap = LinearSegmentedColormap.from_list('blue', ramp)
cmap.set_bad('#f3f3f3')
CAP = 15.0

plt.rcParams.update({'font.family': 'serif', 'font.size': 7})
fig, axes = plt.subplots(1, 2, figsize=(10.5, 0.33 * len(cand) + 1.2), sharey=True,
                         gridspec_kw={'wspace': 0.03})
for ax, (c, title) in zip(axes, classes):
    g = grids[c]
    im = ax.imshow(np.clip(g, 0, CAP), cmap=cmap, vmin=0, vmax=CAP, aspect='auto')
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            v = g[i, j]
            if np.isnan(v):
                continue
            txt = f'{v:.0f}' if v >= 10 else f'{v:.1f}'
            if v > 99:
                txt = f'{v/60:.0f}h'
            ax.text(j, i, txt, ha='center', va='center', fontsize=7.2,
                    color='white' if v > CAP * 0.55 else '#1a1a1a')
    ax.set_xticks(range(len(hours)), labels, fontsize=7.5, rotation=90)
    ax.set_xlabel('Hour of day (local time)', fontsize=8.5)
    ax.set_title(f'{title} turnarounds', fontsize=10)
    ax.set_xticks(np.arange(-.5, len(hours)), minor=True)
    ax.set_yticks(np.arange(-.5, len(cand)), minor=True)
    ax.grid(which='minor', color='white', linewidth=1.2)
    ax.tick_params(which='minor', length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_yticks(range(len(cand)), [c.replace(' (assumed)', '') for c in cand], fontsize=8.5)
cb = fig.colorbar(im, ax=axes, fraction=0.03, pad=0.015)
cb.set_label(f'Median time since the previous event (min; scale capped at {CAP:.0f})', fontsize=8)
cb.ax.tick_params(labelsize=7.5)
cb.outline.set_visible(False)
fig.savefig(out_png, dpi=300, bbox_inches='tight')
print('rows', len(cand), 'hours', labels)
