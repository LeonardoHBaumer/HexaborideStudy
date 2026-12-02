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
    base = mat.replace('_B10', '')
    base = base.replace('_Li1', ' +1.0% Li').replace('_Li25', ' +2.5% Li')
    base = base.replace('B6', 'B$_6$')
    return base

FS_TITLE = 30
FS_SUPTITLE = 26
FS_AXIS = 24
FS_TICK = 18
FS_LEGEND = 14

fig, _ax = plt.subplots(1, 1, figsize=(11, 10.5))
axes = [_ax]   # natural boron only (100% B-10 is not used in the paper)
titles = ['Natural boron (19.9% $^{10}$B)', '100% $^{10}$B']

for ax, mats, title in zip(axes, [NATURAL_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'FilmSlab', extract)
        if d is None:
            continue
        ax.errorbar(d['t'], d['alpha_esc'], yerr=d['alpha_esc_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=f'{label(mat)}  \u03b1', capsize=3, markersize=7,
                    linewidth=2.0)
        ax.errorbar(d['t'], d['li7_esc'], yerr=d['li7_esc_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    capsize=3, markersize=6, linewidth=1.4,
                    alpha=0.5, markerfacecolor='none')
    ax.axhline(0.5, color='gray', linestyle='--', linewidth=1.2, alpha=0.6)
    ax.set_xscale('log')
    ax.set_xlabel('Film thickness (\u00b5m)', fontsize=FS_AXIS)
    ax.set_title(title, fontsize=FS_TITLE, pad=14)
    ax.tick_params(axis='both', labelsize=FS_TICK)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=FS_LEGEND)

axes[0].set_ylabel('Escape fraction to external readout', fontsize=FS_AXIS)
fig.suptitle('Charged-particle escape vs thickness\n'
             'Solid markers: $\\alpha$   Open markers: $^{7}$Li',
             fontsize=FS_SUPTITLE, y=1.04)
plt.tight_layout()

outfile = os.path.join(OUT_DIR, 'charged_particle_escape.png')
plt.savefig(outfile, dpi=300, bbox_inches='tight')
plt.show()

print(f"\nPlot saved to: {outfile}")
