import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, COLORS, MARKERS,
                     OUT_DIR, binom_err)


# The Li-7 recoil is left excited in ~94% of B-10 captures and promptly
# emits a 478 keV gamma. Emitted counts that gamma at birth; escaped
# counts it crossing out of the film with its full energy intact.
def extract(df):
    n    = len(df)
    nc   = df['Captured'].sum()
    emit = df['Gamma478'].sum()
    esc  = df['Gamma478Escaped'].sum()

    return {
        'emit':     emit / n,
        'emit_err': binom_err(emit, n),
        'esc':      esc / n,
        'esc_err':  binom_err(esc, n),
        'capture':  nc / n,
        'emit_per_capture': emit / nc if nc > 0 else 0.,
        'esc_frac':         esc / emit if emit > 0 else 0.,
    }


data = {m: load_sweep(m, 'FilmSlab', extract) for m in MATERIALS}

fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    ax.errorbar(d['t'], d['emit'], yerr=d['emit_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=f'{mat}  emitted', capsize=2, markersize=5,
                linewidth=1.5)
    ax.errorbar(d['t'], d['esc'], yerr=d['esc_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=f'{mat}  escaped', capsize=2, markersize=4,
                linewidth=1.2, linestyle=':', alpha=0.7,
                markerfacecolor='none')

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('478 keV γ per incident neutron')
ax.set_title('478 keV gamma branch: emission and film escape\n'
             'Bare film, natural boron (19.9% B-10), 25 meV neutrons')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9, ncol=2)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'gamma_478_branch.png')
plt.savefig(outfile, dpi=150)
plt.show()

# Two checks: emission should sit at the ~0.94 branching ratio, and the
# escape fraction should stay near 1 because a 478 keV gamma has an
# attenuation length of centimetres in these materials.
print(f"\n{'Mat':<6} {'t(um)':>7} {'Cap(%)':>8} {'emit/cap':>10} "
      f"{'escaped/emitted':>16}")
print("-" * 52)
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        print(f"{mat:<6} {t:>7.1f} {d['capture'][i]*100:>8.3f} "
              f"{d['emit_per_capture'][i]:>10.4f} "
              f"{d['esc_frac'][i]:>16.4f}")

print(f"\nPlot saved to: {outfile}")
