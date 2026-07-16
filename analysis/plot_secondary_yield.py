import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n  = len(df)
    na = df['AlphaEmitted'].sum()
    nl = df['Li7Emitted'].sum()
    nc = df['Captured'].sum()
    return {
        'alpha_yield':     na / n,
        'alpha_yield_err': binom_err(na, n),
        'li7_yield':       nl / n,
        'li7_yield_err':   binom_err(nl, n),
        'capture':         nc / n,
    }


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    ax.errorbar(d['t'], d['alpha_yield'], yerr=d['alpha_yield_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=label, capsize=2, markersize=5, linewidth=1.5)

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Particles emitted per incident neutron')
ax.set_title('Secondary particle yields vs film thickness\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'secondary_yield.png')
plt.savefig(outfile, dpi=150)
plt.show()

print(f"\n{'Material':<12} {'t(um)':>7} {'Cap(%)':>8} {'aYield(%)':>10} {'a/capture':>10}")
print("-" * 52)
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        cap = d['capture'][i]
        r_a = d['alpha_yield'][i] / cap if cap > 0 else 0.
        print(f"{mat:<12} {t:>7.1f} {cap*100:>8.3f} "
              f"{d['alpha_yield'][i]*100:>10.3f} {r_a:>10.4f}")

print(f"\nPlot saved to: {outfile}")
