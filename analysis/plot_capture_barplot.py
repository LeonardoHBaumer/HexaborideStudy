import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os
import pandas as pd

from hexdata import OUT_DIR, NTUPLE_DIR, COLUMNS, binom_err


TARGET_T = '3p0'  # 3 um

# Material groups: (label, natural mat, B10 mat)
GROUPS = [
    ('CaB6\nundoped',  'CaB6',      'CaB6_B10'),
    ('CaB6\n+1.0%Li',  'CaB6_Li1',  'CaB6_B10_Li1'),
    ('CaB6\n+2.5%Li',  'CaB6_Li25', 'CaB6_B10_Li25'),
    ('SrB6\nundoped',  'SrB6',      'SrB6_B10'),
    ('SrB6\n+1.0%Li',  'SrB6_Li1',  'SrB6_B10_Li1'),
    ('SrB6\n+2.5%Li',  'SrB6_Li25', 'SrB6_B10_Li25'),
    ('BaB6\nundoped',  'BaB6',      'BaB6_B10'),
    ('BaB6\n+1.0%Li',  'BaB6_Li1',  'BaB6_B10_Li1'),
    ('BaB6\n+2.5%Li',  'BaB6_Li25', 'BaB6_B10_Li25'),
]

COLOR_NAT = '#4C9A52'   # green for natural boron
COLOR_B10 = '#9B59B6'   # purple for 100% B-10

# Separator positions between metal groups (Ca / Sr / Ba)
SEPARATORS = [2.5, 5.5]


def load_capture(mat, t_str):
    path = os.path.join(NTUPLE_DIR,
                        f'NeutronCapture_{mat}_FilmSlab_{t_str}um.csv')
    if not os.path.exists(path):
        return None, None
    df = pd.read_csv(path, comment='#', names=COLUMNS)
    n  = len(df)
    nc = df['Captured'].sum()
    return nc / n * 100, binom_err(nc, n) * 100


fig, ax = plt.subplots(figsize=(14, 6))

x      = np.arange(len(GROUPS))
width  = 0.35
offset = width / 2

for i, (lbl, mat_nat, mat_b10) in enumerate(GROUPS):
    cap_nat, err_nat = load_capture(mat_nat, TARGET_T)
    cap_b10, err_b10 = load_capture(mat_b10, TARGET_T)

    if cap_nat is not None:
        ax.bar(x[i] - offset, cap_nat, width, color=COLOR_NAT,
               yerr=err_nat, capsize=3, error_kw={'linewidth': 1})
        ax.text(x[i] - offset, cap_nat / 2,
                f'{cap_nat:.2f}', ha='center', va='center',
                fontsize=7, rotation=90, color='white', fontweight='bold')

    if cap_b10 is not None:
        ax.bar(x[i] + offset, cap_b10, width, color=COLOR_B10,
               yerr=err_b10, capsize=3, error_kw={'linewidth': 1})
        ax.text(x[i] + offset, cap_b10 / 2,
                f'{cap_b10:.2f}', ha='center', va='center',
                fontsize=7, rotation=90, color='white', fontweight='bold')

# Separators between metal groups
for sep in SEPARATORS:
    ax.axvline(sep, color='gray', linestyle='--', linewidth=0.8, alpha=0.6)

# Metal group labels
for xpos, metal in zip([1.0, 4.0, 7.0], ['CaB₆', 'SrB₆', 'BaB₆']):
    ax.text(xpos, ax.get_ylim()[1] * 0.97 if ax.get_ylim()[1] > 0 else 30,
            metal, ha='center', va='top', fontsize=11, fontweight='bold',
            color='gray')

ax.set_xticks(x)
ax.set_xticklabels([g[0] for g in GROUPS], fontsize=8)
ax.set_ylabel('Capture probability per incident neutron (%)')
ax.set_title(f'Neutron capture at {TARGET_T.replace("p", ".")} µm film thickness\n'
             'FilmSlab geometry, 25 meV neutrons')

legend = [
    mpatches.Patch(color=COLOR_NAT, label='Natural boron (19.9% B-10)'),
    mpatches.Patch(color=COLOR_B10, label='100% B-10'),
]
ax.legend(handles=legend, fontsize=9)
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'capture_barplot_3um.png')
plt.savefig(outfile, dpi=150)
plt.show()

print(f"\n{'Material':<18} {'Natural B (%)':>14} {'100% B-10 (%)':>14}")
print('-' * 48)
for lbl, mat_nat, mat_b10 in GROUPS:
    c_n, _ = load_capture(mat_nat, TARGET_T)
    c_b, _ = load_capture(mat_b10, TARGET_T)
    c_n_s = f'{c_n:.3f}' if c_n is not None else '-'
    c_b_s = f'{c_b:.3f}' if c_b is not None else '-'
    print(f"{lbl.replace(chr(10),' '):<18} {c_n_s:>14} {c_b_s:>14}")

print(f"\nPlot saved to: {outfile}")
