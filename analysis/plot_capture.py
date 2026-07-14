import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import re
import glob

NTUPLE_DIR = os.path.expanduser(
    '~/HexaborideStudy/NeutronCapture/output/ntuple')
OUT_DIR = os.path.expanduser('~/HexaborideStudy/analysis')

COLUMNS = ['FilmEdep_keV', 'SensorEdep_keV', 'Captured',
           'AlphaEscaped', 'Li7Escaped', 'AlphaFilmEdep_keV',
           'Li7FilmEdep_keV', 'Gamma478']

MATERIALS = ['CaB6', 'SrB6', 'BaB6']
COLORS    = {'CaB6': 'tab:green', 'SrB6': 'tab:purple', 'BaB6': 'tab:orange'}
MARKERS   = {'CaB6': 'o', 'SrB6': 's', 'BaB6': '^'}


def parse_thickness(filename):
    """Extract thickness in um from e.g. ..._10p0um.csv -> 10.0"""
    m = re.search(r'_(\d+)p(\d+)um', filename)
    if m:
        return float(f"{m.group(1)}.{m.group(2)}")
    return None


def load_run(path):
    """Read one merged CSV and return summary statistics."""
    df = pd.read_csv(path, comment='#', names=COLUMNS)
    n = len(df)
    if n == 0:
        return None
    return {
        'n_events':    n,
        'capture':     df['Captured'].sum() / n,
        'capture_err': np.sqrt(df['Captured'].sum()) / n,
        'mean_edep':   df['FilmEdep_keV'].mean(),
    }


# ---- Collect data ----
data = {mat: {'t': [], 'p': [], 'err': []} for mat in MATERIALS}

for mat in MATERIALS:
    pattern = os.path.join(NTUPLE_DIR, f'NeutronCapture_{mat}_FilmSlab_*.csv')
    for path in glob.glob(pattern):
        t = parse_thickness(os.path.basename(path))
        stats = load_run(path)
        if t is None or stats is None:
            continue
        data[mat]['t'].append(t)
        data[mat]['p'].append(stats['capture'])
        data[mat]['err'].append(stats['capture_err'])

    # Sort by thickness
    order = np.argsort(data[mat]['t'])
    for key in ('t', 'p', 'err'):
        data[mat][key] = np.array(data[mat][key])[order]


# ---- Plot ----
fig, ax = plt.subplots(figsize=(8, 6))

for mat in MATERIALS:
    if len(data[mat]['t']) == 0:
        continue
    ax.errorbar(data[mat]['t'], data[mat]['p'],
                yerr=data[mat]['err'],
                marker=MARKERS[mat], color=COLORS[mat],
                label=mat, capsize=3, markersize=6, linewidth=1.5)

ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Capture probability per incident thermal neutron')
ax.set_title('Bare-film neutron capture vs thickness\n'
             'Natural boron (19.9% B-10), 25 meV neutrons')
ax.grid(True, which='both', alpha=0.3)
ax.legend()

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'capture_vs_thickness.png')
plt.savefig(outfile, dpi=150)
plt.show()

# ---- Print table ----
print(f"\n{'Material':<8} {'Thickness (um)':>15} {'Capture (%)':>13}")
print("-" * 40)
for mat in MATERIALS:
    for t, p in zip(data[mat]['t'], data[mat]['p']):
        print(f"{mat:<8} {t:>15.1f} {p*100:>13.3f}")

print(f"\nPlot saved to: {outfile}")
