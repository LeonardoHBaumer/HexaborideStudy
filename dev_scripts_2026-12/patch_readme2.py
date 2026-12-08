
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/NeutronCapture/README.txt"
s = p.read_text()
def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)

sub("""The undoped densities are those in HexaborideMaterials.cc (the source of
each value is not documented there). Li-doped densities are calculated
assuming constant unit-cell volume.
""","""The undoped densities in HexaborideMaterials.cc are Materials Project
(calculated, GGA) values: SrB6 3.42 g/cm3 (mp-242) and BaB6 4.28 g/cm3
(mp-954) were checked against the Materials Project pages; CaB6 2.44 g/cm3
(mp-865) was not checked (the page could not be retrieved). Materials Project
states that its calculated densities are typically underestimated because
computed cell volumes are overestimated by ~3% (+-6%). Li-doped densities are
calculated assuming constant unit-cell volume.
""")

sub("""the capture: at 2.5 at% Li, natural boron, pooled over thickness, the PIN
efficiency is lower by 1.15 +- 0.36% and the ideal readout by 0.60 +- 0.43%
(about 8x more events would be needed for +-0.15%), and the effective alpha
escape range is 0.8-2.3% shorter. Li-6 captures also emit no Li-7 and no
""","""the capture. At 2.5 at% Li, natural boron, pooled over thickness (mean of
the three cations, each relative to its undoped film):

    per incident neutron:  capture +0.21 +- 0.09%
                           ideal readout -0.62 +- 0.43%
                           PIN (> 100 keV) -1.15 +- 0.36%
    per capture:           ideal readout -0.82 +- 0.44%
                           PIN -1.35 +- 0.37%

At 1.0 at% the PIN is lower by 1.06% per incident neutron, so no clear dose
dependence appears between 1.0 and 2.5 at% within the errors. The effective
alpha escape range is 1.1-2.3% shorter at 2.5 at% (each value +-1%). About 6x
(PIN) to 8x (readout) more events would be needed for +-0.15%. Li-6 captures
also emit no Li-7 and no
""")
p.write_text(s); print("ok")
