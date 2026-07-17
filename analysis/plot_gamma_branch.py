import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n    = len(df)
    nc   = df['Captured'].sum()
    emit = df['Gamma478'].sum()
    esc  = df['Gamma478Escaped'].sum()
    return {
        'emit':     emit / n,
        'emit_err': binom_err(emit, n),
        'esc':      esc / n,
        'esc_err':  binom_err(esc, n),
        'capture':  nc / n,
        'emit_per_capture': emit / nc if nc > 0 else 0.,
    }


def label(mat):
    return mat.replace('_B10', '').replace('_Li1', ' + 1.0 at% Li') \
              .replace('_Li25', ' + 2.5 at% Li')


fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
titles = ['Natural boron (19.9% B-10)', '100% B-10']

for ax, mats, title in zip(axes, [NATURAL_MATS, B10_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'FilmSlab', extract)
        if d is None:
            continue
        ax.errorbar(d['t'], d['emit'], yerr=d['emit_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=label(mat), capsize=2, markersize=4, linewidth=1.4)
    ax.set_xscale('log')
    ax.set_xlabel('Film thickness (µm)')
    ax.set_title(title)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=8)

axes[0].set_ylabel('478 keV γ per incident neutron')
fig.suptitle('478 keV gamma branch: emission vs film thickness', y=1.01)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'gamma_478_branch.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()
print(f"\nPlot saved to: {outfile}")
