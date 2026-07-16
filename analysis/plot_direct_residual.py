import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR)


def extract(df):
    n = len(df)
    residual = (df['FilmEdep_keV']
                - df['AlphaFilmEdep_keV']
                - df['Li7FilmEdep_keV']
                - df['OtherFilmEdep_keV'])
    residual = residual.clip(lower=0)
    return {
        'residual_per_n': residual.sum() / n,
        'other_per_n':    df['OtherFilmEdep_keV'].sum() / n,
    }


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    y = np.array(d['residual_per_n'])
    y_plot = np.where(y > 1e-10, y, np.nan)
    ax.plot(d['t'], y_plot,
            marker=MARKERS[mat], color=COLORS[mat],
            linestyle=LINESTYLES[mat],
            label=label, markersize=5, linewidth=1.3)

ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Residual film E_dep per neutron (keV)')
ax.set_title('Direct-deposition residual — tight bound on H1\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'direct_residual_tight.png')
plt.savefig(outfile, dpi=150)
plt.show()
print(f"\nPlot saved to: {outfile}")
