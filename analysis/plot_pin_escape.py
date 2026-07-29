import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


# Two quantities compared on the same axes:
#   AlphaForward / AlphaEmitted   -- left the film toward the readout
#   AlphaThroughStack / AlphaEmitted -- survived the front stack (Al + p++)
#                                      and entered the ActiveSi
# The gap between the two curves is the absorption cost of the front stack.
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
    return mat.replace('_B10', '').replace('_Li1', ' + 1.0 at% Li') \
              .replace('_Li25', ' + 2.5 at% Li')


fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
titles = ['Natural boron (19.9% B-10)', '100% B-10']

for ax, mats, title in zip(axes, [NATURAL_MATS, B10_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'PracticalPIN', extract)
        if d is None:
            continue
        lbl = label(mat)
        # Forward: dashed, thinner
        ax.errorbar(d['t'], d['alpha_fwd'], yerr=d['alpha_fwd_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle='--',
                    capsize=2, markersize=3, linewidth=1.0, alpha=0.5)
        # Through stack: solid, prominent
        ax.errorbar(d['t'], d['alpha_stack'], yerr=d['alpha_stack_err'],
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=lbl, capsize=2, markersize=4, linewidth=1.4)

    ax.axhline(0.5, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    ax.set_xscale('log')
    ax.set_xlabel('Converter thickness (µm)')
    ax.set_title(title)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=7)

axes[0].set_ylabel('Fraction of emitted alphas')
fig.suptitle('PracticalPIN: alphas leaving film (dashed) vs reaching ActiveSi (solid)\n'
             'Gap between curves = absorption in Al anode + p++ Si', y=1.02)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'pin_escape.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()

# Summary table
print(f"\n{'Material':<16} {'t(um)':>7} {'Forward':>9} {'ThroughStack':>13} {'Stack cost%':>12}")
print('-' * 60)
for mat in NATURAL_MATS + B10_MATS:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        fwd   = d['alpha_fwd'][i]
        stack = d['alpha_stack'][i]
        cost  = (fwd - stack) / fwd * 100 if fwd > 0 else 0.
        print(f"{mat:<16} {t:>7.1f} {fwd:>9.4f} {stack:>13.4f} {cost:>12.1f}")

print(f"\nPlot saved to: {outfile}")
