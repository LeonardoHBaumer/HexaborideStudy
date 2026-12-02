import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, NATURAL_MATS, B10_MATS, COLORS,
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


def label(mat):
    return mat.replace('_B10', '').replace('_Li1', ' + 1.0 at% Li') \
              .replace('_Li25', ' + 2.5 at% Li')


fig, _ax = plt.subplots(1, 1, figsize=(8, 6))
axes = [_ax]   # natural boron only (100% B-10 is not used in the paper)
titles = ['Natural boron (19.9% B-10)', '100% B-10']

for ax, mats, title in zip(axes, [NATURAL_MATS], titles):
    for mat in mats:
        d = load_sweep(mat, 'FilmOnSi', extract)
        if d is None:
            continue
        ax.errorbar(d['t'], np.array(d['total']) * 100,
                    yerr=np.array(d['total_err']) * 100,
                    marker=MARKERS[mat], color=COLORS[mat],
                    linestyle=LINESTYLES[mat],
                    label=label(mat), capsize=2, markersize=4, linewidth=1.4)
    ax.set_xscale('log')
    ax.set_xlabel('Film thickness (µm)')
    ax.set_title(title)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=8)

axes[0].set_ylabel('Charged products reaching readout per neutron (%)')
fig.suptitle('Film on ideal Si: capture-vs-escape trade-off', y=1.01)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'products_to_readout.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
plt.show()

print("\nPeak of the trade-off curve:")
for mat in NATURAL_MATS:
    d = load_sweep(mat, 'FilmOnSi', extract)
    if d is None:
        continue
    i = int(np.argmax(d['total']))
    print(f"  {mat}: {d['total'][i]*100:.4f} % at {d['t'][i]:.1f} um")

print(f"\nPlot saved to: {outfile}")
