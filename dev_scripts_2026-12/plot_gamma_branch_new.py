"""
478 keV gamma branch of the B-10(n,alpha)Li-7* reaction, natural boron only.

Reads the per-event CSVs (19 columns, produced with the gamma-counting fix:
emission counted from the energy at birth, column 18 = Gamma478Interacted).

  a) 478 keV gammas emitted per capture vs film thickness (undoped films)
  b) fraction of the emitted gammas that interact inside the film, with a
     Compton-only (Klein-Nishina) reference curve
  c) emitted gammas per capture vs Li content (Li-6(n,t)alpha emits none)

Old 18-column CSVs (before the fix) are refused: their Gamma478 column is not
comparable and column 18 does not exist.
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from hexdata import (load_sweep, MATERIALS, MATERIALS_Li1, MATERIALS_Li25,
                     COLORS, MARKERS, OUT_DIR)


def extract(df):
    if df['Gamma478Interacted'].isna().all():
        raise RuntimeError('CSV has no Gamma478Interacted column (old 18-column '
                           'format). Re-run with the patched NeutronCapture.')
    n = len(df)
    return {
        'n':        n,
        'captured': int(df['Captured'].sum()),
        'emit':     int(df['Gamma478'].sum()),
        'interact': int(df['Gamma478Interacted'].sum()),
    }


# ---- Compton-only reference (Klein-Nishina) --------------------------------
# Probability that an isotropic 477.6 keV gamma born at a uniform depth in a
# 1 x 1 cm film (source on the central axis) interacts before leaving it,
# using only Compton scattering. It ignores photoelectric absorption and
# coherent scattering, so the simulation is expected to lie above it.
NA, RE, MEC2, E_GAMMA = 6.02214e23, 2.8179403e-13, 510.999, 477.6   # cm, keV
M_B_NAT = 10.811
FILM = {  # name: (density g/cm3 [HexaborideMaterials.cc], molar mass, Z per formula unit)
    'CaB6': (2.44, 40.078 + 6 * M_B_NAT, 20 + 30),
    'SrB6': (3.42, 87.62 + 6 * M_B_NAT, 38 + 30),
    'BaB6': (4.28, 137.327 + 6 * M_B_NAT, 56 + 30),
}


def sigma_kn(e_kev):
    k = e_kev / MEC2
    t1 = (1 + k) / k**2 * (2 * (1 + k) / (1 + 2 * k) - np.log(1 + 2 * k) / k)
    t2 = np.log(1 + 2 * k) / (2 * k)
    t3 = -(1 + 3 * k) / (1 + 2 * k)**2
    return 2 * np.pi * RE**2 * (t1 + t2 + t3)          # cm2 per electron


def kn_interaction_percent(mat, thicknesses_um, n=1_000_000, seed=1):
    rng = np.random.default_rng(seed)
    rho, molar, z = FILM[mat]
    mu = rho * NA / molar * z * sigma_kn(E_GAMMA)       # 1/cm
    u = rng.uniform(-1, 1, n)
    phi = rng.uniform(0, 2 * np.pi, n)
    s = np.sqrt(1 - u**2)
    dx, dy, dz = s * np.cos(phi), s * np.sin(phi), u
    zr = rng.uniform(0, 1, n)
    out = []
    for t in thicknesses_um:
        tc = t * 1e-4
        zz = zr * tc
        with np.errstate(divide='ignore'):
            lz = np.where(dz > 0, (tc - zz) / dz, np.where(dz < 0, zz / -dz, np.inf))
            lx = np.where(dx != 0, 0.5 / np.abs(dx), np.inf)
            ly = np.where(dy != 0, 0.5 / np.abs(dy), np.inf)
        path = np.minimum(lz, np.minimum(lx, ly))
        out.append(100 * np.mean(1 - np.exp(-mu * path)))
    return np.array(out)


def cation(mat):
    return mat.split('_')[0]


fig, axes = plt.subplots(1, 3, figsize=(15, 5))
data = {m: load_sweep(m, 'FilmSlab', extract)
        for m in MATERIALS + MATERIALS_Li1 + MATERIALS_Li25}

# a) emission per capture, undoped
ax = axes[0]
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    keep = d['t'] >= 1
    p = d['emit'][keep] / d['captured'][keep]
    e = np.sqrt(p * (1 - p) / d['captured'][keep])
    ax.errorbar(d['t'][keep], p, yerr=e, marker=MARKERS[mat], color=COLORS[mat],
                linestyle='none', markersize=4, capsize=2, label=mat)
pool_k = sum(data[m]['emit'][data[m]['t'] >= 1].sum() for m in MATERIALS)
pool_n = sum(data[m]['captured'][data[m]['t'] >= 1].sum() for m in MATERIALS)
ax.axhline(pool_k / pool_n, color='0.3', ls='--', lw=1,
           label=f'pooled mean {pool_k / pool_n:.4f}')
ax.set_xscale('log'); ax.set_ylim(0.91, 0.96)
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('478 keV gammas emitted per capture (no Li)')
ax.grid(True, which='both', alpha=0.3); ax.legend(fontsize=8)

# b) interaction probability
ax = axes[1]
tg = np.geomspace(1, 110, 25)
for mat in MATERIALS:
    d = data[mat]
    if d is None:
        continue
    keep = d['emit'] > 0
    q = d['interact'][keep] / d['emit'][keep]
    e = np.sqrt(q * (1 - q) / d['emit'][keep])
    ax.errorbar(d['t'][keep], 100 * q, yerr=100 * e, marker=MARKERS[mat],
                color=COLORS[mat], linestyle='none', markersize=4, capsize=2, label=mat)
    ax.plot(tg, kn_interaction_percent(mat, tg), color=COLORS[mat], ls='--', lw=1)
ax.plot([], [], color='0.3', ls='--', label='Compton only (Klein-Nishina)')
ax.set_xscale('log')
ax.set_xlabel('Film thickness (µm)')
ax.set_ylabel('Emitted gammas that interact in the film (%)')
ax.grid(True, which='both', alpha=0.3); ax.legend(fontsize=8)

# c) Li dependence (pooled over t >= 1 um)
ax = axes[2]
for base, group in (('CaB6', ('CaB6', 'CaB6_Li1', 'CaB6_Li25')),
                    ('SrB6', ('SrB6', 'SrB6_Li1', 'SrB6_Li25')),
                    ('BaB6', ('BaB6', 'BaB6_Li1', 'BaB6_Li25'))):
    xs, ys, es = [], [], []
    for mat, li in zip(group, (0.0, 1.0, 2.5)):
        d = data[mat]
        if d is None:
            continue
        keep = d['t'] >= 1
        k, n = d['emit'][keep].sum(), d['captured'][keep].sum()
        p = k / n
        xs.append(li); ys.append(p); es.append(np.sqrt(p * (1 - p) / n))
    ax.errorbar(xs, ys, yerr=es, marker=MARKERS[base], color=COLORS[base],
                markersize=5, capsize=2, label=base)
ax.set_xticks([0, 1.0, 2.5])
ax.set_xlabel('Li content (at%)')
ax.set_ylabel('478 keV gammas emitted per capture (t >= 1 µm, pooled)')
ax.grid(True, alpha=0.3); ax.legend(fontsize=8)

for a, letter in zip(axes, 'abc'):
    a.set_title(letter, loc='left', fontweight='bold')
fig.suptitle('478 keV gamma of the B-10(n,alpha)Li-7* branch, natural boron', y=1.02)
plt.tight_layout()
outfile = os.path.join(OUT_DIR, 'gamma_478_branch.png')
plt.savefig(outfile, dpi=150, bbox_inches='tight')
print(f"\nPlot saved to: {outfile}")
