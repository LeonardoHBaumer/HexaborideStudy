"""
scintdata.py

Shared column definitions and loaders for ScintillationStudy analysis
scripts. Analogous in role to NeutronCapture's hexdata.py.
"""

import pandas as pd

SUMMARY_FILE = "../run_summary.csv"
SPECTRA_FILE = "../spectra.csv"
MU_REFERENCE_FILE = "mu_reference.csv"

MATERIALS = ["NaI_Tl", "CsI_Tl", "EJ200", "LaBr3_Ce", "CeBr3", "CLYC", "CLLB"]

# Display labels for plot titles/legends (chemical notation).
MATERIAL_LABELS = {
    "NaI_Tl": "NaI(Tl)",
    "CsI_Tl": "CsI(Tl)",
    "EJ200": "EJ-200 (PVT)",
    "LaBr3_Ce": "LaBr3(Ce)",
    "CeBr3": "CeBr3",
    "CLYC": "CLYC",
    "CLLB": "CLLB",
}

ENERGIES_KEV = [59.5, 186, 414, 662, 1173, 1332, 2614]

# Display labels tying each energy back to its source isotope, per the spec.
ENERGY_LABELS = {
    59.5: "59.5 keV (Am-241)",
    186: "186 keV (U-235, HEU)",
    414: "414 keV (Pu-239)",
    662: "662 keV (Cs-137)",
    1173: "1173 keV (Co-60, line 1)",
    1332: "1332 keV (Co-60, line 2)",
    2614: "2614 keV (Tl-208)",
}

N_SPECTRUM_BINS = 200


def load_summary():
    """Load run_summary.csv -- one row per (material, energy, thickness) run."""
    df = pd.read_csv(SUMMARY_FILE)
    return df.sort_values(["Material", "Energy_keV", "Thickness_cm"]).reset_index(drop=True)


def load_spectra():
    """Load spectra.csv -- one row per run; Bin_0..Bin_199 columns hold
    the 200-bin histogram of deposited energy for that run."""
    df = pd.read_csv(SPECTRA_FILE)
    return df.sort_values(["Material", "Energy_keV", "Thickness_cm"]).reset_index(drop=True)


def load_mu_reference():
    """Load mu_reference.csv (written by AttenuationCalc) -- mu (1/cm)
    per material per spec energy, for validation against the analytic
    model."""
    return pd.read_csv(MU_REFERENCE_FILE)


def bin_columns():
    return [f"Bin_{i}" for i in range(N_SPECTRUM_BINS)]


def spectrum_bin_edges(energy_kev, n_bins=N_SPECTRUM_BINS):
    """Reconstruct the bin edges (keV) used by RunAction for a given
    incident energy. Must match RunAction::BeginOfRunAction exactly:
    histMax = 1.05 * E_incident, binWidth = histMax / kNBins."""
    hist_max = 1.05 * energy_kev
    bin_width = hist_max / n_bins
    edges = [i * bin_width for i in range(n_bins + 1)]
    return edges, bin_width


def filter_run(df, material=None, energy_kev=None, thickness_cm=None):
    """Filter a summary/spectra dataframe by any combination of
    material, energy, and thickness (thickness matched to the nearest
    available value, since the sweep is log-spaced, not round numbers)."""
    sub = df
    if material is not None:
        sub = sub[sub["Material"] == material]
    if energy_kev is not None:
        sub = sub[sub["Energy_keV"] == energy_kev]
    if thickness_cm is not None:
        idx = (sub["Thickness_cm"] - thickness_cm).abs().idxmin()
        sub = sub.loc[[idx]]
    return sub
