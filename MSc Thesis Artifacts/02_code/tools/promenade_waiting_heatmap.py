# Figure 6.5 rebuilt inside Promenade: median time since the previous event of the
# same turnaround, by activity, hour of day (local) and carrier class.
#
# Usage: not a stand-alone script. In Promenade (https://app.promenade.run), open the
# calibrated 8 November log (06_event_logs/ocel_v3_final/BER_MSc_2026-11-08_calibrated.min.ocel.json),
# choose Explore -> Python notebook, paste this file into one cell and run it.
# The notebook provides `log` and `promenade` and allows top-level `await`.
# Same computation as waiting_heatmap.py, but the carrier class is read from the log
# (Turnaround -> inbound flight -> carriertype) instead of the cases CSV.
# The log tables are capped at 10,000 rows unless a larger `limit` is passed.
import numpy as np, pandas as pd
from datetime import timedelta
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ev = await log.events(limit=10**8)
e2o = await log.e2o(limit=10**8)
o2o = await log.o2o(limit=10**8)
oa = await log.object_attributes(limit=10**8)

ev = ev.reset_index(drop=True)
ev['order'] = np.arange(len(ev))
ev['act'] = ev['activity'].str.split().str.join(' ')
ta_links = e2o[e2o['object_id'].str.startswith('turnaround_')][['event_id', 'object_id']]
x = ta_links.merge(ev, on='event_id').sort_values(['object_id', 'ts', 'order'])

# carrier class: Turnaround -> inbound flight -> carriertype
src, tgt = o2o.columns[0], o2o.columns[1]
inb = o2o[o2o[src].str.startswith('turnaround_') & o2o[tgt].str.startswith('flight_ARR')]
ct = oa[oa['name'] == 'carriertype'][['object_id', 'value']]
carrier = dict(zip(inb[src], inb[tgt].map(dict(zip(ct['object_id'], ct['value'])))))
x['carrier'] = x['object_id'].map(carrier).fillna('unknown')

x['wait'] = x.groupby('object_id')['ts'].diff().dt.total_seconds() / 60
x['k'] = x.groupby('object_id').cumcount()
x['pos'] = x['k'] / x.groupby('object_id')['k'].transform('size')
x = x[x['k'] > 0]

LOCAL = timedelta(hours=1)  # Europe/Berlin in November
start_local = (ta_links.merge(ev, on='event_id')['ts'].min() + LOCAL).floor('h')
x['h'] = ((x['ts'] + LOCAL - start_local).dt.total_seconds() // 3600).astype(int)

# rows: activities whose median or upper-quartile wait is noticeable, in process order
s = x.groupby('act')['wait'].agg(m='median', p75=lambda v: v.quantile(.75), n='size')
cand = s[(s.n >= 50) & ((s.m >= 1.0) | (s.p75 >= 4.0))].index.tolist()
pos = x.groupby('act')['pos'].median()
cand.sort(key=lambda a: pos[a])
hours = sorted(x['h'].unique())
classes = [('low', 'Low-cost'), ('full', 'Full-service')]
med = x.groupby(['act', 'carrier', 'h'])['wait'].agg(['median', 'size'])
grids = {}
for c, _ in classes:
    g = np.full((len(cand), len(hours)), np.nan)
    for i, a in enumerate(cand):
        for j, h in enumerate(hours):
            if (a, c, h) in med.index and med.loc[(a, c, h), 'size'] >= 3:
                g[i, j] = med.loc[(a, c, h), 'median']
    grids[c] = g
# keep only rows that vary noticeably and columns that contain data
keep = [i for i in range(len(cand)) if np.nanmax(np.concatenate([grids[c][i] for c, _ in classes])) >= 5.0]
cand = [cand[i] for i in keep]
grids = {c: g[keep] for c, g in grids.items()}
cols = [j for j in range(len(hours)) if any(not np.all(np.isnan(grids[c][:, j])) for c, _ in classes)]
hours = [hours[j] for j in cols]
grids = {c: g[:, cols] for c, g in grids.items()}
labels = [(start_local + timedelta(hours=int(h))).strftime('%H') + ('+1' if h >= 24 - start_local.hour else '') for h in hours]

ramp = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95', '#0d366b']
cmap = LinearSegmentedColormap.from_list('blue', ramp); cmap.set_bad('#f3f3f3')
CAP = 15.0
plt.rcParams.update({'font.family': 'serif', 'font.size': 7})
fig, axes = plt.subplots(2, 1, figsize=(10, 2 * (0.3 * len(cand) + 1.0)), gridspec_kw={'hspace': 0.35})
for ax, (c, title) in zip(axes, classes):
    g = grids[c]
    im = ax.imshow(np.clip(g, 0, CAP), cmap=cmap, vmin=0, vmax=CAP, aspect='auto')
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            v = g[i, j]
            if np.isnan(v):
                continue
            txt = f'{v/60:.0f}h' if v > 99 else (f'{v:.0f}' if v >= 10 else f'{v:.1f}')
            ax.text(j, i, txt, ha='center', va='center', fontsize=6.5, color='white' if v > CAP * 0.55 else '#1a1a1a')
    ax.set_xticks(range(len(hours)), labels, fontsize=7.5)
    ax.set_yticks(range(len(cand)), cand, fontsize=7.5)
    ax.set_title(f'{title} turnarounds', fontsize=9, loc='left')
    ax.set_xticks(np.arange(-.5, len(hours)), minor=True)
    ax.set_yticks(np.arange(-.5, len(cand)), minor=True)
    ax.grid(which='minor', color='white', linewidth=1.2)
    ax.tick_params(which='minor', length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
axes[1].set_xlabel('Hour of day (local time)', fontsize=8.5)
cb = fig.colorbar(im, ax=axes, fraction=0.025, pad=0.01)
cb.set_label(f'Median time since the previous event (min; scale capped at {CAP:.0f})', fontsize=7.5)
cb.outline.set_visible(False)
print('rows', len(cand), '| hours', labels, '| carriers', x.drop_duplicates('object_id')['carrier'].value_counts().to_dict())
promenade.display(fig)
