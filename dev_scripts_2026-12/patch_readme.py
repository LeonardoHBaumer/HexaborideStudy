
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/NeutronCapture/README.txt"
s = p.read_text()
def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)

sub("""with Q = 2.31 MeV, shared as 1.47 MeV to the alpha and 0.84 MeV to the Li-7
recoil. Both products are short-range ions: a few micrometres in these
""","""with Q = 2.31 MeV, shared as 1.47 MeV to the alpha and 0.84 MeV to the Li-7
recoil (the Li-7 is left in its 478 keV excited state: the ~94% branch). In
the other ~6% the Li-7 is born in its ground state and the ions share
2.79 MeV (alpha 1.78 MeV, Li-7 1.01 MeV) with no gamma; the G4NDL 4.7.1 cross
sections give a 6.3% ground-state branch at 1e-5 eV. Both products are
short-range ions: a few micrometres in these
""")

sub("""18 materials in total. All share the same crystal structure (MB6, cubic) and
use measured densities for the undoped variants. Li-doped densities are
calculated assuming constant unit-cell volume.
""","""18 materials in total. All share the same crystal structure (MB6, cubic).
The undoped densities are those in HexaborideMaterials.cc (the source of
each value is not documented there). Li-doped densities are calculated
assuming constant unit-cell volume.
""")

sub("""LITHIUM DOPING MODEL
""","""NOTE ON THE 100% B-10 DENSITIES (open issue, 2026-12)

The code builds the _B10 materials with the SAME mass density as the natural
boron ones (2.44, 3.42, 4.28 g/cm3). The n(B-10) column above for those rows
corresponds to a constant unit-cell volume (CaB6_B10 2.329, SrB6_B10 3.313,
BaB6_B10 4.179 g/cm3), not to what is simulated. With the densities actually
used, n(B-10) is higher by 4.8% (Ca), 3.2% (Sr) and 2.4% (Ba), and the capture
at 3 um is overestimated by about 4.5%, 3.1% and 2.3%. The 100% B-10 results
are not used in the paper.

LITHIUM DOPING MODEL
""")

sub("""Li-6 has a capture cross section of ~940 barns at 25 meV and produces the
reaction Li-6(n,t)alpha. This channel is included in the capture probability
but the triton product is not explicitly scored (see LIMITATIONS).

KEY FINDING ON LITHIUM DOPING

At 1.0-2.5 at% natural Li, the detection efficiency DECREASES slightly
compared to undoped material. The dilution of B-10 by the added Li mass
dominates over the small Li-6 capture contribution. Li doping is not an
effective lever for improving neutron detection efficiency in hexaborides.
""","""Li-6 has a capture cross section of ~940 barns at 25 meV and produces the
reaction Li-6(n,t)alpha. This channel is counted as a capture and its alpha
is scored as an alpha; the triton is tracked and its energy deposit in the
film falls into OtherFilmEdep (see LIMITATIONS).

KEY FINDING ON LITHIUM DOPING

At 1.0-2.5 at% natural Li the capture probability changes by <= 0.4%, as an
analytic model with Li-6 (940 b) and the Geant4 densities predicts. B-10
dilution is NOT the cause of the lower efficiency. The deficit appears AFTER
the capture: at 2.5 at% Li, natural boron, pooled over thickness, the PIN
efficiency is lower by 1.15 +- 0.36% and the ideal readout by 0.60 +- 0.43%
(about 8x more events would be needed for +-0.15%), and the effective alpha
escape range is 0.8-2.3% shorter. Li-6 captures also emit no Li-7 and no
478 keV gamma (0.9973 Li-7 per capture at 2.5 at%, measured at 30 um; 0.934
gamma per capture instead of 0.937). Compare variants with curves pooled over
thickness: single-thickness values at 3 um carry 2-3% noise in natural boron.
Li doping is not an effective lever for improving neutron detection
efficiency in hexaborides.
""")

sub("""The following identity must hold for every run:

    FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep

Residual after subtracting all three channels is ~10^-5 keV/neutron,
bounding the direct-ionisation hypothesis from above.
""","""The following identity holds for every run:

    FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep

It holds BY CONSTRUCTION: every energy deposit in the film is added to the
total and to exactly one of the three channels. It checks the bookkeeping
(the residual is zero up to numerical effects), not the
physics, and it is NOT a bound on direct ionisation by the neutron. A
physical bound is the energy deposited in events with no capture: 2.3e-6 of
the total film deposit.


WHAT OtherFilmEdep CONTAINS

Natural boron, no Li; Geant4 11.4.3, G4NDL 4.7.1; diagnostic runs with
2e5 events (CaB6, SrB6, BaB6 at 3 and 110 um):

    * Mostly photoelectrons from ~0.74 photons per capture of 1-4.5 keV that
      Geant4 itself creates in the B-10(n,alpha) final state, in pairs of
      equal energy and opposite direction. They come from the energy-balance
      adjustment of G4ParticleHP (G4ParticleHPFinalState::adjust_final_state),
      not from the nuclear data: G4NDL holds a single photon, 477.602 keV.
      They give 98.5-99.6% of Other at 3 um and 69-78% at 110 um.
      /process/had/particle_hp/do_not_adjust_final_state true (given after
      /run/initialize) removes them and changes neither the capture
      probability, the mean film deposit, the PIN efficiency nor the Li
      channel within statistics. They are numerical, not physical.
    * Compton electrons of the 478 keV gamma (21-29% at 110 um). Together
      with photoabsorption of that gamma and a few recoils of rare isotopes
      they account for every capture with Other > 30 keV in undoped films.
    * With Li: the triton of Li-6(n,t)alpha and its delta rays (56% of Other
      at 3 um and 75% at 110 um in CaB6 with 2.5 at% Li).
""")

sub("""    Emitted   Created by the capture. Exactly one alpha and one Li-7
              per B-10 capture, always.
""","""    Emitted   Created by the capture. Exactly one alpha and one Li-7
              per B-10 capture. (Li-6(n,t)alpha emits an alpha and no Li-7,
              so Li7Emitted per capture is slightly below 1 with Li.)
""")

sub("""All scripts produce two-panel figures: left panel for natural boron,
right panel for 100% B-10. Within each panel, line style encodes dopant:
solid = undoped, dotted = 1.0 at% Li, dash-dot = 2.5 at% Li.
""","""Most scripts produce two-panel figures: left panel for natural boron,
right panel for 100% B-10 (not used in the paper). plot_gamma_branch.py is
the exception: three panels, natural boron only. Line style encodes dopant:
solid = undoped, dotted = 1.0 at% Li, dash-dot = 2.5 at% Li.
""")

sub("""plot_gamma_branch.py
    478 keV gammas emitted and escaped per neutron. FilmSlab.
    Emission flat at ~0.94/capture. Escape = 1.000 at all thicknesses:
    the film is transparent to this gamma.
""","""plot_gamma_branch.py
    478 keV gamma, natural boron, FilmSlab. Three panels: emission per
    capture vs thickness (flat at 0.937); fraction of the emitted gammas that
    interact in the film vs thickness, with the NIST XCOM prediction;
    emission per capture vs Li content. Needs 19-column CSVs.
""")

sub("""plot_direct_residual.py
    Tight upper bound on direct neutron ionisation. FilmSlab.
    Residual = FilmEdep - AlphaFilmEdep - Li7FilmEdep - OtherFilmEdep.
    Result: ~10^-5 to 10^-3 keV/neutron, six orders below nuclear signal.
""","""plot_direct_residual.py
    Bookkeeping check, NOT a physical bound. FilmSlab.
    Residual = FilmEdep - AlphaFilmEdep - Li7FilmEdep - OtherFilmEdep is
    zero by construction; any non-zero value plotted is numerical, not
    physical.
""")

sub("""    PracticalPIN. The front stack reduces efficiency ~10-15% vs FilmOnSi.
""","""    PracticalPIN. PIN/ideal readout is ~0.85 (13-16% lower): ~5% from the
    front stack and the rest from the 100 keV threshold.
""")

sub("""    BaB6: 1.751%    BaB6_B10: 8.75%

Li doping slightly reduces capture (B-10 dilution dominates):
    CaB6_Li1: 1.919%   CaB6_Li25: 1.923%
""","""    BaB6: 1.751%    BaB6_B10: 8.75%

The _B10 values are overestimated by about 2.3-4.5% (see the note on the
100% B-10 densities under MATERIALS).

Li doping changes capture by <= 0.4% (CaB6_Li1: 1.919%, CaB6_Li25: 1.923%),
within the +-1.6% noise of a single 3 um point; see KEY FINDING ON LITHIUM
DOPING.
""")

sub("""The front stack reduces efficiency ~10-15% relative to ideal FilmOnSi.

478 KEV GAMMA BRANCH:

    Emission: 0.93 per capture (nuclear branching ratio, flat in thickness)
    Escape:   1.000 at every thickness up to 110 um

The film is completely transparent to the capture gamma.

DIRECT DEPOSITION RESIDUAL:

    ~10^-5 to 10^-3 keV/neutron across all materials and thicknesses.
    Six orders of magnitude below the ~2000 keV/capture nuclear signal.
    Direct ionisation by the neutron is negligible.
""","""PIN/ideal readout is ~0.85 (13-16% lower): the front stack transmits ~0.95 of
the products and ~0.875 of those survive the 100 keV threshold.

478 KEV GAMMA BRANCH (natural boron, CSVs with the 2026-12 counting fix):

    Emission:    0.937 per capture, flat in thickness (CaB6 0.9372, SrB6
                 0.9371, BaB6 0.9369); 0.936 at 1.0 at% Li and 0.934 at
                 2.5 at% Li (Li-6 captures emit no 478 keV gamma)
    Interaction: fraction of the emitted gammas that interact inside the
                 film: 0.09%, 0.09%, 0.16% at 10 um and 0.58%, 0.87%, 1.16%
                 at 110 um (Ca, Sr, Ba)

The simulated interaction agrees with the NIST XCOM total attenuation
(coherent scattering included) within 2% in the attenuation coefficient
(scale factors 0.980, 1.005, 1.015). The film is practically transparent to
the capture gamma, but not exactly: 99.4%, 99.2% and 98.9% of the emitted
gammas leave a 110 um film without interacting.

Triggers with no ion crossing the front stack in PracticalPIN (threshold
100 keV, captures only) are 1.4-1.6% of all triggers at 3 um and 7.6-9.0% at
10 um; they all carry a 478 keV gamma. A 300 keV threshold removes 93-97% of
them at a cost of 20-22% of the ion-triggered efficiency.

DIRECT IONISATION BY THE NEUTRON:

    The energy deposited in events with no capture is 2.3e-6 of the total
    film deposit: direct ionisation by the neutron is negligible. (The
    identity residual under OUTPUT COLUMNS does not measure this.)
""")

sub("""Agreement across three orders of magnitude in thickness.
""","""Agreement across three orders of magnitude in thickness.

A fit of sigma_eff to the sweeps gives 3869 +- 1.5 b (chi2/ndf = 158/179);
3840 b gives chi2 = 518. The 3840 b value has no refereed citation yet.
""")

sub("  - Emitted per capture = 1.000 for alpha and Li-7 (nuclear stoichiometry)\n",
    "  - Emitted per capture = 1.000 for alpha and Li-7 in undoped films\n    (nuclear stoichiometry)\n")
sub("  - Gamma emission per capture = 0.93 (matching ~94% branching ratio)\n",
    "  - Gamma emission per capture = 0.937 (flat; matches the 93.7% Li-7*\n    branch of the G4NDL data)\n")
sub("  - FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep (to float precision)\n",
    "  - FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep (by construction;\n    a bookkeeping check only)\n")

sub("""  - Triton channel not scored. Li-6(n,t)alpha captures are counted in the
    capture probability but the triton and its recoil alpha are not tracked
    in the secondary-product columns. At 1-2.5 at% natural Li, the Li-6
    contribution is < 1% of total captures. The effect on escape and
    readout metrics is negligible.
""","""  - Triton channel only partly scored. Li-6(n,t)alpha captures are counted
    as captures and their alpha is scored as an alpha, but there are no
    triton columns: its film deposit is in OtherFilmEdep and it is not
    counted when it crosses into the sensor. At 2.5 at% Li the Li-6 captures
    are 0.29% of the total in CaB6 (0.273 +- 0.007% predicted).

  - No external gamma. Only the gamma produced by the capture itself is
    simulated; gamma rejection (n/gamma discrimination) is not evaluated.

  - The final-state adjustment of G4ParticleHP is active (default). It adds
    pairs of 1-4.5 keV photons that have no physical meaning (see
    WHAT OtherFilmEdep CONTAINS).
""")
sub("|   |-- plot_gamma_branch.py         478 keV gamma emission and escape\n","|   |-- plot_gamma_branch.py         478 keV gamma emission and interaction\n")
sub("|   |-- plot_direct_residual.py      Direct-deposition residual (H1 bound)\n","|   |-- plot_direct_residual.py      Bookkeeping check (identity residual)\n")
p.write_text(s)
print("README updated")
