#!/usr/bin/env python3
"""
plot_pilot.py

Quick pilot plot: the 3 Part-2 efficiency metrics vs. thickness, for one
material+energy combination, read directly from run_summary.csv.

Axes:
  x: Thickness (cm), log scale -- the sweep is log-spaced, and the
     physics spans nearly three decades (thin: negligible interaction,
     thick: saturated near t99), so log-x is the only scale that shows
     both regimes without crushing one of them.
  y: Efficiency (fraction, 0-1) -- all three Part-2 metrics share this
     scale, so one linear y-axis is correct (no dual-axis).
"""

import pandas as pd
import matplotlib.pyplot as plt

MATERIAL = "NaI_Tl"
ENERGY_KEV = 662

df = pd.read_csv("run_summary.csv")
sub = df[(df["Material"] == MATERIAL) & (df["Energy_keV"] == ENERGY_KEV)]
sub = sub.sort_values("Thickness_cm")

fig, ax = plt.subplots(figsize=(7, 5), facecolor="#fcfcfb")
ax.set_facecolor("#fcfcfb")

ax.plot(sub["Thickness_cm"], sub["TotalInteractionEfficiency"],
        color="#2a78d6", linewidth=2, marker="o", markersize=5,
        label="Total interaction efficiency")
ax.plot(sub["Thickness_cm"], sub["FullEnergyPeakEfficiency"],
        color="#eb6834", linewidth=2, marker="o", markersize=5,
        label="Full-energy peak efficiency")
ax.plot(sub["Thickness_cm"], sub["PeakToTotalRatio"],
        color="#1baf7a", linewidth=2, marker="o", markersize=5,
        label="Peak-to-total ratio")

ax.set_xscale("log")
ax.set_xlabel("Thickness (cm)", color="#0b0b0b")
ax.set_ylabel("Efficiency (fraction)", color="#0b0b0b")
ax.set_ylim(0, 1.05)
ax.set_title(f"NaI(Tl) -- {ENERGY_KEV} keV", color="#0b0b0b")

ax.grid(True, which="both", color="#e1e0d9", linewidth=0.8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_color("#c3c2b7")
ax.spines["bottom"].set_color("#c3c2b7")
ax.tick_params(colors="#898781")

ax.legend(frameon=False, loc="center right")

plt.tight_layout()
plt.savefig("pilot_NaI_Tl_662keV.png", dpi=150)
plt.show()
print("Saved pilot_NaI_Tl_662keV.png")
