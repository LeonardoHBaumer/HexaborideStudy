"""
print_reference_table.py
Prints TotalInteractionEfficiency, FullEnergyPeakEfficiency, and
PeakToTotalRatio for all 7 materials at the reference thickness
(2.54 cm), for all 7 energies -- for use in the README's results
summary. Reuses the same interpolation logic as plot_bars.py.
"""
import numpy as np
from scintdata import load_summary, MATERIALS, MATERIAL_LABELS, ENERGIES_KEV, ENERGY_LABELS

REFERENCE_THICKNESS_CM = 2.54


def interpolate_at_reference(df, material, energy_kev, column):
    sub = df[(df["Material"] == material) & (df["Energy_keV"] == energy_kev)]
    sub = sub.sort_values("Thickness_cm")
    return float(np.interp(REFERENCE_THICKNESS_CM, sub["Thickness_cm"], sub[column]))


def main():
    df = load_summary()
    for energy in ENERGIES_KEV:
        print(f"\n=== {ENERGY_LABELS[energy]} ===")
        print(f"{'Material':<12}{'TotalInt':>10}{'FullPeak':>10}{'PeakToTot':>11}")
        for m in MATERIALS:
            ti = interpolate_at_reference(df, m, energy, "TotalInteractionEfficiency")
            fp = interpolate_at_reference(df, m, energy, "FullEnergyPeakEfficiency")
            pt = interpolate_at_reference(df, m, energy, "PeakToTotalRatio")
            print(f"{m:<12}{ti:>10.4f}{fp:>10.4f}{pt:>11.4f}")


if __name__ == "__main__":
    main()
