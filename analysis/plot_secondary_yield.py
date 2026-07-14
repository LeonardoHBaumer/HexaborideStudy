import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, COLORS, MARKERS,
                     OUT_DIR, binom_err)


# Emitted = created by the capture reaction, regardless of whether the
# product ever leaves the film. Not to be confused with escape.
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


data = {m: load_sweep(m, 'FilmSlab', extract) for m in MATERIALS}

fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    ax.errorbar(d['t'], d['alpha_yield'], yerr=d['alpha_yield_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=f'{mat}  α', capsize=2, markersize=5, linewidth=1.5)
    ax.errorbar(d['t'], d['li7_yield'], yerr=d['li7_yield_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=f'{mat}  Li-7', capsize=2, markersize=4,
                linewidth=1.2, linestyle=':', alpha=0.65,
                markerfacecolor='none')

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Particles emitted per incident neutron')
ax.set_title('Secondary particle yields vs film thickness\n'
             'Bare film, natural boron (19.9% B-10), 25 meV neutrons')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9, ncol=2)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'secondary_yield.png')
plt.savefig(outfile, dpi=150)
plt.show()

# B-10(n,alpha)Li-7 emits exactly one alpha and one Li-7 per capture,
# so both ratios below must come out at ~1.000. Any deviation signals
# a scoring bug.
print(f"\n{'Mat':<6} {'t(um)':>7} {'Cap(%)':>8} {'aYield(%)':>10} "
      f"{'a/capture':>10} {'Li7/capture':>12}")
print("-" * 58)
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        cap = d['capture'][i]
        r_a = d['alpha_yield'][i] / cap if cap > 0 else 0.
        r_l = d['li7_yield'][i]   / cap if cap > 0 else 0.
        print(f"{mat:<6} {t:>7.1f} {cap*100:>8.3f} "
              f"{d['alpha_yield'][i]*100:>10.3f} "
              f"{r_a:>10.4f} {r_l:>12.4f}")

print(f"\nPlot saved to: {outfile}")
