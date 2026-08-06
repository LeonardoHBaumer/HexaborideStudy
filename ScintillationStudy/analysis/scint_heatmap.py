"""
scint_heatmap.py
Heatmap of Total Interaction Efficiency vs. Energy (x) and Material (y)
for the ScintillationStudy module, evaluated at the sweep thickness
closest to 1.0 cm for each material (the data uses a per-material
geometric thickness sweep, so no material has an exact 1.0 cm point).

Data source: scint_efficiency.csv (pasted by the user), columns:
Material, Energy_keV, Thickness_cm, NEvents, NInteracted, NFullPeak,
TotalInteractionEfficiency, FullEnergyPeakEfficiency, PeakToTotalRatio
"""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd
import os

CSV_PATH = "run_summary.csv"
OUT_DIR = "."
TARGET_THICKNESS_CM = 1.0

# -- Display-friendly material labels (code name -> poster label) --
MATERIAL_LABELS = {
    "CLLB": "CLLB",
    "CLYC": "CLYC",
    "CeBr3": "CeBr$_3$",
    "CsI_Tl": "CsI(Tl)",
    "EJ200": "EJ-200 (PVT)",
    "LaBr3_Ce": "LaBr$_3$(Ce)",
    "NaI_Tl": "NaI(Tl)",
}
# Row order (top to bottom) for the heatmap's Y axis
MATERIAL_ORDER = ["NaI_Tl", "CsI_Tl", "EJ200", "LaBr3_Ce", "CeBr3", "CLYC", "CLLB"]

# -- Energy columns, with isotope source labels --
ENERGY_SOURCE = {
    59.5: "$^{241}$Am",
    186: "$^{235}$U",
    414: "$^{239}$Pu",
    662: "$^{137}$Cs",
    1173: "$^{60}$Co",
    1332: "$^{60}$Co",
    2614: "$^{208}$Tl",
}
ENERGY_ORDER = [59.5, 186, 414, 662, 1173, 1332, 2614]

# -- Dark-blue -> red diverging-style sequential gradient (distinct from
# the blue/yellow palette used elsewhere on the poster) --
CMAP = LinearSegmentedColormap.from_list(
    "navy_to_red",
    ["#0b1d4d", "#1f4fa3", "#4f9bd9", "#f4f1a8", "#e8622c", "#8c1010"],
    N=256,
)

FS_TITLE = 26
FS_SUPTITLE = 15
FS_AXIS = 20
FS_TICK = 15
FS_ANNOT = 13
FS_CBAR = 15

df = pd.read_csv(CSV_PATH)

# -- Select, per (material, energy), the row whose Thickness_cm is
# closest to TARGET_THICKNESS_CM. No material has an exact 1.0 cm
# sweep point (geometric progression per material), so this is a
# nearest-neighbor selection, not an exact match. --
rows = []
for mat in MATERIAL_ORDER:
    for e in ENERGY_ORDER:
        sub = df[(df["Material"] == mat) & (df["Energy_keV"] == e)]
        if sub.empty:
            rows.append({"Material": mat, "Energy_keV": e,
                         "Thickness_cm": np.nan, "TotalInteractionEfficiency": np.nan})
            continue
        idx = (sub["Thickness_cm"] - TARGET_THICKNESS_CM).abs().idxmin()
        best = sub.loc[idx]
        rows.append({"Material": mat, "Energy_keV": e,
                     "Thickness_cm": best["Thickness_cm"],
                     "TotalInteractionEfficiency": best["TotalInteractionEfficiency"]})

sel = pd.DataFrame(rows)

# Report the actual thickness used per material (sanity check --
# should all be reasonably close to 1.0 cm across the 7 energies)
print("Nearest-to-1cm thickness actually used, per material:")
for mat in MATERIAL_ORDER:
    ts = sel[sel["Material"] == mat]["Thickness_cm"].values
    print(f"  {mat:10s}: min={ts.min():.4f}  max={ts.max():.4f}  (target 1.0 cm)")

# -- Pivot into the 7 (material) x 7 (energy) matrix --
matrix = sel.pivot(index="Material", columns="Energy_keV",
                    values="TotalInteractionEfficiency")
matrix = matrix.reindex(index=MATERIAL_ORDER, columns=ENERGY_ORDER)
data = matrix.values

fig, ax = plt.subplots(figsize=(19.7, 10.5))  # ~50 cm wide, poster convention

im = ax.imshow(data, cmap=CMAP, aspect="auto",
                vmin=np.nanmin(data), vmax=np.nanmax(data))

# -- Axis ticks / labels --
ax.set_xticks(np.arange(len(ENERGY_ORDER)))
xticklabels = [f"{e:g} keV\n({ENERGY_SOURCE[e]})" for e in ENERGY_ORDER]
ax.set_xticklabels(xticklabels, fontsize=FS_TICK)

ax.set_yticks(np.arange(len(MATERIAL_ORDER)))
ax.set_yticklabels([MATERIAL_LABELS[m] for m in MATERIAL_ORDER], fontsize=FS_TICK)

ax.set_xlabel("Gamma-ray energy", fontsize=FS_AXIS, labelpad=14)
ax.set_ylabel("Scintillator material", fontsize=FS_AXIS, labelpad=14)

# -- Cell annotations (efficiency values) --
for i in range(len(MATERIAL_ORDER)):
    for j in range(len(ENERGY_ORDER)):
        val = data[i, j]
        if np.isnan(val):
            continue
        # Choose text color for contrast against the cell's background
        norm_val = (val - np.nanmin(data)) / (np.nanmax(data) - np.nanmin(data))
        txt_color = "white" if (norm_val < 0.35 or norm_val > 0.85) else "black"
        ax.text(j, i, f"{val:.3f}", ha="center", va="center",
                fontsize=FS_ANNOT, color=txt_color)

# -- Gridlines between cells --
ax.set_xticks(np.arange(-0.5, len(ENERGY_ORDER), 1), minor=True)
ax.set_yticks(np.arange(-0.5, len(MATERIAL_ORDER), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=1.5)
ax.tick_params(which="minor", bottom=False, left=False)

# -- Colorbar --
cbar = fig.colorbar(im, ax=ax, pad=0.02)
cbar.set_label("Total interaction efficiency", fontsize=FS_CBAR)
cbar.ax.tick_params(labelsize=FS_TICK)

fig.suptitle(f"ScintillationStudy: total interaction efficiency vs. energy and material\n"
             f"(thickness $\\approx$ 1 cm, nearest sweep point per material)",
             fontsize=FS_SUPTITLE, y=0.98)

plt.tight_layout()

outfile = os.path.join(OUT_DIR, "scint_heatmap.png")
plt.savefig(outfile, dpi=300, bbox_inches="tight")
plt.savefig(os.path.join(OUT_DIR, "scint_heatmap.svg"), bbox_inches="tight")
plt.show()

print(f"\nPlot saved to: {outfile}")
