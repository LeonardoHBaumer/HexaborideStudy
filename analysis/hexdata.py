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
    'AlphaEscaped',      # 3   any direction, boolean per event
    'Li7Escaped',        # 4
    'AlphaFilmEdep_keV', # 5
    'Li7FilmEdep_keV',   # 6
    'Gamma478',          # 7
    'AlphaEmitted',      # 8
    'Li7Emitted',        # 9
    'AlphaToSensor',     # 10
    'Li7ToSensor',       # 11
    'AlphaForward',      # 12  +Z face, works without a sensor
    'Li7Forward',        # 13
    'Gamma478Escaped',   # 14  left the film without Compton-scattering
]

MATERIALS = ['CaB6', 'SrB6', 'BaB6']
COLORS    = {'CaB6': 'tab:green', 'SrB6': 'tab:purple', 'BaB6': 'tab:orange'}
MARKERS   = {'CaB6': 'o', 'SrB6': 's', 'BaB6': '^'}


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
