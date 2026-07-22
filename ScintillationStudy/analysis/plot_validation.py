#!/usr/bin/env python3
"""
plot_validation.py

Validates TotalInteractionEfficiency against the analytic
exponential-attenuation model P = 1 - exp(-mu*t), with a HYBRID
reference source by energy:

  - 59.5, 186, 414, 662 keV: mu from mu_xcom_reference.csv (xraylib,
    NIST/XCOM photon cross-section data) -- an INDEPENDENT external
    check, entirely separate from Geant4.
  - 1173, 1332, 2614 keV: mu from mu_reference.csv (Geant4's own
    G4EmCalculator, from AttenuationCalc) -- an INTERNAL
    self-consistency check only. xraylib's tabulated data does not
    extend above 1000 keV (confirmed empirically: every element and
    every cross-section function fails above that point), so no
    independent source was readily available for these three energies
    in this workflow. This limitation is documented in the module
    README.

Each row printed below states which source was used, and every figure
title says so too -- never presented as if all 7 energies got the
same strength of validation.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scintdata import load_summary, load_mu_reference, MATERIALS, MATERIAL_LABELS, ENERGIES_KEV, ENERGY_LABELS

MATERIAL_COLORS = {
    "NaI_Tl":   "#2a78d6",
    "CsI_Tl":   "#eb6834",
    "EJ200":    "#1baf7a",
    "LaBr3_Ce": "#eda100",
    "CeBr3":    "#e87ba4",
    "CLYC":     "#008300",
    "CLLB":     "#4a3aa7",
}

XCOM_ENERGIES_KEV = [59.5, 186, 414, 662]  # xraylib's valid range, confirmed empirically
TOLERANCE = 0.02
OUT_DIR = "figures"


def load_xcom_reference():
    return pd.read_csv("mu_xcom_reference.csv")


def get_mu_and_source(material, energy, mu_geant4, mu_xcom):
    if energy in XCOM_ENERGIES_KEV:
        row = mu_xcom[(mu_xcom["Material"] == material) & (mu_xcom["Energy_keV"] == energy)]
        if not row.empty:
            return row["Mu_per_cm_XCOM"].iloc[0], "XCOM"
    row = mu_geant4[(mu_geant4["Material"] == material) & (mu_geant4["Energy_keV"] == energy)]
    if not row.empty:
        return row["Mu_per_cm"].iloc[0], "Geant4"
    return None, None


def analytic_efficiency(mu_per_cm, thickness_cm):
    return 1.0 - np.exp(-mu_per_cm * thickness_cm)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    summary = load_summary()
    mu_geant4 = load_mu_reference()
    mu_xcom = load_xcom_reference()

    print("=" * 86)
    print(" plot_validation.py -- TotalInteractionEfficiency vs analytic model")
    print(" P_analytic(t) = 1 - exp(-mu*t)")
    print(" Source: XCOM (independent) for <=662 keV, Geant4 self-consistency for >=1173 keV")
    print("=" * 86)
    print(f"{'Material':<12}{'Energy_keV':>12}{'Source':>10}{'MaxAbsDev':>14}{'MeanAbsDev':>14}{'Flag':>8}")
    print("-" * 86)

    any_flagged = False

    for material in MATERIALS:
        for energy in ENERGIES_KEV:
            mu, source = get_mu_and_source(material, energy, mu_geant4, mu_xcom)
            if mu is None:
                print(f"{material:<12}{energy:>12}  -- no reference entry, skipped --")
                continue

            sub = summary[(summary["Material"] == material) & (summary["Energy_keV"] == energy)]
            sub = sub.sort_values("Thickness_cm")

            predicted = analytic_efficiency(mu, sub["Thickness_cm"].values)
            actual = sub["TotalInteractionEfficiency"].values
            dev = np.abs(actual - predicted)

            max_dev = dev.max()
            mean_dev = dev.mean()
            flag = "FLAG" if max_dev > TOLERANCE else ""
            if flag:
                any_flagged = True

            print(f"{material:<12}{energy:>12.1f}{source:>10}{max_dev:>14.4f}{mean_dev:>14.4f}{flag:>8}")

    print("-" * 86)
    if any_flagged:
        print(f"WARNING: one or more (material, energy) pairs exceed the "
              f"{TOLERANCE:.0%} absolute deviation tolerance -- inspect before trusting the sweep.")
    else:
        print(f"All pairs agree with their reference model within {TOLERANCE:.0%} absolute efficiency.")
    print()

    # -- overlay figures: simulated points vs analytic dashed curves ------
    for energy in ENERGIES_KEV:
        fig, ax = plt.subplots(figsize=(8, 6), facecolor="#fcfcfb")
        ax.set_facecolor("#fcfcfb")

        source_label = None
        for material in MATERIALS:
            mu, source = get_mu_and_source(material, energy, mu_geant4, mu_xcom)
            if mu is None:
                continue
            source_label = source

            sub = summary[(summary["Material"] == material) & (summary["Energy_keV"] == energy)]
            sub = sub.sort_values("Thickness_cm")

            t = sub["Thickness_cm"].values
            ax.plot(t, sub["TotalInteractionEfficiency"], "o", color=MATERIAL_COLORS[material],
                    markersize=4, label=MATERIAL_LABELS[material])

            t_fine = np.logspace(np.log10(t.min()), np.log10(t.max()), 200)
            ax.plot(t_fine, analytic_efficiency(mu, t_fine), "--",
                    color=MATERIAL_COLORS[material], linewidth=1, alpha=0.7)

        ax.set_xscale("log")
        ax.set_xlabel("Thickness (cm)", color="#0b0b0b")
        ax.set_ylabel("Total interaction efficiency", color="#0b0b0b")
        ax.set_ylim(0, 1.05)
        ref_note = "XCOM (independent)" if source_label == "XCOM" else "Geant4 self-consistency"
        ax.set_title(f"Validation vs {ref_note} -- {ENERGY_LABELS[energy]}",
                     color="#0b0b0b", fontsize=11)
        ax.grid(True, which="both", color="#e1e0d9", linewidth=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#c3c2b7")
        ax.spines["bottom"].set_color("#c3c2b7")
        ax.tick_params(colors="#898781")
        ax.legend(frameon=False, loc="lower right", fontsize=8)

        plt.tight_layout()
        out_name = f"{OUT_DIR}/validation_{energy}keV.png"
        plt.savefig(out_name, dpi=150)
        plt.close(fig)
        print(f"Saved {out_name}")


if __name__ == "__main__":
    main()
