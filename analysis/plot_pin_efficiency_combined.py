import matplotlib.pyplot as plt
from hexdata import PIN_THRESHOLD_KEV
import matplotlib.lines as mlines
import numpy as np
import os
from hexdata import (load_sweep, MATERIALS_ALL, NATURAL_MATS, B10_MATS,
                     COLORS, MARKERS, LINESTYLES, OUT_DIR, binom_err)

def extract(df):
    n    = len(df)
    hits = (df['SensorEdep_keV'] > PIN_THRESHOLD_KEV).sum()
    nc   = df['Captured'].sum()
    return {
        'eff':     hits / n,
        'eff_err': binom_err(hits, n),
        'capture': nc / n,
    }

FS_TITLE = 34
FS_AXIS = 28
FS_TICK = 22
FS_LEGEND_TITLE = 20
FS_LEGEND = 18

fig, ax = plt.subplots(figsize=(19.7, 19.7))  # ~50 x 50 cm

for mat in MATERIALS_ALL:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    is_b10 = mat in B10_MATS
    ax.errorbar(d['t'], np.array(d['eff']) * 100,
                yerr=np.array(d['eff_err']) * 100,
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                markerfacecolor=COLORS[mat] if is_b10 else 'white',
                markeredgecolor=COLORS[mat], markeredgewidth=1.5,
                capsize=4, markersize=9, linewidth=2.2)

ax.set_xlabel('Converter thickness (\u00b5m)', fontsize=FS_AXIS)
ax.set_ylabel('ActiveSi detection efficiency at 300 keV (%)', fontsize=FS_AXIS)
ax.tick_params(axis='both', labelsize=FS_TICK)
ax.set_title('Practical planar PIN: converter thickness sweep',
             fontsize=FS_TITLE, pad=20)
ax.grid(True, alpha=0.3)

# Three compact proxy-handle legends (Element / Li doping / B enrichment)
# instead of one unwieldy 18-entry legend.
element_handles = [
    mlines.Line2D([], [], color='tab:green',  marker='o', linestyle='-',
                  markersize=10, linewidth=2.2, label='CaB$_6$'),
    mlines.Line2D([], [], color='tab:purple', marker='s', linestyle='-',
                  markersize=10, linewidth=2.2, label='SrB$_6$'),
    mlines.Line2D([], [], color='tab:orange', marker='^', linestyle='-',
                  markersize=10, linewidth=2.2, label='BaB$_6$'),
]
li_handles = [
    mlines.Line2D([], [], color='black', linestyle='-',
                  linewidth=2.2, label='undoped'),
    mlines.Line2D([], [], color='black', linestyle=':',
                  linewidth=2.2, label='+1.0% Li'),
    mlines.Line2D([], [], color='black', linestyle='-.',
                  linewidth=2.2, label='+2.5% Li'),
]
enrich_handles = [
    mlines.Line2D([], [], color='black', marker='o', linestyle='',
                  markersize=10, markerfacecolor='white',
                  markeredgecolor='black', markeredgewidth=1.5,
                  label='Natural boron (19.9% $^{10}$B)'),
    mlines.Line2D([], [], color='black', marker='o', linestyle='',
                  markersize=10, markerfacecolor='black',
                  label='100% $^{10}$B'),
]

fig.legend(handles=element_handles, title='Element', fontsize=FS_LEGEND,
          title_fontsize=FS_LEGEND_TITLE, loc='lower left',
          bbox_to_anchor=(0.06, -0.03), ncol=1, frameon=False)
fig.legend(handles=li_handles, title='Li doping', fontsize=FS_LEGEND,
          title_fontsize=FS_LEGEND_TITLE, loc='lower center',
          bbox_to_anchor=(0.5, -0.03), ncol=1, frameon=False)
fig.legend(handles=enrich_handles, title='B enrichment', fontsize=FS_LEGEND,
          title_fontsize=FS_LEGEND_TITLE, loc='lower right',
          bbox_to_anchor=(0.94, -0.03), ncol=1, frameon=False)

plt.tight_layout(rect=[0, 0.08, 1, 1])

outfile = os.path.join(OUT_DIR, 'pin_efficiency_combined.png')
plt.savefig(outfile, dpi=300, bbox_inches='tight')
plt.show()

print("\nPeak efficiency (300 keV threshold):")
for mat in MATERIALS_ALL:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    eff = np.array(d['eff'])
    i   = int(np.argmax(eff))
    print(f"  {mat}: {eff[i]*100:.4f} % at {d['t'][i]:.1f} um")
print(f"\nPlot saved to: {outfile}")
