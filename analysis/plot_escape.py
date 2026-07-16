import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    na_emit = df['AlphaEmitted'].sum()
    nl_emit = df['Li7Emitted'].sum()
    na_fwd  = df['AlphaForward'].sum()
    nl_fwd  = df['Li7Forward'].sum()
    return {
        'alpha_esc':     na_fwd / na_emit if na_emit > 0 else 0.,
        'alpha_esc_err': binom_err(na_fwd, na_emit),
        'li7_esc':       nl_fwd / nl_emit if nl_emit > 0 else 0.,
        'li7_esc_err':   binom_err(nl_fwd, nl_emit),
    }


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    ax.errorbar(d['t'], d['alpha_esc'], yerr=d['alpha_esc_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=f'{label}  α', capsize=2, markersize=5, linewidth=1.5)
    ax.errorbar(d['t'], d['li7_esc'], yerr=d['li7_esc_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=f'{label}  Li-7', capsize=2, markersize=4,
                linewidth=1.0, alpha=0.6, markerfacecolor='none')

ax.axhline(0.5, color='gray', linestyle='--', linewidth=1, alpha=0.7)
ax.text(0.12, 0.515, 'isotropic limit (0.5)', fontsize=8, color='gray')
ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Escape fraction to external readout')
ax.set_title('Charged-particle escape vs thickness\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=7, ncol=2)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'charged_particle_escape.png')
plt.savefig(outfile, dpi=150)
plt.show()
print(f"\nPlot saved to: {outfile}")
