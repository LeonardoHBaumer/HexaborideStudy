import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import numpy as np
import os
from hexdata import (load_sweep, MATERIALS_ALL, COLORS, MARKERS, LINESTYLES,
                     OUT_DIR, binom_err)

def extract(df):
    n  = len(df)
    na = df['AlphaToSensor'].sum()
    nl = df['Li7ToSensor'].sum()
    nc = df['Captured'].sum()
    tot = na + nl
    return {
        'total':           tot / n,
        'total_err':       binom_err(tot, n),
        'capture':         nc / n,
        'esc_per_capture': tot / nc if nc > 0 else 0.,
    }

# Font sizes calibrated for a ~50x50 cm print (points -> physical size on
# paper is fixed by figsize in inches, independent of dpi).
FS_TITLE = 34
FS_AXIS = 28
FS_TICK = 22
FS_LEGEND_TITLE = 20
FS_LEGEND = 18

fig, ax = plt.subplots(figsize=(19.7, 19.7))  # ~50x50 cm

for mat in MATERIALS_ALL:
    d = load_sweep(mat, 'FilmOnSi', extract)
    if d is None:
        continue
    is_b10 = '_B10' in mat
    ax.errorbar(d['t'], np.array(d['total']) * 100,
                yerr=np.array(d['total_err']) * 100,
                marker=MARKERS[mat], linestyle=LINESTYLES[mat],
                color=COLORS[mat],
                markerfacecolor=COLORS[mat] if is_b10 else 'white',
                markeredgecolor=COLORS[mat], markeredgewidth=1.8,
                capsize=4, markersize=10, linewidth=2.4)

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)', fontsize=FS_AXIS)
ax.set_ylabel('Charged products reaching readout per neutron (%)', fontsize=FS_AXIS)
ax.set_title('Film on ideal Si: capture-vs-escape trade-off', fontsize=FS_TITLE, pad=22)
ax.grid(True, which='both', alpha=0.3)
ax.tick_params(axis='both', labelsize=FS_TICK)

# Three compact legends (element=color+marker shape, Li doping=linestyle,
# B enrichment=marker fill) instead of one 18-entry legend.
element_handles = [
    mlines.Line2D([], [], color='tab:green', marker='o', linestyle='-', markersize=11, label='Ca'),
    mlines.Line2D([], [], color='tab:purple', marker='s', linestyle='-', markersize=11, label='Sr'),
    mlines.Line2D([], [], color='tab:orange', marker='^', linestyle='-', markersize=11, label='Ba'),
]
doping_handles = [
    mlines.Line2D([], [], color='black', linestyle='-', linewidth=2.4, label='Undoped'),
    mlines.Line2D([], [], color='black', linestyle=':', linewidth=2.4, label='+1.0 at% Li'),
    mlines.Line2D([], [], color='black', linestyle='-.', linewidth=2.4, label='+2.5 at% Li'),
]
enrich_handles = [
    mlines.Line2D([], [], color='black', marker='o', linestyle='None', markersize=11,
                  markerfacecolor='white', markeredgecolor='black', label='Natural B (19.9% B-10)'),
    mlines.Line2D([], [], color='black', marker='o', linestyle='None', markersize=11,
                  markerfacecolor='black', markeredgecolor='black', label='100% B-10'),
]

fig.subplots_adjust(bottom=0.22)
fig.legend(handles=element_handles, title='Element', loc='lower left',
           bbox_to_anchor=(0.05, 0.01), ncol=3, fontsize=FS_LEGEND,
           title_fontsize=FS_LEGEND_TITLE, frameon=False)
fig.legend(handles=doping_handles, title='Li doping', loc='lower center',
           bbox_to_anchor=(0.5, 0.01), ncol=1, fontsize=FS_LEGEND,
           title_fontsize=FS_LEGEND_TITLE, frameon=False)
fig.legend(handles=enrich_handles, title='B enrichment', loc='lower right',
           bbox_to_anchor=(0.97, 0.01), ncol=1, fontsize=FS_LEGEND,
           title_fontsize=FS_LEGEND_TITLE, frameon=False)

outfile = os.path.join(OUT_DIR, 'products_to_readout_combined.png')
plt.savefig(outfile, dpi=300, bbox_inches='tight')
plt.show()

print("\nPeak of the trade-off curve:")
for mat in MATERIALS_ALL:
    d = load_sweep(mat, 'FilmOnSi', extract)
    if d is None:
        continue
    i = int(np.argmax(d['total']))
    print(f"  {mat}: {d['total'][i]*100:.4f} % at {d['t'][i]:.1f} um")
print(f"\nPlot saved to: {outfile}")
