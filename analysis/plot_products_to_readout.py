import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n  = len(df)
    na = df['AlphaToSensor'].sum()
    nl = df['Li7ToSensor'].sum()
    nc = df['Captured'].sum()
    tot = na + nl
    return {
        'total':           tot / n,
        'total_err':       binom_err(tot, n),
        'capture':         nc / n,
        'esc_per_capture': tot / nc if nc > 0 else 0.,
    }


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmOnSi', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    ax.errorbar(d['t'], np.array(d['total']) * 100,
                yerr=np.array(d['total_err']) * 100,
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=label, capsize=2, markersize=6, linewidth=1.6)

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Charged products reaching readout per neutron (%)')
ax.set_title('Film on ideal Si: capture-vs-escape trade-off\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, which='both', alpha=0.3)
ax.legend(fontsize=9)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'products_to_readout.png')
plt.savefig(outfile, dpi=150)
plt.show()

print(f"\n{'Material':<12} {'t(um)':>7} {'Cap(%)':>8} {'esc/cap':>9} "
      f"{'Total(%)':>9} {'Cap*esc':>9}")
print("-" * 58)
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmOnSi', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        check = d['capture'][i] * d['esc_per_capture'][i]
        print(f"{mat:<12} {t:>7.1f} {d['capture'][i]*100:>8.3f} "
              f"{d['esc_per_capture'][i]:>9.3f} "
              f"{d['total'][i]*100:>9.4f} {check*100:>9.4f}")

print("\nPeak of the trade-off curve:")
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'FilmOnSi', extract)
    if d is None:
        continue
    i = int(np.argmax(d['total']))
    print(f"  {mat}: {d['total'][i]*100:.4f} % at {d['t'][i]:.1f} um")

print(f"\nPlot saved to: {outfile}")
