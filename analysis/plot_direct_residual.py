import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR)


def extract(df):
    n = len(df)
    residual = (df['FilmEdep_keV']
                - df['AlphaFilmEdep_keV']
                - df['Li7FilmEdep_keV']
                - df['OtherFilmEdep_keV'])
    residual = residual.clip(lower=0)
    return {'residual_per_n': residual.sum() / n}


def label(mat):
    return mat.replace('_B10', '').replace('_Li1', ' + 1.0 at% Li') \
              .replace('_Li25', ' + 2.5 at% Li')


fig, _ax = plt.subplots(1, 1, figsize=(8, 6))
axes = [_ax]   # natural boron only (100% B-10 is not used in the paper)
titles = ['Natural boron (19.9% B-10)', '100% B-10']

for ax, mats, title in zip(axes, [NATURAL_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'FilmSlab', extract)
        if d is None:
            continue
        y = np.array(d['residual_per_n'])
        y_plot = np.where(y > 1e-10, y, np.nan)
        ax.plot(d['t'], y_plot,
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=label(mat), markersize=4, linewidth=1.3)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('Film thickness (µm)')
    ax.set_title(title)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=8)

axes[0].set_ylabel('Residual film E_dep per neutron (keV)')
fig.suptitle('Identity residual FilmEdep - Alpha - Li7 - Other (bookkeeping check, not a physical bound)', y=1.01)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'direct_residual_tight.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()
print(f"\nPlot saved to: {outfile}")
