import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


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


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    ax.errorbar(d['t'], d['emit'], yerr=d['emit_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=f'{label}  emitted', capsize=2, markersize=5,
                linewidth=1.5)
    ax.errorbar(d['t'], d['esc'], yerr=d['esc_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=f'{label}  escaped', capsize=2, markersize=4,
                linewidth=1.2, alpha=0.6, markerfacecolor='none')

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('478 keV γ per incident neutron')
ax.set_title('478 keV gamma branch: emission and film escape\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=7, ncol=2)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'gamma_478_branch.png')
plt.savefig(outfile, dpi=150)
plt.show()

print(f"\n{'Material':<12} {'t(um)':>7} {'Cap(%)':>8} {'emit/cap':>10} {'esc/emitted':>12}")
print("-" * 52)
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmSlab', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        print(f"{mat:<12} {t:>7.1f} {d['capture'][i]*100:>8.3f} "
              f"{d['emit_per_capture'][i]:>10.4f} "
              f"{d['esc_frac'][i]:>12.4f}")

print(f"\nPlot saved to: {outfile}")
