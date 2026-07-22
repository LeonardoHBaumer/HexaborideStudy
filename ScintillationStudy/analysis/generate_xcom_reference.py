#!/usr/bin/env python3
"""
generate_xcom_reference.py

Computes mu (1/cm, total interaction: photoelectric + Compton + pair,
Rayleigh excluded) for all 7 materials, using elemental mass
attenuation coefficients from xraylib (NIST/XCOM photon cross-section
data), for the 4 spec energies where xraylib's tabulated data is
valid.

RANGE LIMIT (confirmed empirically): xraylib raises "Spline
extrapolation is not allowed" for every element and every cross
section function above 1000 keV. So this script only covers 59.5,
186, 414, 662 keV. The remaining 3 spec energies (1173, 1332,
2614 keV) have no independent XCOM cross-check in this workflow --
plot_validation.py falls back to Geant4's own G4EmCalculator
(mu_reference.csv) for those, and says so explicitly.

Element compositions and mass fractions below are transcribed directly
from materials/ScintillatorMaterials.cc -- keep the two in sync if
that file ever changes.
"""

import csv
import xraylib

MATERIALS = {
    "NaI_Tl":   (3.67,  {"Na": 0.15303, "Tl": 0.00136,  "I": 0.84561}),
    "CsI_Tl":   (4.51,  {"Cs": 0.51083, "Tl": 0.000865, "I": 0.48831}),
    "EJ200":    (1.023, {"H": 0.0847, "C": 0.9153}),
    "LaBr3_Ce": (5.08,  {"La": 0.34850, "Ce": 0.01850, "Br": 0.63300}),
    "CeBr3":    (5.2,   {"Ce": 0.36890, "Br": 0.63110}),
    "CLYC":     (3.31,  {"Cs": 0.46261, "Li": 0.01208, "Y": 0.15393, "Ce": 0.00122, "Cl": 0.37017}),
    "CLLB":     (4.2,   {"Cs": 0.29829, "Li": 0.00779, "La": 0.15511, "Ce": 0.00079, "Br": 0.53809}),
}

# xraylib's valid range only covers these 4 of the 7 spec energies.
XCOM_ENERGIES_KEV = [59.5, 186, 414, 662]


def mu_per_cm(density, mass_fractions, energy_kev):
    """Total (photo + Compton + pair, no Rayleigh) linear attenuation
    coefficient. xraylib has no separate pair-production function, so
    this is computed by subtraction: CS_Total already includes photo +
    Compton + Rayleigh + pair, so CS_Total - CS_Rayl leaves exactly
    photo + Compton + pair (pair is physically zero below 1022 keV
    anyway, so this is a no-op correction at these 4 energies)."""
    mu_over_rho = 0.0
    for symbol, w in mass_fractions.items():
        Z = xraylib.SymbolToAtomicNumber(symbol)
        cs = xraylib.CS_Total(Z, energy_kev) - xraylib.CS_Rayl(Z, energy_kev)
        mu_over_rho += w * cs
    return mu_over_rho * density


def main():
    rows = []
    for material, (density, fractions) in MATERIALS.items():
        for energy in XCOM_ENERGIES_KEV:
            mu = mu_per_cm(density, fractions, energy)
            rows.append((material, energy, mu))

    with open("mu_xcom_reference.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Material", "Energy_keV", "Mu_per_cm_XCOM"])
        writer.writerows(rows)

    print(f"Wrote mu_xcom_reference.csv ({len(rows)} rows, "
          f"{len(MATERIALS)} materials x {len(XCOM_ENERGIES_KEV)} energies)")


if __name__ == "__main__":
    main()
