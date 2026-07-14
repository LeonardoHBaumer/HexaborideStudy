import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, COLORS, MARKERS,
                     OUT_DIR, binom_err)


# Forward escape: the product left the film through the +Z face, i.e.
# towards where a readout would sit. Normalised by emitted, so this is
# the fraction of produced particles that actually get out on the
# useful side. Isotropic emission caps this at ~0.5 for a thin film.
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
        'n_emit':        na_emit,
    }


data = {m: load_sweep(m, 'FilmSlab', extract) for m in MATERIALS}

fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    ax.errorbar(d['t'], d['alpha_esc'], yerr=d['alpha_esc_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=f'{mat}  α', capsize=2, markersize=5, linewidth=1.5)
    ax.errorbar(d['t'], d['li7_esc'], yerr=d['li7_esc_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=f'{mat}  Li-7', capsize=2, markersize=4,
                linewidth=1.2, linestyle=':', alpha=0.65,
                markerfacecolor='none')

# Isotropic-emission ceiling: half the products head the wrong way.
ax.axhline(0.5, color='gray', linestyle='--', linewidth=1, alpha=0.7)
ax.text(0.12, 0.515, 'isotropic limit (0.5)', fontsize=8, color='gray')

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Escape fraction to external readout')
ax.set_title('Charged-particle escape vs thickness\n'
             'Self-absorption sets in as the film thickens')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9, ncol=2)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'charged_particle_escape.png')
plt.savefig(outfile, dpi=150)
plt.show()

# For a film much thicker than the product range R, only products born
# within R of the exit face get out, so escape -> R/(2t). Inverting
# gives a range estimate that should be stable across thick points.
print(f"\n{'Mat':<6} {'t(um)':>7} {'a-esc':>8} {'Li7-esc':>9} "
      f"{'R_a(um)':>9} {'R_Li7(um)':>10}")
print("-" * 54)
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        ra = 2 * t * d['alpha_esc'][i] if t > 15 else float('nan')
        rl = 2 * t * d['li7_esc'][i]   if t > 15 else float('nan')
        ra_s = f"{ra:>9.2f}" if ra == ra else f"{'-':>9}"
        rl_s = f"{rl:>10.2f}" if rl == rl else f"{'-':>10}"
        print(f"{mat:<6} {t:>7.1f} {d['alpha_esc'][i]:>8.3f} "
              f"{d['li7_esc'][i]:>9.3f} {ra_s} {rl_s}")

print(f"\nPlot saved to: {outfile}")
