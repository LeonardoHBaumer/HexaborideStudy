
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/NeutronCapture/README.txt"
s = p.read_text()
def rep(o, n):
    global s
    assert s.count(o) == 1, o[:60]
    s = s.replace(o, n)

# density table rows for natural BaB6_Li
rep("    BaB6_Li1        4.2720            1.516e22      natural B, 1.0 at% Li\n    BaB6_Li25       4.2880            1.516e22      natural B, 2.5 at% Li\n",
    "    BaB6_Li1        4.2904            1.522e22      natural B, 1.0 at% Li\n    BaB6_Li25       4.3064            1.522e22      natural B, 2.5 at% Li\n")
rep("calculated assuming constant unit-cell volume (exception: BaB6_Li1 and\nBaB6_Li25, see KNOWN ISSUE below).",
    "calculated assuming constant unit-cell volume (rho_doped = rho_undoped x\nM_doped / M_undoped; the Ba values were corrected on 2026-12-02, see below).")

# known issue -> corrected
a = s.index("KNOWN ISSUE (natural boron, not corrected)")
b = s.index("LITHIUM DOPING MODEL")
s = s[:a] + """CORRECTION OF THE BaB6 Li-DOPED DENSITIES (2026-12-02): BaB6_Li1 and BaB6_Li25
had been built with 4.272 and 4.288 g/cm3, about 0.4% below the constant-volume
values (4.2904 and 4.3064 g/cm3); the Ca and Sr Li-doped densities already
followed the rule to 0.03% or better. The two materials were corrected and
their 6 macros re-run (152 points). The pooled capture ratio doped/undoped
(FilmSlab, all thicknesses) for BaB6 changed from 0.9980 and 0.9994 to 1.0010
and 1.0023 (+-0.0016), now in line with Ca (1.0018, 1.0035) and Sr (1.0021,
1.0038) and with the analytic expectation (+0.10% and +0.27%).

""" + s[b:]

# Li doping key finding
a = s.index("KEY FINDING ON LITHIUM DOPING")
b = s.index("To add a new material, edit materials/HexaborideMaterials.cc.")
s = s[:a] + """KEY FINDING ON LITHIUM DOPING

At 1.0-2.5 at% natural Li the capture probability changes by <= 0.4%, as an
analytic model with Li-6 (940 b) and the Geant4 densities predicts (+0.10% and
+0.27%). B-10 dilution is NOT the cause of the lower efficiency. The deficit
appears AFTER the capture. At 2.5 at% Li, natural boron, pooled over thickness
(inverse-variance mean of the three cations, each relative to its undoped
film):

    per incident neutron:  capture +0.32 +- 0.09%
                           ideal readout -0.66 +- 0.43%
                           PIN (> 100 keV) -1.11 +- 0.36%
    per capture:           ideal readout -0.98 +- 0.44%
                           PIN -1.43 +- 0.37%

At 1.0 at% the PIN is lower by 1.01% per incident neutron, so no clear dose
dependence appears between 1.0 and 2.5 at% within the errors. The effective
alpha escape range is 1.8-2.2% shorter at 2.5 at% (each value +-1%). About 6x
(PIN) to 8x (readout) more events would be needed for +-0.15%. Li-6 captures
also emit no Li-7 and no 478 keV gamma (0.9972 Li-7 per capture at 2.5 at%;
0.934 gamma per capture instead of 0.937). Compare variants with curves pooled
over thickness: single-thickness values at 3 um carry 2-3% noise in natural
boron. Li doping is not an effective lever for improving neutron detection
efficiency in hexaborides.

""" + s[b:]

# gamma leaving fractions
rep("99.4%, 99.2% and 98.9% of the emitted", "99.4%, 99.1% and 98.8% of the emitted")
p.write_text(s); print("README patched")
