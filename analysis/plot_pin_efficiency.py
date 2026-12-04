import matplotlib.pyplot as plt
from hexdata import PIN_THRESHOLD_KEV
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n    = len(df)
    hits = (df['SensorEdep_keV'] > PIN_THRESHOLD_KEV).sum()
    nc   = df['Captured'].sum()
    return {
        'eff':     hits / n,
        'eff_err': binom_err(hits, n),
        'capture': nc / n,
    }


def label(mat):
    return mat.replace('_B10', '').replace('_Li1', ' + 1.0 at% Li') \
              .replace('_Li25', ' + 2.5 at% Li')


fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
titles = ['Natural boron (19.9% B-10)', '100% B-10']

for ax, mats, title in zip(axes, [NATURAL_MATS, B10_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'PracticalPIN', extract)
        if d is None:
            continue
        ax.errorbar(d['t'], np.array(d['eff']) * 100,
                    yerr=np.array(d['eff_err']) * 100,
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=label(mat), capsize=3, markersize=5, linewidth=1.5)
    ax.set_xlabel('Converter thickness (µm)')
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

axes[0].set_ylabel('ActiveSi detection efficiency at 300 keV (%)')
fig.suptitle('Practical planar PIN: converter thickness sweep', y=1.01)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'pin_efficiency.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()

print("\nPeak efficiency (300 keV threshold):")
for mat in NATURAL_MATS + B10_MATS:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    eff = np.array(d['eff'])
    i   = int(np.argmax(eff))
    print(f"  {mat}: {eff[i]*100:.4f} % at {d['t'][i]:.1f} um")

print(f"\nPlot saved to: {outfile}")
