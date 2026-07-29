import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os
import pandas as pd
from hexdata import OUT_DIR, NTUPLE_DIR, COLUMNS, binom_err

TARGET_T = '3p0'

GROUPS = [
    ('CaB$_6$\nundoped',   'CaB6',      'CaB6_B10'),
    ('CaB$_6$\n+1.0% Li',  'CaB6_Li1',  'CaB6_B10_Li1'),
    ('CaB$_6$\n+2.5% Li',  'CaB6_Li25', 'CaB6_B10_Li25'),
    ('SrB$_6$\nundoped',   'SrB6',      'SrB6_B10'),
    ('SrB$_6$\n+1.0% Li',  'SrB6_Li1',  'SrB6_B10_Li1'),
    ('SrB$_6$\n+2.5% Li',  'SrB6_Li25', 'SrB6_B10_Li25'),
    ('BaB$_6$\nundoped',   'BaB6',      'BaB6_B10'),
    ('BaB$_6$\n+1.0% Li',  'BaB6_Li1',  'BaB6_B10_Li1'),
    ('BaB$_6$\n+2.5% Li',  'BaB6_Li25', 'BaB6_B10_Li25'),
]

COLOR_NAT = '#2a78d6'   # blue -- natural boron
COLOR_B10 = '#eda100'   # yellow -- 100% B-10

SEPARATORS = [2.5, 5.5]

FS_TITLE = 34
FS_AXIS = 28
FS_TICK = 18
FS_GROUP = 26
FS_BARVAL = 15
FS_ENRICH = 16
FS_LEGEND = 18

def load_capture(mat, t_str):
    path = os.path.join(NTUPLE_DIR,
                        f'NeutronCapture_{mat}_FilmSlab_{t_str}um.csv')
    if not os.path.exists(path):
        return None, None
    df = pd.read_csv(path, comment='#', names=COLUMNS)
    n  = len(df)
    nc = df['Captured'].sum()
    return nc / n * 100, binom_err(nc, n) * 100

# Taller figure (was 9.5in) so there's room for an in-plot legend band
# above the group labels, without needing to place it outside the axes.
fig, ax = plt.subplots(figsize=(19.7, 12.0))  # ~50 cm wide, taller than 50cm
x      = np.arange(len(GROUPS))
width  = 0.35
offset = width / 2

results = []
for i, (lbl, mat_nat, mat_b10) in enumerate(GROUPS):
    cap_nat, err_nat = load_capture(mat_nat, TARGET_T)
    cap_b10, err_b10 = load_capture(mat_b10, TARGET_T)
    results.append((i, cap_nat, err_nat, cap_b10, err_b10))

    if cap_nat is not None:
        ax.bar(x[i] - offset, cap_nat, width, color=COLOR_NAT,
               yerr=err_nat, capsize=4, error_kw={'linewidth': 1.2})
        ax.text(x[i] - offset, cap_nat / 2,
                f'{cap_nat:.2f}', ha='center', va='center',
                fontsize=FS_BARVAL, rotation=90, color='white', fontweight='bold')
    if cap_b10 is not None:
        ax.bar(x[i] + offset, cap_b10, width, color=COLOR_B10,
               yerr=err_b10, capsize=4, error_kw={'linewidth': 1.2})
        ax.text(x[i] + offset, cap_b10 / 2,
                f'{cap_b10:.2f}', ha='center', va='center',
                fontsize=FS_BARVAL, rotation=90, color='black', fontweight='bold')

tallest = max((cap_b10 + (err_b10 or 0)) for _, _, _, cap_b10, err_b10 in results
              if cap_b10 is not None)

# Extra headroom (1.9x instead of 1.5x): bars+enrichment occupy the lower
# ~55% of the axes, group labels sit around 75-80%, and the legend lives
# in a dedicated empty band from ~85% to the top -- three non-overlapping
# vertical bands.
ax.set_ylim(0, tallest * 1.9)
y_range = ax.get_ylim()[1]

for i, cap_nat, err_nat, cap_b10, err_b10 in results:
    if cap_nat is not None and cap_b10 is not None and cap_nat > 0:
        ef = cap_b10 / cap_nat
        bar_top = cap_b10 + (err_b10 or 0)
        ax.text(x[i] + offset, bar_top + y_range * 0.025, f'\u00d7{ef:.2f}',
                ha='center', va='bottom', fontsize=FS_ENRICH,
                fontweight='bold', color='#333333')

for sep in SEPARATORS:
    ax.axvline(sep, color='gray', linestyle='--', linewidth=1.0, alpha=0.6)

# Group labels moved down to ~0.78 of the range (was 0.97) to leave a
# clear empty band above them for the legend.
for xpos, metal in zip([1.0, 4.0, 7.0], ['CaB\u2086', 'SrB\u2086', 'BaB\u2086']):
    ax.text(xpos, y_range * 0.78, metal, ha='center', va='top',
            fontsize=FS_GROUP, fontweight='bold', color='gray')

ax.set_xticks(x)
ax.set_xticklabels([g[0] for g in GROUPS], fontsize=FS_TICK)
ax.tick_params(axis='y', labelsize=FS_TICK)
ax.set_ylabel('Capture probability per incident neutron (%)', fontsize=FS_AXIS)
ax.set_title(f'Neutron capture at {TARGET_T.replace("p", ".")} \u00b5m film thickness\n'
             'FilmSlab geometry, 25 meV neutrons', fontsize=FS_TITLE, pad=20)

legend = [
    mpatches.Patch(color=COLOR_NAT, label='Natural boron (19.9% $^{10}$B)'),
    mpatches.Patch(color=COLOR_B10, label='100% $^{10}$B'),
    mpatches.Patch(color='none', label='\u00d7N = enrichment factor ($^{10}$B / natural)'),
]
# Inside the axes now, in the dedicated empty band above the group
# labels (from ~0.85 to the top of the y-range), centered horizontally
# so it can't reach either edge group (CaB6 on the left, BaB6 on the
# right).
ax.legend(handles=legend, fontsize=FS_LEGEND, loc='upper center',
          bbox_to_anchor=(0.5, 0.99), ncol=3, frameon=True,
          facecolor='white', edgecolor='#cccccc', framealpha=0.9)

ax.grid(axis='y', alpha=0.3)
plt.tight_layout()

outfile = os.path.join(OUT_DIR, 'capture_barplot_3um.png')
plt.savefig(outfile, dpi=300, bbox_inches='tight')
plt.show()

print(f"\n{'Material':<18} {'Natural B (%)':>14} {'100% B-10 (%)':>14} {'Enrichment':>12}")
print('-' * 62)
for i, cap_nat, err_nat, cap_b10, err_b10 in results:
    lbl = GROUPS[i][0]
    c_n_s = f'{cap_nat:.3f}' if cap_nat is not None else '-'
    c_b_s = f'{cap_b10:.3f}' if cap_b10 is not None else '-'
    ef_s = f'{cap_b10/cap_nat:.3f}' if (cap_nat and cap_b10) else '-'
    print(f"{lbl.replace(chr(10),' '):<18} {c_n_s:>14} {c_b_s:>14} {ef_s:>12}")
print(f"\nPlot saved to: {outfile}")
