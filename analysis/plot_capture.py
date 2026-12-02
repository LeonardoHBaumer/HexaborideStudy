import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n  = len(df)
    nc = df['Captured'].sum()
    return {
        'capture':     nc / n,
        'capture_err': binom_err(nc, n),
    }


def label(mat):
    m = mat.replace('_B10', '').replace('_Li1', ' + 1.0 at% Li') \
           .replace('_Li25', ' + 2.5 at% Li')
    return m


fig, _ax = plt.subplots(1, 1, figsize=(8, 6))
axes = [_ax]   # natural boron only (100% B-10 is not used in the paper)
titles = ['Natural boron (19.9% B-10)', '100% B-10']

for ax, mats, title in zip(axes, [NATURAL_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'FilmSlab', extract)
        if d is None:
            continue
        ax.errorbar(d['t'], np.array(d['capture']) * 100,
                    yerr=np.array(d['capture_err']) * 100,
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=label(mat), capsize=2, markersize=4,
                    linewidth=1.4)
    ax.set_xscale('log')
    ax.set_xlabel('Film thickness (µm)')
    ax.set_title(title)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=8)

axes[0].set_ylabel('Capture probability per incident thermal neutron (%)')
fig.suptitle('Bare-film neutron capture vs thickness', y=1.01)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'capture_vs_thickness.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()

print(f"\n{'Material':<16} {'t(um)':>7} {'Capture (%)':>13}")
print("-" * 40)
for mat in NATURAL_MATS:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        print(f"{mat:<16} {t:>7.1f} {d['capture'][i]*100:>13.3f}")

print(f"\nPlot saved to: {outfile}")
