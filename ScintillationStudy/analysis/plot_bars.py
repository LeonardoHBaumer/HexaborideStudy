"""
plot_bars.py
Bar-chart comparison of the 7 scintillator materials at a fixed
reference thickness (2.54 cm / 1 inch), one figure per spec energy.

The thickness sweep is log-spaced from 0.05 cm to each material's own
t99 (Part 1), so it never lands exactly on 2.54 cm. This script
linearly interpolates each efficiency metric between the two bracketing
swept points instead of using load_summary/filter_run's nearest-match
behavior, since a "nearest available thickness" could differ from
2.54 cm by up to ~30% given the log spacing.
"""
import numpy as np
import matplotlib.pyplot as plt
from scintdata import (
    load_summary, MATERIALS, MATERIAL_LABELS, ENERGIES_KEV, ENERGY_LABELS,
)

REFERENCE_THICKNESS_CM = 2.54  # 1 inch

# Categorical palette (dataviz skill, light mode). Same slot order as
# MATERIALS, so colors stay consistent with plot_efficiency_vs_thickness.py.
MATERIAL_COLORS = {
    "NaI_Tl":   "#2a78d6",  # slot 1 blue
    "CsI_Tl":   "#eb6834",  # slot 2 orange
    "EJ200":    "#1baf7a",  # slot 3 aqua
    "LaBr3_Ce": "#eda100",  # slot 4 yellow
    "CeBr3":    "#e87ba4",  # slot 5 magenta
    "CLYC":     "#008300",  # slot 6 green
    "CLLB":     "#4a3aa7",  # slot 7 violet
}

METRICS = [
    ("TotalInteractionEfficiency", "Total Interaction Efficiency"),
    ("FullEnergyPeakEfficiency", "Full-Energy-Peak Efficiency"),
    ("PeakToTotalRatio", "Peak-to-Total Ratio"),
]


def interpolate_at_reference(df, material, energy_kev, column):
    """Linearly interpolate `column` at REFERENCE_THICKNESS_CM for one
    (material, energy) combination, from the swept points bracketing it."""
    sub = df[(df["Material"] == material) & (df["Energy_keV"] == energy_kev)]
    sub = sub.sort_values("Thickness_cm")
    tmin, tmax = sub["Thickness_cm"].min(), sub["Thickness_cm"].max()
    if REFERENCE_THICKNESS_CM < tmin or REFERENCE_THICKNESS_CM > tmax:
        raise ValueError(
            f"{material} @ {energy_kev} keV: reference thickness "
            f"{REFERENCE_THICKNESS_CM} cm is outside the swept range "
            f"[{tmin:.3f}, {tmax:.3f}] cm"
        )
    return float(np.interp(REFERENCE_THICKNESS_CM, sub["Thickness_cm"], sub[column]))


def main():
    df = load_summary()

    for energy in ENERGIES_KEV:
        fig, axes = plt.subplots(1, 3, figsize=(16, 5))
        fig.suptitle(
            f"Efficiency comparison at {REFERENCE_THICKNESS_CM} cm thickness "
            f"-- {ENERGY_LABELS[energy]}"
        )

        x = np.arange(len(MATERIALS))
        labels = [MATERIAL_LABELS[m] for m in MATERIALS]
        colors = [MATERIAL_COLORS[m] for m in MATERIALS]

        for ax, (column, title) in zip(axes, METRICS):
            values = [
                interpolate_at_reference(df, m, energy, column) for m in MATERIALS
            ]
            ax.bar(x, values, color=colors)
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha="right")
            ax.set_title(title)
            ax.set_ylabel(title)
            ax.set_ylim(0, 1.0)
            ax.grid(axis="y", alpha=0.3)

        fig.tight_layout(rect=[0, 0, 1, 0.95])
        outname = f"figures/bars_{energy}keV.png"
        fig.savefig(outname, dpi=150)
        print(f"Saved {outname}")
        plt.close(fig)

    print("Done.")


if __name__ == "__main__":
    main()
