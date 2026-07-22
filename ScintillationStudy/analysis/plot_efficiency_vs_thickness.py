#!/usr/bin/env python3
"""
plot_efficiency_vs_thickness.py

Part 2 sweep plots: for each of the 7 spec energies, one figure with 3
side-by-side panels (total interaction efficiency, full-energy peak
efficiency, peak-to-total ratio), all 7 materials overlaid per panel.

Axes:
  x: Thickness (cm), log scale on every panel -- the sweep spans
     ~3 decades, same reasoning as the pilot plot.
  y: Efficiency / ratio (fraction, 0-1) -- all three metrics share this
     range, so each panel gets one linear y-axis, no dual axes.
"""

import os
import matplotlib.pyplot as plt
from scintdata import load_summary, MATERIALS, MATERIAL_LABELS, ENERGIES_KEV, ENERGY_LABELS

# Fixed categorical color per material -- same color always means the
# same material, across every figure this script produces.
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
    ("TotalInteractionEfficiency", "Total interaction efficiency"),
    ("FullEnergyPeakEfficiency", "Full-energy peak efficiency"),
    ("PeakToTotalRatio", "Peak-to-total ratio"),
]

OUT_DIR = "figures"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = load_summary()

    for energy in ENERGIES_KEV:
        fig, axes = plt.subplots(1, 3, figsize=(16, 5), facecolor="#fcfcfb")

        for ax, (column, title) in zip(axes, METRICS):
            ax.set_facecolor("#fcfcfb")
            for material in MATERIALS:
                sub = df[(df["Material"] == material) & (df["Energy_keV"] == energy)]
                sub = sub.sort_values("Thickness_cm")
                ax.plot(sub["Thickness_cm"], sub[column],
                        color=MATERIAL_COLORS[material], linewidth=2,
                        marker="o", markersize=3.5,
                        label=MATERIAL_LABELS[material])

            ax.set_xscale("log")
            ax.set_xlabel("Thickness (cm)", color="#0b0b0b")
            ax.set_ylabel(title, color="#0b0b0b")
            ax.set_ylim(0, 1.05)
            ax.set_title(title, color="#0b0b0b")
            ax.grid(True, which="both", color="#e1e0d9", linewidth=0.8)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#c3c2b7")
            ax.spines["bottom"].set_color("#c3c2b7")
            ax.tick_params(colors="#898781")

        # Single shared legend for all 3 panels -- the material set is
        # identical across them.
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=7,
                   frameon=False, bbox_to_anchor=(0.5, 1.05))

        fig.suptitle(ENERGY_LABELS[energy], color="#0b0b0b", y=1.12, fontsize=13)
        plt.tight_layout()

        out_name = f"{OUT_DIR}/efficiency_{energy}keV.png"
        plt.savefig(out_name, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {out_name}")


if __name__ == "__main__":
    main()
