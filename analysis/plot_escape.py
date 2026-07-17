import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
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
        ax.errorbar(d['t'], d['alpha_esc'], yerr=d['alpha_esc_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=f'{label(mat)}  α', capsize=2, markersize=4,
                    linewidth=1.4)
        ax.errorbar(d['t'], d['li7_esc'], yerr=d['li7_esc_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    capsize=2, markersize=3, linewidth=1.0,
                    alpha=0.5, markerfacecolor='none')
    ax.axhline(0.5, color='gray', linestyle='--', linewidth=1, alpha=0.6)
    ax.set_xscale('log')
    ax.set_xlabel('Film thickness (µm)')
    ax.set_title(title)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=7)

axes[0].set_ylabel('Escape fraction to external readout')
fig.suptitle('Charged-particle escape vs thickness\n'
             'Solid markers: α   Open markers: Li-7', y=1.02)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'charged_particle_escape.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()
print(f"\nPlot saved to: {outfile}")
