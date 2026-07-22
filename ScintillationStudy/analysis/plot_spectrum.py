#!/usr/bin/env python3
"""
plot_spectrum.py

Plots the deposited-energy spectrum (pulse-height spectrum) for one
material + energy + thickness combination, reading the 200-bin
histogram straight out of spectra.csv -- no per-event data was ever
written to disk.

Usage:
    python3 plot_spectrum.py <material> <energy_kev> <thickness_cm>

Example:
    python3 plot_spectrum.py NaI_Tl 662 5

Axes:
  x: Deposited energy (keV), linear -- energy is a linear physical
     quantity, gamma spectra are always shown linear-x.
  y: Counts, log scale -- the photopeak and the Compton continuum
     typically differ by 1-2 orders of magnitude in height; a linear
     y-axis would flatten the continuum to invisibility. Bins with
     zero counts simply do not render on a log axis (a normal gap,
     not an error).
"""

import sys
import matplotlib.pyplot as plt
from scintdata import load_spectra, filter_run, bin_columns, spectrum_bin_edges, MATERIAL_LABELS


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)

    material = sys.argv[1]
    energy_kev = float(sys.argv[2])
    thickness_cm = float(sys.argv[3])

    df = load_spectra()
    row = filter_run(df, material=material, energy_kev=energy_kev,
                      thickness_cm=thickness_cm)
    if row.empty:
        print(f"No run found for {material} at {energy_kev} keV near {thickness_cm} cm")
        sys.exit(1)
    row = row.iloc[0]

    actual_thickness = row["Thickness_cm"]
    counts = row[bin_columns()].values.astype(float)
    edges, _ = spectrum_bin_edges(energy_kev)
    centers = [(edges[i] + edges[i + 1]) / 2 for i in range(len(edges) - 1)]

    fig, ax = plt.subplots(figsize=(8, 5), facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")

    ax.step(centers, counts, where="mid", color="#2a78d6", linewidth=1.5)
    ax.fill_between(centers, counts, step="mid", color="#2a78d6", alpha=0.15)

    ax.set_yscale("log")
    ax.set_xlabel("Deposited energy (keV)", color="#0b0b0b")
    ax.set_ylabel("Counts", color="#0b0b0b")
    ax.set_title(f"{MATERIAL_LABELS.get(material, material)} -- "
                 f"{energy_kev} keV, {actual_thickness:.3f} cm",
                 color="#0b0b0b")

    ax.axvline(energy_kev, color="#eb6834", linewidth=1, linestyle="--",
               label=f"E_incident = {energy_kev} keV")
    ax.legend(frameon=False)

    ax.grid(True, which="major", color="#e1e0d9", linewidth=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#c3c2b7")
    ax.spines["bottom"].set_color("#c3c2b7")
    ax.tick_params(colors="#898781")

    plt.tight_layout()
    out_name = f"spectrum_{material}_{energy_kev}keV_{actual_thickness:.2f}cm.png"
    plt.savefig(out_name, dpi=150)
    plt.show()
    print(f"Saved {out_name}")


if __name__ == "__main__":
    main()
