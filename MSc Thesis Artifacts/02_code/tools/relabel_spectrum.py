"""Crop the Promenade performance-spectrum screenshot to its plot area and add
print-size row labels, time axis and colour legend (the flows are unchanged).
Usage: python relabel_spectrum.py <screenshot.png> <out.png>"""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from PIL import Image

src, out = sys.argv[1:3]
im = Image.open(src).convert('RGB')
X0, Y0, X1, Y1 = 283, 140, im.width, im.height   # plot area without Promenade's labels
crop = im.crop((X0, Y0, X1, Y1))

ticks_px = [286, 445, 604, 763, 921, 1080, 1240, 1399, 1557]
ticks_lb = ['04:59', '07:55', '10:50', '13:46', '16:42', '19:38', '22:33', '01:29\n(+1)', '04:25\n(+1)']
rows_px = [(147, 260), (262, 375), (377, 490), (492, 605)]
rows_lb = ['(1) Baggage Unload Complete\n→ Baggage Load Start',
           '(2) Start-Up Approved\n→ Off Block',
           '(3) Aircraft Ready\n→ Pushback Tug Attached',
           '(4) In-Block → Start\nGround Handling (reference)']

plt.rcParams.update({'font.family': 'serif', 'font.size': 9})
fig, ax = plt.subplots(figsize=(7.4, 3.6))
ax.imshow(crop, extent=(X0, X1, Y1, Y0), aspect='auto', interpolation='lanczos')
ax.set_xlim(X0, X1); ax.set_ylim(Y1, Y0)
ax.set_xticks(ticks_px, ticks_lb, fontsize=8)
ax.set_yticks([(a + b) / 2 for a, b in rows_px], rows_lb, fontsize=8.5)
ax.tick_params(length=0)
ax.set_xlabel('Time (UTC), 8–9 November 2026', fontsize=9)
for s in ax.spines.values():
    s.set_visible(False)
legend = [Patch(color=c, label=l) for c, l in [('#1f5fa8', 'Fastest 25%'), ('#4aa8e0', 'Fast'),
                                               ('#f2b134', 'Slow'), ('#de5a45', 'Slowest 25%')]]
ax.legend(handles=legend, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=4, frameon=False, fontsize=8.5)
fig.savefig(out, dpi=300, bbox_inches='tight')
print('saved', out)
