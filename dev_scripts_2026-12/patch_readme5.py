
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/NeutronCapture/README.txt"
s = p.read_text()
ROWS = """    CaB6            2.4400            1.672e22      natural B
    SrB6            3.4200            1.613e22      natural B
    BaB6            4.2800            1.522e22      natural B
    CaB6_B10        2.3287            8.401e22      100% B-10
    SrB6_B10        3.3126            8.104e22      100% B-10
    BaB6_B10        4.1786            7.648e22      100% B-10
    CaB6_Li1        2.4510            1.672e22      natural B, 1.0 at% Li
    CaB6_Li25       2.4690            1.672e22      natural B, 2.5 at% Li
    SrB6_Li1        3.4310            1.613e22      natural B, 1.0 at% Li
    SrB6_Li25       3.4490            1.613e22      natural B, 2.5 at% Li
    BaB6_Li1        4.2720            1.516e22      natural B, 1.0 at% Li
    BaB6_Li25       4.2880            1.516e22      natural B, 2.5 at% Li
    CaB6_B10_Li1    2.3401            8.401e22      100% B-10, 1.0 at% Li
    CaB6_B10_Li25   2.3576            8.401e22      100% B-10, 2.5 at% Li
    SrB6_B10_Li1    3.3236            8.104e22      100% B-10, 1.0 at% Li
    SrB6_B10_Li25   3.3405            8.104e22      100% B-10, 2.5 at% Li
    BaB6_B10_Li1    4.1890            7.648e22      100% B-10, 1.0 at% Li
    BaB6_B10_Li25   4.2050            7.649e22      100% B-10, 2.5 at% Li"""

# 1) density table -------------------------------------------------------
a = s.index("    Material        Density (g/cm3)   n(B-10) (cm^-3)   Notes")
b = s.index("NOTE ON THE 100% B-10 DENSITIES (open issue, 2026-12)")
hdr = "    Material        Density (g/cm3)   n(B-10) (cm^-3)   Notes\n"
s = s[:a] + hdr + ROWS + "\n\n" + s[b:]

# 2) note block ----------------------------------------------------------
a = s.index("NOTE ON THE 100% B-10 DENSITIES (open issue, 2026-12)")
b = s.index("LITHIUM DOPING MODEL")
note = """DENSITIES OF THE 100% B-10 MATERIALS (corrected 2026-12-02)

The _B10 materials keep the unit-cell volume of the natural-boron compound;
only the mass of the formula unit changes (6 x 10.013 instead of 6 x 10.811
g/mol): rho(B-10) = rho(natural) x M(B-10) / M(natural). This gives
CaB6_B10 2.3287, SrB6_B10 3.3126 and BaB6_B10 4.1786 g/cm3 (Li-doped values in
the table above). Until commit 26320a3 these materials were built with the
natural-boron densities (2.44, 3.42, 4.28), which overestimated n(B-10) by
4.8%, 3.2% and 2.4% and the capture at 3 um by 4.5%, 3.1% and 2.3%. The same
edit fixes a typo in the Li mass of CaB6_B10_Li1, SrB6_B10_Li1 and
BaB6_B10_Li1 (0.478 g/mol instead of the 0.491 g/mol used for natural boron).
All 27 _B10 macros were re-run (684 points, same numbers of events as the
natural-boron sweeps, 19-column CSVs with the corrected gamma counting).

KNOWN ISSUE (natural boron, not corrected): the densities of BaB6_Li1 (4.272)
and BaB6_Li25 (4.288) are about 0.4% below the constant-volume values
(4.290 and 4.306 g/cm3). The Ca and Sr Li-doped densities follow the rule to
0.03% or better. The pooled capture ratio doped/undoped (FilmSlab, all
thicknesses) is 1.0024 and 1.0041 (Ca), 1.0027 and 1.0044 (Sr), but 0.9980
and 0.9994 (Ba) for 1.0 and 2.5 at% Li, each +-0.002; the Ba shortfall is
consistent with the density. Take this into account when reading the Li-doping
results for BaB6.

"""
s = s[:a] + note + s[b:]

# 3) sentence on constant volume ----------------------------------------
old = "calculated assuming constant unit-cell volume."
assert s.count(old) == 1
s = s.replace(old, "calculated assuming constant unit-cell volume (exception: BaB6_Li1 and\nBaB6_Li25, see KNOWN ISSUE below).")

# 4) results summary ----------------------------------------------------
for o, n in [
 ("    CaB6: 1.936%    CaB6_B10: 9.79%\n    SrB6: 1.873%    SrB6_B10: 9.33%\n    BaB6: 1.751%    BaB6_B10: 8.75%\n\nThe _B10 values are overestimated by about 2.3-4.5% (see the note on the\n100% B-10 densities under MATERIALS).\n",
  "    CaB6: 1.936%    CaB6_B10: 9.35%\n    SrB6: 1.873%    SrB6_B10: 9.05%\n    BaB6: 1.751%    BaB6_B10: 8.55%\n\nThe _B10 values use the corrected densities (see DENSITIES OF THE 100% B-10\\nMATERIALS); the statistical error of each is +-0.07%.\n".replace("\\n","\n")),
 ("    CaB6: 0.881%    CaB6_B10: 4.021%\n    SrB6: 0.812%    SrB6_B10: 3.732%\n    BaB6: 0.712%    BaB6_B10: 3.435%\n",
  "    CaB6: 0.881%    CaB6_B10: 3.962%\n    SrB6: 0.812%    SrB6_B10: 3.727%\n    BaB6: 0.712%    BaB6_B10: 3.427%\n"),
 ("    CaB6: 0.705%    CaB6_B10: 3.360%\n    SrB6: 0.657%    SrB6_B10: 3.119%\n    BaB6: 0.602%    BaB6_B10: 2.878%\n",
  "    CaB6: 0.705%    CaB6_B10: 3.349%\n    SrB6: 0.657%    SrB6_B10: 3.100%\n    BaB6: 0.602%    BaB6_B10: 2.881%\n"),
 ("Adding the three undoped 100% B-10 materials gives the same value,\n3869.0 +- 1.5 b (chi2/ndf = 158/179). The 3840 b value has no refereed\ncitation yet.",
  "The three undoped 100% B-10 materials alone (corrected densities) give\n3869.3 +- 1.8 b (chi2/ndf = 77.8/89), and the six together 3869.2 +- 1.5 b\n(chi2/ndf = 157.9/179); with 3840 b the six give chi2 = 516. Fits with\nbinomial errors. The 3840 b value is quoted, e.g., in Table 1 of Guardiola\net al., JINST 6 (2011) T09001, who take it from a textbook; a primary\nevaluation (ENDF/B or Mughabghab) still has to be cited."),
]:
    assert s.count(o) == 1, o[:40]
    s = s.replace(o, n)
p.write_text(s); print("README patched")
