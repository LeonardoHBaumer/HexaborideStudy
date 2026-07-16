import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, MATERIALS_B10, COLORS,
                     MARKERS, LINESTYLES, OUT_DIR, binom_err)


def extract(df):
    n    = len(df)
    hits = (df['SensorEdep_keV'] > 100).sum()
    nc   = df['Captured'].sum()
    return {
        'eff':     hits / n,
        'eff_err': binom_err(hits, n),
        'capture': nc / n,
    }


fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    label = mat.replace('_B10', ' (100% B-10)') if '_B10' in mat else mat
    ax.errorbar(d['t'], np.array(d['eff']) * 100,
                yerr=np.array(d['eff_err']) * 100,
                marker=MARKERS[mat], color=COLORS[mat],
                linestyle=LINESTYLES[mat],
                label=label, capsize=3, markersize=6, linewidth=1.5)

ax.set_xlabel('Converter thickness (µm)')
ax.set_ylabel('ActiveSi detection efficiency at 100 keV (%)')
ax.set_title('Practical planar PIN: converter thickness sweep\n'
             'Solid: natural boron (19.9% B-10)   Dashed: 100% B-10')
ax.grid(True, alpha=0.3)
ax.legend(fontsize=9)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'pin_efficiency.png')
plt.savefig(outfile, dpi=150)
plt.show()

print(f"\n{'Material':<12} {'t(um)':>7} {'Cap(%)':>8} {'Eff@100keV(%)':>15}")
print("-" * 46)
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        print(f"{mat:<12} {t:>7.1f} {d['capture'][i]*100:>8.3f} "
              f"{d['eff'][i]*100:>15.4f}")

print("\nPeak efficiency (100 keV threshold):")
for mat in MATERIALS + MATERIALS_B10:
    d = load_sweep(mat, 'PracticalPIN', extract)
    if d is None:
        continue
    eff = np.array(d['eff'])
    i   = int(np.argmax(eff))
    print(f"  {mat}: {eff[i]*100:.4f} % at {d['t'][i]:.1f} um")

print(f"\nPlot saved to: {outfile}")
