import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n  = len(df)
    nc = df['Captured'].sum()
    return {
        'capture':     nc / n,
        'capture_err': binom_err(nc, n),
    }


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    ax.errorbar(d['t'], np.array(d['capture']) * 100,
                yerr=np.array(d['capture_err']) * 100,
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=label, capsize=2, markersize=5, linewidth=1.5)

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Capture probability per incident thermal neutron (%)')
ax.set_title('Bare-film neutron capture vs thickness\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'capture_vs_thickness.png')
plt.savefig(outfile, dpi=150)
plt.show()

print(f"\n{'Material':<12} {'Thickness (um)':>15} {'Capture (%)':>13}")
print("-" * 44)
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        print(f"{mat:<12} {t:>15.1f} {d['capture'][i]*100:>13.3f}")

print(f"\nPlot saved to: {outfile}")
