import matplotlib.pyplot as plt
import numpy as np
import os

from hexdata import (load_sweep, MATERIALS, COLORS, MARKERS,
                     OUT_DIR, binom_err)


# Charged products that cross the film/sensor boundary and enter the
# silicon, counted per incident neutron. This is a kinematic count, not
# a detection efficiency: no energy threshold is applied, because a
# threshold is a property of the readout electronics, not of the film.
def extract(df):
    n  = len(df)
    na = df['AlphaToSensor'].sum()
    nl = df['Li7ToSensor'].sum()
    nc = df['Captured'].sum()
    tot = na + nl

    return {
        'alpha':     na / n,
        'alpha_err': binom_err(na, n),
        'li7':       nl / n,
        'li7_err':   binom_err(nl, n),
        'total':     tot / n,
        'total_err': binom_err(tot, n),
        'capture':   nc / n,
        'esc_per_capture': tot / nc if nc > 0 else 0.,
    }


data = {m: load_sweep(m, 'FilmOnSi', extract) for m in MATERIALS}

fig, ax = plt.subplots(figsize=(8.5, 6))

for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    ax.errorbar(d['t'], d['total'], yerr=d['total_err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=mat, capsize=2, markersize=6, linewidth=1.6)

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Charged products reaching readout per neutron')
ax.set_title('Film on ideal Si: capture-vs-escape trade-off\n'
             'Natural boron (19.9% B-10), 25 meV neutrons')
ax.grid(True, which='both', alpha=0.3)
ax.legend()

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'products_to_readout.png')
plt.savefig(outfile, dpi=150)
plt.show()

# The curve is the product of two competing trends: capture rises with
# thickness, escape falls. Printing both alongside makes the trade-off
# explicit and lets us verify total = capture * escape_per_capture.
print(f"\n{'Mat':<6} {'t(um)':>7} {'Cap(%)':>8} {'esc/cap':>9} "
      f"{'Total(%)':>9} {'Cap*esc':>9}")
print("-" * 54)
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    for i, t in enumerate(d['t']):
        check = d['capture'][i] * d['esc_per_capture'][i]
        print(f"{mat:<6} {t:>7.1f} {d['capture'][i]*100:>8.3f} "
              f"{d['esc_per_capture'][i]:>9.3f} "
              f"{d['total'][i]*100:>9.4f} {check*100:>9.4f}")

print("\nPeak of the trade-off curve:")
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    i = int(np.argmax(d['total']))
    print(f"  {mat}: {d['total'][i]*100:.4f} % at {d['t'][i]:.1f} um")

print(f"\nPlot saved to: {outfile}")
