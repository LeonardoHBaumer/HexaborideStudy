"""
Builds summary_all.csv: one row per (material, geometry, thickness) from the
merged per-event CSVs (19 columns, see hexdata.COLUMNS).

By default all 18 materials are summarised (natural boron, 100% B-10 and the Li-doped
variants of both); use --natural for the natural-boron materials only. Errors are binomial,
sqrt(p (1 - p) / N), except products_to_sensor_err, which is sqrt(k) / N for k
products.

Usage:
    python make_summary.py [ntuple_dir] [output_csv] [--natural]
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

from hexdata import (COLUMNS, NATURAL_MATS, MATERIALS_ALL, NTUPLE_DIR, OUT_DIR,
                     parse_thickness, PIN_THRESHOLD_KEV)

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ntuple_dir = args[0] if len(args) > 0 else NTUPLE_DIR
out_csv = args[1] if len(args) > 1 else os.path.join(OUT_DIR, 'summary_all.csv')
materials = NATURAL_MATS if '--natural' in sys.argv else MATERIALS_ALL
GEOMS = ['FilmSlab', 'FilmOnSi', 'PracticalPIN']


def binom(k, n):
    p = k / n
    return p, float(np.sqrt(p * (1 - p) / n))


def ratio(a, b):
    return a / b if b > 0 else np.nan


rows = []
for mat in materials:
    for geom in GEOMS:
        pattern = os.path.join(ntuple_dir, f'NeutronCapture_{mat}_{geom}_*um.csv')
        for path in sorted(glob.glob(pattern)):
            t = parse_thickness(os.path.basename(path))
            if t is None:
                continue
            d = pd.read_csv(path, comment='#', names=COLUMNS)
            n = len(d)
            if n == 0:
                continue
            k = int(d['Captured'].sum())
            p, perr = binom(k, n)
            a_em, l_em = d['AlphaEmitted'].sum(), d['Li7Emitted'].sum()
            g_em = d['Gamma478'].sum()
            resid = (d['FilmEdep_keV'] - d['AlphaFilmEdep_keV']
                     - d['Li7FilmEdep_keV'] - d['OtherFilmEdep_keV'])
            row = {
                'material': mat, 'geometry': geom, 'thickness_um': t,
                'n_events': n, 'n_captured': k,
                'capture_prob': p, 'capture_err': perr,
                'alpha_emitted_per_capture': ratio(a_em, k),
                'li7_emitted_per_capture': ratio(l_em, k),
                'alpha_escape_frac': ratio(d['AlphaEscaped'].sum(), a_em),
                'li7_escape_frac': ratio(d['Li7Escaped'].sum(), l_em),
                'alpha_forward_frac': ratio(d['AlphaForward'].sum(), a_em),
                'li7_forward_frac': ratio(d['Li7Forward'].sum(), l_em),
                'gamma478_per_capture': ratio(g_em, k),
                'gamma478_escaped_frac': ratio(d['Gamma478Escaped'].sum(), g_em),
                'gamma478_interacted_frac': ratio(d['Gamma478Interacted'].sum(), g_em),
                'mean_film_edep_keV': d['FilmEdep_keV'].mean(),
                'mean_other_edep_per_capture_keV': ratio(d['OtherFilmEdep_keV'].sum(), k),
                'mean_direct_residual_keV': resid.mean(),
                'max_abs_residual_keV': resid.abs().max(),
            }
            if geom in ('FilmOnSi', 'PracticalPIN'):
                prods = int(d['AlphaToSensor'].sum() + d['Li7ToSensor'].sum())
                row['products_to_sensor_per_neutron'] = prods / n
                row['products_to_sensor_err'] = float(np.sqrt(prods) / n)
            else:
                row['products_to_sensor_per_neutron'] = np.nan
                row['products_to_sensor_err'] = np.nan
            if geom == 'PracticalPIN':
                pe, pee = binom(int((d['SensorEdep_keV'] > 100).sum()), n)
                row['pin_eff_gt100keV'] = pe
                row['pin_eff_err'] = pee
                p3, p3e = binom(int((d['SensorEdep_keV'] > PIN_THRESHOLD_KEV).sum()), n)
                row['pin_eff_gt300keV'] = p3
                row['pin_eff_gt300keV_err'] = p3e
                row['alpha_through_stack_per_neutron'] = d['AlphaThroughStack'].sum() / n
                row['li7_through_stack_per_neutron'] = d['Li7ThroughStack'].sum() / n
            else:
                row['pin_eff_gt100keV'] = np.nan
                row['pin_eff_err'] = np.nan
                row['pin_eff_gt300keV'] = np.nan
                row['pin_eff_gt300keV_err'] = np.nan
                row['alpha_through_stack_per_neutron'] = np.nan
                row['li7_through_stack_per_neutron'] = np.nan
            rows.append(row)
    print(mat, len(rows), flush=True)

out = pd.DataFrame(rows)
out.to_csv(out_csv, index=False)
print(f'Wrote {len(out)} rows to {out_csv}')
