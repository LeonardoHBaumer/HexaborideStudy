import pandas as pd
import numpy as np
import os
import re
import glob

NTUPLE_DIR = os.path.expanduser(
    '~/HexaborideStudy/NeutronCapture/output/ntuple')
OUT_DIR = os.path.expanduser('~/HexaborideStudy/analysis')

COLUMNS = [
    'FilmEdep_keV',      # 0
    'SensorEdep_keV',    # 1
    'Captured',          # 2
    'AlphaEscaped',      # 3
    'Li7Escaped',        # 4
    'AlphaFilmEdep_keV', # 5
    'Li7FilmEdep_keV',   # 6
    'OtherFilmEdep_keV', # 7
    'Gamma478',          # 8
    'AlphaEmitted',      # 9
    'Li7Emitted',        # 10
    'AlphaToSensor',     # 11
    'Li7ToSensor',       # 12
    'AlphaForward',      # 13
    'Li7Forward',        # 14
    'Gamma478Escaped',   # 15
]

MATERIALS     = ['CaB6', 'SrB6', 'BaB6']
MATERIALS_B10 = ['CaB6_B10', 'SrB6_B10', 'BaB6_B10']
MATERIALS_ALL = MATERIALS + MATERIALS_B10

# Natural boron: solid lines
COLORS  = {'CaB6':     'tab:green',
            'SrB6':     'tab:purple',
            'BaB6':     'tab:orange',
            'CaB6_B10': 'tab:green',
            'SrB6_B10': 'tab:purple',
            'BaB6_B10': 'tab:orange'}

MARKERS = {'CaB6':     'o',
            'SrB6':     's',
            'BaB6':     '^',
            'CaB6_B10': 'o',
            'SrB6_B10': 's',
            'BaB6_B10': '^'}

# Line styles: solid for natural boron, dashed for 100% B-10
LINESTYLES = {'CaB6':     '-',
              'SrB6':     '-',
              'BaB6':     '-',
              'CaB6_B10': '--',
              'SrB6_B10': '--',
              'BaB6_B10': '--'}

def parse_thickness(filename):
    """'..._10p0um.csv' -> 10.0"""
    m = re.search(r'_(\d+)p(\d+)um', filename)
    return float(f"{m.group(1)}.{m.group(2)}") if m else None


def load_sweep(material, geometry, extractor):
    """
    Load every thickness point for one material/geometry.

    extractor(df) -> dict of scalar values computed from one run.
    Returns dict of numpy arrays, sorted by thickness, with key 't'.
    """
    rows = []
    pattern = os.path.join(
        NTUPLE_DIR, f'NeutronCapture_{material}_{geometry}_*.csv')

    for path in sorted(glob.glob(pattern)):
        t = parse_thickness(os.path.basename(path))
        if t is None:
            continue
        df = pd.read_csv(path, comment='#', names=COLUMNS)
        if len(df) == 0:
            continue
        vals = extractor(df)
        vals['t'] = t
        rows.append(vals)

    if not rows:
        return None

    rows.sort(key=lambda r: r['t'])
    return {k: np.array([r[k] for r in rows]) for k in rows[0]}


def binom_err(k, n):
    """Poisson-ish error on a ratio k/n. Returns 0 if k == 0."""
    if n == 0 or k == 0:
        return 0.
    return np.sqrt(k) / n
