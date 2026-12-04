import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os
import pandas as pd
from hexdata import OUT_DIR, NTUPLE_DIR, COLUMNS, binom_err

TARGET_T = '3p0'  # 3 um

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

def load_readout(mat, t_str):
    path = os.path.join(NTUPLE_DIR,
                        f'NeutronCapture_{mat}_FilmOnSi_{t_str}um.csv')
    if not os.path.exists(path):
        return None, None
    df = pd.read_csv(path, comment='#', names=COLUMNS)
    n   = len(df)
    tot = df['AlphaToSensor'].sum() + df['Li7ToSensor'].sum()
    return tot / n * 100, binom_err(tot, n) * 100

# Taller figure so there's room for an in-plot legend band above the
# group labels (same layout as capture_barplot_3um.py).
fig, ax = plt.subplots(figsize=(19.7, 12.0))  # ~50 cm wide, taller than 50cm
x      = np.arange(len(GROUPS))
width  = 0.35
offset = width / 2

results = []
for i, (lbl, mat_nat, mat_b10) in enumerate(GROUPS):
    val_nat, err_nat = load_readout(mat_nat, TARGET_T)
    val_b10, err_b10 = load_readout(mat_b10, TARGET_T)
    results.append((i, val_nat, err_nat, val_b10, err_b10))

    if val_nat is not None:
        ax.bar(x[i] - offset, val_nat, width, color=COLOR_NAT,
               yerr=err_nat, capsize=4, error_kw={'linewidth': 1.2})
        ax.text(x[i] - offset, val_nat / 2,
                f'{val_nat:.3f}', ha='center', va='center',
                fontsize=FS_BARVAL, rotation=90, color='white', fontweight='bold')
    if val_b10 is not None:
        ax.bar(x[i] + offset, val_b10, width, color=COLOR_B10,
               yerr=err_b10, capsize=4, error_kw={'linewidth': 1.2})
        ax.text(x[i] + offset, val_b10 / 2,
                f'{val_b10:.3f}', ha='center', va='center',
                fontsize=FS_BARVAL, rotation=90, color='black', fontweight='bold')

tallest = max((val_b10 + (err_b10 or 0)) for _, _, _, val_b10, err_b10 in results
              if val_b10 is not None)

# Extra headroom: bars+enrichment in the lower band, group labels at
# ~78%, legend in a dedicated empty band above that.
ax.set_ylim(0, tallest * 1.9)
y_range = ax.get_ylim()[1]

for i, val_nat, err_nat, val_b10, err_b10 in results:
    if val_nat is not None and val_b10 is not None and val_nat > 0:
        ef = val_b10 / val_nat
        bar_top = val_b10 + (err_b10 or 0)
        ax.text(x[i] + offset, bar_top + y_range * 0.025, f'\u00d7{ef:.2f}',
                ha='center', va='bottom', fontsize=FS_ENRICH,
                fontweight='bold', color='#333333')

for sep in SEPARATORS:
    ax.axvline(sep, color='gray', linestyle='--', linewidth=1.0, alpha=0.6)

for xpos, metal in zip([1.0, 4.0, 7.0], ['CaB\u2086', 'SrB\u2086', 'BaB\u2086']):
    ax.text(xpos, y_range * 0.78, metal, ha='center', va='top',
            fontsize=FS_GROUP, fontweight='bold', color='gray')

ax.set_xticks(x)
ax.set_xticklabels([g[0] for g in GROUPS], fontsize=FS_TICK)
ax.tick_params(axis='y', labelsize=FS_TICK)
ax.set_ylabel('Charged products reaching readout per neutron (%)', fontsize=FS_AXIS)
ax.set_title(f'Products reaching ideal Si readout at {TARGET_T.replace("p", ".")} \u00b5m\n'
             'FilmOnSi geometry, 25 meV neutrons', fontsize=FS_TITLE, pad=20)

legend = [
    mpatches.Patch(color=COLOR_NAT, label='Natural boron (19.9% $^{10}$B)'),
    mpatches.Patch(color=COLOR_B10, label='100% $^{10}$B'),
    mpatches.Patch(color='none', label='\u00d7N = enrichment factor ($^{10}$B / natural)'),
]
ax.legend(handles=legend, fontsize=FS_LEGEND, loc='upper center',
          bbox_to_anchor=(0.5, 0.99), ncol=3, frameon=True,
          facecolor='white', edgecolor='#cccccc', framealpha=0.9)

ax.grid(axis='y', alpha=0.3)
plt.tight_layout()

outfile = os.path.join(OUT_DIR, 'readout_barplot_3um.png')
plt.savefig(outfile, dpi=300, bbox_inches='tight')
plt.show()

print(f"\n{'Material':<18} {'Natural B (%)':>14} {'100% B-10 (%)':>14} {'Enrichment':>12}")
print('-' * 62)
for i, val_nat, err_nat, val_b10, err_b10 in results:
    lbl = GROUPS[i][0]
    v_n_s = f'{val_nat:.4f}' if val_nat is not None else '-'
    v_b_s = f'{val_b10:.4f}' if val_b10 is not None else '-'
    ef_s = f'{val_b10/val_nat:.3f}' if (val_nat and val_b10) else '-'
    print(f"{lbl.replace(chr(10),' '):<18} {v_n_s:>14} {v_b_s:>14} {ef_s:>12}")
print(f"\nPlot saved to: {outfile}")
