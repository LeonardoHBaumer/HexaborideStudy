import matplotlib.pyplot as plt
import numpy as np
import os
from hexdata import (load_sweep, NATURAL_MATS, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)

def extract(df):
    na_emit  = df['AlphaEmitted'].sum()
    nl_emit  = df['Li7Emitted'].sum()
    na_fwd   = df['AlphaForward'].sum()
    nl_fwd   = df['Li7Forward'].sum()
    na_stack = df['AlphaThroughStack'].sum()
    nl_stack = df['Li7ThroughStack'].sum()
    return {
        'alpha_fwd':       na_fwd   / na_emit if na_emit > 0 else 0.,
        'alpha_fwd_err':   binom_err(na_fwd,   na_emit),
        'li7_fwd':         nl_fwd   / nl_emit if nl_emit > 0 else 0.,
        'li7_fwd_err':     binom_err(nl_fwd,   nl_emit),
        'alpha_stack':     na_stack / na_emit if na_emit > 0 else 0.,
        'alpha_stack_err': binom_err(na_stack, na_emit),
        'li7_stack':       nl_stack / nl_emit if nl_emit > 0 else 0.,
        'li7_stack_err':   binom_err(nl_stack, nl_emit),
    }

def label(mat):
    base = mat.replace('_B10', '')
    base = base.replace('_Li1', ' +1.0% Li').replace('_Li25', ' +2.5% Li')
    base = base.replace('B6', 'B$_6$')
    return base

# Font sizes matched to pin_efficiency_combined.py
FS_TITLE = 34   # used for the suptitle here (this figure has no separate axis title)
FS_AXIS = 28
FS_TICK = 22
FS_LEGEND = 18

fig, ax = plt.subplots(figsize=(19.7, 19.7))  # ~50 x 50 cm -- matches pin_efficiency_combined's width, square

for mat in NATURAL_MATS:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    lbl = label(mat)
    ax.errorbar(d['t'], d['alpha_fwd'], yerr=d['alpha_fwd_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle='--',
                capsize=3, markersize=6, linewidth=1.6, alpha=0.5)
    ax.errorbar(d['t'], d['alpha_stack'], yerr=d['alpha_stack_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=lbl, capsize=3, markersize=7, linewidth=2.0)

ax.axhline(0.5, color='gray', linestyle=':', linewidth=1.2, alpha=0.5)
ax.set_xscale('log')
ax.set_xlabel('Converter thickness (\u00b5m)', fontsize=FS_AXIS)
ax.set_ylabel('Fraction of emitted alphas', fontsize=FS_AXIS)
ax.tick_params(axis='both', labelsize=FS_TICK)
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=FS_LEGEND)

fig.suptitle('PracticalPIN: alphas leaving film (dashed) vs reaching ActiveSi (solid) -- natural boron\n'
             'Gap between curves = absorption in Al anode + p++ Si',
             fontsize=FS_TITLE, y=1.04)
plt.tight_layout()

outfile = os.path.join(OUT_DIR, 'pin_escape.png')
plt.savefig(outfile, dpi=300, bbox_inches='tight')
plt.show()

print(f"\nPlot saved to: {outfile}")
